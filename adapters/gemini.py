"""Adapter Gemini CLI: configura `.gemini/settings.json` per leggere `AGENTS.md` e verificare aggiornamenti del kit."""

from __future__ import annotations

import json
from pathlib import Path

from . import aggiorna_hook_session_start, leggi_settings, valida_hooks_settings

HOOK_COMANDO = (
    'if [ -f "${GEMINI_PROJECT_DIR:-.}/kit/tools/verifica_kit.py" ]; then '
    'python3 "${GEMINI_PROJECT_DIR:-.}/kit/tools/verifica_kit.py" '
    '--radice "${GEMINI_PROJECT_DIR:-.}" --formato hook; '
    "else echo '{}'; fi"
)
HOOK_GEMINI = {
    "name": "pagopa-techdocs-kit-verifica-kit",
    "type": "command",
    "command": HOOK_COMANDO,
    "timeout": 10000,
    "description": "Verifica se il submodule kit/ è aggiornato e se i file generati sono allineati",
}


def verifica(radice: Path, forza: bool) -> None:
    del forza
    percorso = radice / ".gemini" / "settings.json"
    dati = leggi_settings(percorso)
    ctx = dati.get("context")
    if ctx is not None and not isinstance(ctx, dict):
        raise ValueError(f"{percorso}: `context` deve essere un oggetto JSON")
    valida_hooks_settings(percorso, dati)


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
    dati = leggi_settings(percorso)
    valida_hooks_settings(percorso, dati)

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
    dati = aggiorna_hook_session_start(dati, HOOK_GEMINI, matcher="startup")
    nuovo_testo = json.dumps(dati, ensure_ascii=False, indent=2) + "\n"

    if esisteva and originale == nuovo_testo:
        return [f"invariato  {percorso}"]
    if not dry_run:
        percorso.parent.mkdir(parents=True, exist_ok=True)
        percorso.write_text(nuovo_testo, encoding="utf-8")
    esito = "aggiornato" if esisteva else "creato    "
    return [f"{esito} {percorso}"]
