#!/usr/bin/env python3
"""Verifica automatica di integrità del kit `pagopa-techdocs-kit`.

Esegue quattro serie di controlli con la sola libreria standard:

1. **Link e percorsi interni** nei file Markdown del kit (link Markdown e
   percorsi `kit/...` nei documenti operativi).
2. **Conformità delle `SKILL.md`** allo standard Agent Skills e a D11 (campi
   ammessi nel frontmatter, `name` uguale alla cartella, nessun segnaposto o
   sintassi di invocazione proprietaria).
3. **Coerenza processo ↔ template** tra `dati/processo/1.0.toml`,
   `template/ticket-jira.md` e `template/manuale/_lavorazione/stato-manuale.md`.
4. **Test end-to-end dei tools** (`oggi.py`, `installa.py`, `verifica_kit.py`,
   `stato.py`, `crea.py`, `ticket.py`, `registra.py`, `estrai_docx.py`,
   `esporta.py`, `metadati.py`) su una copia temporanea di `esempi/repo-manuali-prova/`, senza
   modificare il repository di prova.

Uso (dalla radice del kit):

    python3 tools/verifica.py
    python3 tools/verifica.py --solo statici
    python3 tools/verifica.py --solo tools

Esito: 0 tutte le verifiche superate; 1 uno o più controlli falliti.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
TOOLS = KIT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import kitlib as k  # noqa: E402
import stato as mod_stato  # noqa: E402

CAMPI_SKILL_AMMESSI = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
NOME_SKILL_VALIDO = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


def ruoli_dichiarati(stato: str) -> list[str]:
    """`ruoli_utente` in linea dal frontmatter di stato-manuale.md."""
    m = re.search(r"^ruoli_utente:[ \t]*\[(.*)\][ \t]*$", stato, re.MULTILINE)
    return [v.strip().strip("\"'") for v in m.group(1).split(",") if v.strip()] if m else []


def esegui_tool(script: str, args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(TOOLS / script), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


# --- 1. Link e percorsi interni ---------------------------------------------

def _togli_codice(testo: str) -> str:
    testo = re.sub(r"```.*?```", "", testo, flags=re.DOTALL)
    testo = re.sub(r"~~~.*?~~~", "", testo, flags=re.DOTALL)
    testo = re.sub(r"`[^`\n]+`", "", testo)
    return testo


def verifica_link() -> list[str]:
    errori: list[str] = []
    md_files = sorted(
        p for p in KIT.rglob("*.md")
        if "esempi/repo-manuali-prova" not in p.as_posix()
    )
    for p in md_files:
        rel_p = p.relative_to(KIT).as_posix()
        testo = p.read_text(encoding="utf-8")

        # Link Markdown [testo](dest) fuori dai blocchi di codice.
        senza_codice = _togli_codice(testo)
        for m in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", senza_codice):
            dest = m.group(1).strip()
            if dest.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_part = dest.split("#", 1)[0]
            if not path_part or any(c in path_part for c in "<>{}*"):
                continue
            if rel_p.startswith("template/repo/") and path_part.startswith("kit/"):
                risolto = (KIT / path_part[4:]).resolve()
            else:
                risolto = (p.parent / path_part).resolve()
            if not risolto.exists():
                errori.append(f"link rotto in {rel_p}: {dest}")

        # Percorsi `kit/...` nei documenti operativi (esclusi docs/ e esempi/).
        if rel_p.startswith(("docs/", "esempi/")):
            continue
        for m in re.finditer(r"`(kit/[^`\s]+)`", testo):
            rif = m.group(1).rstrip(".,;:")
            if any(c in rif for c in "*<>{}…") or rif.endswith("..."):
                continue
            if not (KIT / rif[4:]).exists():
                errori.append(f"percorso inesistente in {rel_p}: {rif}")

    return errori


# --- 2. Conformità SKILL.md (D11) -------------------------------------------

def verifica_skill() -> list[str]:
    errori: list[str] = []
    proc_dir = KIT / "procedure"
    cartelle = sorted(p for p in proc_dir.iterdir() if p.is_dir())
    if not cartelle:
        return ["nessuna procedura trovata in procedure/"]

    nomi = [c.name for c in cartelle]
    alt_nomi = "|".join(re.escape(n) for n in nomi)
    slash_cmd = re.compile(rf"(?:^|[\s(«\"'`])/(?:{alt_nomi})(?=[\s.,;:!?»\"')`]|$)")
    dollar_cmd = re.compile(rf"(?:^|[\s(«\"'`])\$(?:{alt_nomi})(?=[\s.,;:!?»\"')`]|$)")

    for cartella in cartelle:
        skill_md = cartella / "SKILL.md"
        rel = skill_md.relative_to(KIT).as_posix()
        if not skill_md.is_file():
            errori.append(f"manca {rel}")
            continue
        testo = skill_md.read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n", testo, re.DOTALL)
        if not m:
            errori.append(f"{rel}: frontmatter YAML mancante o malformato")
            continue

        campi: dict[str, str] = {}
        for riga in m.group(1).splitlines():
            if not riga.strip() or riga.startswith("  ") or riga.startswith("\t"):
                continue
            km = re.match(r"([a-z-]+):[ \t]*(.*)$", riga)
            if not km:
                errori.append(f"{rel}: riga frontmatter non valida: {riga!r}")
                continue
            campi[km.group(1)] = km.group(2).strip().strip("\"'")

        non_ammessi = set(campi) - CAMPI_SKILL_AMMESSI
        if non_ammessi:
            errori.append(f"{rel}: campi frontmatter non ammessi da D11: {sorted(non_ammessi)}")

        nome = campi.get("name", "")
        if not NOME_SKILL_VALIDO.fullmatch(nome):
            errori.append(f"{rel}: name {nome!r} non conforme a [a-z0-9-]+")
        if nome != cartella.name:
            errori.append(f"{rel}: name {nome!r} diverso dalla cartella {cartella.name!r}")
        if not campi.get("description"):
            errori.append(f"{rel}: description mancante o vuota")

        corpo = testo[m.end():]
        if "$ARGUMENTS" in testo:
            errori.append(f"{rel}: contiene segnaposto proprietario $ARGUMENTS")
        if ".claude/" in corpo:
            errori.append(f"{rel}: cita percorso specifico .claude/")
        if slash_cmd.search(corpo):
            errori.append(f"{rel}: cita una procedura con prefisso `/`")
        if dollar_cmd.search(corpo):
            errori.append(f"{rel}: cita una procedura con prefisso `$`")

    return errori


# --- 3. Coerenza processo TOML <-> template ---------------------------------

def verifica_coerenza_processo() -> list[str]:
    errori: list[str] = []
    proc_path = KIT / "dati" / "processo" / "1.0.toml"
    tmpl_ticket = KIT / "template" / "ticket-jira.md"
    tmpl_stato = KIT / "template" / "manuale" / "_lavorazione" / "stato-manuale.md"

    with proc_path.open("rb") as f:
        proc = tomllib.load(f)

    ultimo = proc["ticket"]["ultimo"]
    gate_ente = proc["ticket"]["gate_per_ente"]
    ripetibili = set(proc["ticket"]["ripetibili"])
    condizionali = set(proc["ticket"]["condizionali"])

    righe_ticket = tmpl_ticket.read_text(encoding="utf-8").splitlines()
    ticket = mod_stato.leggi_ticket(righe_ticket)
    if not ticket:
        return ["template/ticket-jira.md: impossibile leggere la tabella Riepilogo"]

    coperti: set[int] = set()
    id_presenti: set[str] = set()
    for t in ticket:
        id_presenti.add(t["id"])
        coperti.add(t["n"])

    attesi = set(range(1, ultimo + 1))
    if coperti != attesi:
        mancanti = sorted(attesi - coperti)
        extra = sorted(coperti - attesi)
        errori.append(f"ticket in Riepilogo non allineati a 1..{ultimo}: mancanti={mancanti}, extra={extra}")

    if f"{gate_ente}.N" not in id_presenti:
        errori.append(f"template/ticket-jira.md: manca riga {gate_ente}.N in Riepilogo")
    for r in sorted(ripetibili):
        if f"{r}.1" not in id_presenti:
            errori.append(f"template/ticket-jira.md: manca riga ripetibile {r}.1 in Riepilogo")
    for c in sorted(condizionali):
        if str(c) not in id_presenti:
            errori.append(f"template/ticket-jira.md: manca riga condizionale {c} in Riepilogo")

    # Verifica presenza delle sezioni ### nel dettaglio.
    dettagli = []
    for riga in righe_ticket:
        dm = re.match(r"### (\d+)(?:[–-](\d+)|\.N)?\.\s", riga)
        if dm:
            da = int(dm.group(1))
            a = int(dm.group(2)) if dm.group(2) else da
            dettagli.extend(range(da, a + 1))
    mancanti_dett = sorted(attesi - set(dettagli))
    if mancanti_dett:
        errori.append(f"template/ticket-jira.md: sezioni dettaglio mancanti per {mancanti_dett}")

    # Verifica che la legenda di default di template/ticket-jira.md mappi correttamente.
    legenda = mod_stato.leggi_legenda(righe_ticket)
    board = {c: set(proc["board"][c]) for c in ("non_creato", "conclusi", "annullati")}
    attesi_legenda = {"—": "non-creato", "da completare": "aperto", "completata": "concluso"}
    for stato_b, cat_attesa in attesi_legenda.items():
        cat = mod_stato.categoria(stato_b, legenda, board)
        if cat != cat_attesa:
            errori.append(f"legenda ticket-jira.md: {stato_b!r} → {cat!r} (atteso {cat_attesa!r})")

    # Verifica template stato-manuale.md.
    stato_testo = tmpl_stato.read_text(encoding="utf-8")
    fm = k.frontmatter(stato_testo)
    if fm.get("stato") != proc["stati_manuale"][0]:
        errori.append(
            f"template stato-manuale.md: stato iniziale {fm.get('stato')!r} "
            f"diverso da stati_manuale[0] ({proc['stati_manuale'][0]!r})"
        )
    for sez in ("Ciclo di vita", "Registro iterazioni di revisione"):
        if f"## {sez}" not in stato_testo:
            errori.append(f"template stato-manuale.md: manca sezione «{sez}»")

    # Verifica che le cartelle/glob di [[artefatto]] siano compatibili col template manuale.
    tmpl_manuale = KIT / "template" / "manuale"
    for reg in proc.get("artefatto", []):
        if reg["tipo"] in {"file", "assenza"}:
            globs = reg["glob"] if isinstance(reg["glob"], list) else [reg["glob"]]
            for g in globs:
                prefisso = g.split("/", 1)[0]
                if not any(tmpl_manuale.glob(prefisso)):
                    errori.append(f"1.0.toml artefatto #{reg['ticket']}: cartella {prefisso!r} assente da template/manuale")

    return errori


# --- 4. Test end-to-end dei tools -------------------------------------------

def verifica_tools() -> list[str]:
    errori: list[str] = []
    manuale = "demo-prenotazioni/manuale-integratori/v1.0.0"

    def chk(cond: bool, msg: str) -> None:
        if not cond:
            errori.append(msg)

    with tempfile.TemporaryDirectory(prefix="verifica-kit-") as tmp_str:
        tmp = Path(tmp_str)

        # 4.0 oggi.py
        r = esegui_tool("oggi.py", [], tmp)
        chk(r.returncode == 0 and bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", r.stdout.strip())),
            f"oggi.py fallito: rc={r.returncode}, out={r.stdout!r}")

        # Prepara copia temporanea di esempi/repo-manuali-prova con kit symlinkato.
        repo = tmp / "repo"
        shutil.copytree(KIT / "esempi" / "repo-manuali-prova", repo)
        (repo / "kit").symlink_to(KIT)

        # 4.1 installa.py (default: base + claude + gemini; poi --init, all, none, protezione file)
        r = esegui_tool("installa.py", ["--radice", str(repo), "--dry-run"], repo)
        chk(r.returncode == 0, f"installa.py --dry-run rc={r.returncode}: {r.stderr}")
        chk(not (repo / "AGENTS.md").exists(), "installa.py --dry-run ha scritto AGENTS.md")

        r = esegui_tool("installa.py", ["--radice", str(repo)], repo)
        chk(r.returncode == 0, f"installa.py default rc={r.returncode}: {r.stderr}")
        chk((repo / "AGENTS.md").is_file(), "installa.py: AGENTS.md non creato")
        chk((repo / ".agents" / "skills" / "indice" / "SKILL.md").is_file(), "installa.py: .agents/skills mancante")
        chk((repo / ".agents" / "skills" / "aggiorna-kit" / "SKILL.md").is_file(),
            "installa.py: .agents/skills/aggiorna-kit mancante")
        chk((repo / ".claude" / "skills" / "indice" / "SKILL.md").is_file(), "installa.py: .claude/skills mancante")
        chk((repo / ".claude" / "skills" / "aggiorna-kit" / "SKILL.md").is_file(),
            "installa.py: .claude/skills/aggiorna-kit mancante")
        adapter_file = repo / ".agents" / "skills" / ".kit-adapter"
        chk(
            adapter_file.is_file()
            and adapter_file.read_text(encoding="utf-8").splitlines() == ["claude", "gemini"],
            "installa.py: .kit-adapter mancante o inatteso dopo default",
        )
        claude_cfg = repo / ".claude" / "settings.json"
        chk(claude_cfg.is_file(), "installa.py: .claude/settings.json mancante")
        if claude_cfg.is_file():
            dati_c = json.loads(claude_cfg.read_text(encoding="utf-8"))
            ss_c = dati_c.get("hooks", {}).get("SessionStart", [])
            chk(
                any("verifica_kit.py" in h.get("command", "") for g in ss_c for h in g.get("hooks", [])),
                f".claude/settings.json senza hook SessionStart: {dati_c}",
            )
        gem_cfg = repo / ".gemini" / "settings.json"
        chk(gem_cfg.is_file(), "installa.py: .gemini/settings.json mancante")
        if gem_cfg.is_file():
            dati_g = json.loads(gem_cfg.read_text(encoding="utf-8"))
            ss_g = dati_g.get("hooks", {}).get("SessionStart", [])
            chk(dati_g.get("context", {}).get("fileName") == ["AGENTS.md"],
                f".gemini/settings.json inatteso: {dati_g}")
            chk(
                any("verifica_kit.py" in h.get("command", "") for g in ss_g for h in g.get("hooks", [])),
                f".gemini/settings.json senza hook SessionStart: {dati_g}",
            )

        # Idempotenza
        r = esegui_tool("installa.py", ["--radice", str(repo)], repo)
        chk(r.returncode == 0 and "creato" not in r.stdout and "aggiornato" not in r.stdout,
            f"installa.py non idempotente:\n{r.stdout}")

        # --init crea .gitignore e README.md senza sovrascrivere se già presenti e modificati
        r = esegui_tool("installa.py", ["--radice", str(repo), "--init"], repo)
        chk(r.returncode == 0, f"installa.py --init rc={r.returncode}: {r.stderr}")
        chk((repo / ".gitignore").is_file() and (repo / "README.md").is_file(),
            "installa.py --init non ha creato .gitignore / README.md")
        (repo / "README.md").write_text("# Custom README\n", encoding="utf-8")
        r = esegui_tool("installa.py", ["--radice", str(repo), "--init"], repo)
        chk(r.returncode == 0 and (repo / "README.md").read_text(encoding="utf-8") == "# Custom README\n",
            "installa.py --init ha sovrascritto README.md personalizzato")

        # --adapter all (copilot + codex + opencode) e --aggiorna
        r = esegui_tool("installa.py", ["--radice", str(repo), "--adapter", "all"], repo)
        chk(r.returncode == 0, f"installa.py --adapter all rc={r.returncode}: {r.stderr}")
        chk((repo / ".github" / "copilot-instructions.md").is_file(), "adapter copilot non generato")
        chk((repo / ".agents" / "skills" / "indice" / "agents" / "openai.yaml").is_file(),
            "adapter codex non generato")
        chk((repo / ".agents" / "skills" / "aggiorna-kit" / "agents" / "openai.yaml").is_file(),
            "adapter codex per aggiorna-kit non generato")
        r = esegui_tool("installa.py", ["--radice", str(repo), "--aggiorna"], repo)
        chk(
            r.returncode == 0
            and "creato" not in r.stdout
            and "aggiornato" not in r.stdout
            and (repo / ".agents" / "skills" / ".kit-adapter").read_text(encoding="utf-8").splitlines()
            == ["claude", "gemini", "copilot", "codex", "opencode"],
            f"installa.py --aggiorna non ha preservato gli adapter:\n{r.stdout}",
        )
        oc_indice = repo / ".opencode" / "commands" / "indice.md"
        oc_aggiorna = repo / ".opencode" / "commands" / "aggiorna-kit.md"
        oc_conf = repo / ".opencode" / "commands" / "valuta-conformita.md"
        chk(oc_indice.is_file(), "adapter opencode non generato")
        chk(oc_aggiorna.is_file() and "subagent: true" not in oc_aggiorna.read_text(encoding="utf-8"),
            "adapter opencode per aggiorna-kit mancante o con subagent: true")
        chk(oc_conf.is_file() and "subagent: true" in oc_conf.read_text(encoding="utf-8"),
            "adapter opencode: valuta-conformita senza subagent: true")
        r = esegui_tool("installa.py", ["--radice", str(repo), "--adapter", "opencode"], repo)
        chk(r.returncode == 0, f"installa.py --adapter opencode rc={r.returncode}: {r.stderr}")
        r = esegui_tool("installa.py", ["--radice", str(repo), "--adapter", "opencode"], repo)
        chk(r.returncode == 0 and "creato" not in r.stdout and "aggiornato" not in r.stdout,
            f"adapter opencode non idempotente:\n{r.stdout}")
        oc_indice.write_text("# Custom OpenCode command\n", encoding="utf-8")
        r = esegui_tool("installa.py", ["--radice", str(repo), "--adapter", "opencode"], repo)
        chk(r.returncode == 1, f"installa.py doveva bloccare comando opencode custom (rc={r.returncode})")
        r = esegui_tool("installa.py", ["--radice", str(repo), "--adapter", "opencode", "--forza"], repo)
        chk(r.returncode == 0, f"installa.py --adapter opencode --forza rc={r.returncode}: {r.stderr}")

        # --adapter none, protezione file non del kit e preservazione di .gemini/settings.json
        (repo / "AGENTS.md").write_text("# Custom AGENTS\n", encoding="utf-8")
        r = esegui_tool("installa.py", ["--radice", str(repo), "--adapter", "none"], repo)
        chk(r.returncode == 1, f"installa.py doveva bloccare AGENTS.md custom (rc={r.returncode})")
        r = esegui_tool("installa.py", ["--radice", str(repo), "--adapter", "none", "--forza"], repo)
        chk(r.returncode == 0, f"installa.py --forza rc={r.returncode}: {r.stderr}")

        gem_cfg.write_text(
            json.dumps({
                "theme": "dark",
                "context": {"fileName": "GEMINI.md"},
                "hooks": {"SessionStart": [{"matcher": "startup", "hooks": [{"type": "command", "command": "echo custom"}]}]},
            }),
            encoding="utf-8",
        )
        r = esegui_tool("installa.py", ["--radice", str(repo), "--adapter", "gemini"], repo)
        chk(r.returncode == 0, f"installa.py --adapter gemini su settings esistente rc={r.returncode}: {r.stderr}")
        if gem_cfg.is_file():
            dati_g = json.loads(gem_cfg.read_text(encoding="utf-8"))
            ss_g = dati_g.get("hooks", {}).get("SessionStart", [])
            comandi_g = [h.get("command", "") for g in ss_g for h in g.get("hooks", [])]
            chk(
                dati_g.get("theme") == "dark"
                and dati_g.get("context", {}).get("fileName") == ["GEMINI.md", "AGENTS.md"]
                and "echo custom" in comandi_g
                and any("verifica_kit.py" in c for c in comandi_g),
                f".gemini/settings.json non ha preservato i campi/hook esistenti: {dati_g}",
            )

        # 4.2 stato.py
        r = esegui_tool("stato.py", ["--radice", str(repo), "--formato", "json"], repo)
        chk(r.returncode == 0, f"stato.py rc={r.returncode}: {r.stderr}")
        if r.returncode == 0:
            dati_s = json.loads(r.stdout)
            chk(len(dati_s) == 1 and dati_s[0]["conclusi"] == 6 and dati_s[0]["incoerenze"] == 0,
                f"stato.py output inatteso: {dati_s}")

        # 4.3 crea.py manuale + versione
        r = esegui_tool("crea.py", [
            "manuale", "--radice", str(repo),
            "--prodotto", "Demo Prenotazioni",
            "--manuale", "Guida operativa",
            "--versione", "v1",
            "--epica", "ABC-812",
        ], repo)
        chk(r.returncode == 2, f"crea.py manuale senza --ruolo rc={r.returncode} (atteso 2)")

        r = esegui_tool("crea.py", [
            "manuale", "--radice", str(repo),
            "--prodotto", "Demo Prenotazioni",
            "--manuale", "Guida operativa",
            "--versione", "v1",
            "--epica", "ABC-812",
            "--ruolo", "Fruitore", "--ruolo", " Partner  Tecnologico ", "--ruolo", "fruitore",
        ], repo)
        chk(r.returncode == 0, f"crea.py manuale rc={r.returncode}: {r.stderr}")
        nuovo_m = repo / "demo-prenotazioni" / "manuale-guida-operativa" / "v1.0.0"
        chk((nuovo_m / "_lavorazione" / "stato-manuale.md").is_file(), "crea.py manuale: stato-manuale mancante")
        chk((nuovo_m / "_lavorazione" / "ticket-jira.md").is_file(), "crea.py manuale: ticket-jira mancante")
        if (nuovo_m / "_lavorazione" / "stato-manuale.md").is_file():
            ruoli = ruoli_dichiarati((nuovo_m / "_lavorazione" / "stato-manuale.md").read_text(encoding="utf-8"))
            chk(ruoli == ["Fruitore", "Partner Tecnologico"], f"crea.py manuale: ruoli_utente inattesi {ruoli}")

        r = esegui_tool("crea.py", [
            "versione", "--radice", str(repo),
            "--sorgente", manuale, "--versione", "v1.1",
        ], repo)
        chk(r.returncode == 4, f"crea.py versione senza conferma rc={r.returncode} (atteso 4)")

        r = esegui_tool("crea.py", [
            "versione", "--radice", str(repo),
            "--sorgente", manuale, "--versione", "v1.1", "--conferma-stato",
        ], repo)
        chk(r.returncode == 0, f"crea.py versione rc={r.returncode}: {r.stderr}")
        stato_v11 = repo / "demo-prenotazioni" / "manuale-integratori" / "v1.1.0" / "_lavorazione" / "stato-manuale.md"
        if stato_v11.is_file():
            ruoli = ruoli_dichiarati(stato_v11.read_text(encoding="utf-8"))
            chk(ruoli == ["Partner Tecnologico"], f"crea.py versione: ruoli_utente non ereditati {ruoli}")
        chk((repo / "demo-prenotazioni" / "manuale-integratori" / "v1.1.0" / "_sorgenti" / "A1-specifiche-api-prenotazioni.md").is_file(),
            "crea.py versione: sorgenti non ereditati")

        # 4.4 ticket.py
        r = esegui_tool("ticket.py", ["prossimo", "--radice", str(repo), "--manuale", manuale], repo)
        chk(r.returncode == 0 and json.loads(r.stdout)["riga"] == "7", f"ticket.py prossimo: rc={r.returncode}")

        r = esegui_tool("ticket.py", [
            "imposta", "--radice", str(repo), "--manuale", manuale,
            "--riga", "7", "--chiave", "ABC-907", "--stato", "Da completare",
        ], repo)
        chk(r.returncode == 0, f"ticket.py imposta rc={r.returncode}: {r.stderr}")

        r = esegui_tool("ticket.py", [
            "stato", "--radice", str(repo), "--manuale", manuale,
            "--riga", "7", "--stato", "Completata",
        ], repo)
        chk(r.returncode == 0, f"ticket.py stato rc={r.returncode}: {r.stderr}")

        # Scenario B2: ticket 7 concluso senza proposta di indice -> stato.py esce con 2
        r = esegui_tool("stato.py", ["--radice", str(repo), "--manuale", manuale], repo)
        chk(r.returncode == 2, f"stato.py B2 rc={r.returncode} (atteso 2 per incoerenza)")

        r = esegui_tool("ticket.py", ["enti", "--radice", str(repo), "--manuale", manuale, "--nessuno"], repo)
        chk(r.returncode == 0, f"ticket.py enti --nessuno rc={r.returncode}: {r.stderr}")

        r = esegui_tool("ticket.py", ["iterazione", "--radice", str(repo), "--manuale", manuale], repo)
        chk(r.returncode == 0 and json.loads(r.stdout)["iterazione"] == 2,
            f"ticket.py iterazione rc={r.returncode}: {r.stderr}")

        # 4.5 registra.py
        r = esegui_tool("registra.py", [
            "iterazione", "--radice", str(repo), "--manuale", manuale,
            "--tipo", "revisione", "--riferimento", "_lavorazione/gap-analysis/test.md",
            "--descrizione", "prova", "--attore", "SME",
        ], repo)
        chk(r.returncode == 3, f"registra.py iterazione fuori revisione rc={r.returncode} (atteso 3)")

        # Ruoli utente cambiati dal Questionario di Contesto
        guida = "demo-prenotazioni/manuale-guida-operativa/v1.0.0"
        r = esegui_tool("registra.py", [
            "ruoli", "--radice", str(repo), "--manuale", guida,
            "--ruolo", "Fruitore", "--ruolo", "Erogatore", "--nota", "Questionario di Contesto",
        ], repo)
        chk(r.returncode == 0, f"registra.py ruoli senza gap analysis rc={r.returncode}: {r.stderr}")
        stato_guida = (repo / guida / "_lavorazione" / "stato-manuale.md").read_text(encoding="utf-8")
        chk(ruoli_dichiarati(stato_guida) == ["Fruitore", "Erogatore"] and "Ruoli utente aggiornati" in stato_guida,
            "registra.py ruoli: frontmatter o «Ciclo di vita» non aggiornati")

        r = esegui_tool("registra.py", [
            "ruoli", "--radice", str(repo), "--manuale", manuale, "--ruolo", "partner tecnologico",
        ], repo)
        chk(r.returncode == 3, f"registra.py ruoli invariati rc={r.returncode} (atteso 3)")

        ruoli_q = ["ruoli", "--radice", str(repo), "--manuale", manuale,
                   "--ruolo", "Partner Tecnologico", "--ruolo", "Fruitore"]
        r = esegui_tool("registra.py", ruoli_q, repo)
        chk(r.returncode == 4, f"registra.py ruoli con gap analysis rc={r.returncode} (atteso 4)")
        r = esegui_tool("registra.py", ruoli_q + ["--conferma"], repo)
        chk(r.returncode == 0, f"registra.py ruoli --conferma rc={r.returncode}: {r.stderr}")

        r = esegui_tool("registra.py", [
            "stato", "--radice", str(repo), "--manuale", manuale, "--nuovo", "in-revisione",
        ], repo)
        chk(r.returncode == 0, f"registra.py stato in-revisione rc={r.returncode}: {r.stderr}")

        r = esegui_tool("registra.py", ruoli_q[:-2] + ["--ruolo", "PSP"], repo)
        chk(r.returncode == 1, f"registra.py ruoli in revisione rc={r.returncode} (atteso 1)")

        r = esegui_tool("registra.py", [
            "iterazione", "--radice", str(repo), "--manuale", manuale,
            "--tipo", "revisione", "--riferimento", "_lavorazione/gap-analysis/test.md",
            "--descrizione", "recepiti commenti SME", "--attore", "SME",
        ], repo)
        chk(r.returncode == 0, f"registra.py iterazione in revisione rc={r.returncode}: {r.stderr}")

        r = esegui_tool("registra.py", [
            "stato", "--radice", str(repo), "--manuale", manuale, "--nuovo", "pubblicato-in-prod",
        ], repo)
        chk(r.returncode == 0, f"registra.py stato pubblicato-in-prod rc={r.returncode}: {r.stderr}")

        # Blocco di approvazioni_esterne su nuovo manuale v1.1.0 (in redazione -> passaggio con --conferma ma bloccato da ENTE-A)
        manuale_11 = "demo-prenotazioni/manuale-integratori/v1.1.0"
        stato_11 = repo / manuale_11 / "_lavorazione" / "stato-manuale.md"
        stato_11.write_text(
            stato_11.read_text(encoding="utf-8").replace("approvazioni_esterne: []", "approvazioni_esterne: [ENTE-A]"),
            encoding="utf-8",
        )
        r = esegui_tool("registra.py", [
            "stato", "--radice", str(repo), "--manuale", manuale_11, "--nuovo", "pubblicato-in-prod", "--conferma",
        ], repo)
        chk(r.returncode == 1 and "ENTE-A" in r.stderr,
            f"registra.py doveva bloccare pubblicazione senza ticket 20.k (rc={r.returncode}, err={r.stderr!r})")
        r = esegui_tool("ticket.py", ["enti", "--radice", str(repo), "--manuale", manuale_11], repo)
        chk(r.returncode == 0 and "20.1 — ENTE-A" in r.stdout, f"ticket.py enti su ENTE-A rc={r.returncode}")

        # 4.6 estrai_docx.py sui drop di esempio
        rev_dir = repo / manuale / "_sorgenti" / "revisioni"
        for docx in (KIT / "esempi" / "drop-revisione").glob("*.docx"):
            shutil.copy2(docx, rev_dir / docx.name)
        r = esegui_tool("estrai_docx.py", ["--radice", str(repo), "--manuale", manuale], repo)
        chk(r.returncode == 0 and len(json.loads(r.stdout)["drop"]) == 2,
            f"estrai_docx.py elenco drop: rc={r.returncode}")
        r = esegui_tool("estrai_docx.py", [
            "--radice", str(repo), "--manuale", manuale,
            "--file", "2026-10-07-revisione-sme.docx",
        ], repo)
        chk(r.returncode == 0, f"estrai_docx.py estrazione rc={r.returncode}: {r.stderr}")
        if r.returncode == 0:
            dati_d = json.loads(r.stdout)
            chk(len(dati_d["commenti"]) == 1 and len(dati_d["modifiche"]) == 2 and len(dati_d["diff_da_base"]) >= 1,
                f"estrai_docx.py risultati inattesi: {dati_d}")

        # 4.7 esporta.py (html, configura, push verso bare remote)
        r = esegui_tool("esporta.py", ["html", "--radice", str(repo), "--manuale", manuale], repo)
        chk(r.returncode == 1, f"esporta.py html senza capitoli rc={r.returncode} (atteso 1)")

        cap = repo / manuale / "02-tutorial" / "2.1 - come-creare-una-prenotazione.md"
        cap.write_text(
            "# Come creare una prenotazione\n\n"
            "{% hint style=\"info\" %}\nNota di prova.\n{% endhint %}\n\n"
            "```mermaid\ngraph LR\n  A --> B\n```\n",
            encoding="utf-8",
        )
        r = esegui_tool("esporta.py", ["html", "--radice", str(repo), "--manuale", manuale], repo)
        chk(r.returncode == 0, f"esporta.py html rc={r.returncode}: {r.stderr}")
        if r.returncode == 0:
            dati_e = json.loads(r.stdout)
            chk((repo / dati_e["file"]).is_file(), "esporta.py html: file HTML non creato")
            chk(any("mermaid" in a for a in dati_e["avvisi"]), "esporta.py html: avviso mermaid mancante")

        # 4.7b metadati.py (vocabolario ridotto offline; il manuale è pubblicato-in-prod)
        errori.extend(verifica_metadati(repo, manuale, tmp))

        bare = tmp / "remoto.git"
        subprocess.run(["git", "init", "-q", "--bare", str(bare)], check=True)
        subprocess.run(["git", "-C", str(repo), "init", "-q", "-b", "main"], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.email", "test@example.org"], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.name", "Test Kit"], check=True)
        # Sostituiamo il symlink `kit` con una cartella locale per testare git add/commit/push.
        (repo / "kit").unlink()
        (repo / "kit").mkdir()
        (repo / "kit" / ".gitkeep").write_text("", encoding="utf-8")

        r = esegui_tool("esporta.py", ["push", "--radice", str(repo)], repo)
        chk(r.returncode == 5, f"esporta.py push senza techdocs.toml rc={r.returncode} (atteso 5)")

        r = esegui_tool("esporta.py", [
            "configura", "--radice", str(repo),
            "--remote", "origin", "--branch", "main", "--url", str(bare),
        ], repo)
        chk(r.returncode == 0, f"esporta.py configura rc={r.returncode}: {r.stderr}")

        r = esegui_tool("esporta.py", ["push", "--radice", str(repo)], repo)
        chk(r.returncode == 3, f"esporta.py push con modifiche non committate rc={r.returncode} (atteso 3)")

        subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(repo), "-c", "commit.gpgsign=false", "commit", "-qm", "Test"], check=True)

        subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "altro"], check=True)
        r = esegui_tool("esporta.py", ["push", "--radice", str(repo)], repo)
        chk(r.returncode == 4, f"esporta.py push su branch errato rc={r.returncode} (atteso 4)")
        subprocess.run(["git", "-C", str(repo), "checkout", "-q", "main"], check=True)

        r = esegui_tool("esporta.py", ["push", "--radice", str(repo)], repo)
        chk(r.returncode == 0, f"esporta.py push rc={r.returncode}: {r.stderr}")

        # 4.8 verifica_kit.py (allineamento locale + fetch remoto con tag semver)
        kit_src = tmp / "kit-src"
        shutil.copytree(KIT, kit_src, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        subprocess.run(["git", "-C", str(kit_src), "init", "-q", "-b", "main"], check=True)
        subprocess.run(["git", "-C", str(kit_src), "config", "user.email", "test@example.org"], check=True)
        subprocess.run(["git", "-C", str(kit_src), "config", "user.name", "Test Kit"], check=True)
        subprocess.run(["git", "-C", str(kit_src), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(kit_src), "-c", "commit.gpgsign=false", "commit", "-qm", "v1.0.0"], check=True)
        subprocess.run(["git", "-C", str(kit_src), "tag", "v1.0.0"], check=True)

        kit_bare = tmp / "kit-remoto.git"
        subprocess.run(["git", "clone", "-q", "--bare", str(kit_src), str(kit_bare)], check=True)

        repo2 = tmp / "repo2"
        repo2.mkdir()
        subprocess.run(["git", "-C", str(repo2), "init", "-q", "-b", "main"], check=True)
        subprocess.run(["git", "-C", str(repo2), "config", "user.email", "test@example.org"], check=True)
        subprocess.run(["git", "-C", str(repo2), "config", "user.name", "Test Kit"], check=True)
        subprocess.run(
            ["git", "-C", str(repo2), "-c", "protocol.file.allow=always", "submodule", "add", "-q", str(kit_bare), "kit"],
            check=True,
        )
        subprocess.run(["git", "-C", str(repo2 / "kit"), "checkout", "-q", "v1.0.0"], check=True)

        def run_repo2(script: str, args: list[str]) -> subprocess.CompletedProcess:
            return subprocess.run(
                [sys.executable, str(repo2 / "kit" / "tools" / script), *args],
                cwd=repo2,
                capture_output=True,
                text=True,
            )

        r = run_repo2("installa.py", ["--radice", str(repo2)])
        chk(r.returncode == 0, f"verifica_kit setup installa rc={r.returncode}: {r.stderr}")

        r = run_repo2("verifica_kit.py", ["--radice", str(repo2)])
        chk(r.returncode == 0, f"verifica_kit allineato rc={r.returncode}: {r.stdout} {r.stderr}")
        r = run_repo2("verifica_kit.py", ["--radice", str(repo2), "--formato", "hook"])
        chk(r.returncode == 0 and json.loads(r.stdout) == {},
            f"verifica_kit hook allineato inatteso: {r.stdout}")

        # Simula disallineamento locale (file generato modificato / obsoleto)
        agents_r2 = repo2 / "AGENTS.md"
        agents_r2.write_text(agents_r2.read_text(encoding="utf-8") + "\n<!-- drift -->\n", encoding="utf-8")
        r = run_repo2("verifica_kit.py", ["--radice", str(repo2), "--no-fetch"])
        chk(r.returncode == 2, f"verifica_kit con drift doveva uscire 2 (rc={r.returncode})")
        r = run_repo2("verifica_kit.py", ["--radice", str(repo2), "--no-fetch", "--formato", "hook"])
        dati_h = json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else {}
        chk(
            r.returncode == 0
            and "installa.py --aggiorna" in dati_h.get("systemMessage", "")
            and dati_h.get("hookSpecificOutput", {}).get("hookEventName") == "SessionStart",
            f"verifica_kit hook con drift inatteso: rc={r.returncode}, out={r.stdout!r}",
        )
        r = run_repo2("installa.py", ["--radice", str(repo2), "--aggiorna"])
        chk(r.returncode == 0, f"installa.py --aggiorna ripristino rc={r.returncode}: {r.stderr}")

        # Pubblica nuovo tag v1.1.0 sul remoto del kit e verifica fetch automatico
        (kit_src / "README.md").write_text("# Kit v1.1.0\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(kit_src), "add", "README.md"], check=True)
        subprocess.run(["git", "-C", str(kit_src), "-c", "commit.gpgsign=false", "commit", "-qm", "v1.1.0"], check=True)
        subprocess.run(["git", "-C", str(kit_src), "tag", "v1.1.0"], check=True)
        subprocess.run(["git", "-C", str(kit_src), "push", "-q", str(kit_bare), "main", "--tags"], check=True)

        r = run_repo2("verifica_kit.py", ["--radice", str(repo2), "--no-fetch"])
        chk(r.returncode == 0, f"verifica_kit --no-fetch doveva uscire 0 (rc={r.returncode})")

        r = run_repo2("verifica_kit.py", ["--radice", str(repo2), "--formato", "json"])
        chk(r.returncode == 2, f"verifica_kit con v1.1.0 remota doveva uscire 2 (rc={r.returncode})")
        if r.returncode == 2:
            dati_vk = json.loads(r.stdout)
            chk(
                dati_vk.get("aggiornamento_disponibile") is True
                and dati_vk.get("target_aggiornamento") == "v1.1.0"
                and "git -C kit checkout v1.1.0" in (dati_vk.get("comando_proposto") or ""),
                f"verifica_kit json v1.1.0 inatteso: {dati_vk}",
            )
        r = run_repo2("verifica_kit.py", ["--radice", str(repo2), "--formato", "hook"])
        chk(
            r.returncode == 0 and "v1.1.0" in json.loads(r.stdout).get("systemMessage", ""),
            f"verifica_kit hook v1.1.0 inatteso: {r.stdout}",
        )

    return errori


def verifica_metadati(repo: Path, manuale: str, tmp: Path) -> list[str]:
    """Test di `metadati.py` su una copia del repository di prova, senza rete."""
    import metadati as mm

    errori: list[str] = []

    def chk(cond: bool, msg: str) -> None:
        if not cond:
            errori.append(msg)

    def esegui(*args: str) -> subprocess.CompletedProcess:
        return esegui_tool("metadati.py", [*args, "--radice", str(repo)], repo)

    def json_di(r: subprocess.CompletedProcess):
        try:
            return json.loads(r.stdout)
        except json.JSONDecodeError:
            return {}

    # YAML: andata e ritorno del sottoinsieme scritto, e frontmatter estranei semplici.
    campione = {
        "a": "l'apostrofo: \"virgolette\" e #cancelletto\na capo", "n": 1, "f": 1.5, "b": True, "z": None,
        "vuota": [], "mappa_vuota": {}, "lista": ["x", "y: z"],
        "schema": {"@type": "HowTo", "step": [{"@type": "HowToStep", "position": 1, "text": "è"},
                                              {"@type": "HowToStep", "about": {"@type": "Thing", "name": "n"}}]},
    }
    try:
        chk(mm.yaml_carica("\n".join(mm.yaml_dump(campione)) + "\n") == campione,
            "metadati.py: il frontmatter scritto non si rilegge identico")
        chk(mm.yaml_carica("title: Guida: parte 1\ntags:\n- a\n- 'b'\n") ==
            {"title": "Guida: parte 1", "tags": ["a", "b"]},
            "metadati.py: frontmatter estraneo semplice non letto")
    except Exception as e:  # noqa: BLE001
        errori.append(f"metadati.py: YAML: {e}")

    ridotto = KIT / "esempi" / "schemaorg" / "schemaorg-ridotto.jsonld"
    vuota = tmp / "radice-vuota"
    vuota.mkdir()
    r = esegui_tool("metadati.py", ["vocabolario", "--radice", str(vuota),
                                    "--sorgente", "http://127.0.0.1:9/schemaorg.jsonld"], vuota)
    chk(r.returncode == 5, f"metadati.py vocabolario offline senza cache rc={r.returncode} (atteso 5)")

    r = esegui("vocabolario", "--sorgente", str(ridotto))
    chk(r.returncode == 0 and json_di(r).get("stato") == "scaricato",
        f"metadati.py vocabolario --sorgente rc={r.returncode}: {r.stdout}{r.stderr}")
    cache = repo / "_cache" / "schemaorg" / "schemaorg-current-https.jsonld"
    chk(cache.is_file() and (repo / "_cache" / ".gitignore").is_file(),
        "metadati.py vocabolario: cache o .gitignore di _cache/ mancanti")
    r = esegui("vocabolario", "--sorgente", str(ridotto))
    chk(r.returncode == 0 and json_di(r).get("stato") == "invariato",
        f"metadati.py vocabolario ripetuto non invariato: {r.stdout}")
    r = esegui("vocabolario", "--sorgente", "http://127.0.0.1:9/schemaorg.jsonld")
    chk(r.returncode == 0 and json_di(r).get("stato") == "cache" and json_di(r).get("avvisi"),
        f"metadati.py vocabolario offline con cache rc={r.returncode}: {r.stdout}")

    r = esegui("cerca", "--termine", "how to")
    chk(r.returncode == 0 and json_di(r) and json_di(r)[0]["tipo"] == "HowTo",
        f"metadati.py cerca: atteso HowTo in testa: {r.stdout[:200]}")
    r = esegui("descrivi", "--tipo", "HowTo")
    nomi = [p["nome"] for p in json_di(r).get("proprieta", [])] if r.returncode == 0 else []
    chk("step" in nomi and "name" in nomi and "awards" not in nomi,
        f"metadati.py descrivi HowTo: proprietà inattese {nomi}")
    r = esegui("descrivi", "--tipo", "Inesistente")
    chk(r.returncode == 1, f"metadati.py descrivi tipo inesistente rc={r.returncode} (atteso 1)")

    m = repo / manuale
    tut = m / "02-tutorial" / "2.1 - come-creare-una-prenotazione.md"
    corpo = tut.read_text(encoding="utf-8")
    ref = m / "03-riferimenti-tecnici" / "3.1 - api-prenotazioni.md"
    ref.write_text("---\ntitle: API\n---\n# API Prenotazioni\n\nRiferimento.\n", encoding="utf-8")

    r = esegui("pagine", "--manuale", manuale)
    stati = {p["pagina"]: p["metadati"] for p in json_di(r).get("pagine", [])}
    chk(r.returncode == 0 and stati == {
        "02-tutorial/2.1 - come-creare-una-prenotazione.md": "assenti",
        "03-riferimenti-tecnici/3.1 - api-prenotazioni.md": "estranei"},
        f"metadati.py pagine inatteso: {stati}")

    dati = tmp / "metadati-tutorial.json"
    scelte = {
        "livello": "intermedio", "ruoli_utente": ["partner tecnologico"], "tecnologie": ["REST"],
        "parole_chiave": ["prenotazione", "API"],
        "argomenti_correlati": ["03-riferimenti-tecnici/3.1 - api-prenotazioni.md"],
        "schema": {"@type": "HowTo", "description": "Come creare una prenotazione.",
                   "step": [{"@type": "HowToStep", "position": 1, "text": "Invia la richiesta."}]},
    }
    dati.write_text(json.dumps(scelte), encoding="utf-8")
    pagina = ["--manuale", manuale, "--pagina", "02-tutorial/2.1 - come-creare-una-prenotazione.md",
              "--dati", str(dati)]

    r = esegui("scrivi", *pagina)
    chk(r.returncode == 4, f"metadati.py scrivi su manuale pubblicato senza --conferma rc={r.returncode} (atteso 4)")

    sbagliate = dict(scelte, ruoli_utente=["PSP"], livello="esperto",
                     schema={"@type": "TechArticle", "description": "x", "step": [], "awards": "x",
                             "fooBar": 1, "about": {"name": "senza tipo"}})
    dati.write_text(json.dumps(sbagliate), encoding="utf-8")
    r = esegui("scrivi", *pagina, "--conferma")
    testo_errori = " ".join(json_di(r).get("errori", []))
    chk(r.returncode == 2 and all(s in testo_errori for s in (
        "'PSP'", "livello", "schema.step", "schema.awards: superata", "schema.fooBar", "schema.about: manca @type")),
        f"metadati.py scrivi non valido: rc={r.returncode}, errori={testo_errori}")
    dati.write_text(json.dumps(dict(scelte, schema={"@type": "WebAPI", "description": "x"})), encoding="utf-8")
    r = esegui("scrivi", *pagina, "--conferma")
    chk(r.returncode == 2 and "non discende da CreativeWork" in r.stdout,
        f"metadati.py scrivi con @type non CreativeWork rc={r.returncode}")

    dati.write_text(json.dumps(scelte), encoding="utf-8")
    r = esegui("scrivi", *pagina, "--conferma", "--dry-run")
    chk(r.returncode == 0 and tut.read_text(encoding="utf-8") == corpo,
        f"metadati.py scrivi --dry-run rc={r.returncode} o ha scritto: {r.stdout}{r.stderr}")
    r = esegui("scrivi", *pagina, "--conferma")
    chk(r.returncode == 0, f"metadati.py scrivi rc={r.returncode}: {r.stdout}{r.stderr}")
    grezzo, dopo = mm.separa(tut.read_text(encoding="utf-8"))
    fm = mm.yaml_carica(grezzo or "")
    chk(dopo.lstrip("\n") == corpo, "metadati.py scrivi: il corpo della pagina è cambiato")
    chk(fm.get("ruoli_utente") == ["Partner Tecnologico"]
        and fm.get("schema", {}).get("name") == "Come creare una prenotazione"
        and fm.get("schema", {}).get("audience") == [{"@type": "Audience", "audienceType": "Partner Tecnologico"}]
        and fm.get("prodotto", {}).get("versione") == "v1.0.0",
        f"metadati.py scrivi: frontmatter inatteso {fm}")

    r = esegui("scrivi", *pagina, "--conferma")
    chk(r.returncode == 3, f"metadati.py scrivi ripetuto rc={r.returncode} (atteso 3)")
    dati.write_text(json.dumps(dict(scelte, livello="avanzato")), encoding="utf-8")
    r = esegui("scrivi", *pagina, "--conferma")
    chk(r.returncode == 4, f"metadati.py scrivi su metadati esistenti senza --forza rc={r.returncode} (atteso 4)")
    r = esegui("scrivi", *pagina, "--conferma", "--forza")
    chk(r.returncode == 0, f"metadati.py scrivi --forza rc={r.returncode}: {r.stdout}{r.stderr}")

    dati_ref = tmp / "metadati-ref.json"
    dati_ref.write_text(json.dumps({
        "livello": "avanzato", "ruoli_utente": ["Partner Tecnologico"], "parole_chiave": ["API"],
        "schema": {"@type": "APIReference", "description": "Riferimento dell'API.", "programmingModel": "REST"},
    }), encoding="utf-8")
    r = esegui("scrivi", "--manuale", manuale, "--pagina", "3.1 - api-prenotazioni.md",
               "--dati", str(dati_ref), "--conferma")
    fm_ref = mm.yaml_carica(mm.separa(ref.read_text(encoding="utf-8"))[0] or "")
    chk(r.returncode == 0 and fm_ref.get("title") == "API"
        and fm_ref.get("schema", {}).get("proficiencyLevel") == "Expert",
        f"metadati.py scrivi su frontmatter estraneo rc={r.returncode}: {fm_ref}")

    r = esegui("valida", "--manuale", manuale, "--vocabolario", str(ridotto))
    chk(r.returncode == 0 and json_di(r).get("errori") == 0,
        f"metadati.py valida rc={r.returncode}: {r.stdout[:400]}")

    r = esegui_tool("esporta.py", ["html", "--radice", str(repo), "--manuale", manuale], repo)
    html_file = repo / json_di(r).get("file", "_") if r.returncode == 0 else None
    chk(html_file is not None and html_file.is_file()
        and "metadati:" not in html_file.read_text(encoding="utf-8"),
        "esporta.py html: il frontmatter dei metadati è finito nella copia HTML")

    tut.write_text(tut.read_text(encoding="utf-8").replace(
        "# Come creare una prenotazione", "# Come si crea una prenotazione"), encoding="utf-8")
    r = esegui("valida", "--manuale", manuale)
    chk(r.returncode == 2 and "schema.name" in r.stdout,
        f"metadati.py valida con titolo cambiato rc={r.returncode} (atteso 2)")
    tut.write_text(tut.read_text(encoding="utf-8").replace(
        "# Come si crea una prenotazione", "# Come creare una prenotazione"), encoding="utf-8")

    return errori


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--solo",
        choices=["tutti", "statici", "tools"],
        default="tutti",
        help="esegue solo i controlli statici, solo i test dei tools, o tutti (predefinito)",
    )
    args = parser.parse_args()

    controlli: list[tuple[str, list[str]]] = []
    if args.solo in {"tutti", "statici"}:
        controlli.append(("Link e percorsi interni", verifica_link()))
        controlli.append(("Conformità SKILL.md (D11)", verifica_skill()))
        controlli.append(("Coerenza processo ↔ template", verifica_coerenza_processo()))
    if args.solo in {"tutti", "tools"}:
        controlli.append(("Test end-to-end tools", verifica_tools()))

    totale_errori = 0
    for nome, errori in controlli:
        if errori:
            totale_errori += len(errori)
            print(f"❌ {nome} ({len(errori)} errori)")
            for e in errori:
                print(f"   - {e}")
        else:
            print(f"✅ {nome}")

    return 1 if totale_errori else 0


if __name__ == "__main__":
    sys.exit(main())
