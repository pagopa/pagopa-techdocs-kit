#!/usr/bin/env python3
"""Crea un manuale (prima versione) o la nuova versione di un manuale esistente.

    manuale   nuovo manuale dal template: cartelle, stato-manuale.md,
              00-indice.md ed elenco dei ticket JIRA del ciclo
    versione  nuova versione come cartella sorella della sorgente: eredita
              capitoli e _sorgenti/, riparte con stato e ticket puliti

Il tool non chiede nulla: le domande le fa la procedura, prima di chiamarlo.
Dove serve una decisione umana si ferma con codice 4 e dice quale opzione
`--conferma-…` la registra. Con --dry-run mostra l'identità risolta e cosa
farebbe, senza scrivere: è il passo da mostrare all'utente prima di creare.

Uso (dalla radice del repository dei manuali):

    python3 kit/tools/crea.py manuale --prodotto "Prodotto A" \\
        --manuale "Manuale per gli Integratori" --versione v1 --epica ABC-812 \\
        --ruolo "Ente creditore" --ruolo "Partner Tecnologico" --dry-run
    python3 kit/tools/crea.py versione --sorgente prodotto-a/manuale-integratori/v1.0.0 \\
        --versione v1.1 --dry-run

I ruoli degli utenti del manuale (`--ruolo`, ripetibile) sono obbligatori per
un nuovo manuale; una nuova versione li eredita dalla sorgente, salvo che
vengano ridichiarati.

Esito: 0 fatto (o da fare, con --dry-run); 4 serve una conferma; 1 errore.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

import kitlib as k

TEMPLATE_MANUALE = k.KIT / "template" / "manuale"
TEMPLATE_TICKET = k.KIT / "template" / "ticket-jira.md"
SERVE_CONFERMA = 4
NOTA_CICLO = (
    "vedi «Ciclo di prima versione e ciclo di nuova versione» in "
    "`kit/knowledge/processo/ticket-jira.md`"
)


class ServeConferma(Exception):
    pass


def ignora_spuri(_cartella, nomi):
    return [n for n in nomi if n == ".DS_Store"]


def epiche_del_prodotto(cartella_prodotto: Path, escluso: Path | None = None) -> list[str]:
    """Epiche dichiarate dagli altri manuali dello stesso prodotto."""
    trovate = set()
    if cartella_prodotto.is_dir():
        for m in cartella_prodotto.glob("*/*/_lavorazione/ticket-jira.md"):
            manuale = m.parent.parent
            if escluso is not None and manuale == escluso:
                continue
            e = k.epica_di(manuale)
            if e:
                trovate.add(f"{e[0]} - {e[1]}")
    return sorted(trovate)


def istanzia_file(percorso: Path, valori: dict[str, str]) -> None:
    percorso.write_text(k.istanzia(percorso.read_text(encoding="utf-8"), valori), encoding="utf-8")


def scrivi_istanza(dest: Path, valori: dict[str, str], riga_extra: list[str] | None) -> None:
    """Stato, indice ed elenco dei ticket nella cartella appena creata."""
    istanzia_file(k.file_stato(dest), valori)
    indice = dest / "00-indice.md"
    if "{{" in indice.read_text(encoding="utf-8"):
        istanzia_file(indice, valori)
    ticket = k.istanzia(TEMPLATE_TICKET.read_text(encoding="utf-8"), valori)
    (dest / "_lavorazione" / "ticket-jira.md").write_text(ticket, encoding="utf-8")
    stato = k.file_stato(dest)
    testo = stato.read_text(encoding="utf-8")
    if riga_extra:
        testo = k.aggiungi_riga(testo, "Ciclo di vita", riga_extra)
    testo = k.aggiungi_riga(
        testo, "Ciclo di vita", ["Generazione elenco ticket JIRA", valori["data"], valori["origine"]]
    )
    stato.write_text(testo, encoding="utf-8")


def cartelle(dest: Path, radice: Path) -> list[str]:
    return sorted(
        str(p.relative_to(radice)) + "/"
        for p in [dest, *dest.rglob("*")] if p.is_dir()
    )


# --- nuovo manuale ----------------------------------------------------------

def nuovo_manuale(a) -> dict:
    radice = a.radice.resolve()
    if not k.CHIAVE_JIRA.fullmatch(a.epica):
        raise k.ErroreKit(
            f"epica {a.epica!r} non ha la forma di una chiave JIRA (es. ABC-812): "
            "serve la chiave, non il titolo"
        )
    versione = k.normalizza_versione(a.versione)
    s_prodotto = k.slug_prodotto(a.prodotto)
    s_manuale = a.slug or k.slug_manuale(a.manuale)
    if not k.NOME_CARTELLA.fullmatch(s_manuale):
        raise k.ErroreKit(f"slug non valido: {s_manuale!r} (solo a-z, 0-9 e trattini)")
    dest = radice / s_prodotto / s_manuale / versione
    if dest.exists():
        raise k.ErroreKit(f"{dest.relative_to(radice)} esiste già: non sovrascrivo nulla")

    evoluzione = k.normalizza_versione(a.evoluzione_da) if a.evoluzione_da else ""
    if evoluzione and any((dest.parent / v).exists() for v in {evoluzione, a.evoluzione_da}):
        raise k.ErroreKit(
            f"la versione precedente {a.evoluzione_da} è nel repository: "
            "serve la procedura nuova-versione, che ne eredita i contenuti"
        )

    ruoli = k.normalizza_ruoli(a.ruolo or [])
    if not ruoli:
        raise k.ErroreKit(
            "servono i ruoli degli utenti del manuale (--ruolo, ripetibile): "
            "si dichiarano, non si deducono dal prodotto"
        )
    epica_titolo = a.epica_titolo or f"Documentazione Tecnica {a.prodotto}"
    altre = epiche_del_prodotto(radice / s_prodotto)
    dichiarata = f"{a.epica} - {epica_titolo}"
    processo = k.processo_corrente()
    esito = {
        "operazione": "nuovo manuale",
        "percorso": str(dest.relative_to(radice)) + "/",
        "prodotto": a.prodotto, "manuale": a.manuale, "versione": versione,
        "versione_dichiarata": a.versione, "slug": s_manuale,
        "ruoli_utente": ruoli,
        "prefisso_ticket": f"[{a.manuale} {versione}]",
        "epica": dichiarata,
        "epiche_altri_manuali_del_prodotto": altre,
        "processo": processo,
        "evoluzione_da": evoluzione or None,
        "avvisi": [],
    }
    if altre and dichiarata not in altre:
        esito["avvisi"].append(
            "altri manuali dello stesso prodotto dichiarano un'epica diversa: "
            "l'epica è del prodotto, verifica con l'utente quale usare"
        )
    if a.dry_run:
        return esito

    data = k.oggi()
    valori = {
        "prodotto": a.prodotto, "manuale": a.manuale, "versione": versione,
        "slug": s_manuale, "processo": processo,
        "ruoli_utente": k.lista_yaml(ruoli), "ruoli_utente_testo": ", ".join(ruoli),
        "evoluzione_da": evoluzione or "null",
        "evento_creazione": "Creazione manuale", "origine": "nuovo-manuale",
        "data": data, "percorso": esito["percorso"],
        "epica": a.epica, "epica_titolo": epica_titolo,
        "progetto": a.epica.split("-")[0],
        "ciclo": "prima versione" if not evoluzione else
                 f"evoluzione di {evoluzione}, versione precedente non presente nel repository",
    }
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(TEMPLATE_MANUALE, dest, ignore=ignora_spuri)
    extra = (
        [f"Versione precedente {evoluzione} non presente nel repository", data, "nuovo-manuale"]
        if evoluzione else None
    )
    scrivi_istanza(dest, valori, extra)
    esito["cartelle"] = cartelle(dest, radice)
    return esito


# --- nuova versione ---------------------------------------------------------

def riferimenti_alla_sorgente(dest: Path, versione_sorgente: str) -> list[str]:
    """Righe del contenuto ereditato che citano la versione precedente."""
    maj, mi, pa = k.numeri_versione(versione_sorgente)
    schema = re.compile(
        rf"\bv?{maj}\.{mi}(?:\.{pa})?\b|\bversione\s+v?{maj}(?:\.{mi})?\b", re.IGNORECASE
    )
    file = [dest / "00-indice.md", *sorted(dest.glob("0[1-5]-*/**/*.md"))]
    trovate = []
    for f in file:
        for n, riga in enumerate(k.leggi(f).splitlines(), 1):
            if schema.search(riga):
                trovate.append(f"{f.relative_to(dest)}:{n}: {riga.strip()[:120]}")
    return trovate


def nuova_versione(a) -> dict:
    radice = a.radice.resolve()
    sorgente = k.risolvi_manuale(radice, a.sorgente)
    versione = k.normalizza_versione(a.versione)
    dest = sorgente.parent / versione
    if dest.exists():
        raise k.ErroreKit(f"{dest.relative_to(radice)} esiste già: non sovrascrivo nulla")

    stato_testo = k.leggi(k.file_stato(sorgente))
    fm = k.frontmatter(stato_testo)
    identita = {
        "prodotto": k.valore(fm.get("prodotto")) or a.prodotto or "",
        "manuale": k.valore(fm.get("manuale")) or a.manuale or "",
        "slug": k.valore(fm.get("slug")) or a.slug or "",
    }
    mancanti = [c for c, v in identita.items() if not v]
    if mancanti:
        raise k.ErroreKit(
            "la sorgente non ha stato-manuale.md con l'identità completa: servono "
            + ", ".join(f"--{c}" for c in mancanti)
            + " (da chiedere all'utente, non da ricavare dai nomi di cartella)"
        )

    ereditata = k.epica_di(sorgente)
    if a.epica:
        if not k.CHIAVE_JIRA.fullmatch(a.epica):
            raise k.ErroreKit(f"epica {a.epica!r} non ha la forma di una chiave JIRA (es. ABC-812)")
        titolo = a.epica_titolo or (ereditata[1] if ereditata else f"Documentazione Tecnica {identita['prodotto']}")
        epica, origine_epica = (a.epica, titolo), "dichiarata ora"
    elif ereditata:
        epica, origine_epica = ereditata, "ereditata dalla sorgente"
    else:
        raise k.ErroreKit(
            "nella sorgente non c'è un'epica con chiave risolta: serve --epica "
            "(da chiedere all'utente; l'epica non si crea e non si inventa)"
        )

    ereditati = k.ruoli_utente(stato_testo)
    if a.ruolo:
        ruoli, origine_ruoli = k.normalizza_ruoli(a.ruolo), "dichiarati ora"
    else:
        ruoli, origine_ruoli = ereditati, "ereditati dalla sorgente"
    if not ruoli:
        raise k.ErroreKit(
            "la sorgente non dichiara i ruoli degli utenti del manuale (ruoli_utente): "
            "servono --ruolo, ripetibile (da chiedere all'utente, non da dedurre)"
        )

    stato_sorgente = k.valore(fm.get("stato"))
    esito = {
        "operazione": "nuova versione",
        "sorgente": str(sorgente.relative_to(radice)) + "/",
        "percorso": str(dest.relative_to(radice)) + "/",
        **identita,
        "versioni": f"{sorgente.name} → {versione}",
        "versione_dichiarata": a.versione,
        "ruoli_utente": ruoli, "ruoli_utente_origine": origine_ruoli,
        "prefisso_ticket": f"[{identita['manuale']} {versione}]",
        "epica": f"{epica[0]} - {epica[1]}", "epica_origine": origine_epica,
        "epiche_altri_manuali_del_prodotto": epiche_del_prodotto(sorgente.parent.parent, escluso=sorgente),
        "stato_sorgente": stato_sorgente or "nessuno stato-manuale.md",
        "approvazioni_esterne_sorgente": k.enti_esterni(stato_testo),
        "processo": k.processo_corrente(),
        "avvisi": [],
        "conferme_richieste": [],
    }

    if k.numeri_versione(versione) <= k.numeri_versione(sorgente.name) and not a.conferma_versione:
        esito["conferme_richieste"].append(
            f"la versione nuova {versione} non è maggiore della sorgente {sorgente.name}: "
            "conferma con --conferma-versione"
        )
    if stato_sorgente and stato_sorgente != "pubblicato-in-prod" and not a.conferma_stato:
        esito["conferme_richieste"].append(
            f"la sorgente è in stato {stato_sorgente}, non pubblicato-in-prod: "
            "conferma con --conferma-stato"
        )
    fuori = sorted(
        p.name for p in sorgente.iterdir()
        if p.is_dir() and not p.name.startswith(("_", ".")) and not re.fullmatch(r"0[1-5]-.+", p.name)
    )
    if fuori:
        esito["avvisi"].append(
            "cartelle fuori convenzione nella sorgente, non copiate: " + ", ".join(fuori)
            + ". Chiedi all'utente come procedere: non rinominarle d'iniziativa"
        )
    cambio_ruoli = bool(
        a.ruolo and ereditati and [r.casefold() for r in ruoli] != [r.casefold() for r in ereditati]
    )
    if cambio_ruoli:
        esito["avvisi"].append(
            "i ruoli dichiarati differiscono da quelli della sorgente ("
            + ", ".join(ereditati) + "): è un cambio di pubblico, conferma con l'utente"
        )
    if esito["conferme_richieste"]:
        raise ServeConferma(esito)
    if a.dry_run:
        return esito

    # Lo scheletro si stende sempre per intero; il contenuto solo se esiste.
    shutil.copytree(TEMPLATE_MANUALE, dest, ignore=ignora_spuri)
    ereditato, vuoto = [], []
    if (sorgente / "00-indice.md").is_file():
        shutil.copy2(sorgente / "00-indice.md", dest / "00-indice.md")
        ereditato.append("00-indice.md")
    else:
        vuoto.append("00-indice.md (dal template)")
    for sezione in sorted(p for p in TEMPLATE_MANUALE.iterdir() if re.fullmatch(r"0[1-5]-.+", p.name)):
        origine = sorgente / sezione.name
        capitoli = sum(1 for _ in origine.rglob("*.md")) if origine.is_dir() else 0
        if origine.is_dir():
            shutil.copytree(origine, dest / sezione.name, dirs_exist_ok=True, ignore=ignora_spuri)
        if capitoli:
            ereditato.append(f"{sezione.name}/ ({capitoli} file .md)")
        else:
            vuoto.append(f"{sezione.name}/")
    if (sorgente / ".gitbook").is_dir():
        shutil.copytree(sorgente / ".gitbook", dest / ".gitbook", ignore=ignora_spuri)
        ereditato.append(".gitbook/ (asset dei capitoli)")
    sorgenti = sorgente / "_sorgenti"
    copiati = [p for p in sorgenti.iterdir() if p.name not in {"revisioni", ".DS_Store", ".gitkeep"}] if sorgenti.is_dir() else []
    for p in copiati:
        if p.is_dir():
            shutil.copytree(p, dest / "_sorgenti" / p.name, ignore=ignora_spuri)
        else:
            shutil.copy2(p, dest / "_sorgenti" / p.name)
    if copiati:
        ereditato.append(f"_sorgenti/ ({len(copiati)} elementi, senza revisioni/)")
    else:
        vuoto.append("_sorgenti/ — i ticket 2 e 3 sono una fornitura completa, non un delta")

    data = k.oggi()
    valori = {
        **identita, "versione": versione, "processo": esito["processo"],
        "ruoli_utente": k.lista_yaml(ruoli), "ruoli_utente_testo": ", ".join(ruoli),
        "evoluzione_da": sorgente.name,
        "evento_creazione": f"Creazione versione (evoluzione di {sorgente.name})",
        "origine": "nuova-versione", "data": data, "percorso": esito["percorso"],
        "epica": epica[0], "epica_titolo": epica[1], "progetto": epica[0].split("-")[0],
        "ciclo": f"nuova versione, evoluzione di {sorgente.name} — {NOTA_CICLO}",
    }
    extra = (
        [f"Ruoli utente ridichiarati: {', '.join(ereditati)} → {', '.join(ruoli)}", data, "nuova-versione"]
        if cambio_ruoli else None
    )
    scrivi_istanza(dest, valori, extra)

    stato_sorg = k.file_stato(sorgente)
    if stato_sorg.is_file():
        stato_sorg.write_text(k.aggiungi_riga(
            stato_sorg.read_text(encoding="utf-8"), "Ciclo di vita",
            [f"Apertura della versione {versione} (evoluzione)", data, "nuova-versione"],
        ), encoding="utf-8")
        esito["sorgente_aggiornata"] = "riga in «Ciclo di vita» della sorgente"
    else:
        esito["sorgente_aggiornata"] = "nessuna: la sorgente non ha stato-manuale.md"

    esito["ereditato"] = ereditato
    esito["nato_vuoto"] = vuoto
    esito["riferimenti_alla_versione_precedente"] = riferimenti_alla_sorgente(dest, sorgente.name)
    esito["cartelle"] = cartelle(dest, radice)
    return esito


# --- uscita -----------------------------------------------------------------

def in_testo(esito: dict, dry_run: bool) -> str:
    titolo = {True: "Anteprima (nulla è stato scritto)", False: "Fatto"}[dry_run]
    righe = [f"{titolo} — {esito['operazione']}"]
    for chiave, v in esito.items():
        if chiave == "operazione" or v in (None, [], ""):
            continue
        etichetta = chiave.replace("_", " ")
        if isinstance(v, list):
            righe.append(f"{etichetta}:")
            righe += [f"  - {x}" for x in v]
        else:
            righe.append(f"{etichetta}: {v}")
    return "\n".join(righe)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    comuni = argparse.ArgumentParser(add_help=False)
    comuni.add_argument("--radice", type=Path, default=Path.cwd())
    comuni.add_argument("--dry-run", action="store_true")
    comuni.add_argument("--formato", choices=["testo", "json"], default="testo")
    comuni.add_argument("--epica", help="chiave JIRA dell'epica del prodotto (es. ABC-812)")
    comuni.add_argument("--epica-titolo")
    comuni.add_argument(
        "--ruolo", action="append", metavar="RUOLO",
        help="ruolo degli utenti del manuale (es. \"Ente creditore\"); ripetibile",
    )
    sub = parser.add_subparsers(dest="operazione", required=True)

    p = sub.add_parser("manuale", parents=[comuni], help="nuovo manuale dal template")
    p.add_argument("--prodotto", required=True)
    p.add_argument("--manuale", required=True)
    p.add_argument("--versione", required=True)
    p.add_argument("--slug")
    p.add_argument("--evoluzione-da", help="versione precedente NON presente nel repository")
    p.set_defaults(funzione=nuovo_manuale)

    p = sub.add_parser("versione", parents=[comuni], help="nuova versione di un manuale esistente")
    p.add_argument("--sorgente", required=True, help="<prodotto>/<manuale>/<versione>")
    p.add_argument("--versione", required=True)
    p.add_argument("--prodotto")
    p.add_argument("--manuale")
    p.add_argument("--slug")
    p.add_argument("--conferma-versione", action="store_true")
    p.add_argument("--conferma-stato", action="store_true")
    p.set_defaults(funzione=nuova_versione)

    a = parser.parse_args()
    if a.operazione == "manuale" and not a.epica:
        parser.error("manuale: --epica è obbligatoria")
    if a.operazione == "manuale" and not a.ruolo:
        parser.error("manuale: serve almeno un --ruolo (ruoli degli utenti del manuale)")
    codice = 0
    try:
        esito = a.funzione(a)
    except ServeConferma as e:
        esito, codice = e.args[0], SERVE_CONFERMA
    except k.ErroreKit as e:
        print(f"errore: {e}", file=sys.stderr)
        return 1
    if a.formato == "json":
        print(json.dumps(esito, ensure_ascii=False, indent=2))
    else:
        print(in_testo(esito, a.dry_run or codice == SERVE_CONFERMA))
    return codice


if __name__ == "__main__":
    sys.exit(main())
