"""Adapter per le harness AI usati da `tools/installa.py`."""

from __future__ import annotations

import json
from pathlib import Path

HOOK_MARCATORE = "kit/tools/verifica_kit.py"


def leggi_settings(percorso: Path) -> dict:
    if not percorso.exists():
        return {}
    try:
        dati = json.loads(percorso.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ValueError(f"{percorso} non è JSON valido: {e}") from None
    if not isinstance(dati, dict):
        raise ValueError(f"{percorso} deve contenere un oggetto JSON alla radice")
    return dati


def valida_hooks_settings(percorso: Path, dati: dict) -> None:
    hooks = dati.get("hooks")
    if hooks is None:
        return
    if not isinstance(hooks, dict):
        raise ValueError(f"{percorso}: `hooks` deve essere un oggetto JSON")
    session_start = hooks.get("SessionStart")
    if session_start is not None and not isinstance(session_start, list):
        raise ValueError(f"{percorso}: `hooks.SessionStart` deve essere una lista JSON")


def aggiorna_hook_session_start(
    dati: dict,
    hook: dict,
    matcher: str = "startup",
) -> dict:
    nuovo = dict(dati)
    hooks = dict(nuovo.get("hooks") or {})
    session_start = [
        dict(g) if isinstance(g, dict) else g
        for g in (hooks.get("SessionStart") or [])
    ]
    trovato = False
    for gruppo in session_start:
        if not isinstance(gruppo, dict) or not isinstance(gruppo.get("hooks"), list):
            continue
        voci = list(gruppo["hooks"])
        for i, h in enumerate(voci):
            if not isinstance(h, dict):
                continue
            stesso_cmd = HOOK_MARCATORE in str(h.get("command", ""))
            stesso_nome = bool(hook.get("name")) and h.get("name") == hook.get("name")
            if stesso_cmd or stesso_nome:
                voci[i] = dict(hook)
                gruppo["hooks"] = voci
                gruppo["matcher"] = matcher
                trovato = True
                break
        if trovato:
            break
    if not trovato:
        session_start.append({"matcher": matcher, "hooks": [dict(hook)]})
    hooks["SessionStart"] = session_start
    nuovo["hooks"] = hooks
    return nuovo


from . import claude, codex, copilot, gemini, opencode  # noqa: E402

ADAPTER_PREDEFINITI = ("claude", "gemini")
ADAPTER_DISPONIBILI = ("claude", "gemini", "copilot", "codex", "opencode")

_MODULI = {
    "claude": claude,
    "gemini": gemini,
    "copilot": copilot,
    "codex": codex,
    "opencode": opencode,
}


def risolvi_adapter(voci: list[str] | None) -> list[str]:
    """Risolve i valori di `--adapter` in un elenco ordinato e validato."""
    if not voci:
        return list(ADAPTER_PREDEFINITI)
    scelti: list[str] = []
    for voce in voci:
        for token in voce.split(","):
            nome = token.strip().lower()
            if not nome:
                continue
            if nome in {"none", "nessuno", "base"}:
                if len(voci) > 1 or "," in voce:
                    raise ValueError(f"--adapter {nome!r} non può essere combinato con altri adapter")
                return []
            if nome == "all":
                for d in ADAPTER_DISPONIBILI:
                    if d not in scelti:
                        scelti.append(d)
                continue
            if nome not in _MODULI:
                ammessi = ", ".join((*ADAPTER_DISPONIBILI, "all", "none"))
                raise ValueError(f"adapter sconosciuto: {nome!r} (ammessi: {ammessi})")
            if nome not in scelti:
                scelti.append(nome)
    return scelti


def verifica(adapter: list[str], radice: Path, forza: bool) -> None:
    for nome in adapter:
        mod = _MODULI[nome]
        if hasattr(mod, "verifica"):
            mod.verifica(radice, forza)


def applica(
    adapter: list[str],
    radice: Path,
    procedure: list[Path],
    contratto: Path,
    marcatore: str,
    dry_run: bool,
    copia_fn,
) -> list[str]:
    esiti: list[str] = []
    for nome in adapter:
        esiti.extend(
            _MODULI[nome].applica(
                radice=radice,
                procedure=procedure,
                contratto=contratto,
                marcatore=marcatore,
                dry_run=dry_run,
                copia_fn=copia_fn,
            )
        )
    return esiti
