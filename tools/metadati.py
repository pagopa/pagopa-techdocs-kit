#!/usr/bin/env python3
"""Metadati semantici schema.org nel frontmatter delle pagine di un manuale.

La procedura `aggiungi-metadati` legge le pagine e sceglie i metadati che
richiedono giudizio (tipo schema.org, livello, ruoli, parole chiave…); questo
tool fa tutto ciò che è deterministico: scarica il vocabolario, lo interroga,
completa i valori fissi, valida e scrive. Profilo dei campi e sezioni:
`kit/dati/metadati.toml`; regole: `kit/knowledge/03-metadati-schemaorg.md`.

Sei operazioni:

    vocabolario  scarica l'ultima versione del vocabolario schema.org dall'URL
                 di `dati/metadati.toml` nella cache locale `_cache/schemaorg/`
                 del repository dei manuali (esclusa da git da sé). Usa l'ETag:
                 se il vocabolario non è cambiato non lo riscarica. Offline, con
                 una cache presente, la usa e lo segnala.
    pagine       elenca le pagine pubblicabili (cartelle `01..05`) di un
                 manuale, con titolo, sezione, tipi consigliati e stato dei
                 metadati (assenti, del kit, estranei), più identità e ruoli
                 utente dichiarati del manuale.
    cerca        cerca nel vocabolario i tipi pertinenti a uno o più termini
                 (in inglese, la lingua del vocabolario), fra i discendenti di
                 CreativeWork salvo --tutti.
    descrivi     descrive un tipo: antenati, sottotipi diretti e tutte le
                 proprietà applicabili (ereditate comprese), con i range attesi.
    scrivi       compone il frontmatter di una pagina dai metadati scelti dalla
                 procedura (`--dati`, file JSON), aggiunge i valori fissi,
                 lo valida e lo scrive in testa alla pagina, senza toccare il
                 corpo. Metadati del kit già presenti o chiavi in conflitto
                 richiedono --forza; un manuale `pubblicato-in-prod` richiede
                 --conferma (decisione umana).
    valida       verifica i metadati di una pagina o di tutte le pagine del
                 manuale contro il vocabolario, il profilo e l'identità del
                 manuale (titolo, prodotto, versione, ruoli utente).

Uso (dalla radice del repository dei manuali):

    python3 kit/tools/metadati.py vocabolario [--aggiorna] [--sorgente F|URL]
    python3 kit/tools/metadati.py pagine --manuale P
    python3 kit/tools/metadati.py cerca --termine "how to" --termine guide
    python3 kit/tools/metadati.py descrivi --tipo HowTo
    python3 kit/tools/metadati.py scrivi --manuale P --pagina "02-tutorial/2.1 - x.md" \\
        --dati _lavorazione/metadati/2.1-x.json [--forza] [--conferma]
    python3 kit/tools/metadati.py valida --manuale P [--pagina ...]

Opzioni comuni: --radice; --vocabolario F (usa un file JSON-LD locale invece
della cache, es. offline); --dry-run (vocabolario, scrivi: mostra senza
scrivere).

Formato di `--dati` (solo ciò che richiede giudizio; il resto lo scrive il tool):

    {"tipo_diataxis": "how-to", "livello": "intermedio",
     "ruoli_utente": ["Partner Tecnologico"], "tecnologie": ["REST"],
     "parole_chiave": ["prenotazione"],
     "argomenti_correlati": ["03-riferimenti-tecnici/3.1 - api.md"],
     "schema": {"@type": "HowTo", "description": "...", "step": [...]}}

Esito: 0 fatto (valida: nessun errore); 1 errore; 2 metadati non validi
(scrivi li rifiuta, valida trova errori: JSON con `errori`); 3 nulla da scrivere
(metadati identici, salvo la data); 4 serve --forza o --conferma; 5 vocabolario
non disponibile (nessuna cache e download fallito).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tomllib
import urllib.error
import urllib.request
from pathlib import Path

import kitlib as k

PROFILO = k.KIT / "dati" / "metadati.toml"
FILE_VOCABOLARIO = "schemaorg-current-https.jsonld"
FILE_INFO = "vocabolario.json"
PENDING = "https://pending.schema.org"

NON_VALIDI = 2
NULLA_DA_SCRIVERE = 3
SERVE_CONFERMA = 4
VOCABOLARIO_ASSENTE = 5

# Chiavi del frontmatter scritte dal tool, nell'ordine in cui si scrivono.
CHIAVI = ("metadati", "sezione", "tipo_diataxis", "livello", "ruoli_utente", "tecnologie",
          "parole_chiave", "prodotto", "argomenti_correlati", "schema")
# Chiavi che la procedura fornisce in --dati.
CHIAVI_DATI = {"tipo_diataxis", "livello", "ruoli_utente", "tecnologie", "parole_chiave",
               "argomenti_correlati", "schema"}
# Proprietà schema.org che il tool deriva da sé: se la procedura le fornisce,
# vengono sostituite (con un avviso).
SCHEMA_FISSE = ("@context", "name", "headline", "inLanguage", "keywords", "audience",
                "proficiencyLevel", "author", "publisher", "isPartOf", "version", "dateModified")


class NonValidi(Exception):
    def __init__(self, errori: list[str]):
        super().__init__("; ".join(errori))
        self.errori = errori


class NullaDaScrivere(Exception):
    pass


class ServeConferma(Exception):
    pass


class VocabolarioAssente(Exception):
    pass


def profilo() -> dict:
    with PROFILO.open("rb") as f:
        return tomllib.load(f)


# --- vocabolario --------------------------------------------------------------

def _ids(v) -> list[str]:
    if v is None:
        return []
    voci = v if isinstance(v, list) else [v]
    return [x["@id"] for x in voci if isinstance(x, dict) and isinstance(x.get("@id"), str)]


def _nome(id_: str) -> str | None:
    return id_[len("schema:"):] if id_.startswith("schema:") else None


def _testo(v) -> str:
    if isinstance(v, dict):
        v = v.get("@value", "")
    if isinstance(v, list):
        v = " ".join(_testo(x) for x in v)
    return " ".join(str(v or "").split())


class Vocabolario:
    """Classi e proprietà di schema.org, lette dal JSON-LD ufficiale."""

    def __init__(self, dati: dict):
        grafo = dati.get("@graph") if isinstance(dati, dict) else None
        if not isinstance(grafo, list):
            raise k.ErroreKit("vocabolario non valido: manca @graph")
        self.classi: dict[str, dict] = {}
        self.proprieta: dict[str, dict] = {}
        tipi_dato: set[str] = set()
        for nodo in grafo:
            nome = _nome(str(nodo.get("@id", "")))
            if not nome:
                continue
            tipi = nodo.get("@type")
            tipi = tipi if isinstance(tipi, list) else [tipi]
            voce = {
                "commento": _testo(nodo.get("rdfs:comment")),
                "pending": PENDING in _ids(nodo.get("schema:isPartOf")),
                "superato_da": [n for n in map(_nome, _ids(nodo.get("schema:supersededBy"))) if n],
            }
            if "rdfs:Class" in tipi:
                voce["padri"] = [n for n in map(_nome, _ids(nodo.get("rdfs:subClassOf"))) if n]
                self.classi[nome] = voce
                if "schema:DataType" in tipi:
                    tipi_dato.add(nome)
            elif "rdf:Property" in tipi:
                voce["domini"] = [n for n in map(_nome, _ids(nodo.get("schema:domainIncludes"))) if n]
                voce["range"] = [n for n in map(_nome, _ids(nodo.get("schema:rangeIncludes"))) if n]
                self.proprieta[nome] = voce
        if "CreativeWork" not in self.classi:
            raise k.ErroreKit("vocabolario non valido: manca la classe CreativeWork")
        self.tipi_dato = {c for c in self.classi if self.antenati(c) & (tipi_dato | {"DataType"})}

    def antenati(self, tipo: str) -> set[str]:
        return set(self.antenati_ordinati(tipo))

    def antenati_ordinati(self, tipo: str) -> list[str]:
        """Il tipo e i suoi antenati, dal più vicino (visita in ampiezza)."""
        visti, coda = [], [tipo]
        while coda:
            t = coda.pop(0)
            if t in visti or t not in self.classi:
                continue
            visti.append(t)
            coda.extend(self.classi[t]["padri"])
        return visti

    def e_sottotipo(self, tipo: str, base: str) -> bool:
        return base in self.antenati(tipo)

    def sottotipi(self, tipo: str) -> list[str]:
        return sorted(c for c, v in self.classi.items() if tipo in v["padri"])

    def proprieta_di(self, tipo: str) -> list[tuple[str, str]]:
        """(proprietà, tipo da cui viene) applicabili a `tipo`, ereditate comprese."""
        ordine = self.antenati_ordinati(tipo)
        posizione = {t: i for i, t in enumerate(ordine)}
        trovate = []
        for nome, p in self.proprieta.items():
            origini = [d for d in p["domini"] if d in posizione]
            if origini:
                trovate.append((nome, min(origini, key=posizione.get)))
        return sorted(trovate, key=lambda x: (posizione[x[1]], x[0]))

    def applicabile(self, prop: str, tipi: list[str]) -> bool:
        domini = set(self.proprieta[prop]["domini"])
        return any(self.antenati(t) & domini for t in tipi)


def cartella_cache(radice: Path, prof: dict) -> Path:
    return radice / prof["vocabolario"]["cache"]


def _valida_scaricato(grezzo: bytes) -> dict:
    try:
        dati = json.loads(grezzo.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise k.ErroreKit(f"vocabolario non è JSON valido: {e}") from None
    Vocabolario(dati)
    return dati


def aggiorna_vocabolario(radice: Path, sorgente: str | None, forza: bool, dry_run: bool) -> dict:
    prof = profilo()
    cache = cartella_cache(radice, prof)
    file_voc, file_info = cache / FILE_VOCABOLARIO, cache / FILE_INFO
    info = json.loads(k.leggi(file_info) or "{}") if file_info.is_file() else {}
    url = sorgente or prof["vocabolario"]["url"]
    avvisi: list[str] = []
    stato, grezzo, etag = "invariato", None, info.get("etag")

    if re.match(r"https?://", url):
        intestazioni = {"User-Agent": "pagopa-techdocs-kit", "Accept": "application/ld+json"}
        if etag and file_voc.is_file() and not forza and info.get("url") == url:
            intestazioni["If-None-Match"] = etag
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=intestazioni), timeout=60) as r:
                grezzo, etag, stato = r.read(), r.headers.get("ETag"), "scaricato"
        except urllib.error.HTTPError as e:
            if e.code != 304:
                stato = "cache"
                avvisi.append(f"download fallito ({e.code} {e.reason}): uso la cache")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            stato = "cache"
            avvisi.append(f"vocabolario non raggiungibile ({getattr(e, 'reason', e)}): uso la cache")
        if stato == "cache" and not file_voc.is_file():
            raise VocabolarioAssente(
                f"vocabolario non disponibile: nessuna cache in {cache.relative_to(radice)} "
                f"e download da {url} fallito ({'; '.join(avvisi)})"
            )
    else:
        percorso = Path(url).expanduser()
        if not percorso.is_file():
            raise k.ErroreKit(f"sorgente del vocabolario inesistente: {url}")
        grezzo, etag, stato = percorso.read_bytes(), None, "scaricato"

    if grezzo is not None:
        _valida_scaricato(grezzo)
        impronta = hashlib.sha256(grezzo).hexdigest()
        if impronta == info.get("sha256") and file_voc.is_file():
            stato = "invariato"
        info = {"url": url, "etag": etag, "scaricato_il": k.oggi(), "sha256": impronta}
        if not dry_run:
            cache.mkdir(parents=True, exist_ok=True)
            ignora = cache.parent / ".gitignore"
            if not ignora.exists():
                ignora.write_text("# Cache locale di kit/tools/metadati.py: non va in git.\n*\n",
                                  encoding="utf-8")
            if stato == "scaricato":
                temporaneo = file_voc.with_suffix(".tmp")
                temporaneo.write_bytes(grezzo)
                os.replace(temporaneo, file_voc)
            file_info.write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
        voc = Vocabolario(json.loads(grezzo.decode("utf-8")))
    else:
        voc = Vocabolario(json.loads(k.leggi(file_voc)))
    return {
        "file": str(file_voc.relative_to(radice)),
        "url": info.get("url", url),
        "stato": stato,
        "scaricato_il": info.get("scaricato_il"),
        "sha256": info.get("sha256"),
        "classi": len(voc.classi),
        "proprieta": len(voc.proprieta),
        "scritto": not dry_run and grezzo is not None,
        "avvisi": avvisi,
    }


def carica_vocabolario(radice: Path, locale: Path | None) -> Vocabolario:
    if locale:
        if not locale.is_file():
            raise k.ErroreKit(f"vocabolario inesistente: {locale}")
        return Vocabolario(json.loads(locale.read_text(encoding="utf-8")))
    file_voc = cartella_cache(radice, profilo()) / FILE_VOCABOLARIO
    if not file_voc.is_file():
        aggiorna_vocabolario(radice, None, False, False)
    return Vocabolario(json.loads(file_voc.read_text(encoding="utf-8")))


# --- YAML: il sottoinsieme che il tool scrive (e che rilegge) -----------------

class FormatoNonRiconosciuto(Exception):
    pass


CHIAVE_SEMPLICE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def _chiave_yaml(c: str) -> str:
    return c if CHIAVE_SEMPLICE.fullmatch(c) else json.dumps(c, ensure_ascii=False)


def _scalare_yaml(v) -> str:
    if v is None or isinstance(v, (str, bool, int, float)):
        return json.dumps(v, ensure_ascii=False)
    raise k.ErroreKit(f"valore non rappresentabile nel frontmatter: {v!r}")


def yaml_dump(d: dict, rientro: int = 0) -> list[str]:
    """Mappe a blocchi, liste di scalari in linea, stringhe sempre tra virgolette."""
    spazi, righe = " " * rientro, []
    for c, v in d.items():
        testa = f"{spazi}{_chiave_yaml(c)}:"
        if isinstance(v, dict):
            righe += [f"{testa} {{}}"] if not v else [testa, *yaml_dump(v, rientro + 2)]
        elif isinstance(v, list):
            if all(not isinstance(x, (dict, list)) for x in v):
                righe.append(f"{testa} [" + ", ".join(_scalare_yaml(x) for x in v) + "]")
                continue
            righe.append(testa)
            for x in v:
                if isinstance(x, dict) and x:
                    interne = yaml_dump(x, rientro + 4)
                    righe.append(f"{spazi}  - " + interne[0].lstrip())
                    righe += interne[1:]
                elif isinstance(x, list):
                    raise k.ErroreKit(f"liste annidate non ammesse nel frontmatter ({c})")
                else:
                    righe.append(f"{spazi}  - " + ("{}" if isinstance(x, dict) else _scalare_yaml(x)))
        else:
            righe.append(f"{testa} {_scalare_yaml(v)}")
    return righe


_VOCE = re.compile(r'("(?:[^"\\]|\\.)*"|[^\s"\'\[{#-][^:]*?|-[^\s:][^:]*?)[ \t]*:(?:[ \t]+|$)(.*)$')


def _scalare_letto(s: str):
    s = s.strip()
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        pass
    if s in {"~", ""}:
        return None
    if len(s) >= 2 and s[0] == s[-1] == "'":
        return s[1:-1].replace("''", "'")
    if s.startswith("[") and s.endswith("]"):
        return [e.strip().strip("\"'") for e in s[1:-1].split(",") if e.strip()]
    if s.startswith(("{", "|", ">", "&", "*", "!")):
        raise FormatoNonRiconosciuto(f"costrutto YAML non gestito: {s[:30]!r}")
    return s


def yaml_carica(testo: str) -> dict:
    """Legge il sottoinsieme di YAML scritto da `yaml_dump` (più scalari semplici)."""
    voci = []
    for riga in testo.split("\n"):
        if not riga.strip() or riga.lstrip().startswith("#"):
            continue
        if "\t" in riga[: len(riga) - len(riga.lstrip())]:
            raise FormatoNonRiconosciuto("tabulazioni nel rientro")
        voci.append([len(riga) - len(riga.lstrip(" ")), riga.strip()])

    def blocco(i: int, rientro: int):
        if voci[i][1] == "-" or voci[i][1].startswith("- "):
            return sequenza(i, rientro)
        return mappa(i, rientro)

    def valore_dopo(i: int, rientro: int, resto: str):
        if resto:
            return _scalare_letto(resto), i + 1
        if i + 1 < len(voci) and voci[i + 1][0] > rientro:
            return blocco(i + 1, voci[i + 1][0])
        if i + 1 < len(voci) and voci[i + 1][0] == rientro and voci[i + 1][1].startswith("-"):
            return sequenza(i + 1, rientro)
        return None, i + 1

    def mappa(i: int, rientro: int):
        d = {}
        while i < len(voci) and voci[i][0] == rientro and not voci[i][1].startswith("- "):
            m = _VOCE.match(voci[i][1])
            if not m:
                raise FormatoNonRiconosciuto(f"riga non riconosciuta: {voci[i][1]!r}")
            chiave = json.loads(m.group(1)) if m.group(1).startswith('"') else m.group(1).strip()
            valore, i = valore_dopo(i, rientro, m.group(2).strip())
            d[chiave] = valore
        if i < len(voci) and voci[i][0] > rientro:
            raise FormatoNonRiconosciuto(f"rientro inatteso: {voci[i][1]!r}")
        return d, i

    def sequenza(i: int, rientro: int):
        out = []
        while i < len(voci) and voci[i][0] == rientro and (voci[i][1] == "-" or voci[i][1].startswith("- ")):
            resto = voci[i][1][1:].lstrip()
            if not resto:
                if i + 1 < len(voci) and voci[i + 1][0] > rientro:
                    v, i = blocco(i + 1, voci[i + 1][0])
                else:
                    v, i = None, i + 1
            elif _VOCE.match(resto):
                voci[i] = [rientro + len(voci[i][1]) - len(resto), resto]
                v, i = mappa(i, voci[i][0])
            else:
                v, i = _scalare_letto(resto), i + 1
            out.append(v)
        return out, i

    if not voci:
        return {}
    radice, i = blocco(0, voci[0][0])
    if i != len(voci) or not isinstance(radice, dict):
        raise FormatoNonRiconosciuto("struttura del frontmatter non riconosciuta")
    return radice


def separa(testo: str) -> tuple[str | None, str]:
    """(frontmatter grezzo o None, corpo)."""
    testo = testo.lstrip("﻿")
    m = re.match(r"---[ \t]*\n(.*?\n)?---[ \t]*(?:\n|$)", testo, re.DOTALL)
    if not m:
        return None, testo
    return m.group(1) or "", testo[m.end():]


def titolo(corpo: str) -> str | None:
    recinto = False
    for riga in corpo.split("\n"):
        if re.match(r"^ {0,3}(```|~~~)", riga):
            recinto = not recinto
            continue
        if not recinto and (m := re.match(r"^ {0,3}#[ \t]+(.+?)[ \t#]*$", riga)):
            return m.group(1).strip()
    return None


# --- manuale e pagine -----------------------------------------------------------

def identita(manuale: Path) -> dict:
    testo = k.leggi(k.file_stato(manuale))
    if not testo:
        raise k.ErroreKit(f"{manuale}: manca _lavorazione/stato-manuale.md")
    fm = k.frontmatter(testo)
    return {
        "prodotto": k.valore(fm.get("prodotto")),
        "manuale": k.valore(fm.get("manuale")),
        "versione": k.valore(fm.get("versione")),
        "stato": k.valore(fm.get("stato")),
        "ruoli_utente": k.ruoli_utente(testo),
    }


def pagine_del_manuale(manuale: Path, prof: dict) -> list[Path]:
    trovate = []
    for cartella in prof["sezioni"]:
        if (manuale / cartella).is_dir():
            trovate += sorted((manuale / cartella).glob("*.md"))
    return trovate


def risolvi_pagina(manuale: Path, prof: dict, rif: str) -> Path:
    rif = rif.strip().strip("/")
    pagine = pagine_del_manuale(manuale, prof)
    for p in pagine:
        if p.relative_to(manuale).as_posix() == rif:
            return p
    omonime = [p for p in pagine if p.name == rif]
    if len(omonime) == 1:
        return omonime[0]
    elenco = ", ".join(p.relative_to(manuale).as_posix() for p in (omonime or pagine)) or "nessuna"
    raise k.ErroreKit(f"pagina {rif!r} non trovata nelle cartelle 01..05 (pagine: {elenco})")


def stato_metadati(grezzo: str | None) -> str:
    if grezzo is None:
        return "assenti"
    try:
        dati = yaml_carica(grezzo)
    except FormatoNonRiconosciuto:
        return "estranei"
    return "kit" if "metadati" in dati else ("assenti" if not dati else "estranei")


# --- composizione e validazione ---------------------------------------------------

def _lista_testi(v, campo: str, errori: list[str]) -> list[str]:
    if not isinstance(v, list) or not all(isinstance(x, str) and x.strip() for x in v):
        errori.append(f"{campo}: attesa una lista di stringhe non vuote")
        return []
    visti, out = set(), []
    for x in (" ".join(x.split()) for x in v):
        if x.casefold() not in visti:
            visti.add(x.casefold())
            out.append(x)
    return out


def componi(dati: dict, pagina: Path, manuale: Path, prof: dict, voc: Vocabolario) -> tuple[dict, list[str]]:
    """Frontmatter completo dai metadati scelti dalla procedura: errori → NonValidi."""
    errori, avvisi = [], []
    if not isinstance(dati, dict):
        raise NonValidi(["--dati: atteso un oggetto JSON"])
    estranee = sorted(set(dati) - CHIAVI_DATI)
    if estranee:
        errori.append(f"--dati: chiavi non previste {estranee} (ammesse: {sorted(CHIAVI_DATI)})")
    cartella = pagina.parent.name
    sez = prof["sezioni"][cartella]
    idt = identita(manuale)

    diataxis = dati.get("tipo_diataxis") or (sez["diataxis"][0] if len(sez["diataxis"]) == 1 else None)
    if diataxis is None:
        errori.append(f"tipo_diataxis: obbligatorio in {cartella} (uno fra {sez['diataxis']})")

    ruoli = []
    dichiarati = {r.casefold(): r for r in idt["ruoli_utente"]}
    for r in _lista_testi(dati.get("ruoli_utente", []), "ruoli_utente", errori):
        if r.casefold() in dichiarati:
            ruoli.append(dichiarati[r.casefold()])
        else:
            errori.append(f"ruoli_utente: {r!r} non è fra i ruoli dichiarati del manuale "
                          f"{idt['ruoli_utente']}")

    schema_in = dati.get("schema")
    if not isinstance(schema_in, dict):
        raise NonValidi(errori + ["schema: atteso un oggetto con almeno @type e description"])
    tipo = schema_in.get("@type")
    sostituite = sorted(c for c in schema_in if c in SCHEMA_FISSE)
    if sostituite:
        avvisi.append(f"schema: {sostituite} li scrive il tool; i valori forniti sono stati ignorati")
    nome = titolo(separa(k.leggi(pagina))[1])
    if not nome:
        errori.append("la pagina non ha un titolo «# …»: serve per schema.name")
    parole = _lista_testi(dati.get("parole_chiave", []), "parole_chiave", errori)
    livello = dati.get("livello")

    schema = {"@context": prof["fissi"]["contesto"], "@type": tipo, "name": nome}
    if isinstance(tipo, str) and tipo in voc.classi and voc.e_sottotipo(tipo, "Article"):
        schema["headline"] = nome
    for c, v in schema_in.items():
        if c not in SCHEMA_FISSE and c != "@type":
            schema[c] = v
    organizzazione = {"@type": "Organization", "name": prof["fissi"]["organizzazione"],
                      "url": prof["fissi"]["organizzazione_url"]}
    schema["inLanguage"] = prof["fissi"]["lingua"]
    if parole:
        schema["keywords"] = parole
    if ruoli:
        schema["audience"] = [{"@type": "Audience", "audienceType": r} for r in ruoli]
    if isinstance(tipo, str) and tipo in voc.classi and voc.e_sottotipo(tipo, "TechArticle") \
            and livello in prof["livelli"]:
        schema["proficiencyLevel"] = prof["livelli"][livello]
    schema["author"] = organizzazione
    schema["publisher"] = dict(organizzazione)
    schema["isPartOf"] = {"@type": "CreativeWork", "name": idt["manuale"], "version": idt["versione"],
                          "about": {"@type": "Thing", "name": idt["prodotto"]}}
    schema["version"] = idt["versione"]
    schema["dateModified"] = k.oggi()

    fm = {
        "metadati": prof["profilo"],
        "sezione": sez["nome"],
        "tipo_diataxis": diataxis,
        "livello": livello,
        "ruoli_utente": ruoli,
        "tecnologie": _lista_testi(dati.get("tecnologie", []), "tecnologie", errori),
        "parole_chiave": parole,
        "prodotto": {"nome": idt["prodotto"], "manuale": idt["manuale"], "versione": idt["versione"]},
        "argomenti_correlati": _lista_testi(dati.get("argomenti_correlati", []),
                                            "argomenti_correlati", errori),
        "schema": schema,
    }
    e, a = controlla(fm, pagina, manuale, prof, voc)
    # Tutti gli errori in una volta, senza ripetere i campi già segnalati sui dati.
    campi = {x.split(":", 1)[0] for x in errori}
    errori += [x for x in e if x.split(":", 1)[0] not in campi]
    if errori:
        raise NonValidi(errori)
    return fm, avvisi + a


def controlla(fm: dict, pagina: Path, manuale: Path, prof: dict, voc: Vocabolario) -> tuple[list[str], list[str]]:
    """Errori e avvisi dei metadati di una pagina, nella forma scritta dal tool."""
    errori, avvisi = [], []
    cartella = pagina.parent.name
    sez = prof["sezioni"].get(cartella)
    if sez is None:
        return [f"la pagina non è in una sezione 01..05 ({cartella})"], []
    idt = identita(manuale)

    if fm.get("metadati") != prof["profilo"]:
        errori.append(f"metadati: profilo {fm.get('metadati')!r}, atteso {prof['profilo']!r}")
    if fm.get("sezione") != sez["nome"]:
        errori.append(f"sezione: {fm.get('sezione')!r}, ma la pagina è in {cartella} ({sez['nome']!r})")
    if fm.get("tipo_diataxis") not in sez["diataxis"]:
        errori.append(f"tipo_diataxis: {fm.get('tipo_diataxis')!r} non ammesso in {cartella} "
                      f"(ammessi: {sez['diataxis']})")
    if fm.get("livello") not in prof["livelli"]:
        errori.append(f"livello: {fm.get('livello')!r} non ammesso (ammessi: {list(prof['livelli'])})")

    for campo in ("ruoli_utente", "tecnologie", "parole_chiave", "argomenti_correlati"):
        v = fm.get(campo)
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            errori.append(f"{campo}: attesa una lista di stringhe")
    ruoli = fm.get("ruoli_utente") if isinstance(fm.get("ruoli_utente"), list) else []
    fuori = [r for r in ruoli if r not in idt["ruoli_utente"]]
    if fuori:
        errori.append(f"ruoli_utente: {fuori} non dichiarati in stato-manuale.md {idt['ruoli_utente']}")
    if not ruoli:
        avvisi.append("ruoli_utente vuoto: nessun ruolo dichiarato del manuale è destinatario della pagina?")
    if not fm.get("parole_chiave"):
        avvisi.append("parole_chiave vuoto")

    atteso = {"nome": idt["prodotto"], "manuale": idt["manuale"], "versione": idt["versione"]}
    if fm.get("prodotto") != atteso:
        errori.append(f"prodotto: {fm.get('prodotto')!r} diverso dall'identità del manuale {atteso!r}")

    for rel in fm.get("argomenti_correlati") or []:
        if not isinstance(rel, str):
            continue
        dest = (manuale / rel)
        if not dest.is_file() or dest.parent.name not in prof["sezioni"]:
            errori.append(f"argomenti_correlati: {rel!r} non è una pagina del manuale (01..05)")
        elif dest.resolve() == pagina.resolve():
            errori.append(f"argomenti_correlati: {rel!r} è la pagina stessa")

    schema = fm.get("schema")
    if not isinstance(schema, dict):
        return errori + ["schema: blocco assente o non valido"], avvisi
    if schema.get("@context") != prof["fissi"]["contesto"]:
        errori.append(f"schema.@context: atteso {prof['fissi']['contesto']!r}")
    tipo = schema.get("@type")
    radice = prof["vocabolario"]["radice_tipi"]
    if not isinstance(tipo, str):
        errori.append("schema.@type: atteso un solo tipo (stringa)")
    elif tipo in voc.classi:
        if not voc.e_sottotipo(tipo, radice):
            # Le proprietà fisse sono di CreativeWork: gli errori a cascata non aiutano.
            return errori + [f"schema.@type: {tipo} non discende da {radice}: una pagina è un'opera; "
                             f"servizi e API vanno in `about` o `mainEntity`"], avvisi
        if tipo not in sez["tipi"]:
            avvisi.append(f"schema.@type: {tipo} non è fra i tipi consigliati per {cartella} {sez['tipi']}")
    nome = titolo(separa(k.leggi(pagina))[1])
    if schema.get("name") != nome:
        errori.append(f"schema.name: {schema.get('name')!r} diverso dal titolo della pagina {nome!r} "
                      f"(rigenerare i metadati)")
    if not isinstance(schema.get("description"), str) or not schema["description"].strip():
        errori.append("schema.description: obbligatoria")
    if schema.get("inLanguage") != prof["fissi"]["lingua"]:
        errori.append(f"schema.inLanguage: atteso {prof['fissi']['lingua']!r}")
    if schema.get("version") != idt["versione"]:
        errori.append(f"schema.version: atteso {idt['versione']!r}")
    if fm.get("parole_chiave") and schema.get("keywords") != fm.get("parole_chiave"):
        errori.append("schema.keywords: diverso da parole_chiave")
    pubblico = [a.get("audienceType") for a in schema.get("audience") or [] if isinstance(a, dict)]
    if pubblico != ruoli:
        errori.append("schema.audience: diverso da ruoli_utente")
    if isinstance(tipo, str) and tipo in voc.classi and voc.e_sottotipo(tipo, "TechArticle") \
            and schema.get("proficiencyLevel") != prof["livelli"].get(fm.get("livello")):
        errori.append("schema.proficiencyLevel: non corrisponde a livello")
    e, a = controlla_nodo(schema, "schema", voc)
    return errori + e, avvisi + a


def controlla_nodo(nodo: dict, dove: str, voc: Vocabolario) -> tuple[list[str], list[str]]:
    """Validazione di un nodo JSON-LD contro il vocabolario, ricorsiva."""
    errori, avvisi = [], []
    tipi = nodo.get("@type")
    tipi = tipi if isinstance(tipi, list) else [tipi]
    if not tipi or not all(isinstance(t, str) for t in tipi):
        return [f"{dove}: manca @type"], []
    validi = []
    for t in tipi:
        if t not in voc.classi:
            errori.append(f"{dove}.@type: {t!r} non esiste in schema.org")
            continue
        if voc.classi[t]["superato_da"]:
            errori.append(f"{dove}.@type: {t} è superato da {voc.classi[t]['superato_da']}")
        if voc.classi[t]["pending"]:
            avvisi.append(f"{dove}.@type: {t} è ancora in pending.schema.org")
        if t in voc.tipi_dato:
            errori.append(f"{dove}.@type: {t} è un tipo di dato, non un'entità")
        validi.append(t)
    if not validi:
        return errori, avvisi

    for prop, valore in nodo.items():
        if prop.startswith("@"):
            if prop not in {"@type", "@context", "@id"}:
                errori.append(f"{dove}.{prop}: parola chiave JSON-LD non ammessa")
            continue
        qui = f"{dove}.{prop}"
        if prop not in voc.proprieta:
            errori.append(f"{qui}: proprietà inesistente in schema.org")
            continue
        p = voc.proprieta[prop]
        if not voc.applicabile(prop, validi):
            errori.append(f"{qui}: non applicabile a {'/'.join(validi)} (domini: {p['domini']})")
            continue
        if p["superato_da"]:
            errori.append(f"{qui}: superata da {p['superato_da']}")
        if p["pending"]:
            avvisi.append(f"{qui}: proprietà ancora in pending.schema.org")
        for i, v in enumerate(valore if isinstance(valore, list) else [valore]):
            pos = f"{qui}[{i}]" if isinstance(valore, list) else qui
            if isinstance(v, dict):
                e, a = controlla_nodo(v, pos, voc)
                errori += e
                avvisi += a
                vt = v.get("@type")
                vt = vt if isinstance(vt, list) else [vt]
                if not e and p["range"] and not any(
                        isinstance(t, str) and voc.antenati(t) & set(p["range"]) for t in vt):
                    avvisi.append(f"{pos}: tipo {vt} fuori dai range attesi {p['range']}")
            elif isinstance(v, list):
                errori.append(f"{pos}: liste annidate non ammesse")
            elif v is None or (isinstance(v, str) and not v.strip()):
                errori.append(f"{pos}: valore vuoto")
            elif p["range"] and not set(p["range"]) & voc.tipi_dato:
                avvisi.append(f"{pos}: atteso un oggetto {p['range']}, trovato un valore semplice")
    return errori, avvisi


# --- operazioni ---------------------------------------------------------------------

def op_vocabolario(a) -> int:
    esito = aggiorna_vocabolario(a.radice, a.sorgente, a.aggiorna, a.dry_run)
    print(json.dumps(esito, ensure_ascii=False, indent=2))
    return 0


def op_pagine(a) -> int:
    prof = profilo()
    manuale = k.risolvi_manuale(a.radice, a.manuale)
    idt = identita(manuale)
    pagine, avvisi = [], []
    for p in pagine_del_manuale(manuale, prof):
        grezzo, corpo = separa(k.leggi(p))
        sez = prof["sezioni"][p.parent.name]
        rel = p.relative_to(manuale).as_posix()
        if not re.fullmatch(r"\d+\.\d+ - .+\.md", p.name):
            avvisi.append(f"{rel}: nome fuori convenzione <N>.<M> - <slug>.md")
        pagine.append({
            "pagina": rel,
            "titolo": titolo(corpo),
            "sezione": sez["nome"],
            "diataxis": sez["diataxis"],
            "tipi_consigliati": sez["tipi"],
            "metadati": stato_metadati(grezzo),
        })
    print(json.dumps({"manuale": str(manuale.relative_to(a.radice)), **idt,
                      "livelli": list(prof["livelli"]), "pagine": pagine, "avvisi": avvisi},
                     ensure_ascii=False, indent=2))
    return 0


def op_cerca(a) -> int:
    voc = carica_vocabolario(a.radice, a.vocabolario)
    radice = profilo()["vocabolario"]["radice_tipi"]
    termini = [t.casefold() for t in a.termine if t.strip()]
    risultati = []
    for nome, c in voc.classi.items():
        if c["superato_da"] or nome in voc.tipi_dato:
            continue
        if not a.tutti and not voc.e_sottotipo(nome, radice):
            continue
        etichetta = re.sub(r"(?<!^)(?=[A-Z])", " ", nome).casefold()
        commento = c["commento"].casefold()
        punti = 0
        for t in termini:
            if t in (nome.casefold(), etichetta):
                punti += 10
            elif t in etichetta or t in nome.casefold():
                punti += 4
            punti += min(commento.count(t), 3)
        if punti:
            risultati.append((punti, nome))
    risultati.sort(key=lambda x: (-x[0], x[1]))
    print(json.dumps([
        {"tipo": n, "punteggio": p, "padri": voc.classi[n]["padri"], "pending": voc.classi[n]["pending"],
         "commento": voc.classi[n]["commento"][:240]}
        for p, n in risultati[: a.limite]
    ], ensure_ascii=False, indent=2))
    return 0


def op_descrivi(a) -> int:
    voc = carica_vocabolario(a.radice, a.vocabolario)
    if a.tipo not in voc.classi:
        simili = sorted(c for c in voc.classi if a.tipo.casefold() in c.casefold())[:10]
        raise k.ErroreKit(f"tipo {a.tipo!r} inesistente in schema.org" + (f" (simili: {simili})" if simili else ""))
    c = voc.classi[a.tipo]
    proprieta = []
    for nome, origine in voc.proprieta_di(a.tipo):
        p = voc.proprieta[nome]
        if p["superato_da"]:
            continue
        proprieta.append({"nome": nome, "da": origine, "range": p["range"], "pending": p["pending"],
                          "commento": p["commento"][:200]})
    print(json.dumps({
        "tipo": a.tipo, "commento": c["commento"], "pending": c["pending"], "superato_da": c["superato_da"],
        "antenati": voc.antenati_ordinati(a.tipo)[1:], "sottotipi": voc.sottotipi(a.tipo),
        "proprieta": proprieta,
    }, ensure_ascii=False, indent=2))
    return 0


def _senza_data(fm: dict) -> dict:
    copia = json.loads(json.dumps(fm))
    if isinstance(copia.get("schema"), dict):
        copia["schema"].pop("dateModified", None)
    return copia


def op_scrivi(a) -> int:
    prof = profilo()
    manuale = k.risolvi_manuale(a.radice, a.manuale)
    pagina = risolvi_pagina(manuale, prof, a.pagina)
    file_dati = a.dati if a.dati.is_absolute() else (a.radice / a.dati)
    if not file_dati.is_file() and (manuale / a.dati).is_file():
        file_dati = manuale / a.dati
    try:
        dati = json.loads(file_dati.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise k.ErroreKit(f"file --dati inesistente: {a.dati}") from None
    except json.JSONDecodeError as e:
        raise NonValidi([f"--dati non è JSON valido: {e}"]) from None

    idt = identita(manuale)
    if idt["stato"] == "pubblicato-in-prod" and not a.conferma:
        raise ServeConferma("il manuale è pubblicato-in-prod: modificare le pagine pubblicate è una "
                            "decisione umana (--conferma), di norma si fa in una nuova versione")
    voc = carica_vocabolario(a.radice, a.vocabolario)
    fm, avvisi = componi(dati, pagina, manuale, prof, voc)

    grezzo, corpo = separa(k.leggi(pagina))
    estranee: dict = {}
    if grezzo is not None:
        try:
            esistente = yaml_carica(grezzo)
        except FormatoNonRiconosciuto as e:
            if not a.forza:
                raise ServeConferma(f"la pagina ha un frontmatter non riconosciuto ({e}): con --forza "
                                    "viene sostituito per intero") from None
            esistente = {}
            avvisi.append("frontmatter non riconosciuto sostituito per intero (--forza)")
        if "metadati" in esistente:
            if _senza_data({c: esistente.get(c) for c in CHIAVI}) == _senza_data(fm):
                raise NullaDaScrivere("metadati identici a quelli presenti (salvo la data)")
            if not a.forza:
                raise ServeConferma("la pagina ha già i metadati del kit: --forza per rigenerarli")
        else:
            conflitto = sorted(set(esistente) & set(CHIAVI))
            if conflitto and not a.forza:
                raise ServeConferma(f"il frontmatter esistente usa già le chiavi {conflitto}: --forza "
                                    "per sostituirle")
        estranee = {c: v for c, v in esistente.items() if c not in CHIAVI}
        if estranee:
            avvisi.append(f"chiavi esistenti mantenute: {sorted(estranee)}")

    testo_fm = "\n".join(yaml_dump({**fm, **estranee})) + "\n"
    if yaml_carica(testo_fm) != {**fm, **estranee}:
        raise k.ErroreKit("frontmatter non rileggibile: errore interno del serializzatore")
    if not a.dry_run:
        pagina.write_text(f"---\n{testo_fm}---\n" + (corpo if corpo.startswith("\n") else "\n" + corpo),
                          encoding="utf-8")
    print(json.dumps({"pagina": pagina.relative_to(manuale).as_posix(), "scritto": not a.dry_run,
                      "frontmatter": testo_fm, "avvisi": avvisi}, ensure_ascii=False, indent=2))
    return 0


def op_valida(a) -> int:
    prof = profilo()
    manuale = k.risolvi_manuale(a.radice, a.manuale)
    pagine = [risolvi_pagina(manuale, prof, a.pagina)] if a.pagina else pagine_del_manuale(manuale, prof)
    if not pagine:
        raise k.ErroreKit("nessuna pagina nelle cartelle 01..05 del manuale")
    voc = carica_vocabolario(a.radice, a.vocabolario)
    esiti, totale = [], 0
    for p in pagine:
        rel = p.relative_to(manuale).as_posix()
        grezzo, _ = separa(k.leggi(p))
        stato = stato_metadati(grezzo)
        if stato != "kit":
            esiti.append({"pagina": rel, "metadati": stato, "errori": [],
                          "avvisi": ["metadati del kit assenti"]})
            continue
        errori, avvisi = controlla(yaml_carica(grezzo), p, manuale, prof, voc)
        totale += len(errori)
        esiti.append({"pagina": rel, "metadati": stato, "errori": errori, "avvisi": avvisi})
    print(json.dumps({"manuale": str(manuale.relative_to(a.radice)), "errori": totale, "pagine": esiti},
                     ensure_ascii=False, indent=2))
    return NON_VALIDI if totale else 0


def main() -> int:
    comune = argparse.ArgumentParser(add_help=False)
    comune.add_argument("--radice", type=Path, default=Path.cwd(),
                        help="radice del repository dei manuali (predefinita: cartella corrente)")
    comune.add_argument("--vocabolario", type=Path, help="file JSON-LD di schema.org da usare al posto della cache")
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="op", required=True)

    p = sub.add_parser("vocabolario", parents=[comune], help="scarica o aggiorna il vocabolario schema.org")
    p.add_argument("--sorgente", help="URL o file da cui prendere il vocabolario (predefinito: dati/metadati.toml)")
    p.add_argument("--aggiorna", action="store_true", help="riscarica anche se l'ETag non è cambiato")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(fn=op_vocabolario)

    p = sub.add_parser("pagine", parents=[comune], help="pagine del manuale e stato dei metadati")
    p.add_argument("--manuale", required=True)
    p.set_defaults(fn=op_pagine)

    p = sub.add_parser("cerca", parents=[comune], help="tipi schema.org pertinenti a dei termini")
    p.add_argument("--termine", action="append", required=True)
    p.add_argument("--limite", type=int, default=10)
    p.add_argument("--tutti", action="store_true", help="anche i tipi che non discendono da CreativeWork")
    p.set_defaults(fn=op_cerca)

    p = sub.add_parser("descrivi", parents=[comune], help="proprietà applicabili a un tipo")
    p.add_argument("--tipo", required=True)
    p.set_defaults(fn=op_descrivi)

    p = sub.add_parser("scrivi", parents=[comune], help="scrive i metadati nel frontmatter di una pagina")
    p.add_argument("--manuale", required=True)
    p.add_argument("--pagina", required=True)
    p.add_argument("--dati", type=Path, required=True, help="JSON con i metadati scelti dalla procedura")
    p.add_argument("--forza", action="store_true", help="sostituisce metadati o frontmatter esistenti")
    p.add_argument("--conferma", action="store_true", help="ammette un manuale pubblicato-in-prod")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(fn=op_scrivi)

    p = sub.add_parser("valida", parents=[comune], help="valida i metadati delle pagine")
    p.add_argument("--manuale", required=True)
    p.add_argument("--pagina")
    p.set_defaults(fn=op_valida)

    a = parser.parse_args()
    a.radice = a.radice.resolve()
    try:
        return a.fn(a)
    except NonValidi as e:
        print(json.dumps({"errori": e.errori}, ensure_ascii=False, indent=2))
        return NON_VALIDI
    except NullaDaScrivere as e:
        print(f"nulla da scrivere: {e}", file=sys.stderr)
        return NULLA_DA_SCRIVERE
    except ServeConferma as e:
        print(f"serve conferma: {e}", file=sys.stderr)
        return SERVE_CONFERMA
    except VocabolarioAssente as e:
        print(f"errore: {e}", file=sys.stderr)
        return VOCABOLARIO_ASSENTE
    except k.ErroreKit as e:
        print(f"errore: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
