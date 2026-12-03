#!/usr/bin/env python3
"""Esportazione di un manuale: file HTML locale e push del repository su GitHub.

Tre operazioni:

    html       aggrega i capitoli `01..05` di un manuale in un **unico file
               HTML**, da aprire nel browser e copiare e incollare in un
               documento condiviso (Google Doc) per la revisione. Il file è
               locale: si scrive in `_esportazione/` alla radice del repository
               dei manuali, che si esclude da git da sé. Le trasformazioni dei
               costrutti del sorgente sono quelle di
               `kit/knowledge/revisioni-docx.md`: questo codice ne è la fonte di
               verità.
    configura  scrive `techdocs.toml` alla radice del repository dei manuali,
               con il remote e il branch su cui si fa il push.
    push       spinge il branch configurato del repository dei manuali sul
               remote configurato. Non fa commit: il messaggio lo decide chi
               lavora, prima.

Uso (dalla radice del repository dei manuali):

    python3 kit/tools/esporta.py html --manuale P
    python3 kit/tools/esporta.py configura --remote origin --branch main [--url U]
    python3 kit/tools/esporta.py push

Opzioni comuni: --radice, --dry-run (mostra cosa farebbe, senza scrivere né
spingere).

Esito: 0 fatto; 1 errore; 3 modifiche non committate (push); 4 branch
corrente diverso da quello configurato (push); 5 configurazione assente (push).
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import kitlib as k

USCITA = "_esportazione"
CONFIGURAZIONE = "techdocs.toml"

SEZIONI = {
    "01-per-iniziare": "Per iniziare",
    "02-tutorial": "Tutorial",
    "03-riferimenti-tecnici": "Riferimenti Tecnici",
    "04-riferimenti-normativi": "Riferimenti Normativi",
    "05-casi-duso": "Casi d'uso",
}
CAPITOLO = re.compile(r"(\d+)\.(\d+) - .+\.md")

STILE_HINT = "border-collapse:collapse;width:100%;margin:8px 0"
STILE_CELLA_HINT = "border:0.5px solid #808080;padding:8px"
STILE_TABELLA = "border-collapse:collapse;margin:8px 0"
STILE_CELLA = "border:0.5px solid #808080;padding:4px 8px;vertical-align:top"
STILE_LINK_RELATIVO = "color:#1155cc;text-decoration:underline"
STILE_CODICE = "font-family:monospace;background:#f3f3f3;padding:8px;white-space:pre-wrap"


# --- tag GitBook -------------------------------------------------------------

TAG = re.compile(r"^\s*\{%\s*(\w[\w-]*)(.*?)%\}\s*$")
ATTRIBUTO = re.compile(r'(\w+)="([^"]*)"')
TAG_IN_LINEA = re.compile(r"\{%.*?%\}")

# Marcatori interni per i contenitori: non possono comparire in un sorgente.
APRI_HINT = "\x00hint\x00"
CHIUDI_HINT = "\x00/hint\x00"


def recinto(riga: str) -> re.Match | None:
    return re.match(r"^(\s*)(`{3,}|~{3,})(.*)$", riga)


def risolvi_tag(righe: list[str], avvisi: list[str], dove: str) -> list[str]:
    """Traduce i tag `{% … %}` su riga propria; i blocchi di codice restano intatti."""
    out, aperto = [], None
    for riga in righe:
        m = recinto(riga)
        if aperto:
            out.append(riga)
            if m and m.group(2)[0] == aperto[0] and len(m.group(2)) >= len(aperto) and not m.group(3).strip():
                aperto = None
            continue
        if m:
            aperto = m.group(2)
            out.append(riga)
            continue
        t = TAG.match(riga)
        if not t:
            out.append(riga)
            continue
        nome, attributi = t.group(1), dict(ATTRIBUTO.findall(t.group(2)))
        if nome == "hint":
            out += ["", APRI_HINT, ""]
        elif nome == "endhint":
            out += ["", CHIUDI_HINT, ""]
        elif nome == "tab":
            out += ["", f"**{attributi.get('title', '')}**", ""]
        elif nome == "file":
            nome_file = Path(attributi.get("src", "")).name
            out += ["", f"**Allegato:** `{nome_file}`", ""]
        elif nome == "embed" and attributi.get("url"):
            out += ["", f"<{attributi['url']}>", ""]
        elif nome not in {"stepper", "endstepper", "step", "endstep", "tabs", "endtabs",
                          "endtab", "endfile", "endembed", "content-ref", "endcontent-ref"}:
            avvisi.append(f"{dove}: tag {{% {nome} %}} rimosso")
    return out


# --- elementi in linea -------------------------------------------------------

class Contesto:
    def __init__(self, file: Path, avvisi: list[str]):
        self.file = file
        self.avvisi = avvisi

    def dove(self) -> str:
        return f"{self.file.parent.name}/{self.file.name}"

    def immagine(self, src: str) -> str:
        """Le immagini locali si incorporano: il file HTML è autonomo."""
        if re.match(r"[a-z]+:", src):
            return src
        percorso = (self.file.parent / src.split("#")[0].split("?")[0]).resolve()
        if not percorso.is_file():
            self.avvisi.append(f"{self.dove()}: immagine assente {src}")
            return src
        tipo = mimetypes.guess_type(percorso.name)[0] or "application/octet-stream"
        return f"data:{tipo};base64,{base64.b64encode(percorso.read_bytes()).decode()}"


# Solo i tag HTML in linea ammessi: un `<id>` nel testo resta testo.
def img(c: Contesto, src: str, alt: str) -> str:
    sorgente = c.immagine(src)
    if sorgente == src and not re.match(r"[a-z]+:", src):
        return f"<strong>[Immagine assente: {html.escape(Path(src).name)}]</strong>"
    return f'<img src="{sorgente}" alt="{html.escape(alt)}" style="max-width:100%">'


HTML_IN_LINEA = re.compile(
    r"</?(a|b|br|code|del|em|i|img|kbd|mark|s|small|span|strong|sub|sup|u)(\s[^<>]*)?/?>",
    re.IGNORECASE,
)
SRC = re.compile(r'(\bsrc=")([^"]*)(")')


def in_linea(testo: str, c: Contesto) -> str:
    segnaposto: list[str] = []

    def tieni(frammento: str) -> str:
        segnaposto.append(frammento)
        return f"\x01{len(segnaposto) - 1}\x01"

    testo = TAG_IN_LINEA.sub("", testo)
    testo = re.sub(r"(`+)(.+?)\1", lambda m: tieni(f"<code>{html.escape(m.group(2).strip())}</code>"), testo)
    testo = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|>~<])", lambda m: tieni(html.escape(m.group(1))), testo)
    testo = re.sub(
        r"!\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)",
        lambda m: tieni(img(c, m.group(2), m.group(1))),
        testo,
    )

    def link(m: re.Match) -> str:
        etichetta, destinazione = m.group(1), m.group(2)
        if re.match(r"(https?|mailto):", destinazione):
            return tieni(f'<a href="{html.escape(destinazione)}">') + etichetta + tieni("</a>")
        return tieni(f'<span style="{STILE_LINK_RELATIVO}">') + etichetta + tieni("</span>")

    testo = re.sub(r"\[([^\]]+)\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)", link, testo)
    testo = re.sub(r"<((?:https?|mailto):[^>\s]+)>",
                   lambda m: tieni(f'<a href="{html.escape(m.group(1))}">{html.escape(m.group(1))}</a>'), testo)
    testo = HTML_IN_LINEA.sub(lambda m: tieni(SRC.sub(lambda s: s.group(1) + c.immagine(s.group(2)) + s.group(3), m.group(0))), testo)
    testo = html.escape(testo, quote=False)
    testo = re.sub(r"(\*\*|__)(?=\S)(.+?)(?<=\S)\1", r"<strong>\2</strong>", testo)
    testo = re.sub(r"(?<![\w*])\*(?=\S)(.+?)(?<=\S)\*(?![\w*])", r"<em>\1</em>", testo)
    testo = re.sub(r"(?<![\w_])_(?=\S)(.+?)(?<=\S)_(?![\w_])", r"<em>\1</em>", testo)
    testo = re.sub(r"~~(?=\S)(.+?)(?<=\S)~~", r"<del>\1</del>", testo)
    testo = re.sub(r"( {2,}|\\)\n", "<br>\n", testo)
    while "\x01" in testo:
        testo = re.sub(r"\x01(\d+)\x01", lambda m: segnaposto[int(m.group(1))], testo)
    return testo


# --- blocchi -----------------------------------------------------------------

ELENCO = re.compile(r"^( {0,3})([-*+]|\d{1,9}[.)])( +|$)(.*)$")
TITOLO = re.compile(r"^ {0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
RIGA_ORIZZONTALE = re.compile(r"^ {0,3}([-*_])( *\1){2,} *$")
SEPARATORE = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")


def celle(riga: str) -> list[str]:
    riga = riga.strip()
    if riga.startswith("|"):
        riga = riga[1:]
    if riga.endswith("|") and not riga.endswith("\\|"):
        riga = riga[:-1]
    return [x.strip().replace("\\|", "|") for x in re.split(r"(?<!\\)\|", riga)]


def inizia_blocco(righe: list[str], i: int) -> bool:
    r = righe[i]
    return bool(
        not r.strip() or recinto(r) or TITOLO.match(r) or RIGA_ORIZZONTALE.match(r)
        or r.lstrip().startswith(">") or ELENCO.match(r) or r in (APRI_HINT, CHIUDI_HINT)
        or re.match(r"^\s*</?details", r)
    )


def blocchi(righe: list[str], c: Contesto, scarto: int) -> list[str]:
    """Markdown a blocchi → HTML. `scarto`: livelli da aggiungere ai titoli."""
    out, i = [], 0
    while i < len(righe):
        r = righe[i]
        if not r.strip():
            i += 1
            continue

        if m := recinto(r):
            rientro, apertura, lingua = len(m.group(1)), m.group(2), m.group(3).strip()
            i += 1
            codice = []
            while i < len(righe):
                f = recinto(righe[i])
                if f and f.group(2)[0] == apertura[0] and len(f.group(2)) >= len(apertura) and not f.group(3).strip():
                    i += 1
                    break
                codice.append(righe[i][rientro:] if righe[i][:rientro].isspace() else righe[i].lstrip())
                i += 1
            if lingua.split()[:1] == ["mermaid"]:
                c.avvisi.append(f"{c.dove()}: diagramma mermaid esportato come codice")
                out.append("<p><strong>⚠️ Diagramma (mermaid):</strong> inserire qui "
                           "l'immagine del diagramma; il codice sorgente è riportato sotto.</p>")
            out.append(f'<pre style="{STILE_CODICE}"><code>{html.escape(chr(10).join(codice))}</code></pre>')
            continue

        if r == APRI_HINT:
            profondita, j = 1, i + 1
            while j < len(righe) and profondita:
                profondita += {APRI_HINT: 1, CHIUDI_HINT: -1}.get(righe[j], 0)
                j += 1
            corpo = righe[i + 1:j - 1] if not profondita else righe[i + 1:j]
            out.append(f'<table style="{STILE_HINT}"><tr><td style="{STILE_CELLA_HINT}">'
                       + "\n".join(blocchi(corpo, c, scarto)) + "</td></tr></table>")
            i = j
            continue
        if r == CHIUDI_HINT:
            i += 1
            continue

        if m := TITOLO.match(r):
            livello = min(len(m.group(1)) + scarto, 6)
            out.append(f"<h{livello}>{in_linea(m.group(2), c)}</h{livello}>")
            i += 1
            continue

        if RIGA_ORIZZONTALE.match(r):
            out.append("<hr>")
            i += 1
            continue

        if re.match(r"^\s*<details", r):
            sommario = ""
            testo = "\n".join(righe[i:])
            fine = re.search(r"</details>", testo)
            interno = testo[:fine.start()] if fine else testo
            consumato = (testo[:fine.end()] if fine else testo).count("\n") + 1
            interno = re.sub(r"^\s*<details[^>]*>", "", interno, count=1)
            if s := re.search(r"<summary>(.*?)</summary>", interno, re.DOTALL):
                sommario = s.group(1).strip()
                interno = interno[:s.start()] + interno[s.end():]
            if sommario:
                out.append(f"<p><strong>{in_linea(sommario, c)}</strong></p>")
            out += blocchi(interno.split("\n"), c, scarto)
            i += consumato
            continue
        if re.match(r"^\s*</details>", r):
            i += 1
            continue

        if r.lstrip().startswith(">"):
            citazione = []
            while i < len(righe) and righe[i].lstrip().startswith(">"):
                citazione.append(re.sub(r"^\s*> ?", "", righe[i]))
                i += 1
            out.append("<blockquote>" + "\n".join(blocchi(citazione, c, scarto)) + "</blockquote>")
            continue

        if m := ELENCO.match(r):
            ordinato = m.group(2)[0].isdigit()
            html_elenco, i = elenco(righe, i, c, scarto, ordinato)
            out.append(html_elenco)
            continue

        if "|" in r and i + 1 < len(righe) and SEPARATORE.match(righe[i + 1]) and "-" in righe[i + 1]:
            intestazione = celle(r)
            i += 2
            corpo = []
            while i < len(righe) and righe[i].strip() and "|" in righe[i]:
                corpo.append(celle(righe[i]))
                i += 1
            th = "".join(f'<th style="{STILE_CELLA}">{in_linea(x, c)}</th>' for x in intestazione)
            tr = "".join(
                "<tr>" + "".join(f'<td style="{STILE_CELLA}">{in_linea(x, c)}</td>' for x in riga) + "</tr>"
                for riga in corpo
            )
            out.append(f'<table style="{STILE_TABELLA}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>')
            continue

        if re.match(r"^\s*<(figure|div|table|img|p|picture|br)\b", r, re.IGNORECASE):
            blocco = []
            while i < len(righe) and righe[i].strip():
                blocco.append(righe[i])
                i += 1
            grezzo = "\n".join(blocco)
            out.append(SRC.sub(lambda s: s.group(1) + c.immagine(s.group(2)) + s.group(3), grezzo))
            continue

        paragrafo = [r]
        i += 1
        while i < len(righe) and not inizia_blocco(righe, i):
            paragrafo.append(righe[i])
            i += 1
        out.append(f"<p>{in_linea(chr(10).join(paragrafo), c)}</p>")
    return out


def elenco(righe: list[str], i: int, c: Contesto, scarto: int, ordinato: bool) -> tuple[str, int]:
    """Un elenco dalla riga `i`: l'HTML e l'indice della riga che lo segue."""
    voci: list[list[str]] = []
    primo = ELENCO.match(righe[i])
    base = len(primo.group(1))
    inizio = int(re.match(r"\d+", primo.group(2)).group()) if ordinato else 1
    while i < len(righe):
        m = ELENCO.match(righe[i])
        if m and len(m.group(1)) == base and m.group(2)[0].isdigit() == ordinato:
            rientro = len(m.group(1)) + len(m.group(2)) + max(len(m.group(3)), 1)
            voci.append([m.group(4)])
            i += 1
            while i < len(righe):
                riga = righe[i]
                if not riga.strip():
                    successiva = next((x for x in righe[i + 1:] if x.strip()), "")
                    if successiva and len(successiva) - len(successiva.lstrip()) >= rientro:
                        voci[-1].append("")
                        i += 1
                        continue
                    break
                spazi = len(riga) - len(riga.lstrip())
                if spazi >= rientro:
                    voci[-1].append(riga[rientro:])
                elif ELENCO.match(riga) or inizia_blocco(righe, i):
                    break
                else:
                    voci[-1].append(riga.lstrip())
                i += 1
            continue
        break
    tag = "ol" if ordinato else "ul"
    attributo = f' start="{inizio}"' if ordinato and inizio != 1 else ""
    corpo = []
    for voce in voci:
        interno = blocchi(voce, c, scarto)
        if len(interno) == 1 and interno[0].startswith("<p>"):
            interno = [interno[0][3:-4]]
        corpo.append("<li>" + "\n".join(interno) + "</li>")
    return f"<{tag}{attributo}>" + "".join(corpo) + f"</{tag}>", i


# --- manuale -----------------------------------------------------------------

def senza_frontmatter(testo: str) -> str:
    m = re.match(r"---\n.*?\n---\n", testo, re.DOTALL)
    return testo[m.end():] if m else testo


def capitoli(manuale: Path, avvisi: list[str]) -> list[tuple[str, str, list[tuple[Path, str]]]]:
    """(cartella, titolo della sezione, [(file, prefisso N.M)]) in ordine."""
    sezioni = []
    for cartella, titolo in SEZIONI.items():
        dir_sezione = manuale / cartella
        if not dir_sezione.is_dir():
            continue
        trovati = []
        for f in sorted(dir_sezione.glob("*.md")):
            m = CAPITOLO.fullmatch(f.name)
            if not m:
                avvisi.append(f"{cartella}/{f.name}: nome fuori convenzione <N>.<M> - <slug>.md, escluso")
                continue
            trovati.append(((int(m.group(1)), int(m.group(2))), f))
        trovati.sort()
        sezioni.append((cartella, titolo, [(f, f"{n}.{mm}") for (n, mm), f in trovati]))
    return sezioni


def capitolo_html(file: Path, prefisso: str, avvisi: list[str]) -> str:
    c = Contesto(file, avvisi)
    righe = senza_frontmatter(k.leggi(file)).replace("\r\n", "\n").split("\n")
    righe = risolvi_tag(righe, avvisi, c.dove())
    # Il primo titolo di livello 1 è il titolo del capitolo: prende il prefisso N.M.
    for n, riga in enumerate(righe):
        if m := re.match(r"^ {0,3}#\s+(.*)$", riga):
            righe[n] = f"# {prefisso} {m.group(1)}"
            break
        if riga.strip() and not recinto(riga):
            avvisi.append(f"{c.dove()}: il capitolo non inizia con un titolo # ")
            righe.insert(0, f"# {prefisso} {file.stem.split(' - ', 1)[-1]}")
            break
    return "\n".join(blocchi(righe, c, scarto=1))


def documento(manuale: Path, radice: Path) -> tuple[str, dict]:
    avvisi: list[str] = []
    stato = k.frontmatter(k.leggi(k.file_stato(manuale)))
    titolo = k.valore(stato.get("manuale")) or manuale.parent.name
    versione = k.valore(stato.get("versione")) or manuale.name
    prodotto = k.valore(stato.get("prodotto")) or manuale.parent.parent.name
    corpo, numero = [], 0
    for cartella, sezione, files in capitoli(manuale, avvisi):
        if not files:
            continue
        numero_sezione = int(cartella[:2])
        corpo.append(f"<h1>{numero_sezione}. {html.escape(sezione)}</h1>")
        for f, prefisso in files:
            corpo.append(capitolo_html(f, prefisso, avvisi))
            numero += 1
    if not numero:
        raise k.ErroreKit("nessun capitolo nelle cartelle 01..05: niente da esportare")
    intestazione = html.escape(f"{titolo} {versione} — {prodotto}")
    pagina = (
        "<!doctype html>\n<html lang=\"it\">\n<head>\n<meta charset=\"utf-8\">\n"
        f"<title>{intestazione}</title>\n"
        "<style>body{font-family:Arial,sans-serif;max-width:900px;margin:24px auto;"
        "padding:0 16px;line-height:1.5;color:#202124;background:#fff}"
        "code{font-family:monospace}blockquote{border-left:3px solid #ccc;margin:8px 0;"
        "padding:0 12px;color:#444}</style>\n</head>\n<body>\n"
        f"<p><strong>{intestazione}</strong></p>\n"
        + "\n".join(corpo)
        + "\n</body>\n</html>\n"
    )
    return pagina, {"capitoli": numero, "avvisi": avvisi}


def file_uscita(radice: Path, manuale: Path) -> Path:
    nome = "-".join(manuale.relative_to(radice).parts) + ".html"
    return radice / USCITA / nome


def esporta_html(a) -> int:
    radice = a.radice.resolve()
    manuale = k.risolvi_manuale(radice, a.manuale)
    pagina, esito = documento(manuale, radice)
    uscita = file_uscita(radice, manuale)
    if not a.dry_run:
        uscita.parent.mkdir(exist_ok=True)
        ignora = uscita.parent / ".gitignore"
        if not ignora.exists():
            ignora.write_text("# Output locale di kit/tools/esporta.py: non va in git.\n*\n", encoding="utf-8")
        uscita.write_text(pagina, encoding="utf-8")
    print(json.dumps({"file": str(uscita.relative_to(radice)), "scritto": not a.dry_run, **esito},
                     ensure_ascii=False, indent=2))
    return 0


# --- push ----------------------------------------------------------------------

def git(radice: Path, *argomenti: str, controlla: bool = True) -> subprocess.CompletedProcess:
    esito = subprocess.run(
        ["git", "-c", f"safe.directory={radice.resolve()}", "-C", str(radice), *argomenti],
        capture_output=True,
        text=True,
    )
    if controlla and esito.returncode:
        raise k.ErroreKit(f"git {' '.join(argomenti)}: {esito.stderr.strip() or esito.stdout.strip()}")
    return esito


def carica_configurazione(radice: Path) -> dict | None:
    percorso = radice / CONFIGURAZIONE
    if not percorso.is_file():
        return None
    try:
        with percorso.open("rb") as f:
            dati = tomllib.load(f)
    except tomllib.TOMLDecodeError as e:
        raise k.ErroreKit(f"{CONFIGURAZIONE} non valido: {e}") from None
    github = dati.get("github", {})
    for chiave in ("remote", "branch"):
        if not isinstance(github.get(chiave), str) or not github[chiave].strip():
            raise k.ErroreKit(f"{CONFIGURAZIONE}: manca [github] {chiave}")
    return github


def configura(a) -> int:
    radice = a.radice.resolve()
    righe = [
        "# Configurazione del repository dei manuali per il kit pagopa-techdocs-kit.",
        "# Si modifica con: python3 kit/tools/esporta.py configura …",
        "",
        "[github]",
        f'remote = "{a.remote}"   # nome del remote git su cui si fa il push',
        f'branch = "{a.branch}"   # branch di destinazione, uguale al branch di lavoro',
    ]
    if a.url:
        righe.append(f'url = "{a.url}"   # indirizzo atteso del remote: il push si rifiuta se diverge')
    testo = "\n".join(righe) + "\n"
    percorso = radice / CONFIGURAZIONE
    precedente = k.leggi(percorso)
    esito = "invariato" if precedente == testo else ("aggiornato" if precedente else "creato")
    if not a.dry_run and esito != "invariato":
        percorso.write_text(testo, encoding="utf-8")
    print(json.dumps({"file": CONFIGURAZIONE, "esito": esito, "scritto": not a.dry_run,
                      "remote": a.remote, "branch": a.branch, "url": a.url or None},
                     ensure_ascii=False, indent=2))
    return 0


def push(a) -> int:
    radice = a.radice.resolve()
    if git(radice, "rev-parse", "--show-toplevel", controlla=False).returncode:
        raise k.ErroreKit(f"{radice} non è un repository git")
    conf = carica_configurazione(radice)
    if conf is None:
        print(f"configurazione assente: manca {CONFIGURAZIONE} (operazione configura)", file=sys.stderr)
        return 5
    remote, branch, url = conf["remote"], conf["branch"], conf.get("url")
    avvisi: list[str] = []

    corrente = git(radice, "branch", "--show-current").stdout.strip()
    if corrente != branch:
        print(f"branch corrente {corrente or '(detached)'!r}, configurato {branch!r}", file=sys.stderr)
        return 4
    sporco = git(radice, "status", "--porcelain").stdout.strip()
    if sporco:
        print("modifiche non committate:\n" + sporco, file=sys.stderr)
        return 3

    # Verifiche prima di ogni scrittura: il remote si aggiunge solo al push vero.
    destinazione = remote
    attuale = git(radice, "remote", "get-url", remote, controlla=False)
    if attuale.returncode:
        if not url:
            raise k.ErroreKit(f"il remote {remote!r} non esiste e {CONFIGURAZIONE} non ne indica l'url")
        if a.dry_run:
            destinazione = url
            avvisi.append(f"remote {remote!r} da aggiungere con url {url}")
        else:
            git(radice, "remote", "add", remote, url)
            avvisi.append(f"remote {remote!r} aggiunto con url {url}")
    elif url and attuale.stdout.strip() != url:
        raise k.ErroreKit(f"il remote {remote!r} punta a {attuale.stdout.strip()}, "
                          f"{CONFIGURAZIONE} indica {url}")

    # Il submodule fissa un commit del kit: chi clona deve poterlo scaricare.
    if (radice / "kit" / ".git").exists():
        contenuto = git(radice / "kit", "branch", "-r", "--contains", "HEAD", controlla=False)
        if contenuto.returncode == 0 and not contenuto.stdout.strip():
            avvisi.append("il commit del kit fissato dal submodule non è su nessun remote del kit: "
                          "chi clona il repository non potrà scaricarlo")

    comando = ["push", destinazione, f"{branch}:{branch}"]
    if a.dry_run:
        comando.insert(1, "--dry-run")
    esito = git(radice, *comando, controlla=False)
    if esito.returncode:
        raise k.ErroreKit(f"push rifiutato: {esito.stderr.strip()}")
    print(json.dumps({"remote": remote, "branch": branch, "spinto": not a.dry_run,
                      "commit": git(radice, "rev-parse", "--short", "HEAD").stdout.strip(),
                      "git": esito.stderr.strip(), "avvisi": avvisi},
                     ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    comuni = argparse.ArgumentParser(add_help=False)
    comuni.add_argument("--radice", type=Path, default=Path.cwd())
    comuni.add_argument("--dry-run", action="store_true")
    sub = parser.add_subparsers(dest="operazione", required=True)

    p = sub.add_parser("html", parents=[comuni], help="file HTML unico del manuale")
    p.add_argument("--manuale", required=True, help="<prodotto>/<manuale>/<versione>")
    p.set_defaults(funzione=esporta_html)

    p = sub.add_parser("configura", parents=[comuni], help=f"scrive {CONFIGURAZIONE}")
    p.add_argument("--remote", required=True)
    p.add_argument("--branch", required=True)
    p.add_argument("--url", default="")
    p.set_defaults(funzione=configura)

    p = sub.add_parser("push", parents=[comuni], help="push del repository dei manuali")
    p.set_defaults(funzione=push)

    a = parser.parse_args()
    try:
        return a.funzione(a)
    except k.ErroreKit as e:
        print(f"errore: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
