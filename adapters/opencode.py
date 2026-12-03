"""Adapter OpenCode: genera `.opencode/commands/<nome>.md` per gli slash command."""

from __future__ import annotations

import re
from pathlib import Path

MANIFESTO = ".kit-installate"
MARCATORE = "<!-- Generato da pagopa-techdocs-kit (adapter opencode): non modificare a mano. -->"
PROCEDURE_DIR = Path(__file__).resolve().parent.parent / "procedure"

# Procedure di analisi/verifica eseguibili in una sessione separata (D11g).
SUBAGENT_PROCEDURE = frozenset({"valuta-conformita"})


def _frontmatter(skill_md: Path) -> dict[str, str]:
    testo = skill_md.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", testo, re.DOTALL)
    if not m:
        return {}
    dati: dict[str, str] = {}
    for riga in m.group(1).splitlines():
        km = re.match(r"([a-z-]+):[ \t]*(.*)$", riga)
        if km:
            dati[km.group(1)] = km.group(2).strip().strip("\"'")
    return dati


def _short_description(desc: str) -> str:
    prima_frase = re.split(r"(?<=[.!?])\s+", desc.strip(), maxsplit=1)[0]
    if len(prima_frase) <= 160:
        return prima_frase
    return prima_frase[:157].rstrip() + "..."


def _yaml_str(valore: str) -> str:
    return '"' + valore.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _render(nome: str, desc: str) -> str:
    short = _short_description(desc or nome)
    righe_fm = [
        "---",
        f"description: {_yaml_str(short)}",
    ]
    if nome in SUBAGENT_PROCEDURE:
        righe_fm.append("subagent: true")
    righe_fm.append("---")
    corpo = (
        f"{MARCATORE}\n\n"
        f"L'utente ha invocato esplicitamente la procedura `{nome}`.\n"
        f"Carica la skill `{nome}` (`.agents/skills/{nome}/SKILL.md`) tramite il tool `skill` "
        "ed eseguine le istruzioni, verificando tutte le altre precondizioni e rispettando `AGENTS.md`.\n"
    )
    return "\n".join(righe_fm) + "\n\n" + corpo


def verifica(radice: Path, forza: bool) -> None:
    if forza:
        return
    commands = radice / ".opencode" / "commands"
    if not commands.is_dir():
        return
    nomi_kit = {p.parent.name for p in PROCEDURE_DIR.glob("*/SKILL.md")}
    for nome in sorted(nomi_kit):
        dest = commands / f"{nome}.md"
        if dest.exists() and MARCATORE not in dest.read_text(encoding="utf-8"):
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
    del contratto, marcatore, copia_fn
    esiti: list[str] = []
    commands = radice / ".opencode" / "commands"
    manifesto = commands / MANIFESTO
    precedenti = (
        set(manifesto.read_text(encoding="utf-8").split()) if manifesto.exists() else set()
    )

    for proc in procedure:
        fm = _frontmatter(proc / "SKILL.md")
        contenuto = _render(proc.name, fm.get("description", ""))
        dest = commands / f"{proc.name}.md"
        esisteva = dest.exists()
        if esisteva and dest.read_text(encoding="utf-8") == contenuto:
            esiti.append(f"invariato  {dest}")
            continue
        if not dry_run:
            commands.mkdir(parents=True, exist_ok=True)
            dest.write_text(contenuto, encoding="utf-8")
        esiti.append(f"{'aggiornato' if esisteva else 'creato    '} {dest}")

    for nome in sorted(precedenti - {p.name for p in procedure}):
        vecchio = commands / f"{nome}.md"
        if vecchio.is_file():
            if not dry_run:
                vecchio.unlink()
            esiti.append(f"rimosso    {vecchio}")

    contenuto_man = "".join(f"{p.name}\n" for p in procedure)
    esisteva_man = manifesto.exists()
    if not (esisteva_man and manifesto.read_text(encoding="utf-8") == contenuto_man):
        if not dry_run:
            commands.mkdir(parents=True, exist_ok=True)
            manifesto.write_text(contenuto_man, encoding="utf-8")
        esiti.append(f"{'aggiornato' if esisteva_man else 'creato    '} {manifesto}")
    return esiti
