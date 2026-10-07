"""Funzioni comuni ai tools del kit.

Solo libreria standard (Python 3.11+, per `tomllib`). Nessuna funzione chiede
nulla all'utente: le domande le fa la procedura, prima di chiamare un tool.
"""

from __future__ import annotations

import datetime as _dt
import re
import tomllib
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
DATI_PROCESSO = KIT / "dati" / "processo"

# Cartella di versione: `v` seguita da numeri separati da punti (v1.0.0; anche
# le forme brevi v1, v1.2 di manuali nati altrove).
VERSIONE = re.compile(r"v\d+(\.\d+)*")
SEMVER = re.compile(r"v(\d+)\.(\d+)\.(\d+)")


class ErroreKit(Exception):
    """Errore da riportare all'utente così com'è (codice di uscita 1)."""


def oggi() -> str:
    """Data di sistema in formato ISO: mai dedotta."""
    return _dt.date.today().isoformat()


def leggi(percorso: Path) -> str:
    try:
        return percorso.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


# --- processo ---------------------------------------------------------------

def versioni_processo() -> list[str]:
    return sorted(
        (p.stem for p in DATI_PROCESSO.glob("*.toml")),
        key=lambda v: [int(x) for x in v.split(".")],
    )


def carica_processo(versione: str) -> dict:
    percorso = DATI_PROCESSO / f"{versione}.toml"
    if not percorso.is_file():
        disponibili = ", ".join(versioni_processo()) or "nessuna"
        raise ErroreKit(
            f"processo {versione!r} non presente nel kit (disponibili: {disponibili})"
        )
    with percorso.open("rb") as f:
        return tomllib.load(f)


def processo_corrente() -> str:
    """Versione di processo con cui nascono i nuovi manuali: la più recente."""
    versioni = versioni_processo()
    if not versioni:
        raise ErroreKit(f"nessun processo in {DATI_PROCESSO}")
    return versioni[-1]


# --- manuali ----------------------------------------------------------------

def trova_manuali(radice: Path) -> list[Path]:
    """Cartelle `<prodotto>/<manuale>/<versione>/` sotto la radice.

    Si scartano le cartelle nascoste, quelle che iniziano con `_` (output come
    `_pubblicazione/`) e il kit stesso.
    """
    trovati = []
    for prodotto in sorted(radice.iterdir()):
        if not prodotto.is_dir() or prodotto.name.startswith((".", "_")) or prodotto.name == "kit":
            continue
        for manuale in sorted(p for p in prodotto.iterdir() if p.is_dir()):
            if manuale.name.startswith((".", "_")):
                continue
            for versione in sorted(p for p in manuale.iterdir() if p.is_dir()):
                if VERSIONE.fullmatch(versione.name):
                    trovati.append(versione)
    return trovati


def risolvi_manuale(radice: Path, riferimento: str) -> Path:
    """Il manuale indicato da `<prodotto>/<manuale>/<versione>`, o errore.

    Nessuna scelta fra candidati: un riferimento ambiguo o incompleto è un errore
    che elenca le alternative, e la scelta la fa l'umano.
    """
    rif = riferimento.strip().strip("/")
    candidati = [m for m in trova_manuali(radice) if str(m.relative_to(radice)) == rif]
    if candidati:
        return candidati[0]
    simili = [
        str(m.relative_to(radice)) for m in trova_manuali(radice)
        if rif and rif in str(m.relative_to(radice))
    ]
    elenco = f" Candidati: {', '.join(simili)}." if simili else ""
    raise ErroreKit(
        f"nessun manuale in {rif!r}: serve il percorso completo "
        f"<prodotto>/<manuale>/<versione>.{elenco}"
    )


# --- stato-manuale.md -------------------------------------------------------

def file_stato(manuale: Path) -> Path:
    return manuale / "_lavorazione" / "stato-manuale.md"


