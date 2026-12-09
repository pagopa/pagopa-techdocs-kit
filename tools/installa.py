#!/usr/bin/env python3
"""Installa il kit in un repository dei manuali.

Il kit vive nel repository dei manuali come submodule in `kit/` (D7). Questo
script genera, alla radice di quel repository, i file che le harness leggono:

- `AGENTS.md`        copia di `kit/contratto/AGENTS.md`;
- `.agents/skills/`  una cartella per ogni procedura di `kit/procedure/`;
- adapter harness    predefiniti: `claude` (`.claude/skills/`) e `gemini`
                     (`.gemini/settings.json` con `context.fileName` → `AGENTS.md`).
                     Opzionali: `copilot` (`.github/copilot-instructions.md`),
                     `codex` (`agents/openai.yaml` nelle skill) e `opencode`
                     (`.opencode/commands/`).

Le procedure installate sono elencate in `.kit-installate` (e gli adapter scelti
in `.kit-adapter`): a ogni esecuzione quelle non più presenti nel kit vengono
rimosse, mentre le skill che il kit non ha installato non vengono mai toccate.

Con `--init` crea anche i file di bootstrap (`template/repo/`: `.gitignore`,
`README.md`) se non esistono già alla radice.

Uso (dalla radice del repository dei manuali):

    python3 kit/tools/installa.py
    python3 kit/tools/installa.py --init
    python3 kit/tools/installa.py --aggiorna
    python3 kit/tools/installa.py --adapter all
    python3 kit/tools/installa.py --adapter none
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
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))

import adapters  # noqa: E402

CONTRATTO = KIT / "contratto" / "AGENTS.md"
PROCEDURE = KIT / "procedure"
TEMPLATE_REPO = KIT / "template" / "repo"

# Riga presente in ogni AGENTS.md generato: distingue un file del kit, che si
# può riscrivere, da uno scritto a mano, che non si tocca senza --forza.
MARCATORE = "`kit/contratto/AGENTS.md`"
MANIFESTO = ".kit-installate"
MANIFESTO_ADAPTER = ".kit-adapter"
# Agent Skills: a-z, 0-9 e trattini singoli, non in testa né in coda.
NOME_VALIDO = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


def adapter_inferiti(radice: Path) -> list[str]:
    """Deduce gli adapter presenti nel repository dai file già generati."""
    trovati: list[str] = []
    if (radice / ".claude" / "skills").is_dir() or (radice / ".claude" / "settings.json").is_file():
        trovati.append("claude")
    if (radice / ".gemini" / "settings.json").is_file():
        trovati.append("gemini")
    if (radice / ".github" / "copilot-instructions.md").is_file():
        trovati.append("copilot")
    if any((radice / ".agents" / "skills").glob("*/agents/openai.yaml")):
        trovati.append("codex")
    if (radice / ".opencode" / "commands").is_dir():
        trovati.append("opencode")
    return trovati


def adapter_salvati(radice: Path) -> list[str]:
    """Restituisce gli adapter salvati in `.kit-adapter`, o li deduce se assente."""
    manifesto = radice / ".agents" / "skills" / MANIFESTO_ADAPTER
    if manifesto.is_file():
        voci = [r.strip() for r in manifesto.read_text(encoding="utf-8").splitlines() if r.strip()]
        return [a for a in voci if a in adapters.ADAPTER_DISPONIBILI]
    inferiti = adapter_inferiti(radice)
    if inferiti:
        return inferiti
    return list(adapters.ADAPTER_PREDEFINITI)


class Blocco(Exception):
    """Verifica non superata: l'installazione non procede."""


def procedure_del_kit() -> list[Path]:
    return sorted(p.parent for p in PROCEDURE.glob("*/SKILL.md"))


def file_di(cartella: Path) -> list[Path]:
    return sorted(f for f in cartella.rglob("*") if f.is_file())


def verifica(radice: Path, forza: bool, adapter: list[str]) -> None:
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
    try:
        adapters.verifica(adapter, radice, forza)
    except ValueError as e:
        raise Blocco(str(e)) from None


