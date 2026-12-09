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


def lista_frontmatter(testo: str, chiave: str) -> list[str]:
    """Lista del frontmatter: in linea, scalare a virgole o a trattini."""
    m = re.search(rf"^{chiave}:[ \t]*(.*)$", testo, re.MULTILINE)
    if not m:
        return []
    inline = m.group(1).strip().strip("[]").strip()
    if inline:
        return [e.strip().strip("\"'") for e in inline.split(",") if e.strip()]
    voci = []
    for riga in testo[m.end():].splitlines():
        spoglia = riga.strip()
        if spoglia.startswith("- "):
            voci.append(spoglia[2:].strip().strip("\"'"))
        elif spoglia:
            break
    return voci


def enti_esterni(testo: str) -> list[str]:
    """`approvazioni_esterne`: gli stakeholder esterni dichiarati in F0."""
    return lista_frontmatter(testo, "approvazioni_esterne")


def ruoli_utente(testo: str) -> list[str]:
    """`ruoli_utente`: i ruoli degli utenti del manuale, dichiarati alla nascita."""
    return lista_frontmatter(testo, "ruoli_utente")


def lista_yaml(voci: list[str]) -> str:
    """Lista in linea per il frontmatter, con le voci tra virgolette."""
    return "[" + ", ".join('"' + v.replace('"', "'") + '"' for v in voci) + "]"


def normalizza_ruoli(dichiarati: list[str]) -> list[str]:
    """Ruoli dichiarati: spazi ripuliti, duplicati (senza maiuscole) rimossi."""
    visti, ruoli = set(), []
    for r in dichiarati:
        nome = " ".join(r.split())
        if not nome:
            continue
        if any(c in nome for c in ",[]"):
            raise ErroreKit(f"ruolo {nome!r}: virgole e parentesi quadre non sono ammesse")
        if nome.casefold() not in visti:
            visti.add(nome.casefold())
            ruoli.append(nome)
    return ruoli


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


# --- identità di un manuale -------------------------------------------------

CHIAVE_JIRA = re.compile(r"[A-Z][A-Z0-9_]*-\d+")
NOME_CARTELLA = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")

# Parole che non entrano nello slug di un manuale («Manuale per gli
# Integratori» → manuale-integratori).
_VUOTE = {
    "il", "lo", "la", "i", "gli", "le", "l", "un", "uno", "una",
    "di", "del", "dello", "della", "dei", "degli", "delle", "dell",
    "a", "al", "allo", "alla", "ai", "agli", "alle", "all",
    "da", "dal", "dallo", "dalla", "dai", "dagli", "dalle", "dall",
    "in", "nel", "nello", "nella", "nei", "negli", "nelle", "nell",
    "con", "su", "sul", "sullo", "sulla", "sui", "sugli", "sulle", "sull",
    "per", "tra", "fra", "e", "ed",
}


def kebab(testo: str) -> str:
    import unicodedata
    senza_accenti = unicodedata.normalize("NFKD", testo).encode("ascii", "ignore").decode()
    return "-".join(re.findall(r"[a-z0-9]+", senza_accenti.lower()))


def slug_prodotto(nome: str) -> str:
    return kebab(nome)


def slug_manuale(titolo: str) -> str:
    parole = [p for p in kebab(titolo).split("-") if p and p not in _VUOTE]
    if not parole or parole[0] != "manuale":
        parole.insert(0, "manuale")
    return "-".join(parole)


def normalizza_versione(dichiarata: str) -> str:
    """`v2` → `v2.0.0`, `1.2` → `v1.2.0`: forma, non deduzione del numero."""
    m = re.fullmatch(r"v?(\d+)(?:\.(\d+))?(?:\.(\d+))?", dichiarata.strip())
    if not m:
        raise ErroreKit(f"versione non valida: {dichiarata!r} (attesa vMAJOR.MINOR.PATCH)")
    return "v" + ".".join(c or "0" for c in m.groups())


def numeri_versione(versione: str) -> tuple[int, ...]:
    """Confronto numerico per componente: v1.10.0 > v1.9.0."""
    parti = [int(x) for x in versione.lstrip("v").split(".")]
    return tuple(parti + [0] * (3 - len(parti)))


def epica_di(manuale: Path) -> tuple[str, str] | None:
    """(chiave, titolo) dell'epica dichiarata nell'istanza dei ticket, se risolta."""
    testo = leggi(manuale / "_lavorazione" / "ticket-jira.md")
    m = re.search(r"^\|\s*\*\*Epica\*\*\s*\|\s*`?([^|`]+?)`?\s*\|", testo, re.MULTILINE)
    if not m:
        return None
    voce = m.group(1).strip()
    km = re.match(rf"({CHIAVE_JIRA.pattern})\s*-\s*(.+)$", voce)
    return (km.group(1), km.group(2).strip()) if km else None


def istanzia(testo: str, valori: dict[str, str]) -> str:
    for chiave, v in valori.items():
        testo = testo.replace("{{" + chiave + "}}", v)
    residui = sorted(set(re.findall(r"\{\{(\w+)\}\}", testo)))
    if residui:
        raise ErroreKit(f"segnaposto non risolti: {', '.join(residui)}")
    return testo
