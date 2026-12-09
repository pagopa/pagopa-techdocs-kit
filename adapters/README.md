# Adapters per harness AI

I sorgenti del kit (`contratto/AGENTS.md` e `procedure/*/SKILL.md`) usano solo
gli standard aperti `AGENTS.md` e [Agent Skills](https://agentskills.io).

Questo modulo fornisce i generatori sottili per le harness che richiedono
percorsi o file di configurazione dedicati. Sono eseguiti da
[`tools/installa.py`](../tools/installa.py); i file generati nei repository dei
manuali non vanno modificati a mano (D7).

| Adapter | Predefinito | File generati nel repo dei manuali | Scopo |
|---|---|---|---|
| `claude` | sì | `.claude/skills/<nome>/` (+ `.kit-installate`) e `.claude/settings.json` (`SessionStart`) | Claude Code non legge `.agents/skills/`; l'hook `SessionStart` esegue `verifica_kit.py` all'avvio |
| `gemini` | sì | `.gemini/settings.json` (`context.fileName` → `AGENTS.md` + `SessionStart`) | Gemini CLI legge `GEMINI.md` di default: punta ad `AGENTS.md` e verifica aggiornamenti del kit all'avvio |
| `copilot` | opzionale | `.github/copilot-instructions.md` | Istruzioni di repository per GitHub Copilot IDE |
| `codex` | opzionale | `.agents/skills/<nome>/agents/openai.yaml` | Metadati UI/policy per Codex |
| `opencode` | opzionale | `.opencode/commands/<nome>.md` (+ `.kit-installate`) | Slash command `/<nome>` per OpenCode (`subagent: true` su `valuta-conformita`) |

Uso da un repository dei manuali:

```bash
python3 kit/tools/installa.py                  # base + claude + gemini
python3 kit/tools/installa.py --adapter all    # base + tutti gli adapter
python3 kit/tools/installa.py --adapter none   # solo base (AGENTS.md + .agents/skills/)
```
