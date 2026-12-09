#!/usr/bin/env python3
"""Verifica se il submodule `kit/` è aggiornato e se l'installazione è allineata.

Esegue due controlli non distruttivi dalla radice del repository dei manuali:

1. **Remoto di `kit/`**: esegue `git fetch --tags --quiet` (salvo `--no-fetch`)
   con timeout breve e confronta `HEAD` con l'ultimo tag semver remoto oppure
   con il branch remoto predefinito.
2. **Allineamento locale**: verifica in dry-run se `AGENTS.md`, `.agents/skills/`
   e gli adapter configurati coincidono con i sorgenti in `kit/`.

Non modifica mai `kit/`, `AGENTS.md` o gli adapter: segnala l'eventuale
aggiornamento o disallineamento e propone il comando da confermare.

Uso (dalla radice del repository dei manuali):

    python3 kit/tools/verifica_kit.py
    python3 kit/tools/verifica_kit.py --no-fetch
    python3 kit/tools/verifica_kit.py --formato json
    python3 kit/tools/verifica_kit.py --formato hook

Esito (formati `testo` e `json`):
    0  kit aggiornato e allineato (o verifica remota non disponibile con avviso)
    2  aggiornamento disponibile o reinstallazione necessaria
    1  errore strutturale

Con `--formato hook` esce sempre con 0 e stampa JSON valido su stdout
(`{}` se non c'è nulla da segnalare), per compatibilità con gli hook
`SessionStart` di Claude Code e Gemini CLI.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
TOOLS = KIT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import installa as mod_installa  # noqa: E402

TAG_SEMVER = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")


def _chiave_semver(tag: str) -> tuple[int, int, int]:
    m = TAG_SEMVER.fullmatch(tag)
    assert m is not None
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def _env_git() -> dict[str, str]:
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    env.setdefault("GIT_SSH_COMMAND", "ssh -o BatchMode=yes")
    return env


def _git(args: list[str], cwd: Path, timeout: int = 5) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=timeout,
        env=_env_git(),
    )


def _controlla_remoto(no_fetch: bool, timeout: int) -> dict:
    info: dict = {
        "git": False,
        "kit_commit": None,
        "kit_versione": None,
        "kit_branch": None,
        "remoto_verificato": False,
        "aggiornamento_disponibile": False,
        "target_aggiornamento": None,
        "commit_indietro": 0,
        "comando_aggiornamento": None,
        "avvisi": [],
    }
    try:
        r = _git(["-C", str(KIT), "rev-parse", "--is-inside-work-tree"], cwd=KIT)
    except OSError as e:
        info["avvisi"].append(f"git non disponibile ({e}): verifica remota saltata")
        return info

    if r.returncode != 0 or r.stdout.strip() != "true":
        return info

    info["git"] = True
    head_sha = _git(["-C", str(KIT), "rev-parse", "HEAD"], cwd=KIT).stdout.strip()
    head_short = _git(["-C", str(KIT), "rev-parse", "--short", "HEAD"], cwd=KIT).stdout.strip()
    branch = _git(["-C", str(KIT), "symbolic-ref", "--quiet", "--short", "HEAD"], cwd=KIT).stdout.strip()
    tags_head = [
        t.strip()
        for t in _git(["-C", str(KIT), "tag", "--points-at", "HEAD"], cwd=KIT).stdout.splitlines()
        if t.strip()
    ]
    semver_head = sorted((t for t in tags_head if TAG_SEMVER.fullmatch(t)), key=_chiave_semver)

    info["kit_commit"] = head_short or head_sha[:7]
    info["kit_branch"] = branch or None
    info["kit_versione"] = semver_head[-1] if semver_head else (tags_head[0] if tags_head else info["kit_commit"])

    remoti = [
        rm.strip()
        for rm in _git(["-C", str(KIT), "remote"], cwd=KIT).stdout.splitlines()
        if rm.strip()
    ]
    remote = "origin" if "origin" in remoti else (remoti[0] if remoti else "")
    if not remote:
        return info

    if not no_fetch:
        try:
            rf = _git(["-C", str(KIT), "fetch", "--tags", "--quiet", remote], cwd=KIT, timeout=timeout)
            if rf.returncode == 0:
                info["remoto_verificato"] = True
            else:
                dettaglio = rf.stderr.strip().splitlines()[0] if rf.stderr.strip() else f"exit {rf.returncode}"
                info["avvisi"].append(
                    f"impossibile contattare il remoto di kit/ ({dettaglio}): verifica remota saltata"
                )
        except subprocess.TimeoutExpired:
            info["avvisi"].append(
                f"timeout ({timeout}s) nel fetch di kit/: verifica remota saltata"
            )

    # 1. Confronto con l'ultimo tag semver disponibile.
    tutti_tag = [
        t.strip()
        for t in _git(["-C", str(KIT), "tag", "-l"], cwd=KIT).stdout.splitlines()
        if t.strip()
    ]
    semver_tutti = sorted((t for t in tutti_tag if TAG_SEMVER.fullmatch(t)), key=_chiave_semver)
    nuovo_tag: str | None = None
    if semver_tutti:
        ultimo_tag = semver_tutti[-1]
        tag_sha = _git(["-C", str(KIT), "rev-list", "-n", "1", ultimo_tag], cwd=KIT).stdout.strip()
        if tag_sha and tag_sha != head_sha:
            anc = _git(["-C", str(KIT), "merge-base", "--is-ancestor", head_sha, tag_sha], cwd=KIT)
            if anc.returncode == 0:
                nuovo_tag = ultimo_tag

    if nuovo_tag:
        info["aggiornamento_disponibile"] = True
        info["target_aggiornamento"] = nuovo_tag
        info["comando_aggiornamento"] = (
            f"git -C kit checkout {nuovo_tag} && python3 kit/tools/installa.py --aggiorna"
        )
        return info

    # Se HEAD è fissato a un tag semver e non esistono tag più recenti (D7),
    # il submodule è considerato aggiornato rispetto ai rilasci.
    if semver_head:
        return info

    # 2. Confronto con il branch remoto (se non fissato a un tag semver).
    ref_remoto = ""
    if branch:
        up = _git(["-C", str(KIT), "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"], cwd=KIT)
        if up.returncode == 0 and up.stdout.strip():
            ref_remoto = up.stdout.strip()
        else:
            cand = f"refs/remotes/{remote}/{branch}"
            if _git(["-C", str(KIT), "rev-parse", "--verify", "--quiet", cand], cwd=KIT).returncode == 0:
                ref_remoto = f"{remote}/{branch}"
    else:
        sym = _git(["-C", str(KIT), "symbolic-ref", "--quiet", f"refs/remotes/{remote}/HEAD"], cwd=KIT)
        if sym.returncode == 0 and sym.stdout.strip():
            ref_remoto = sym.stdout.strip().removeprefix("refs/remotes/")
        else:
            for cand in (f"{remote}/main", f"{remote}/master"):
                if _git(["-C", str(KIT), "rev-parse", "--verify", "--quiet", f"refs/remotes/{cand}"], cwd=KIT).returncode == 0:
                    ref_remoto = cand
                    break

    if ref_remoto:
        cnt = _git(["-C", str(KIT), "rev-list", "--count", f"HEAD..{ref_remoto}"], cwd=KIT)
        if cnt.returncode == 0:
            indietro = int(cnt.stdout.strip() or "0")
            if indietro > 0:
                sha_rem = _git(["-C", str(KIT), "rev-parse", "--short", ref_remoto], cwd=KIT).stdout.strip()
                info["aggiornamento_disponibile"] = True
                info["commit_indietro"] = indietro
                info["target_aggiornamento"] = f"{ref_remoto} ({sha_rem}, +{indietro} commit)"
                if branch:
                    info["comando_aggiornamento"] = (
                        "git -C kit pull --ff-only && python3 kit/tools/installa.py --aggiorna"
                    )
                else:
                    info["comando_aggiornamento"] = (
                        f"git -C kit checkout {ref_remoto} && python3 kit/tools/installa.py --aggiorna"
                    )
    return info


def _controlla_locale(radice: Path) -> dict:
    scelti = mod_installa.adapter_salvati(radice)
    info: dict = {
        "reinstallazione_necessaria": False,
        "non_installato": False,
        "adapter_attivi": scelti,
        "file_disallineati": [],
        "blocco": None,
    }
    if not (radice / "AGENTS.md").exists() and not (radice / ".agents" / "skills").exists():
        info["non_installato"] = True
        info["reinstallazione_necessaria"] = True
        info["file_disallineati"] = ["AGENTS.md", ".agents/skills/"]
        return info

    try:
        esiti = mod_installa.installa(radice, dry_run=True, forza=False, adapter=scelti)
    except mod_installa.Blocco as e:
        info["reinstallazione_necessaria"] = True
        info["blocco"] = str(e)
        return info

    disallineati = [
        r.replace(f"{radice}/", "")
        for r in esiti
        if not r.startswith("invariato")
    ]
    if disallineati:
        info["reinstallazione_necessaria"] = True
        info["file_disallineati"] = disallineati
    return info


def analizza(radice: Path, no_fetch: bool, timeout: int) -> dict:
    if not radice.is_dir():
        raise mod_installa.Blocco(f"la radice {radice} non esiste")
    kit_atteso = (radice / "kit").resolve()
    if kit_atteso != KIT:
        raise mod_installa.Blocco(
            f"il kit deve trovarsi in {radice / 'kit'} (D7): il contratto cita "
            f"i percorsi `kit/…`. Kit in uso: {KIT}"
        )

    remoto = _controlla_remoto(no_fetch=no_fetch, timeout=timeout)
    locale = _controlla_locale(radice)

    comando_proposto: str | None = None
    if remoto["aggiornamento_disponibile"]:
        comando_proposto = remoto["comando_aggiornamento"]
    elif locale["reinstallazione_necessaria"]:
        if locale["non_installato"]:
            comando_proposto = "python3 kit/tools/installa.py"
        elif locale["blocco"]:
            comando_proposto = "python3 kit/tools/installa.py --aggiorna --forza"
        else:
            comando_proposto = "python3 kit/tools/installa.py --aggiorna"

    return {
        "radice": str(radice),
        **remoto,
        **locale,
        "comando_proposto": comando_proposto,
    }


def in_testo(esito: dict) -> str:
    righe: list[str] = []
    ver = esito["kit_versione"] or "sconosciuta"
    if esito["aggiornamento_disponibile"]:
        righe.append(
            f"⬆️ Aggiornamento disponibile per kit/ ({ver} → {esito['target_aggiornamento']})."
        )
    if esito["reinstallazione_necessaria"]:
        if esito["non_installato"]:
            righe.append("📦 Il kit non risulta ancora installato nel repository dei manuali.")
        elif esito["blocco"]:
            righe.append(f"⚠️ Reinstallazione necessaria ma bloccata: {esito['blocco']}")
        else:
            righe.append(
                f"🔄 File generati nel repository non allineati a kit/ ({len(esito['file_disallineati'])}):"
            )
            righe.extend(f"   - {f}" for f in esito["file_disallineati"][:10])
            if len(esito["file_disallineati"]) > 10:
                righe.append(f"   - ... (+{len(esito['file_disallineati']) - 10} altri)")
    if esito["comando_proposto"]:
        righe.append(f"Proposta (richiede conferma utente): `{esito['comando_proposto']}`")
    elif not esito["aggiornamento_disponibile"] and not esito["reinstallazione_necessaria"]:
        righe.append(f"✅ Kit aggiornato e allineato ({ver}).")

    for avviso in esito["avvisi"]:
        righe.append(f"⚠️ {avviso}")
    return "\n".join(righe)


def in_hook(esito: dict) -> dict:
    if not esito["aggiornamento_disponibile"] and not esito["reinstallazione_necessaria"]:
        return {}

    parti_msg: list[str] = []
    if esito["aggiornamento_disponibile"]:
        parti_msg.append(
            f"Aggiornamento kit disponibile ({esito['kit_versione']} → {esito['target_aggiornamento']})."
        )
    if esito["reinstallazione_necessaria"]:
        if esito["non_installato"]:
            parti_msg.append("Kit non ancora installato nel repository.")
        elif esito["blocco"]:
            parti_msg.append(f"File generati non allineati (verifica bloccata: {esito['blocco']}).")
        else:
            parti_msg.append(
                f"File generati non allineati a kit/ ({len(esito['file_disallineati'])} file)."
            )
    comando = esito["comando_proposto"]
    messaggio = " ".join(parti_msg) + f" Proposta: `{comando}`"
    contesto = (
        f"[pagopa-techdocs-kit] {messaggio}\n"
        "Segnala questa situazione all'utente e proponi di eseguire il comando indicato "
        "(attendendo la conferma esplicita prima di modificare il submodule o i file generati)."
    )
    return {
        "systemMessage": messaggio,
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": contesto,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--radice",
        type=Path,
        default=Path.cwd(),
        help="radice del repository dei manuali (predefinita: cartella corrente)",
    )
    parser.add_argument(
        "--no-fetch",
        action="store_true",
        help="salta il git fetch verso il remoto di kit/ (solo controllo locale)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=5,
        help="timeout in secondi per il fetch remoto (predefinito: 5)",
    )
    parser.add_argument(
        "--formato",
        choices=["testo", "json", "hook"],
        default="testo",
        help="formato di uscita (predefinito: testo)",
    )
    args = parser.parse_args()
    radice = args.radice.resolve()

    try:
        esito = analizza(radice, no_fetch=args.no_fetch, timeout=args.timeout)
    except mod_installa.Blocco as e:
        if args.formato == "hook":
            print(json.dumps({"systemMessage": f"verifica_kit: {e}"}, ensure_ascii=False))
            return 0
        print(f"errore: {e}", file=sys.stderr)
        return 1

    if args.formato == "hook":
        print(json.dumps(in_hook(esito), ensure_ascii=False))
        return 0
    if args.formato == "json":
        print(json.dumps(esito, ensure_ascii=False, indent=2))
    else:
        print(in_testo(esito))

    if esito["aggiornamento_disponibile"] or esito["reinstallazione_necessaria"]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
