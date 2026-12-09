#!/usr/bin/env python3
"""Scrive in `stato-manuale.md`: ciclo di vita, registro iterazioni, stato, ruoli.

Quattro operazioni, sempre con la data di sistema (mai dedotta):

    ciclo       appende una riga alla tabella «Ciclo di vita»
    iterazione  appende una riga al «Registro iterazioni di revisione», solo se
                il manuale è in `stato: in-revisione`
    stato       porta il manuale allo stato successivo del ciclo di vita
                (redazione → in-revisione → pubblicato-in-prod), valorizza la
                data corrispondente e registra l'evento in «Ciclo di vita».
                Due passaggi fuori sequenza richiedono --conferma (decisione
                umana): la riapertura della revisione di un manuale pubblicato
                (pubblicato-in-prod → in-revisione) e la chiusura di un ciclo
                mai passato in revisione (redazione → pubblicato-in-prod).
                Il passaggio a pubblicato-in-prod richiede in ogni caso che ogni
                ente di `approvazioni_esterne` abbia il suo ticket 20.k concluso:
                l'approvazione esterna è vincolante e nessuna conferma la sostituisce.
    ruoli       aggiorna `ruoli_utente` (i ruoli degli utenti del manuale) e
                registra il cambio in «Ciclo di vita». Tipicamente dopo il
                Questionario di Contesto (ticket #03). Ammesso solo in stato
                `redazione`; se esiste già una gap analysis richiede --conferma,
                perché il cambio di pubblico la rende da rivedere. Ruoli
                identici agli attuali: nulla da scrivere.

Uso (dalla radice del repository dei manuali):

    python3 kit/tools/registra.py ciclo --manuale P --evento "..." --nota "..."
    python3 kit/tools/registra.py iterazione --manuale P --tipo revisione \\
        --riferimento _lavorazione/gap-analysis/F.md --descrizione "..." --attore SME
    python3 kit/tools/registra.py stato --manuale P --nuovo in-revisione --nota "..."
    python3 kit/tools/registra.py ruoli --manuale P --ruolo PSP \
        --ruolo "Ente creditore" --nota "Questionario di Contesto"

Opzioni comuni: --radice, --dry-run (mostra la modifica senza scriverla).

Esito: 0 scritto (o da scrivere, con --dry-run); 3 nulla da scrivere perché il
manuale non è nello stato richiesto (es. iterazione fuori revisione: non è un
errore, la procedura decide cosa dire); 4 serve --conferma; 1 errore.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import kitlib as k
import stato as lettore_stato

NULLA_DA_SCRIVERE = 3
SERVE_CONFERMA = 4

# Stato → (chiave della data nel frontmatter, evento in «Ciclo di vita»).
TRANSIZIONI = {
    "in-revisione": ("avvio_revisione", "Avvio revisione"),
    "pubblicato-in-prod": ("pubblicazione_prod", "Pubblicazione in produzione"),
}


class NullaDaScrivere(Exception):
    pass


class ServeConferma(Exception):
    pass


def processo_di(testo: str) -> dict:
    versione = k.valore(k.frontmatter(testo).get("processo")) or k.processo_corrente()
    return k.carica_processo(versione)


def ciclo(testo: str, a) -> str:
    return k.aggiungi_riga(testo, "Ciclo di vita", [a.evento, k.oggi(), a.nota or ""])


def iterazione(testo: str, a) -> str:
    proc = processo_di(testo)
    if a.tipo not in proc["tipi_iterazione"]:
        raise k.ErroreKit(
            f"tipo {a.tipo!r} non ammesso: {', '.join(proc['tipi_iterazione'])}"
        )
    stato = k.valore(k.frontmatter(testo).get("stato"))
    if stato != "in-revisione":
        raise NullaDaScrivere(
            f"il manuale è in stato {stato or 'non dichiarato'}: il registro "
            "iterazioni si popola solo in stato in-revisione"
        )
    if not a.descrizione.strip():
        raise k.ErroreKit("la descrizione è obbligatoria: deve dire che cosa è cambiato e perché")
    return k.aggiungi_riga(
        testo, "Registro iterazioni di revisione",
        [k.oggi(), a.tipo, a.riferimento, a.descrizione, a.attore],
    )


def approvazioni_mancanti(manuale: Path, testo: str, proc: dict) -> list[str]:
    """Enti dichiarati senza un ticket 20.k concluso nell'elenco dei ticket."""
    enti = k.enti_esterni(testo)
    if not enti:
        return []
    righe = k.leggi(manuale / "_lavorazione" / "ticket-jira.md").splitlines()
    legenda = lettore_stato.leggi_legenda(righe)
    board = {c: set(proc["board"][c]) for c in ("non_creato", "conclusi", "annullati")}
    famiglia = proc["ticket"]["gate_per_ente"]
    conclusi = [
        t for t in lettore_stato.leggi_ticket(righe)
        if t["id"].startswith(f"{famiglia}.")
        and lettore_stato.categoria(t["stato"], legenda, board) == "concluso"
    ]
    return [e for e in enti if not any(e in t["titolo"] for t in conclusi)]


