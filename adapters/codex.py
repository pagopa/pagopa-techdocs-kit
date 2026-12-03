"""Adapter Codex: genera `agents/openai.yaml` per ciascuna skill in `.agents/skills/`."""

from __future__ import annotations

import re
from pathlib import Path

MARCATORE = "# Generato da pagopa-techdocs-kit (adapter codex): non modificare a mano."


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


def _display_name(slug: str) -> str:
    return " ".join(p.capitalize() for p in slug.split("-"))


def _short_description(desc: str) -> str:
    prima_frase = re.split(r"(?<=[.!?])\s+", desc.strip(), maxsplit=1)[0]
    if len(prima_frase) <= 140:
        return prima_frase
    return prima_frase[:137].rstrip() + "..."


def _yaml_str(valore: str) -> str:
    return '"' + valore.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _render(slug: str, desc: str) -> str:
    display = _display_name(slug)
    short = _short_description(desc or display)
    return (
        f"{MARCATORE}\n"
        "interface:\n"
        f"  display_name: {_yaml_str(display)}\n"
        f"  short_description: {_yaml_str(short)}\n"
        "policy:\n"
        "  allow_implicit_invocation: true\n"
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
    skills = radice / ".agents" / "skills"
    for proc in procedure:
        fm = _frontmatter(proc / "SKILL.md")
        contenuto = _render(fm.get("name", proc.name), fm.get("description", ""))
        dest = skills / proc.name / "agents" / "openai.yaml"
        esisteva = dest.exists()
        if esisteva and dest.read_text(encoding="utf-8") == contenuto:
            esiti.append(f"invariato  {dest}")
            continue
        if not dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(contenuto, encoding="utf-8")
        esiti.append(f"{'aggiornato' if esisteva else 'creato    '} {dest}")
    return esiti
