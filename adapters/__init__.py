"""Adapter per le harness AI usati da `tools/installa.py`."""

from __future__ import annotations

from pathlib import Path

from . import claude, codex, copilot, gemini, opencode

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
