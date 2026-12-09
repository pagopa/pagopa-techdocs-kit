#!/usr/bin/env python3
"""Stato dei manuali: ticket JIRA, artefatti di processo, incoerenze.

Per ogni manuale con `_lavorazione/ticket-jira.md` legge la colonna `Stato`
(specchio della board JIRA) e, per ogni ticket concluso, verifica che l'artefatto di
processo atteso esista davvero. Le regole vengono dalla versione di processo
dichiarata in `stato-manuale.md` (`kit/dati/processo/<versione>.toml`).

Non modifica nulla.

Uso (dalla radice del repository dei manuali):

    python3 kit/tools/stato.py
    python3 kit/tools/stato.py --manuale prodotto/manuale/v1.0.0
    python3 kit/tools/stato.py --formato json

Esito: 0 nessuna incoerenza, 2 incoerenze rilevate, 1 errore.

Simboli: ✅ concluso e artefatto presente · ❌ incoerenza (da segnalare
all'utente, mai da risolvere d'iniziativa) · ➖ artefatto ereditato dalla
versione precedente, presente ma non prova il lavoro di questo ciclo ·
⏳ in lavorazione · 🚫 annullato.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import kitlib as k


def pulisci(c: str) -> str:
    return c.replace("`", "").replace("*", "").strip()


def leggi_legenda(righe: list[str]) -> dict[str, str]:
    for i, riga in enumerate(righe):
        if "Legenda stati della board" in riga:
            legenda = {}
            for celle in k.righe_tabella(righe, i + 1)[1:]:
                if len(celle) >= 2 and pulisci(celle[0]):
                    legenda[pulisci(celle[0]).lower()] = pulisci(celle[1]).lower()
            return legenda
    return {}


def leggi_ticket(righe: list[str]) -> list[dict]:
    for i, riga in enumerate(righe):
        if not riga.startswith("## Riepilogo"):
            continue
        celle = k.righe_tabella(righe, i + 1)
        if not celle:
            return []
        intest = [pulisci(c).lower() for c in celle[0]]
        if "#" not in intest or "stato" not in intest:
            return []
        i_num, i_stato = intest.index("#"), intest.index("stato")
        i_tit = next((j for j, c in enumerate(intest) if c.startswith("titolo")), 1)
        i_fase = intest.index("fase") if "fase" in intest else None
        ticket = []
        for r in celle[1:]:
            if len(r) <= max(i_num, i_stato, i_tit):
                continue
            ident = pulisci(r[i_num])
            m = re.match(r"(\d+)", ident)
            if not m:
                continue
            titolo = pulisci(r[i_tit])
            titolo = re.sub(r"^\S+\s*-\s*", "", titolo)          # chiave JIRA
            titolo = re.sub(r"^\[[^\]]*\]\s*", "", titolo)       # [Manuale vN]
            titolo = re.sub(r"^#[\d.N]+(\s*[–—-]\s*\d+)?\s*", "", titolo)
            ticket.append({
                "n": int(m.group(1)), "id": ident, "titolo": titolo,
                "stato": pulisci(r[i_stato]),
                "fase": pulisci(r[i_fase]) if i_fase is not None else "",
            })
        return ticket
    return []


def categoria(stato: str, legenda: dict[str, str], board: dict) -> str:
    s = stato.lower()
    if s in board["non_creato"]:
        return "non-creato"
    dichiarata = legenda.get(s)
    if dichiarata is not None:
        if "non creato" in dichiarata:
            return "non-creato"
        if "conclus" in dichiarata:
            return "concluso"
        if "annull" in dichiarata or "abbandon" in dichiarata:
            return "annullato"
        return "aperto"
    if s in board["conclusi"]:
        return "concluso"
    if s in board["annullati"]:
        return "annullato"
    return "aperto"


def espandi(ident: str) -> list[int]:
    """Numeri coperti da un id di riga: `9–13` → 9..13; `17.1` → 17."""
    intervallo = re.match(r"(\d+)\s*[–—-]\s*(\d+)", ident)
    if intervallo:
        da, a = int(intervallo.group(1)), int(intervallo.group(2))
        if da <= a:
            return list(range(da, a + 1))
    singolo = re.match(r"(\d+)", ident)
    return [int(singolo.group(1))] if singolo else []


def verifica_uno(manuale: Path, regola: dict, stato_m: str) -> tuple[str, str]:
    if regola["tipo"] == "stato":
        if stato_m == regola["valore"]:
            return "ok", f"stato-manuale.md: stato: {stato_m}"
        return "ko", f"atteso stato: {regola['valore']}, trovato: {stato_m or 'assente'}"

    globs = regola["glob"] if isinstance(regola["glob"], list) else [regola["glob"]]
    trovati = []
    for g in globs:
        trovati += [
            p for p in sorted(manuale.glob(g))
            if p.is_file() and not any(e in str(p.relative_to(manuale)) for e in regola.get("esclusi", []))
        ]

    if regola["tipo"] == "assenza":
        if not trovati:
            return "ko", f"nessun file in {globs[0]}"
        sporchi = [str(p.relative_to(manuale)) for p in trovati if regola["marcatore"] in k.leggi(p)]
        if sporchi:
            return "ko", f"«{regola['marcatore']}» ancora in {len(sporchi)} file: {', '.join(sporchi[:3])}"
        return "ok", f"nessun «{regola['marcatore']}» in {len(trovati)} file"

    if trovati:
        extra = f" (+{len(trovati) - 3})" if len(trovati) > 3 else ""
        return "ok", ", ".join(p.name for p in trovati[:3]) + extra
    return "ko", f"atteso {' o '.join(globs)}: nessun file"


def verifica(manuale: Path, ident: str, regole: dict, stato_m: str) -> tuple[str, str] | None:
    esiti = [(n, verifica_uno(manuale, regole[n], stato_m)) for n in espandi(ident) if n in regole]
    if not esiti:
        return None
    if len(esiti) == 1:
        return esiti[0][1]
    ko = [(n, e) for n, e in esiti if e[0] == "ko"]
    scelti = ko or esiti
    return ("ko" if ko else "ok"), " · ".join(f"#{n}: {e[1]}" for n, e in scelti)


def analizza(manuale: Path, radice: Path) -> dict | None:
    testo = k.leggi(manuale / "_lavorazione" / "ticket-jira.md")
    if not testo:
        return None
    righe = testo.splitlines()
    ticket = leggi_ticket(righe)
    if not ticket:
        return None

    stato_testo = k.leggi(k.file_stato(manuale))
    fm = k.frontmatter(stato_testo)
    voci: list[dict] = []
    avvisi: list[str] = []

    versione_proc = k.valore(fm.get("processo"))
    if not versione_proc:
        versione_proc = k.processo_corrente()
        avvisi.append(
            f"`processo` non dichiarato in stato-manuale.md: uso le regole della {versione_proc}. "
            "Chiedi all'utente quale processo segue questo manuale."
        )
    proc = k.carica_processo(versione_proc)
    regole = {a["ticket"]: a for a in proc.get("artefatto", [])}
    gate = set(proc["ticket"]["gate"])
    famiglia = proc["ticket"]["gate_per_ente"]
    ereditati_proc = set(proc["ticket"]["ereditati"])
    board = {c: set(proc["board"][c]) for c in ("non_creato", "conclusi", "annullati")}

    legenda = leggi_legenda(righe)
    if not legenda:
        avvisi.append(
            "«Legenda stati della board» non compilata: riconosciuti solo gli stati "
            "di default. Chiedi conferma prima di trarne conclusioni."
        )
    for t in ticket:
        t["categoria"] = categoria(t["stato"], legenda, board)

    stato_m = k.valore(fm.get("stato"))
    evoluta = k.valore(fm.get("evoluzione_da"))

    def voce(simbolo: str, t: dict | None, nota: str) -> None:
        etichetta = f"#{t['id']} {t['titolo']} [{t['stato']}]" if t else ""
        voci.append({"simbolo": simbolo, "ticket": t["id"] if t else None,
                     "testo": f"{etichetta} — {nota}" if etichetta else nota})

    conclusi = [t for t in ticket if t["categoria"] == "concluso"]
    for t in conclusi:
        numeri = espandi(t["id"])
        ered = sorted(n for n in numeri if n in ereditati_proc) if evoluta else []
        esito = verifica(manuale, t["id"], regole, stato_m)
        if esito is None:
            voce("✅", t, "nessun artefatto locale da verificare")
        elif esito[0] == "ko":
            voce("❌", t, f"INCOERENZA: {esito[1]}")
        elif ered and len(ered) == len(numeri):
            voce("➖", t, f"artefatto ereditato da {evoluta}: presente ma non prodotto in questo ciclo, l'evidenza sta sul ticket JIRA")
        elif ered:
            voce("✅", t, f"{esito[1]} · ➖ #{', #'.join(map(str, ered))} ereditati da {evoluta}")
        else:
            voce("✅", t, esito[1])

    def is_gate(t: dict) -> bool:
        return t["n"] in gate or bool(re.fullmatch(rf"{famiglia}\.\d+", t["id"]))

    massimo = max((t["n"] for t in conclusi), default=0)
    for t in ticket:
        if t["categoria"] == "non-creato" and is_gate(t) and t["n"] < massimo:
            voce("❌", t, "INCOERENZA: gate mai creato su JIRA, ma ticket successivi risultano conclusi")

    enti = k.enti_esterni(stato_testo)
    if enti:
        per_ente = [t for t in ticket if re.fullmatch(rf"{famiglia}\.\d+", t["id"])]
        if len(per_ente) < len(enti):
            voce("❌", None,
                 f"INCOERENZA: approvazioni esterne dichiarate: {len(enti)} ({', '.join(enti)}), "
                 f"ma {len(per_ente)} ticket #{famiglia}.N nel riepilogo: serve un ticket per ente")

    for t in ticket:
        if t["categoria"] == "annullato":
            voce("🚫", t, "è un GATE: i ticket che ne dipendono restano scoperti" if is_gate(t) else "annullato")
    aperti = [t for t in ticket if t["categoria"] == "aperto"]
    for t in aperti:
        fase = f" ({t['fase']})" if t["fase"] else ""
        voce("⏳", t, f"in lavorazione{fase}")

    return {
        "manuale": str(manuale.relative_to(radice)),
        "processo": versione_proc,
        "stato": stato_m or None,
        "evoluzione_da": evoluta or None,
        "ruoli_utente": k.ruoli_utente(stato_testo),
        "conclusi": len(conclusi),
        "totale": len(ticket),
        "in_lavorazione": len(aperti),
        "annullati": sum(t["categoria"] == "annullato" for t in ticket),
        "avvisi": avvisi,
        "voci": voci,
        "incoerenze": sum(v["simbolo"] == "❌" for v in voci),
    }


def in_testo(esiti: list[dict]) -> str:
    blocchi = []
    for e in esiti:
        evo = f" · evoluzione di {e['evoluzione_da']}" if e["evoluzione_da"] else ""
        ann = f", annullati {e['annullati']}" if e["annullati"] else ""
        testa = (
            f"### {e['manuale']}\n"
            f"Processo {e['processo']} · stato: {e['stato'] or 'non dichiarato'}{evo}"
            f" · ticket conclusi {e['conclusi']}/{e['totale']}, "
            f"in lavorazione {e['in_lavorazione']}{ann}"
        )
        righe = [testa]
        if e["ruoli_utente"]:
            righe.append(f"Ruoli utente: {', '.join(e['ruoli_utente'])}")
        righe += [f"⚠️ {a}" for a in e["avvisi"]]
        righe += [f"- {v['simbolo']} {v['testo']}" for v in e["voci"]]
        blocchi.append("\n".join(righe))
    return "\n\n".join(blocchi)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--radice", type=Path, default=Path.cwd(),
                        help="radice del repository dei manuali (predefinita: cartella corrente)")
    parser.add_argument("--manuale", help="solo questo manuale: <prodotto>/<manuale>/<versione>")
    parser.add_argument("--formato", choices=["testo", "json"], default="testo")
    args = parser.parse_args()
    radice = args.radice.resolve()

    try:
        manuali = [k.risolvi_manuale(radice, args.manuale)] if args.manuale else k.trova_manuali(radice)
        esiti = [e for e in (analizza(m, radice) for m in manuali) if e]
    except k.ErroreKit as e:
        print(f"errore: {e}", file=sys.stderr)
        return 1

    if args.formato == "json":
        print(json.dumps(esiti, ensure_ascii=False, indent=2))
    elif esiti:
        print(in_testo(esiti))
    else:
        print("Nessun manuale con _lavorazione/ticket-jira.md.")
    return 2 if any(e["incoerenze"] for e in esiti) else 0


if __name__ == "__main__":
    sys.exit(main())
