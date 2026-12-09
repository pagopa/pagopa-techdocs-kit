"""Adapter Claude Code: pubblica `.claude/skills/` e configura `.claude/settings.json`."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from . import aggiorna_hook_session_start, leggi_settings, valida_hooks_settings

MANIFESTO = ".kit-installate"
HOOK_COMANDO = (
    'if [ -f "${CLAUDE_PROJECT_DIR:-.}/kit/tools/verifica_kit.py" ]; then '
    'python3 "${CLAUDE_PROJECT_DIR:-.}/kit/tools/verifica_kit.py" '
    '--radice "${CLAUDE_PROJECT_DIR:-.}" --formato hook; '
    "else echo '{}'; fi"
)
HOOK_CLAUDE = {
    "type": "command",
    "command": HOOK_COMANDO,
    "timeout": 10,
}


def _file_di(cartella: Path) -> list[Path]:
    return sorted(f for f in cartella.rglob("*") if f.is_file())


def verifica(radice: Path, forza: bool) -> None:
    del forza
    percorso = radice / ".claude" / "settings.json"
    dati = leggi_settings(percorso)
    valida_hooks_settings(percorso, dati)


def _applica_settings(radice: Path, dry_run: bool, esiti: list[str]) -> None:
    percorso = radice / ".claude" / "settings.json"
    esisteva = percorso.exists()
    originale = percorso.read_text(encoding="utf-8") if esisteva else ""
    dati = leggi_settings(percorso)
    valida_hooks_settings(percorso, dati)
    nuovo = aggiorna_hook_session_start(dati, HOOK_CLAUDE, matcher="startup")
    nuovo_testo = json.dumps(nuovo, ensure_ascii=False, indent=2) + "\n"
    if esisteva and originale == nuovo_testo:
        esiti.append(f"invariato  {percorso}")
        return
    if not dry_run:
        percorso.parent.mkdir(parents=True, exist_ok=True)
        percorso.write_text(nuovo_testo, encoding="utf-8")
    esito = "aggiornato" if esisteva else "creato    "
    esiti.append(f"{esito} {percorso}")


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

    _applica_settings(radice, dry_run, esiti)
    return esiti
