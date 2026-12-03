"""Adapter GitHub Copilot IDE: genera `.github/copilot-instructions.md`."""

from __future__ import annotations

from pathlib import Path

MARCATORE_KIT = "`kit/contratto/AGENTS.md`"


def verifica(radice: Path, forza: bool) -> None:
    dest = radice / ".github" / "copilot-instructions.md"
    if dest.exists() and not forza and MARCATORE_KIT not in dest.read_text(encoding="utf-8"):
        raise ValueError(
            f"{dest} esiste e non è stato generato dal kit: non lo sovrascrivo. "
            "Rimuovilo o rilancia con --forza."
        )


def applica(
    radice: Path,
    procedure: list[Path],
    contratto: Path,
    marcatore: str,
    dry_run: bool,
    copia_fn,
) -> list[str]:
    del procedure, marcatore
    esiti: list[str] = []
    copia_fn(contratto, radice / ".github" / "copilot-instructions.md", dry_run, esiti)
    return esiti