def copia(sorgente: Path, destinazione: Path, dry_run: bool, esiti: list[str]) -> None:
    if destinazione.exists() and filecmp.cmp(sorgente, destinazione, shallow=False):
        esiti.append(f"invariato  {destinazione}")
        return
    esito = "aggiornato" if destinazione.exists() else "creato    "
    if not dry_run:
        destinazione.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(sorgente, destinazione)
    esiti.append(f"{esito} {destinazione}")


def inizializza_repo(radice: Path, dry_run: bool, esiti: list[str]) -> None:
    if not TEMPLATE_REPO.is_dir():
        return
    for src in file_di(TEMPLATE_REPO):
        rel = src.relative_to(TEMPLATE_REPO)
        dest = radice / rel
        if dest.exists():
            if filecmp.cmp(src, dest, shallow=False):
                esiti.append(f"invariato  {dest}")
            else:
                esiti.append(f"saltato    {dest} (già presente)")
            continue
        if not dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
        esiti.append(f"creato     {dest}")


def installa(
    radice: Path,
    dry_run: bool,
    forza: bool,
    adapter: list[str] | None = None,
    init: bool = False,
) -> list[str]:
    scelti = list(adapters.ADAPTER_PREDEFINITI) if adapter is None else adapter
    verifica(radice, forza, scelti)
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
            if "codex" in scelti:
                attesi.add(dest / "agents" / "openai.yaml")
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

    manifesto_adapter = skills / MANIFESTO_ADAPTER
    contenuto_adapter = "".join(f"{a}\n" for a in scelti)
    esisteva_adapter = manifesto_adapter.exists()
    if esisteva_adapter and manifesto_adapter.read_text(encoding="utf-8") == contenuto_adapter:
        esiti.append(f"invariato  {manifesto_adapter}")
    else:
        if not dry_run:
            skills.mkdir(parents=True, exist_ok=True)
            manifesto_adapter.write_text(contenuto_adapter, encoding="utf-8")
        esiti.append(f"{'aggiornato' if esisteva_adapter else 'creato    '} {manifesto_adapter}")

    try:
        esiti.extend(
            adapters.applica(
                adapter=scelti,
                radice=radice,
                procedure=attuali,
                contratto=CONTRATTO,
                marcatore=MARCATORE,
                dry_run=dry_run,
                copia_fn=copia,
            )
        )
    except ValueError as e:
        raise Blocco(str(e)) from None

    if init:
        inizializza_repo(radice, dry_run, esiti)
    return esiti


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--radice", type=Path, default=Path.cwd(),
                        help="radice del repository dei manuali (predefinita: cartella corrente)")
    parser.add_argument("--dry-run", action="store_true",
                        help="mostra cosa farebbe, senza scrivere nulla")
    parser.add_argument("--forza", action="store_true",
                        help="sovrascrive file generabili non prodotti dal kit")
    parser.add_argument(
        "--adapter",
        action="append",
        help="adapter da installare separati da virgola: claude, gemini, copilot, codex, opencode, all, none "
             "(predefinito: claude,gemini)",
    )
    parser.add_argument(
        "--aggiorna",
        action="store_true",
        help="riapplica l'installazione usando gli adapter già configurati nel repository",
    )
    parser.add_argument(
        "--init",
        action="store_true",
        help="crea i file di bootstrap (.gitignore, README.md) da template/repo/ se assenti",
    )
    args = parser.parse_args()

    if args.aggiorna and args.adapter:
        parser.error("--aggiorna non si può combinare con --adapter")

    radice = args.radice.resolve()
    try:
        scelti = adapter_salvati(radice) if args.aggiorna else adapters.risolvi_adapter(args.adapter)
        esiti = installa(radice, args.dry_run, args.forza, adapter=scelti, init=args.init)
    except (Blocco, ValueError) as e:
        print(f"bloccato: {e}", file=sys.stderr)
        return 1
    prefisso = "[dry-run] " if args.dry_run else ""
    for riga in esiti:
        print(prefisso + riga.replace(f"{radice}/", ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
