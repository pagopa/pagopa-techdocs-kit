#!/usr/bin/env python3
"""Installa il kit in un repository dei manuali.

Il kit vive nel repository dei manuali come submodule in `kit/` (D7). Questo
script genera, alla radice di quel repository, i file che le harness leggono:

- `AGENTS.md`        copia di `kit/contratto/AGENTS.md`;
- `.agents/skills/`  una cartella per ogni procedura di `kit/procedure/`.

Le procedure installate sono elencate in `.agents/skills/.kit-installate`: a
ogni esecuzione quelle non più presenti nel kit vengono rimosse, mentre le
skill che il kit non ha installato non vengono mai toccate.

Uso (dalla radice del repository dei manuali):

    python3 kit/tools/installa.py
    python3 kit/tools/installa.py --radice /percorso/repo-manuali --dry-run

Esito: una riga per file (`creato`, `aggiornato`, `invariato`, `rimosso`),
codice di uscita 0 se riuscito, 1 se una verifica blocca l'installazione.
"""

from __future__ import annotations

import argparse
import filecmp
import re
import shutil
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
CONTRATTO = KIT / "contratto" / "AGENTS.md"
PROCEDURE = KIT / "procedure"

# Riga presente in ogni AGENTS.md generato: distingue un file del kit, che si
# può riscrivere, da uno scritto a mano, che non si tocca senza --forza.
MARCATORE = "`kit/contratto/AGENTS.md`"
MANIFESTO = ".kit-installate"
# Agent Skills: a-z, 0-9 e trattini singoli, non in testa né in coda.
NOME_VALIDO = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


class Blocco(Exception):
    """Verifica non superata: l'installazione non procede."""


def procedure_del_kit() -> list[Path]:
    return sorted(p.parent for p in PROCEDURE.glob("*/SKILL.md"))


def file_di(cartella: Path) -> list[Path]:
    return sorted(f for f in cartella.rglob("*") if f.is_file())


def verifica(radice: Path, forza: bool) -> None:
    if not radice.is_dir():
        raise Blocco(f"la radice {radice} non esiste")
    kit_atteso = (radice / "kit").resolve()
    if kit_atteso != KIT:
        raise Blocco(
            f"il kit deve trovarsi in {radice / 'kit'} (D7): il contratto cita "
            f"i percorsi `kit/…`. Kit in uso: {KIT}"
        )
    agents = radice / "AGENTS.md"
    if agents.exists() and not forza and MARCATORE not in agents.read_text(encoding="utf-8"):
        raise Blocco(
            f"{agents} esiste e non è stato generato dal kit: non lo sovrascrivo. "
            "Rimuovilo o rilancia con --forza."
        )
    for proc in procedure_del_kit():
        if not NOME_VALIDO.fullmatch(proc.name):
            raise Blocco(f"nome di procedura non conforme ad Agent Skills: {proc.name}")


def copia(sorgente: Path, destinazione: Path, dry_run: bool, esiti: list[str]) -> None:
    if destinazione.exists() and filecmp.cmp(sorgente, destinazione, shallow=False):
        esiti.append(f"invariato  {destinazione}")
        return
    esito = "aggiornato" if destinazione.exists() else "creato    "
    if not dry_run:
        destinazione.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(sorgente, destinazione)
    esiti.append(f"{esito} {destinazione}")


def installa(radice: Path, dry_run: bool, forza: bool) -> list[str]:
    verifica(radice, forza)
    esiti: list[str] = []
    copia(CONTRATTO, radice / "AGENTS.md", dry_run, esiti)

    skills = radice / ".agents" / "skills"
    manifesto = skills / MANIFESTO
    precedenti = (
        set(manifesto.read_text(encoding="utf-8").split()) if manifesto.exists() else set()
    )
    attuali = procedure_del_kit()

    for proc in attuali:
        dest = skills / proc.name
        for f in file_di(proc):
            copia(f, dest / f.relative_to(proc), dry_run, esiti)
        # File rimasti da un'installazione precedente della stessa procedura.
        if dest.is_dir():
            attesi = {dest / f.relative_to(proc) for f in file_di(proc)}
            for f in file_di(dest):
                if f not in attesi:
                    if not dry_run:
                        f.unlink()
                    esiti.append(f"rimosso    {f}")

    for nome in sorted(precedenti - {p.name for p in attuali}):
        vecchia = skills / nome
        if vecchia.is_dir():
            if not dry_run:
                shutil.rmtree(vecchia)
            esiti.append(f"rimosso    {vecchia}")

    contenuto = "".join(f"{p.name}\n" for p in attuali)
    esisteva = manifesto.exists()
    if not (esisteva and manifesto.read_text(encoding="utf-8") == contenuto):
        if not dry_run:
            skills.mkdir(parents=True, exist_ok=True)
            manifesto.write_text(contenuto, encoding="utf-8")
        esiti.append(f"{'aggiornato' if esisteva else 'creato    '} {manifesto}")
    return esiti


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--radice", type=Path, default=Path.cwd(),
                        help="radice del repository dei manuali (predefinita: cartella corrente)")
    parser.add_argument("--dry-run", action="store_true",
                        help="mostra cosa farebbe, senza scrivere nulla")
    parser.add_argument("--forza", action="store_true",
                        help="sovrascrive un AGENTS.md non generato dal kit")
    args = parser.parse_args()

    radice = args.radice.resolve()
    try:
        esiti = installa(radice, args.dry_run, args.forza)
    except Blocco as e:
        print(f"bloccato: {e}", file=sys.stderr)
        return 1
    prefisso = "[dry-run] " if args.dry_run else ""
    for riga in esiti:
        print(prefisso + riga.replace(f"{radice}/", ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
