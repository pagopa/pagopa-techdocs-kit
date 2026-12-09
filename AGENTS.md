# AGENTS.md — Sviluppo di `pagopa-techdocs-kit`

> Istruzioni per chi lavora **sul repository del kit**.
>
> ⚠️ **Questo NON è un repository di manuali.** Il contratto operativo dei
> repository dei manuali è [`contratto/AGENTS.md`](contratto/AGENTS.md), dove i
> percorsi iniziano con `kit/...` perché il kit viene montato come submodule
> nella cartella `kit/`. Qui i file corrispondono ai percorsi alla radice
> (`knowledge/...`, `procedure/...`, `tools/...`, `dati/...`, `template/...`).

## Scopo del repository

`pagopa-techdocs-kit` contiene il *come si lavora* per produrre la
documentazione tecnica PagoPA sul Developer Portal con workflow
Human-in-the-Loop (HITL) e framework TechDocs:

- **Brain**: contratto per i repo manuali, knowledge editoriale e di processo,
  procedure (Agent Skills) e dati di processo.
- **Tools**: script deterministici in Python 3.11+ (solo libreria standard).
- **Adapters**: generatori per le harness che richiedono file dedicati oltre
  agli standard aperti `AGENTS.md` e `.agents/skills/`.

Le decisioni di progetto (D1–D13) sono documentate in
[`docs/architettura.md`](docs/architettura.md).

## Mappa delle cartelle

| Percorso | Ruolo |
|---|---|
| `contratto/AGENTS.md` | Contratto installato da `tools/installa.py` alla radice dei repo manuali |
| `knowledge/` | Regole editoriali (`01`), framework TechDocs (`02`), metadati schema.org delle pagine (`03`), revisioni `.docx`, processo HITL (`knowledge/processo/`) |
| `dati/processo/<v>.toml` | Fonte di verità unica per stati, gate, ticket ripetibili/condizionali e artefatti attesi (D8) |
| `dati/metadati.toml` | Profilo dei metadati delle pagine: URL del vocabolario schema.org, sezioni → tipi consigliati, livelli, valori fissi (D13) |
| `procedure/<nome>/SKILL.md` | Tredici Agent Skills conformi allo standard aperto |
| `template/manuale/` | Scheletro di un nuovo manuale (`00-indice.md`, `01..05/`, `_sorgenti/`, `_lavorazione/`) |
| `template/repo/` | File modello opzionali per il bootstrap di nuovi repo manuali (`--init` in `installa.py`) |
| `template/ticket-jira.md` | Elenco ticket del ciclo HITL istanziato da `tools/crea.py` |
| `template/report-conformita.md` | Scheletro del report prodotto da `valuta-conformita` |
| `tools/` | Script Python 3.11+ deterministici (`kitlib.py`, `installa.py`, `verifica_kit.py`, `crea.py`, `stato.py`, `registra.py`, `ticket.py`, `estrai_docx.py`, `esporta.py`, `metadati.py`, `oggi.py`, `verifica.py`) |
| `adapters/` | Adattatori per harness (`claude`, `gemini`, `copilot`, `codex`, `opencode`) invocati da `tools/installa.py` |
| `esempi/` | Repository fittizio di prova (`esempi/repo-manuali-prova/`), drop `.docx`, vocabolario schema.org ridotto per i test offline e scenari S1–G6 (`esempi/README.md`) |
| `docs/` | Architettura e inventario di estrazione |

## Regole di sviluppo del kit

1. **Separazione dall'origine (D5, D10).** Nel kit entrano solo le regole in
   vigore in forma generale. Non inserire cronologie storiche, note di
   transizione, riferimenti a manuali reali o chiavi JIRA di singoli prodotti.
2. **Una sola fonte per il processo (D8).** Gate, ticket ripetibili/condizionali,
   stati del manuale e mappa ticket → artefatto stanno in
   `dati/processo/<versione>.toml`. Non codificare i gate nella prosa delle
   procedure. Modifiche non retrocompatibili ai gate richiedono una nuova
   versione (`<nuova>.toml`), non la modifica di `1.0.toml`. Mantenere
   allineati `dati/processo/1.0.toml` e `template/ticket-jira.md`.
3. **Procedure come Agent Skills neutre (D6, D11).** In `procedure/<nome>/SKILL.md`:
   - usa solo i sei campi frontmatter dello standard (`name`, `description`,
     `license`, `compatibility`, `metadata`, `allowed-tools`);
   - `name` in `[a-z0-9-]`, identico al nome della cartella;
   - descrivi gli input a parole, senza segnaposto proprietari (`$ARGUMENTS`);
   - cita altre procedure per nome (`indice`, non `/indice` né `$indice`);
   - verifica nel testo le precondizioni della procedura;
   - esprimi le integrazioni esterne come *capacità* richieste alla harness
     (es. scrittura su JIRA), mai tramite credenziali o nomi di tool MCP fissi.
4. **Confine brain / tools (D9).** Tutto ciò che, a parità di input, deve
   produrre lo stesso risultato deterministico va in `tools/` (Python 3.11+,
   solo libreria standard, non interattivo, con `--radice` e `--dry-run` se
   scrive, e codici di uscita documentati nella docstring).
5. **Adapters e file generati (D7).** Nessun contenuto specifico di una singola
   harness va nei sorgenti `contratto/` o `procedure/`. Le differenze di harness
   (`.claude/skills/`, `.gemini/settings.json`, `.github/copilot-instructions.md`,
   `agents/openai.yaml`, `.opencode/commands/`) vivono in `adapters/` e sono
   applicate da `tools/installa.py`.
6. **Non sporcare gli esempi.** Non lasciare file generati o modifiche di prova
   dentro `esempi/repo-manuali-prova/`: esegui test e prove su una copia
   temporanea.

## Verifica automatica

Dopo ogni modifica a contratto, knowledge, procedure, dati, template, adapter o
tools, esegui dalla radice del kit:

```bash
python3 tools/verifica.py
```

Lo script controlla link e percorsi interni, conformità delle `SKILL.md` allo
standard, coerenza tra `dati/processo/1.0.toml` e `template/ticket-jira.md`, e
esegue i test end-to-end dei tool su una copia temporanea di
`esempi/repo-manuali-prova/`.
