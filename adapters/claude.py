"""Adapter Claude Code: pubblica le procedure in `.claude/skills/`."""

from __future__ import annotations

import shutil
from pathlib import Path

MANIFESTO = ".kit-installate"


def _file_di(cartella: Path) -> list[Path]:
    return sorted(f for f in cartella.rglob("*") if f.is_file())


def applica(
    radice: Path,
    procedure: list[Path],
    contratto: Path,
    marcatore: str,
    dry_run: bool,
    copia_fn,
) -> list[str]:
    del contratto, marcatore
    esiti: list[str] = []
    skills = radice / ".claude" / "skills"
    manifesto = skills / MANIFESTO
    precedenti = (
        set(manifesto.read_text(encoding="utf-8").split()) if manifesto.exists() else set()
    )

    for proc in procedure:
        dest = skills / proc.name
        sorgenti = _file_di(proc)
        for f in sorgenti:
            copia_fn(f, dest / f.relative_to(proc), dry_run, esiti)
        if dest.is_dir():
            attesi = {dest / f.relative_to(proc) for f in sorgenti}
            for f in _file_di(dest):
                if f not in attesi:
                    if not dry_run:
                        f.unlink()
                    esiti.append(f"rimosso    {f}")

    for nome in sorted(precedenti - {p.name for p in procedure}):
        vecchia = skills / nome
        if vecchia.is_dir():
            if not dry_run:
                shutil.rmtree(vecchia)
            esiti.append(f"rimosso    {vecchia}")

    contenuto = "".join(f"{p.name}\n" for p in procedure)
    esisteva = manifesto.exists()
    if not (esisteva and manifesto.read_text(encoding="utf-8") == contenuto):
        if not dry_run:
            skills.mkdir(parents=True, exist_ok=True)
            manifesto.write_text(contenuto, encoding="utf-8")
        esiti.append(f"{'aggiornato' if esisteva else 'creato    '} {manifesto}")
    return esiti
