#!/usr/bin/env python3
"""Gestione dell'elenco dei ticket di un manuale (`_lavorazione/ticket-jira.md`).

    prossimo    il prossimo ticket da creare su JIRA (`<PROGETTO>-XXX`), con
                titolo, campi e testo del dettaglio da riportare nel ticket
    imposta     sostituisce `<PROGETTO>-XXX` con la chiave assegnata da JIRA
                (e opzionalmente aggiorna la colonna `Stato` con `--stato`)
    stato       aggiorna la colonna `Stato` di un ticket già creato con lo
                stato reale letto dalla board JIRA
    enti        sostituisce la riga generica 20.N con una riga per ogni ente di
                `approvazioni_esterne` (o la elimina, con --nessuno)
    iterazione  aggiunge la coppia 17.k/18.k per una nuova iterazione di revisione

Il tool non crea nulla su JIRA: la creazione e le transizioni le fa l'agente
con la capacità di scrittura su JIRA della propria harness, un ticket alla
volta, chiamando `prossimo` prima e `imposta` dopo ogni creazione, e
sincronizzando la colonna `Stato` con `stato` solo a partire dallo stato reale
letto sulla board JIRA.

Uso (dalla radice del repository dei manuali):

    python3 kit/tools/ticket.py prossimo --manuale P
    python3 kit/tools/ticket.py imposta --manuale P --riga 5 --chiave ABC-905 [--stato "Da completare"]
    python3 kit/tools/ticket.py stato --manuale P --riga 5 --stato "Completata"
    python3 kit/tools/ticket.py enti --manuale P
    python3 kit/tools/ticket.py iterazione --manuale P

Esito: 0 fatto; 3 nulla da fare (es. nessun ticket da creare); 4 serve una
conferma o un passo precedente; 1 errore.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import kitlib as k

NULLA = 3
SERVE_CONFERMA = 4


class Esito(Exception):
    def __init__(self, codice: int, messaggio: str):
        super().__init__(messaggio)
        self.codice = codice


# --- lettura dell'istanza ---------------------------------------------------

def separa(riga: str) -> list[str]:
    return [c.strip() for c in re.split(r"(?<!\\)\|", riga.strip().strip("|"))]


def unisci(celle: list[str]) -> str:
    return "| " + " | ".join(celle) + " |"


class Istanza:
    def __init__(self, manuale: Path):
        self.manuale = manuale
        self.percorso = manuale / "_lavorazione" / "ticket-jira.md"
        if not self.percorso.is_file():
            raise k.ErroreKit(f"{self.percorso} non esiste: il manuale non ha l'elenco dei ticket")
        self.righe = self.percorso.read_text(encoding="utf-8").split("\n")
        if any("{{" in r for r in self.righe):
            raise k.ErroreKit("l'elenco contiene segnaposto {{…}} non risolti: va rigenerato")
        epica = k.epica_di(manuale)
        if not epica:
            raise k.ErroreKit(
                "l'epica non è risolta nell'intestazione (riga «Epica» con chiave e titolo): "
                "senza epica i ticket nascerebbero scollegati. Non crearla e non dedurla: "
                "chiedi la chiave all'utente"
            )
        self.epica = epica
        self.progetto = epica[0].split("-")[0]
        self.segnaposto = f"{self.progetto}-XXX"
        inizio = next((i for i, r in enumerate(self.righe) if r.startswith("## Riepilogo")), None)
        if inizio is None:
            raise k.ErroreKit("sezione «Riepilogo» assente")
        i = inizio + 1
        while i < len(self.righe) and not self.righe[i].startswith("|"):
            i += 1
        self.intestazione = [c.lower() for c in separa(self.righe[i])]
        self.prima = i + 2                     # salta intestazione e separatore
        j = self.prima
        while j < len(self.righe) and self.righe[j].startswith("|"):
            j += 1
        self.dopo = j                          # prima riga dopo la tabella

    def col(self, nome: str) -> int:
        for i, c in enumerate(self.intestazione):
            if c.replace("*", "").startswith(nome):
                return i
        raise k.ErroreKit(f"colonna {nome!r} assente dal riepilogo")

    def ticket(self) -> list[tuple[int, list[str]]]:
        return [(i, separa(self.righe[i])) for i in range(self.prima, self.dopo)]

    def chiavi_reali(self) -> list[str]:
        t = self.col("titolo")
        trovate = []
        for _, c in self.ticket():
            m = re.match(rf"`?({k.CHIAVE_JIRA.pattern})\s+-", c[t])
            if m:
                trovate.append(m.group(1))
        return trovate

    def salva(self, dry_run: bool) -> None:
        if not dry_run:
            self.percorso.write_text("\n".join(self.righe), encoding="utf-8")

    def dettaglio(self, ident: str) -> str:
        """Testo della sezione `### N.` del dettaglio che copre il ticket."""
        n = int(re.match(r"\d+", ident).group(0))
        for i, r in enumerate(self.righe):
            m = re.match(r"### (\d+)(?:[–-](\d+)|\.N)?\.\s", r)
            if not m:
                continue
            da = int(m.group(1))
            a = int(m.group(2)) if m.group(2) else da
            if da <= n <= a:
                fine = next((j for j in range(i + 1, len(self.righe))
                             if self.righe[j].startswith("### ") or self.righe[j].startswith("## ")),
                            len(self.righe))
                return "\n".join(self.righe[i:fine]).strip()
        return ""


def processo_di(manuale: Path) -> dict:
    fm = k.frontmatter(k.leggi(k.file_stato(manuale)))
    return k.carica_processo(k.valore(fm.get("processo")) or k.processo_corrente())


# --- operazioni -------------------------------------------------------------

def prossimo(a, ist: Istanza) -> dict:
    proc = processo_di(ist.manuale)
    famiglia = str(proc["ticket"]["gate_per_ente"])
    condizionali = {str(n) for n in proc["ticket"].get("condizionali", [])}
    includi = set(a.includi or [])
    reali = ist.chiavi_reali()
    doppie = sorted({c for c in reali if reali.count(c) > 1})
    if doppie:
        raise k.ErroreKit(f"chiavi ripetute nel riepilogo: {', '.join(doppie)}. Fermati e segnalalo")

    c_num, c_tit = ist.col("#"), ist.col("titolo")
    saltati = []
    for _, celle in ist.ticket():
        ident, titolo = celle[c_num], celle[c_tit]
        if ist.segnaposto not in titolo:
            continue
        if ident == f"{famiglia}.N":
            enti = k.enti_esterni(k.leggi(k.file_stato(ist.manuale)))
            if enti:
                raise Esito(SERVE_CONFERMA,
                            f"approvazioni_esterne dichiara {', '.join(enti)}: prima di proseguire "
                            f"esegui `ticket.py enti` per avere una riga {famiglia}.k per ente")
            saltati.append(f"{ident}: nessun ente dichiarato (se il kick-off lo conferma, `ticket.py enti --nessuno` elimina la riga)")
            continue
        if ident in condizionali and ident not in includi:
            saltati.append(f"{ident}: si crea solo se si verifica la sua condizione (--includi {ident})")
            continue
        campi = {nome: celle[i] for i, nome in enumerate(ist.intestazione)}
        titolo_jira = re.sub(rf"^`?{re.escape(ist.segnaposto)}\s+-\s+", "", titolo).strip("`")
        titolo_jira = re.sub(r"\s*\*\(.*?\)\*\s*$", "", titolo_jira)
        return {
            "riga": ident,
            "titolo": titolo_jira,
            "epica": f"{ist.epica[0]} - {ist.epica[1]}",
            "progetto": ist.progetto,
            "tipo": campi.get("tipo", ""),
            "fase": campi.get("fase", ""),
            "responsible": campi.get("r", ""),
            "accountable": campi.get("a", ""),
            "bloccato_da": campi.get("bloccato da", ""),
            "dettaglio": ist.dettaglio(ident),
            "saltati": saltati,
        }
    raise Esito(NULLA, "nessun ticket da creare" + (": " + "; ".join(saltati) if saltati else ""))


def imposta(a, ist: Istanza) -> dict:
    if not k.CHIAVE_JIRA.fullmatch(a.chiave):
        raise k.ErroreKit(f"{a.chiave!r} non è una chiave JIRA")
    if a.chiave.split("-")[0] != ist.progetto:
        raise k.ErroreKit(
            f"{a.chiave} è nel progetto {a.chiave.split('-')[0]}, l'epica in {ist.progetto}: "
            "fermati e segnalalo"
        )
    if a.chiave in ist.chiavi_reali() or a.chiave == ist.epica[0]:
        raise k.ErroreKit(f"la chiave {a.chiave} è già usata in questo elenco")
    if a.stato is not None and (not a.stato.strip() or "|" in a.stato):
        raise k.ErroreKit("lo stato deve essere non vuoto e non può contenere '|'")
    c_num, c_tit, c_stato = ist.col("#"), ist.col("titolo"), ist.col("stato")
    for i, celle in ist.ticket():
        if celle[c_num] == a.riga:
            if ist.segnaposto not in celle[c_tit]:
                raise k.ErroreKit(f"la riga {a.riga} ha già una chiave: {celle[c_tit][:40]}…")
            celle[c_tit] = celle[c_tit].replace(ist.segnaposto, a.chiave, 1)
            if a.stato is not None:
                celle[c_stato] = a.stato.strip()
            ist.righe[i] = unisci(celle)
            ist.salva(a.dry_run)
            esito = {"riga": a.riga, "chiave": a.chiave, "titolo": celle[c_tit]}
            if a.stato is not None:
                esito["stato"] = celle[c_stato]
            return esito
    raise k.ErroreKit(f"nessuna riga {a.riga!r} nel riepilogo")


def stato(a, ist: Istanza) -> dict:
    nuovo = a.stato.strip()
    if not nuovo or "|" in nuovo:
        raise k.ErroreKit("lo stato deve essere non vuoto e non può contenere '|'")
    c_num, c_tit, c_stato = ist.col("#"), ist.col("titolo"), ist.col("stato")
    proc = processo_di(ist.manuale)
    non_creato = set(proc["board"]["non_creato"])
    for i, celle in ist.ticket():
        if celle[c_num] == a.riga:
            if ist.segnaposto in celle[c_tit] and nuovo.lower() not in non_creato:
                raise k.ErroreKit(
                    f"la riga {a.riga} ha ancora il segnaposto {ist.segnaposto}: "
                    "non può avere uno stato di board JIRA"
                )
            celle[c_stato] = nuovo
            ist.righe[i] = unisci(celle)
            ist.salva(a.dry_run)
            return {"riga": a.riga, "stato": nuovo, "titolo": celle[c_tit]}
    raise k.ErroreKit(f"nessuna riga {a.riga!r} nel riepilogo")


def enti(a, ist: Istanza) -> dict:
    famiglia = str(processo_di(ist.manuale)["ticket"]["gate_per_ente"])
    dichiarati = k.enti_esterni(k.leggi(k.file_stato(ist.manuale)))
    c_num, c_tit = ist.col("#"), ist.col("titolo")
    righe = ist.ticket()
    generica = next(((i, c) for i, c in righe if c[c_num] == f"{famiglia}.N"), None)
    esistenti = [(i, c) for i, c in righe if re.fullmatch(rf"{famiglia}\.\d+", c[c_num])]

    if not dichiarati:
        if generica is None:
            raise Esito(NULLA, "nessun ente dichiarato e nessuna riga generica: nulla da fare")
        if not a.nessuno:
            raise Esito(SERVE_CONFERMA,
                        "approvazioni_esterne è vuoto. Se il kick-off ha dichiarato che non ci "
                        "sono stakeholder esterni, conferma con --nessuno per eliminare la riga "
                        f"{famiglia}.N; altrimenti va prima compilato approvazioni_esterne")
        del ist.righe[generica[0]]
        ist.salva(a.dry_run)
        return {"eliminata": f"{famiglia}.N", "motivo": "nessuno stakeholder esterno dichiarato"}

    gia = [e for e in dichiarati if any(e in c[c_tit] for _, c in esistenti)]
    nuovi = [e for e in dichiarati if e not in gia]
    if not nuovi:
        raise Esito(NULLA, f"ogni ente dichiarato ha già la sua riga {famiglia}.k")
    modello = generica[1] if generica else esistenti[-1][1]
    pos = generica[0] if generica else esistenti[-1][0] + 1
    if generica:
        del ist.righe[generica[0]]
    aggiunte = []
    for n, ente in enumerate(nuovi, start=len(esistenti) + 1):
        celle = list(modello)
        ident = f"{famiglia}.{n}"
        tit = re.sub(rf"#{famiglia}\.(N|\d+)", f"#{ident}", celle[c_tit])
        tit = re.sub(r"— [^`]*`", f"— {ente}`", tit, count=1)
        tit = re.sub(rf"^`?{k.CHIAVE_JIRA.pattern}", f"`{ist.segnaposto}", tit).replace("``", "`")
        tit = re.sub(r"\s*\*\(.*?\)\*\s*$", "", tit)
        celle[c_num], celle[c_tit] = ident, tit
        celle[ist.col("stato")] = "—"
        ist.righe.insert(pos, unisci(celle))
        pos += 1
        aggiunte.append(f"{ident} — {ente}")
    ist.salva(a.dry_run)
    return {"aggiunte": aggiunte}


def iterazione(a, ist: Istanza) -> dict:
    c_num, c_tit, c_blocco = ist.col("#"), ist.col("titolo"), ist.col("bloccato")
    righe = ist.ticket()
    coppie = {}
    for i, c in righe:
        m = re.fullmatch(r"(17|18)\.(\d+)", c[c_num])
        if m:
            coppie.setdefault(int(m.group(2)), {})[m.group(1)] = (i, c)
    if not coppie or 1 not in coppie or set(coppie[1]) != {"17", "18"}:
        raise k.ErroreKit("righe 17.1/18.1 assenti: l'elenco non segue il formato del kit")
    ultima = max(coppie)
    nuova = ultima + 1
    pos = coppie[ultima]["18"][0] + 1
    for tipo, bloccato in (("17", f"18.{ultima}"), ("18", f"17.{nuova}")):
        celle = list(coppie[1][tipo][1])
        tit = celle[c_tit]
        tit = re.sub(rf"#{tipo}\.1\b", f"#{tipo}.{nuova}", tit)
        tit = re.sub(r"iterazione \d+", f"iterazione {nuova}", tit)
        tit = re.sub(rf"^`{k.CHIAVE_JIRA.pattern}", f"`{ist.segnaposto}", tit)
        celle[c_num], celle[c_tit], celle[c_blocco] = f"{tipo}.{nuova}", tit, bloccato
        celle[ist.col("stato")] = "—"
        ist.righe.insert(pos, unisci(celle))
        pos += 1
    ist.salva(a.dry_run)
    return {"aggiunte": [f"17.{nuova}", f"18.{nuova}"], "iterazione": nuova}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    comuni = argparse.ArgumentParser(add_help=False)
    comuni.add_argument("--radice", type=Path, default=Path.cwd())
    comuni.add_argument("--manuale", required=True, help="<prodotto>/<manuale>/<versione>")
    comuni.add_argument("--dry-run", action="store_true")
    sub = parser.add_subparsers(dest="operazione", required=True)

    p = sub.add_parser("prossimo", parents=[comuni])
    p.add_argument("--includi", nargs="*", help="ticket condizionali da considerare (es. 25)")
    p.set_defaults(funzione=prossimo)
    p = sub.add_parser("imposta", parents=[comuni])
    p.add_argument("--riga", required=True, help="valore della colonna # (es. 5, 17.1, 20.2)")
    p.add_argument("--chiave", required=True)
    p.add_argument("--stato", help="stato reale letto dalla board JIRA")
    p.set_defaults(funzione=imposta)
    p = sub.add_parser("stato", parents=[comuni])
    p.add_argument("--riga", required=True, help="valore della colonna # (es. 5, 17.1, 20.2)")
    p.add_argument("--stato", required=True, help="stato reale letto dalla board JIRA")
    p.set_defaults(funzione=stato)
    p = sub.add_parser("enti", parents=[comuni])
    p.add_argument("--nessuno", action="store_true",
                   help="il kick-off ha dichiarato che non ci sono stakeholder esterni")
    p.set_defaults(funzione=enti)
    p = sub.add_parser("iterazione", parents=[comuni])
    p.set_defaults(funzione=iterazione)

    a = parser.parse_args()
    try:
        ist = Istanza(k.risolvi_manuale(a.radice.resolve(), a.manuale))
        esito = a.funzione(a, ist)
    except Esito as e:
        print(json.dumps({"esito": str(e)}, ensure_ascii=False, indent=2))
        return e.codice
    except k.ErroreKit as e:
        print(f"errore: {e}", file=sys.stderr)
        return 1
    if a.dry_run:
        esito["dry_run"] = True
    print(json.dumps(esito, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