def stato(testo: str, a) -> str:
    proc = processo_di(testo)
    ordine = proc["stati_manuale"]
    attuale = k.valore(k.frontmatter(testo).get("stato"))
    if a.nuovo not in TRANSIZIONI or a.nuovo not in ordine:
        raise k.ErroreKit(f"stato di arrivo non valido: {a.nuovo!r} (ammessi: {', '.join(TRANSIZIONI)})")
    if attuale not in ordine:
        raise k.ErroreKit(f"stato attuale non riconosciuto: {attuale or 'assente'!r}")
    if attuale == a.nuovo:
        raise NullaDaScrivere(f"il manuale è già in stato {attuale}")

    chiave_data, evento = TRANSIZIONI[a.nuovo]
    salto = ordine.index(a.nuovo) - ordine.index(attuale)
    riapertura = attuale == "pubblicato-in-prod" and a.nuovo == "in-revisione"
    if riapertura:
        if not a.conferma:
            raise ServeConferma(
                "il manuale è già pubblicato-in-prod: riaprire la revisione è un "
                "aggiornamento entro la versione corrente. Serve --conferma"
            )
        evento = "Riapertura della revisione (manuale già pubblicato)"
    elif salto == 2:
        if not a.conferma:
            raise ServeConferma(
                "il manuale è in redazione: si chiuderebbe un ciclo di revisione mai "
                "aperto, senza iterazioni tracciate. Serve --conferma"
            )
        evento += " (senza revisione tracciata)"
    elif salto != 1:
        raise k.ErroreKit(
            f"transizione non ammessa: {attuale} → {a.nuovo}. "
            f"Il ciclo di vita è {' → '.join(ordine)}"
        )

    if a.nuovo == "pubblicato-in-prod":
        mancanti = approvazioni_mancanti(a.manuale_path, testo, proc)
        if mancanti:
            raise k.ErroreKit(
                "approvazioni esterne dichiarate senza ticket 20.k concluso: "
                + ", ".join(mancanti)
                + ". L'approvazione esterna è vincolante e precede la pubblicazione: "
                "fermati e segnalalo"
            )

    testo = k.imposta_frontmatter(testo, "stato", a.nuovo)
    testo = k.imposta_frontmatter(testo, chiave_data, k.oggi())
    if riapertura:
        testo = k.imposta_frontmatter(testo, "pubblicazione_prod", "null")
    return k.aggiungi_riga(testo, "Ciclo di vita", [evento, k.oggi(), a.nota or ""])


def gap_analysis_esistenti(manuale: Path) -> list[str]:
    cartella = manuale / "_lavorazione" / "gap-analysis"
    if not cartella.is_dir():
        return []
    return sorted(
        p.name for p in cartella.iterdir()
        if p.is_file() and p.suffix == ".md" and not p.name.startswith(("_", "."))
    )


