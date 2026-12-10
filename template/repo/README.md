# Repository dei manuali tecnici PagoPA

Questo repository ospita la documentazione tecnica dei prodotti PagoPA per il
[Developer Portal](https://developer.pagopa.it), sviluppata con il kit
[`pagopa-techdocs-kit`](kit/README.md) in modalità Human-in-the-Loop (HITL).

## Struttura

```
.
├── kit/                              ← submodule di pagopa-techdocs-kit
├── AGENTS.md                         ← generato dal kit (non modificare a mano)
├── .agents/skills/                   ← generato dal kit (non modificare a mano)
├── techdocs.toml                     ← configurazione push su GitHub (facoltativo)
├── _esportazione/                    ← copie HTML locali per la revisione (esclusa da git)
└── <prodotto>/<manuale>/<versione>/  ← manuali (es. prodotto-a/manuale-integratori/v1.0.0/)
```

## Clonazione

```bash
git clone --recurse-submodules <url-repository>
# oppure, se già clonato:
git submodule update --init
```

## Uso quotidiano

Avvia la tua harness AI dalla radice di questo repository. L'agente legge
`AGENTS.md` e attiva le procedure del kit su richiesta in linguaggio naturale
(oppure con l'invocazione prevista dalla harness).

- **Stato dei manuali:** `python3 kit/tools/stato.py`
- **Nuovo manuale:** chiedi la procedura `nuovo-manuale` indicando prodotto,
  titolo del manuale, versione e chiave dell'epica JIRA.
- **Ciclo di lavoro:** Gap analysis (`gap-analysis`) → Proposta indice
  (`indice`) → Redazione (`redigi`) → Avvio revisione (`avvia-revisione`) →
  Esportazione HTML (`esporta`) → Analisi `.docx` (`revisione`) →
  Pubblicazione (`pubblicato-in-prod`) → Conformità (`valuta-conformita`).

## Aggiornare il kit

A inizio sessione l'ambiente (tramite hook `SessionStart` su Claude/Gemini,
oppure su iniziativa dell'agente secondo `AGENTS.md` sulle altre harness come
Copilot o OpenCode) può eseguire `kit/tools/verifica_kit.py` per controllare con
un `git fetch` in sola lettura se esistono nuove versioni di `kit/` o file
disallineati: **non modifica nulla** senza tua conferma esplicita.

Per avviare verifica e aggiornamento guidato puoi chiedere la procedura
`aggiorna-kit` (o usare `/aggiorna-kit` nelle harness che supportano gli slash
command) oppure eseguire i comandi direttamente:

```bash
python3 kit/tools/verifica_kit.py
cd kit
git fetch && git checkout <versione>
cd ..
python3 kit/tools/installa.py --aggiorna
```
