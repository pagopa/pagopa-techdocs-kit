#!/usr/bin/env python3
"""Estrae da un `.docx` di revisione commenti, modifiche tracciate e differenze.

Legge direttamente l'XML del documento (un `.docx` è uno zip), senza programmi
esterni. Restituisce in JSON:

- `commenti`        autore, data, testo del commento e testo commentato;
- `modifiche`       inserimenti e cancellazioni tracciati ancora pendenti, con
                    autore, data e paragrafo di contesto;
- `diff_da_base`    differenze rispetto al drop precedente della stessa serie
                    (`<data>-<serie>.docx`): sono le modifiche **già fuse** nel
                    documento (suggerimenti accettati, modifiche dirette), che non
                    lasciano markup e il cui autore è perso. Si confronta il testo
                    della base, con le sue modifiche accettate, con il testo
                    attuale **senza** le modifiche ancora pendenti: così le
                    pendenti non compaiono due volte.

Il canale di verità per **chi** ha scritto cosa sono `commenti` e `modifiche`:
autore e data vengono dal documento, non da una conversione.

Uso (dalla radice del repository dei manuali):

    python3 kit/tools/estrai_docx.py --manuale P --file 2026-08-10-revisione-sme.docx
    python3 kit/tools/estrai_docx.py --manuale P --file F.docx --base G.docx

Senza --file elenca i drop presenti in `_sorgenti/revisioni/`.
Esito: 0 fatto; 1 errore.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import kitlib as k

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
DROP = re.compile(r"(\d{4}-\d{2}-\d{2})-(.+)\.docx")


def leggi_xml(docx: Path, nome: str) -> ET.Element | None:
    try:
        with zipfile.ZipFile(docx) as z:
            if nome not in z.namelist():
                return None
            return ET.fromstring(z.read(nome))
    except zipfile.BadZipFile:
        raise k.ErroreKit(f"{docx.name} non è un .docx valido") from None


def testo_di(elem: ET.Element) -> str:
    return "".join(t.text or "" for t in elem.iter() if t.tag in (f"{W}t", f"{W}delText"))


class Lettore:
    """Percorre il corpo del documento in ordine e raccoglie ciò che serve."""

    def __init__(self, radice: ET.Element):
        self.paragrafi_accettati: list[str] = []
        self.paragrafi_rifiutati: list[str] = []
        self.modifiche: list[dict] = []
        self.ancore: dict[str, list[str]] = {}
        self._aperti: set[str] = set()
        corpo = radice.find(f"{W}body")
        for p in corpo.iter(f"{W}p") if corpo is not None else []:
            self._paragrafo(p)

    def _paragrafo(self, p: ET.Element) -> None:
        accettato, rifiutato, modifiche = [], [], []

        def visita(e: ET.Element, in_ins: bool, in_del: bool) -> None:
            if e.tag == f"{W}commentRangeStart":
                self._aperti.add(e.get(f"{W}id"))
            elif e.tag == f"{W}commentRangeEnd":
                self._aperti.discard(e.get(f"{W}id"))
            elif e.tag in (f"{W}t", f"{W}delText"):
                testo = e.text or ""
                if not in_del:
                    accettato.append(testo)
                if not in_ins:
                    rifiutato.append(testo)
                for cid in self._aperti:
                    self.ancore.setdefault(cid, []).append(testo)
            elif e.tag == f"{W}tab":
                accettato.append("\t")
                rifiutato.append("\t")
            if e.tag in (f"{W}ins", f"{W}del"):
                modifiche.append({
                    "tipo": "inserimento" if e.tag == f"{W}ins" else "cancellazione",
                    "autore": e.get(f"{W}author", "n/d"),
                    "data": e.get(f"{W}date", ""),
                    "testo": testo_di(e),
                })
            for figlio in e:
                if figlio.tag == f"{W}p":
                    continue                     # paragrafi annidati: visitati a parte
                visita(figlio, in_ins or e.tag == f"{W}ins", in_del or e.tag == f"{W}del")

        visita(p, False, False)
        acc = "".join(accettato).strip()
        rif = "".join(rifiutato).strip()
        self.paragrafi_accettati.append(acc)
        self.paragrafi_rifiutati.append(rif)
        for m in modifiche:
            if m["testo"].strip():
                m["paragrafo"] = (acc or rif)[:160]
                self.modifiche.append(m)


def commenti(docx: Path, ancore: dict[str, list[str]]) -> list[dict]:
    radice = leggi_xml(docx, "word/comments.xml")
    if radice is None:
        return []
    out = []
    for c in radice.iter(f"{W}comment"):
        cid = c.get(f"{W}id")
        out.append({
            "id": cid,
            "autore": c.get(f"{W}author", "n/d"),
            "data": c.get(f"{W}date", ""),
            "testo": "\n".join(testo_di(p) for p in c.iter(f"{W}p")).strip(),
            "testo_commentato": "".join(ancore.get(cid, [])).strip()[:300],
        })
    return out


def base_della_serie(drop: Path) -> Path | None:
    m = DROP.fullmatch(drop.name)
    if not m:
        return None
    precedenti = sorted(
        p for p in drop.parent.glob(f"*-{m.group(2)}.docx")
        if DROP.fullmatch(p.name) and DROP.fullmatch(p.name).group(2) == m.group(2)
        and p.name < drop.name
    )
    return precedenti[-1] if precedenti else None


def differenze(base: list[str], attuale: list[str]) -> list[dict]:
    blocchi = []
    sm = difflib.SequenceMatcher(a=base, b=attuale, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        prima = "\n".join(x for x in base[i1:i2] if x)
        dopo = "\n".join(x for x in attuale[j1:j2] if x)
        if prima or dopo:
            blocchi.append({"prima": prima, "dopo": dopo, "autore": "n/d"})
    return blocchi


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--radice", type=Path, default=Path.cwd())
    parser.add_argument("--manuale", required=True, help="<prodotto>/<manuale>/<versione>")
    parser.add_argument("--file", help="nome del drop in _sorgenti/revisioni/")
    parser.add_argument("--base", help="drop di confronto (predefinito: il precedente della stessa serie)")
    a = parser.parse_args()
    try:
        manuale = k.risolvi_manuale(a.radice.resolve(), a.manuale)
        cartella = manuale / "_sorgenti" / "revisioni"
        drop = sorted(p.name for p in cartella.glob("*.docx")) if cartella.is_dir() else []
        if not a.file:
            print(json.dumps({"drop": drop}, ensure_ascii=False, indent=2))
            return 0
        docx = cartella / a.file
        if not docx.is_file():
            raise k.ErroreKit(f"{a.file} non è in _sorgenti/revisioni/ (presenti: {', '.join(drop) or 'nessuno'})")
        documento = leggi_xml(docx, "word/document.xml")
        if documento is None:
            raise k.ErroreKit(f"{a.file}: manca word/document.xml")
        attuale = Lettore(documento)
        esito = {
            "file": a.file,
            "serie": DROP.fullmatch(a.file).group(2) if DROP.fullmatch(a.file) else None,
            "commenti": commenti(docx, attuale.ancore),
            "modifiche": attuale.modifiche,
            "avvisi": [],
        }
        if not esito["serie"]:
            esito["avvisi"].append("nome fuori convenzione <data>-<serie>.docx: nessun confronto automatico")
        base = cartella / a.base if a.base else base_della_serie(docx)
        if base is not None and base.is_file():
            precedente = Lettore(leggi_xml(base, "word/document.xml"))
            esito["base"] = base.name
            esito["diff_da_base"] = differenze(precedente.paragrafi_accettati, attuale.paragrafi_rifiutati)
        else:
            esito["base"] = None
            esito["diff_da_base"] = []
            esito["avvisi"].append(
                "nessun drop precedente della stessa serie: estraibili solo commenti e "
                "modifiche pendenti; le modifiche già accettate non sono ricostruibili"
            )
    except k.ErroreKit as e:
        print(f"errore: {e}", file=sys.stderr)
        return 1
    print(json.dumps(esito, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