def ruoli(testo: str, a) -> str:
    stato_m = k.valore(k.frontmatter(testo).get("stato"))
    if stato_m != "redazione":
        raise k.ErroreKit(
            f"il manuale è in stato {stato_m or 'non dichiarato'}: i ruoli utente si "
            "aggiornano solo in redazione. A ciclo avanzato il cambio di pubblico "
            "passa da una nuova versione (procedura nuova-versione, con --ruolo)"
        )
    nuovi = k.normalizza_ruoli(a.ruolo)
    if not nuovi:
        raise k.ErroreKit("serve almeno un --ruolo")
    attuali = k.ruoli_utente(testo)
    if [r.casefold() for r in nuovi] == [r.casefold() for r in attuali]:
        raise NullaDaScrivere(f"i ruoli utente sono già {', '.join(attuali)}")
    gap = gap_analysis_esistenti(a.manuale_path)
    if gap and not a.conferma:
        raise ServeConferma(
            "esiste già una gap analysis (" + ", ".join(gap) + "), scritta per i ruoli "
            + (", ".join(attuali) or "non dichiarati")
            + ": cambiare il pubblico la rende da rivedere. Serve --conferma"
        )
    valore = k.lista_yaml(nuovi)
    if "ruoli_utente" in k.frontmatter(testo):
        testo = k.imposta_frontmatter(testo, "ruoli_utente", valore)
    else:
        testo, n = re.subn(r"^(slug:.*)$", rf"\1\nruoli_utente: {valore}", testo, count=1, flags=re.MULTILINE)
        if n != 1:
            raise k.ErroreKit("frontmatter di stato-manuale.md senza slug: identità incompleta")
    evento = f"Ruoli utente aggiornati: {', '.join(attuali) or 'non dichiarati'} → {', '.join(nuovi)}"
    return k.aggiungi_riga(testo, "Ciclo di vita", [evento, k.oggi(), a.nota or ""])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    comuni = argparse.ArgumentParser(add_help=False)
    comuni.add_argument("--radice", type=Path, default=Path.cwd())
    comuni.add_argument("--manuale", required=True, help="<prodotto>/<manuale>/<versione>")
    comuni.add_argument("--dry-run", action="store_true")
    sub = parser.add_subparsers(dest="operazione", required=True)

    p = sub.add_parser("ciclo", parents=[comuni], help="riga in «Ciclo di vita»")
    p.add_argument("--evento", required=True)
    p.add_argument("--nota", default="")
    p.set_defaults(funzione=ciclo)

    p = sub.add_parser("iterazione", parents=[comuni], help="riga nel registro iterazioni")
    p.add_argument("--tipo", required=True)
    p.add_argument("--riferimento", required=True)
    p.add_argument("--descrizione", required=True)
    p.add_argument("--attore", required=True)
    p.set_defaults(funzione=iterazione)

    p = sub.add_parser("stato", parents=[comuni], help="stato successivo del ciclo di vita")
    p.add_argument("--nuovo", required=True)
    p.add_argument("--nota", default="")
    p.add_argument("--conferma", action="store_true",
                   help="l'utente ha confermato un passaggio fuori sequenza")
    p.set_defaults(funzione=stato)

    p = sub.add_parser("ruoli", parents=[comuni], help="aggiorna i ruoli degli utenti del manuale")
    p.add_argument("--ruolo", action="append", required=True, metavar="RUOLO",
                   help="ruolo degli utenti del manuale; ripetibile, l'elenco sostituisce l'attuale")
    p.add_argument("--nota", default="")
    p.add_argument("--conferma", action="store_true",
                   help="l'utente ha confermato il cambio di pubblico dopo la gap analysis")
    p.set_defaults(funzione=ruoli)

    a = parser.parse_args()
    try:
        manuale = k.risolvi_manuale(a.radice.resolve(), a.manuale)
        a.manuale_path = manuale
        percorso = k.file_stato(manuale)
        if not percorso.is_file():
            raise k.ErroreKit(f"{percorso} non esiste: il manuale non è registrato")
        prima = percorso.read_text(encoding="utf-8")
        dopo = a.funzione(prima, a)
    except NullaDaScrivere as e:
        print(f"nulla da scrivere: {e}")
        return NULLA_DA_SCRIVERE
    except ServeConferma as e:
        print(f"serve conferma: {e}")
        return SERVE_CONFERMA
    except k.ErroreKit as e:
        print(f"errore: {e}", file=sys.stderr)
        return 1

    nuove = [r for r in dopo.splitlines() if r not in prima.splitlines()]
    prefisso = "[dry-run] " if a.dry_run else ""
    if not a.dry_run:
        percorso.write_text(dopo, encoding="utf-8")
    print(f"{prefisso}aggiornato {percorso.relative_to(a.radice.resolve())}")
    for r in nuove:
        print(f"{prefisso}+ {r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
