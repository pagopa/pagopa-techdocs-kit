"""Adapter Gemini CLI: configura `.gemini/settings.json` per leggere `AGENTS.md`."""

from __future__ import annotations

import json
from pathlib import Path


def _leggi_settings(percorso: Path) -> dict:
    if not percorso.exists():
        return {}
    try:
        dati = json.loads(percorso.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ValueError(f"{percorso} non è JSON valido: {e}") from None
    if not isinstance(dati, dict):
        raise ValueError(f"{percorso} deve contenere un oggetto JSON alla radice")
    return dati


def verifica(radice: Path, forza: bool) -> None:
    del forza
    percorso = radice / ".gemini" / "settings.json"
    dati = _leggi_settings(percorso)
    ctx = dati.get("context")
    if ctx is not None and not isinstance(ctx, dict):
        raise ValueError(f"{percorso}: `context` deve essere un oggetto JSON")


def applica(
    radice: Path,
    procedure: list[Path],
    contratto: Path,
    marcatore: str,
    dry_run: bool,
    copia_fn,
) -> list[str]:
    del procedure, contratto, marcatore, copia_fn
    percorso = radice / ".gemini" / "settings.json"
    esisteva = percorso.exists()
    originale = percorso.read_text(encoding="utf-8") if esisteva else ""
    dati = _leggi_settings(percorso)

    ctx = dict(dati.get("context") or {})
    file_name = ctx.get("fileName")
    if file_name is None:
        nuovi_file = ["AGENTS.md"]
    elif isinstance(file_name, str):
        nuovi_file = [file_name] if file_name == "AGENTS.md" else [file_name, "AGENTS.md"]
    elif isinstance(file_name, list):
        nuovi_file = list(file_name)
        if "AGENTS.md" not in nuovi_file:
            nuovi_file.append("AGENTS.md")
    else:
        raise ValueError(f"{percorso}: `context.fileName` deve essere stringa o lista")

    ctx["fileName"] = nuovi_file
    dati["context"] = ctx
    nuovo_testo = json.dumps(dati, ensure_ascii=False, indent=2) + "\n"

    if esisteva and originale == nuovo_testo:
        return [f"invariato  {percorso}"]
    if not dry_run:
        percorso.parent.mkdir(parents=True, exist_ok=True)
        percorso.write_text(nuovo_testo, encoding="utf-8")
    esito = "aggiornato" if esisteva else "creato    "
    return [f"{esito} {percorso}"]