def frontmatter(testo: str) -> dict[str, str]:
    """Chiavi di primo livello del frontmatter, come stringhe grezze."""
    m = re.match(r"---\n(.*?)\n---\n", testo, re.DOTALL)
    if not m:
        return {}
    valori = {}
    for riga in m.group(1).splitlines():
        km = re.match(r"([A-Za-z_]+):[ \t]*(.*)$", riga)
        if km:
            valori[km.group(1)] = km.group(2).strip()
    return valori


def valore(grezzo: str | None) -> str:
    """Valore scalare senza virgolette; "" per null e simili."""
    if grezzo is None:
        return ""
    v = grezzo.strip().strip("\"'")
    return "" if v.lower() in {"", "null", "~", "none", "n/d"} else v


def enti_esterni(testo: str) -> list[str]:
    """`approvazioni_esterne`: lista in linea, scalare a virgole o a trattini."""
    m = re.search(r"^approvazioni_esterne:[ \t]*(.*)$", testo, re.MULTILINE)
    if not m:
        return []
    inline = m.group(1).strip().strip("[]").strip()
    if inline:
        return [e.strip() for e in inline.split(",") if e.strip()]
    voci = []
    for riga in testo[m.end():].splitlines():
        spoglia = riga.strip()
        if spoglia.startswith("- "):
            voci.append(spoglia[2:].strip())
        elif spoglia:
            break
    return voci


def imposta_frontmatter(testo: str, chiave: str, nuovo: str) -> str:
    """Sostituisce il valore di una chiave esistente del frontmatter."""
    fine = testo.find("\n---", 3)
    if not testo.startswith("---\n") or fine < 0:
        raise ErroreKit("stato-manuale.md senza frontmatter")
    testa, coda = testo[:fine], testo[fine:]
    nuova, n = re.subn(rf"^{chiave}:.*$", f"{chiave}: {nuovo}", testa, flags=re.MULTILINE)
    if n != 1:
        raise ErroreKit(f"chiave {chiave!r} assente dal frontmatter di stato-manuale.md")
    return nuova + coda


# --- tabelle markdown -------------------------------------------------------

def cella(testo: str) -> str:
    return testo.replace("|", "\\|").replace("\n", " ").strip()


def aggiungi_riga(testo: str, titolo_sezione: str, celle: list[str]) -> str:
    """Appende una riga alla prima tabella della sezione `## <titolo>`."""
    righe = testo.split("\n")
    try:
        inizio = next(i for i, r in enumerate(righe) if r.strip() == f"## {titolo_sezione}")
    except StopIteration:
        raise ErroreKit(f"sezione «{titolo_sezione}» assente") from None
    i = inizio + 1
    while i < len(righe) and not righe[i].startswith("|"):
        if righe[i].startswith("## "):
            raise ErroreKit(f"la sezione «{titolo_sezione}» non contiene una tabella")
        i += 1
    if i >= len(righe):
        raise ErroreKit(f"la sezione «{titolo_sezione}» non contiene una tabella")
    while i < len(righe) and righe[i].startswith("|"):
        i += 1
    colonne = righe[inizio + 1:i][-1].count("|") - 1 if i > inizio + 1 else len(celle)
    if len(celle) != colonne:
        raise ErroreKit(
            f"la tabella «{titolo_sezione}» ha {colonne} colonne, la riga ne ha {len(celle)}"
        )
    righe.insert(i, "| " + " | ".join(cella(c) for c in celle) + " |")
    return "\n".join(righe)


def righe_tabella(righe: list[str], da: int) -> list[list[str]]:
    """Celle delle righe di tabella a partire da `da`, saltati i separatori."""
    out = []
    for riga in righe[da:]:
        spoglia = riga.strip()
        if not spoglia.startswith("|"):
            if out:
                break
            continue
        celle = [c.strip() for c in re.split(r"(?<!\\)\|", spoglia.strip("|"))]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in celle if c):
            continue
        out.append(celle)
    return out
