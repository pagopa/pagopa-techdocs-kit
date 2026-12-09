# Architettura del kit — documento di progetto

> Passaggio di consegne della sessione di progettazione del 2026-10-07, svolta
> nel repository di origine `~/pagopa-manuali-copilot` (contesto APPLICAZIONE).
> Chi riprende il lavoro in una nuova sessione parte da qui: questo file è
> l'unica memoria della discussione.

## 1. Obiettivo

Costruire, a partire da ciò che l'applicazione di produzione dei manuali
PagoPA ha dimostrato di funzionare, un **kit indipendente dalla harness**:
knowledge, procedure (skill/comandi) e tools utilizzabili da qualsiasi agente
(Claude Code, Copilot, Codex, Gemini CLI…) senza duplicazioni e senza
conoscenza intrappolata in file letti da una sola harness. **Nessuna harness
e nessun modello sono di riferimento**: l'adozione aziendale più probabile è di
harness diverse da Claude Code, con modelli Claude o di altri fornitori (D11).

Il kit è una **ripartenza pulita**, non una migrazione: contiene le regole che
valgono oggi, non la storia di come ci si è arrivati, e non ha alcun legame con
i manuali già in lavorazione (D5, D10).

## 2. Decisioni prese

| # | Decisione | Motivo |
|---|---|---|
| D1 | **Due repository**: il kit (questo) e i repository dei manuali, che lo usano. | Il kit deve essere riusabile da altri team e progetti, separato dai contenuti. |
| D2 | **Repository vergine**: nessuna copia d'ufficio del repository di origine e nessun file di manuale. Knowledge, processo e procedure vengono **estratti** in modo deliberato, uno alla volta, e distillati (D5). | Non ereditare d'ufficio accoppiamenti e duplicazioni; non contaminare le attività in corso nel repository di origine. |
| D3 | Il repository di origine **non viene toccato**: è solo la fonte da cui si leggono le regole, e non verrà migrato (D10). | Ci sono manuali attivi (es. Authentic Sources in revisione, gate 21.5.2 aperto), che proseguono con le regole dell'origine. |
| D4 | La **memoria personale non va nel repository**: il kit è la base di partenza condivisa, e ciascuno costruisce la propria memoria in modo indipendente. Ciò che si condivide ed evolve sono i prompt. | Separare l'evoluzione condivisa del kit dalle preferenze del singolo. |
| D5 | **Tutto entra nel kit — knowledge, processo HITL e procedure — distillato**: si porta la regola in vigore, scritta come se fosse sempre stata così. Non entrano: storico delle versioni e cronologie (es. «Storico delle versioni» di `04`, versioni 3.5–3.7 del template ticket), note di transizione («fino alla v1.6 era F3.5», «i ticket già aperti non si rinominano»), punti aperti e divergenze motivate, riferimenti a manuali, epiche e decisioni di questo workspace (`DPC-750`, cartelle `v1.0` «legacy valide»). Restano i **casi generali** che ogni adottante incontra, riscritti in forma generale (es. nuova versione di un manuale nato fuori dal processo). Fra due fonti incoerenti si sceglie la regola giusta, senza annotare la divergenza. La parità perfetta con l'origine **non è un obiettivo**. | Il kit è uno strato nuovo e indipendente: portarsi dietro revisioni, incertezze e chiarimenti lo legherebbe alla lavorazione attuale. |
| D6 | **Integrazioni esterne tramite la harness** (es. Jira via MCP Atlassian), non tramite tools del kit con credenziali proprie. Le procedure dichiarano la **capacità** richiesta (es. «scrittura su Jira»), non i nomi dei tool MCP, che variano per prefisso da una harness all'altra. Riferimento operativo: GitHub Copilot CLI è già autenticata con l'MCP Atlassian. | Il kit non gestisce credenziali; ogni harness fornisce la capacità con i propri mezzi. |
| D7 | **Il repository dei manuali usa il kit come git submodule**, fissato a un tag, nella cartella `kit/`. Un tool del kit (`tools/installa`) genera nel repository dei manuali i file che le harness leggono (`AGENTS.md`, `.agents/skills/`, ed eventuali adapter specifici di una harness): file generati, mai modificati a mano. Scartati il path configurato e la copia installata. | Le harness scoprono comandi e istruzioni solo dentro il progetto, e alcune (Copilot, Codex) limitano la lettura al workspace: la knowledge deve stare nel repository, con percorsi relativi. Il submodule fissa la versione in git senza duplicare il kit. Una copia installata reintrodurrebbe la deriva; un path esterno non sarebbe né leggibile da tutte le harness né riproducibile. |
| D8 | **La versione del processo è separata dalla versione del kit.** Il processo del kit parte dalla **sua prima versione**, senza ereditare la numerazione dell'origine (v1.7). Ogni manuale dichiara nel frontmatter di `stato-manuale.md` il processo che segue (es. `processo: "1.0"`), scritto alla nascita del manuale; il kit mantiene `dati/processo/<versione>.toml` per ogni versione ancora in uso da almeno un manuale; tools e procedure leggono gate, ticket ripetibili e artefatti attesi dalla versione dichiarata. La griglia di conformità fa parte del processo e segue la stessa versione. I dati sono in TOML, letto dalla libreria standard di Python (`tomllib`). Il passaggio di un manuale a un processo più recente è una procedura esplicita. Ne segue un vincolo: **nessuna procedura codifica i gate nella prosa**. | Con un submodule c'è un solo kit per repository, ma i manuali di uno stesso repository sono in fasi diverse: il legame deve essere per manuale. Così il kit si aggiorna liberamente (correzioni a tools, procedure, adapters) senza cambiare i gate a metà ciclo. |
| D9 | **Confine brain / tools**: un passo diventa tool se, a parità di input, ha un solo risultato corretto e verificabile; resta nel brain se richiede di leggere il contenuto, scegliere, chiedere all'umano o usare un'integrazione esterna (D6). I casi misti si dividono: il tool rileva, il brain decide. I tools non sono interattivi (il brain fa le domande e poi chiama il tool con argomenti espliciti), hanno `--dry-run`, restituiscono codice di uscita e output strutturato, ricevono la radice del repository dei manuali come argomento, e sono scritti in Python 3.11 o successivo con la sola libreria standard. Ripartizione iniziale nel §4.1. | Più harness significa più modelli che interpretano la stessa prosa: ciò che è meccanico deve dare sempre lo stesso risultato. La prosa attuale lo segnala già quando impone «ottieni la data eseguendo il comando di sistema» o «copia integralmente e verbatim». |
| D11 | **Procedure come Agent Skills (`SKILL.md`), sul solo standard aperto, senza harness di riferimento.** Ogni procedura è `procedure/<nome>/SKILL.md` con i soli sei campi dello standard ([agentskills.io](https://agentskills.io/specification)): `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`. `tools/installa` le pubblica in `.agents/skills/`, letta nativamente da Copilot CLI, Codex e Gemini CLI; per le harness che non la leggono (es. Claude Code, che legge solo `.claude/skills/`) si aggiunge un adapter opzionale. Regole di scrittura: (a) `name` in `a-z0-9-`, uguale alla cartella (`valuta-conformità` → `valuta-conformita`); (b) l'input si descrive a parole, senza segnaposto di una harness (`$ARGUMENTS`); (c) ogni procedura di fase **verifica nel testo le proprie precondizioni**, perché tutte le harness possono attivarla da sole e solo alcune permettono di impedirlo; dove possibile, l'adapter disattiva l'attivazione automatica in aggiunta, non in sostituzione; (d) la knowledge cita una procedura per nome («la procedura `nuova-versione`»), mai con la sintassi d'invocazione (`/`, `$`), che varia; (e) i tools restano in `kit/tools/`, condivisi, non duplicati nelle `scripts/` delle singole procedure; (f) nessuna procedura presuppone un modello specifico: ciò che deve dare sempre lo stesso risultato va nei tools (D9); (g) le procedure sono skill, **non agenti**: gli agenti non hanno un formato comune fra harness e girano in un contesto isolato, inadatto ai gate umani del processo. Eseguire una skill come agente è un'opzione degli adapter dove la harness la offre, candidata per le analisi in sola lettura che restituiscono un rapporto (es. `valuta-conformita`, per indipendenza dal contesto che ha scritto il manuale). | Verifica del 2026-10-07 sulle documentazioni ufficiali: `SKILL.md` è letto da Claude Code, Copilot CLI, Codex e Gemini CLI, ma cartelle, invocazione esplicita, argomenti e controllo dell'attivazione automatica differiscono. Lo standard comune è ciò che resta valido qualunque harness venga adottata. |
| D10 | **Nessun legame fra il kit e l'origine.** Il kit non gestirà mai manuali iniziati prima di lui: l'origine non lo adotta, non c'è cutover, non c'è doppia manutenzione da sincronizzare né registro di porting. I manuali che usano il kit nascono sul kit. | Conseguenza di D5: un kit senza storia non può prendere in carico cicli avviati con regole diverse, e non deve contenere compatibilità con il passato. |
| D12 | **Esportazione senza GitBook: HTML locale per il copia-incolla, push configurabile delle sorgenti.** Esce la pubblicazione GitBook dell'origine (repository annidato `_pubblicazione/`, `SUMMARY.md`); esce `preview.py`. (a) L'HTML è **un unico file per manuale**, scritto in `_esportazione/` alla radice del repository dei manuali, **solo locale** (la cartella si esclude da git da sé): serve a copiarlo e incollarlo in un Google Doc per la revisione, finché non ci sarà una procedura che crei il documento via MCP (D6). (b) I capitoli **mantengono i tag GitBook** `{% … %}`; le trasformazioni restano quelle documentate in `knowledge/revisioni-docx.md`. (c) La conversione è un **convertitore Markdown nel kit**, con la sola libreria standard (D9), che copre il sottoinsieme ammesso dal manuale editoriale; niente `pandoc`. (d) I diagrammi **mermaid** restano codice, preceduto da un avviso: l'immagine la inserisce a mano chi crea il documento. (e) Il **push** riguarda solo il repository dei manuali, sul remote e sul branch dichiarati in `techdocs.toml` alla radice; il tool verifica e spinge, il commit e il suo messaggio restano al brain, con la conferma dell'utente; mai push forzati. Il flusso delle revisioni stakeholder (`.docx` dal documento condiviso, `estrai_docx.py`) non cambia. Tool `tools/esporta.py`, procedura `esporta`. | Indicazioni dell'utente del 2026-10-07 e 2026-10-08: l'HTML ha un uso solo locale, e senza GitBook la parte di pubblicazione dell'origine non ha più scopo. HTML statico e immagini incorporate si incollano in Google Docs senza perdite inattese; un SVG di mermaid no, e renderlo in PNG richiederebbe Node su ogni macchina. |
| D13 | **Metadati semantici delle pagine con il vocabolario schema.org, senza LLM né database vettoriale nel kit.** La procedura `aggiungi-metadati` arricchisce i capitoli con un frontmatter (classificazione TechDocs, ruoli utente, parole chiave, blocco JSON-LD schema.org). (a) **Il modello della harness sceglie** (tipo, proprietà, livello, ruoli, parole chiave): niente chiamate a un'API LLM con chiavi proprie (D6) né ricerca semantica su un database vettoriale; il recupero dei tipi pertinenti diventa un'interrogazione lessicale e strutturale del vocabolario (`cerca`, `descrivi`). (b) **Il tool fa il resto** (D9): scarica a ogni esecuzione l'ultima versione del vocabolario dall'URL ufficiale (ETag, cache locale `_cache/` fuori da git), aggiunge i valori fissi o derivati (identità del manuale, titolo, editore, lingua, data di sistema), valida tipi e proprietà su domini, range, `supersededBy` e `pending`, e scrive il frontmatter in un sottoinsieme di YAML che sa rileggere, con la sola libreria standard. (c) I **ruoli** si scelgono solo fra i `ruoli_utente` dichiarati del manuale, mai dal testo. (d) Profilo dei campi e mappa sezione → tipi consigliati in `dati/metadati.toml`, fuori dal processo: la procedura non è un ticket né un gate, e non cambia `dati/processo/1.0.toml`. (e) Esce l'aggiornamento dei `data-roles` in `SUMMARY.md`, che senza GitBook (D12) non ha più destinatario. | Indicazione dell'utente del 2026-12-09, a partire da un'applicazione esistente di iniezione del frontmatter (LLM con RAG su schema.org). Nel kit il modello è già quello della harness, e ciò che deve essere sempre uguale (vocabolario, validazione, scrittura) non può dipendere da quale modello interpreta la prosa. |

## 3. Diagnosi del repository di origine

Riferimento: `~/pagopa-manuali-copilot`, HEAD `a32f97a0fa29f049d086846e3cc2ec6444dbc218`,
letto nel suo working tree del 2026-10-07 (19 file modificati e due comandi mai
committati, `nuova-versione.md` e `aggiorna-ticket.md`). È la **fonte** da cui
si distillano le regole in vigore (D5), non una baseline da cui migrare: il kit
non ha bisogno che l'origine sia committata.

Gli script dell'origine ricavano la radice del workspace dalla propria posizione
(`esporta.py`, `preview.py`: `Path(__file__).parent`) o da `CLAUDE_PROJECT_DIR`,
una variabile di Claude Code (`stato-ticket.py`): spostati nel kit, devono
riceverla come argomento (D9).

Dove la conoscenza è oggi legata alla harness:

| Dove | Cosa contiene davvero | Problema |
|---|---|---|
| `CLAUDE.md` | Contratto operativo: regole non negoziabili, identità del manuale, gate | Letto solo da Claude Code; `.github/copilot-instructions.md` ne è un parallelo che può divergere |
| `.claude/commands/*.md` (13 file) | Procedure **e** regole di dominio (es. reverse-mapping dei costrutti in `revisione.md`, citato come fonte da `redigi.md`) | Conoscenza che esiste solo dentro un comando, in sintassi della harness (`$ARGUMENTS`, frontmatter) |
| `.claude/hooks/stato-ticket.py` | Processo HITL codificato: mappa ticket → artefatto, gate bloccanti, famiglia 21.5.N, regole di eredità | Il processo è descritto due volte (Python e `04-Processo-HITL.md`); l'aggancio `SessionStart` non esiste in tutte le harness |
| `knowledge/*.md` | Manuale editoriale, TechDocs, griglia di conformità, processo HITL, template | Sostanzialmente già neutro; contiene però riferimenti a percorsi `.claude/` |
| Memoria utente di Claude Code (fuori repo) | Decisioni editoriali e di progetto | Invisibile a ogni altra harness e a ogni altro utente |
| `/contesto` | Stato della conversazione | Esiste solo nella sessione |

## 4. Architettura proposta: tre strati

| Strato | Cos'è | Chi lo esegue |
|---|---|---|
| **Brain** | Testo: contratto, knowledge, procedure, dati di processo | Lo **interpreta** il modello |
| **Tools** | Script deterministici | Li **esegue** la macchina, identici per ogni harness |
| **Adapters** | File sottili specifici di una harness (comandi Claude, prompt Copilot, hook) | La harness, che li usa solo come punto di aggancio al brain |

Principi:

- **Il deterministico va nei tools.** Ciò che oggi è prosa meccanica (es. gran
  parte di `nuova-versione.md`: creare la cartella sorella, normalizzare il
  semver, copiare capitoli e `_sorgenti/`, azzerare stato e registro, generare
  i ticket) diventa script. Nel brain resta solo ciò che richiede giudizio:
  prerequisiti, domande all'umano, segnalazione delle anomalie. Più harness
  significa più modelli che interpretano la stessa prosa: uno script non varia.
- **Le funzioni proprie di una harness sono una comodità, non un requisito.** Il brain dice «a
  inizio sessione esegui `tools/stato`»; l'hook `SessionStart` di Claude Code è
  solo un'automazione di quel passo.
- **Una sola fonte per il processo.** Gate, ticket-tipo e mappa ticket →
  artefatto stanno in un file di dati (TOML), letto sia dai tools sia dalle
  procedure.
- **Gli adapters sono generati** dalle procedure, per non divergere.
- **Entry point neutro**: `AGENTS.md` come contratto. Una harness che non lo
  legge nativamente riceve un adapter che vi rimanda (Claude Code lo legge in
  assenza di `CLAUDE.md`).
- **Nessun modello di riferimento.** Le procedure devono funzionare con modelli
  diversi: meno determinismo si chiede alla prosa, meno il risultato dipende da
  chi la interpreta (D9, D11).

Struttura di massima (ipotesi, da raffinare):

```
pagopa-techdocs-kit/
  AGENTS.md          istruzioni per chi lavora SUL kit (non il contratto)
  contratto/         AGENTS.md dei repository dei manuali: copiato da
                     tools/installa alla loro radice, percorsi kit/…
  knowledge/         ciò che è vero: stile, TechDocs, griglia, processo HITL
  procedure/         come si fa: una Agent Skill per flusso, procedure/<nome>/SKILL.md
                     (gap-analysis, indice, redigi, revisione, nuovo-manuale,
                     nuova-versione, valuta-conformita, …) — D11
  dati/              processo come dati: gate, ticket-tipo, mappa artefatti, sezioni
                     (dati/processo/<versione>.toml, una per versione in uso — D8)
  template/          template di manuale, report, ticket
  tools/             script: esporta (HTML e push), stato, registra, scaffold, …
  adapters/          generatori dei file per Claude Code, Copilot, …
```

### 4.1 Ripartizione iniziale brain / tools (D9)

| Destinazione | Cosa (dai comandi e script dell'origine) |
|---|---|
| **Tools** | `stato` (ex hook `stato-ticket.py`); scaffold di `nuovo-manuale` (copia del template, inizializzazione di `stato-manuale.md`, generazione di `ticket-jira.md`); passi 4–9 di `nuova-versione` (copie condizionate, rigenerazione di stato e ticket con epica ereditata, traccia nella versione precedente); scrittura delle righe del «Ciclo di vita» con data di sistema (`avvia-revisione`, `pubblicato-in-prod`); `esporta` (HTML e push, D12); verifica dei link |
| **Misti** — il tool rileva, il brain decide | passo 10 di `nuova-versione` (censimento dei riferimenti alla versione precedente); precondizioni di `avvia-revisione`; individuazione del prossimo `DPC-XXX` e scrittura della chiave in `aggiorna-ticket` (la creazione su Jira resta alla harness, D6) |
| **Brain** | `gap-analysis`, `indice`, `redigi`, `revisione`, `valuta-conformità`, `contesto` |

Formato delle procedure: `SKILL.md` (D11).

| Harness | Cartella di progetto | Invocazione esplicita | Argomenti | Attivazione automatica disattivabile |
|---|---|---|---|---|
| Copilot CLI | `.github/skills/`, `.claude/skills/`, `.agents/skills/` | `/nome` | non documentati | non documentato |
| Codex | `.agents/skills/` | `$nome`, `/skills` | non documentati | sì (`agents/openai.yaml`) |
| Gemini CLI | `.gemini/skills/`, `.agents/skills/` | no (il modello la attiva, l'utente conferma) | no | no |
| Claude Code | `.claude/skills/` | `/nome` | `$ARGUMENTS` | sì (`disable-model-invocation`) |

Rilevato il 2026-10-07 sulle documentazioni ufficiali; da riverificare prima
di scrivere gli adapter.

## 5. Tre livelli di memoria

| Livello | Dove vive | Esempi dalla memoria attuale (classificazione **proposta, da confermare**) |
|---|---|---|
| Regole condivise (evolvono con i prompt) | Kit | casing `pagoPA` / `PagoPA`; attore non-AI = TDPM nel registro iterazioni |
| Decisioni di manuale / di progetto | Repository dei manuali (es. `_lavorazione/` del manuale) | niente stime di durata (direttiva stakeholder 2026-07-28, Relying Parties); forma canonica «IT-Wallet»; bug GitBook in `/esporta`; decisione aperta sulla condivisione di `_sorgenti/` — tutte dell'origine, dove **restano** (D10) |
| Memoria personale | Per utente, fuori da git | nessuna delle attuali, a rigore |

Ipotesi (non decisa): una convenzione neutra per la memoria personale, es. una
cartella locale ignorata da git (`.memoria/`) che le procedure leggono e
aggiornano; chi preferisce usa la memoria nativa della propria harness.

## 6. Il processo nel kit

Il processo HITL esiste oggi in quattro forme, tenute coerenti a mano:

| Forma | Oggi | Nel kit |
|---|---|---|
| **Descrizione** — fasi F0–F5, F3.7, F4.5, ruoli, RACI, griglia di conformità | `knowledge/04-Processo-HITL.md` (v1.7), `knowledge/03-griglia-conformita.md` | `knowledge/processo/` |
| **Dati** — gate, ticket-tipo, mappa ticket → artefatto, stati del ciclo di vita | sparsi tra `knowledge/_template-ticket-jira.md` e il codice di `.claude/hooks/stato-ticket.py` | `dati/` — **unica fonte** |
| **Procedure di governance** | comandi `avvia-revisione`, `pubblicato-in-prod`, `valuta-conformità`, `aggiorna-ticket`, parte ticket di `nuovo-manuale` / `nuova-versione` | `procedure/` |
| **Verifica automatica** | `stato-ticket.py` via hook `SessionStart` | `tools/stato`; l'hook diventa un adapter |

### 6.1 Processo 1.0: scelte rispetto all'origine

Il processo del kit nasce come versione 1.0 (D8) e, per D5, non eredita la
numerazione né le convenzioni legate alla board dell'origine:

- **ticket numerati nell'ordine di esecuzione**: approvazioni esterne `20.N`,
  approvazione finale 21, pubblicazione 22, attestazione di pubblicazione 23,
  attestazione di conformità 24, remediation 25. Gate: 6, 8, 21 e i `20.N`;
- **progetto JIRA ricavato dall'epica**: il segnaposto dei ticket da creare è
  `<PROGETTO>-XXX`, con `<PROGETTO>` preso dalla chiave dell'epica; nessuna
  chiave fissa;
- **tipo di issue `Task`** per tutti i ticket, approvazioni comprese;
- **artefatti distinti per i ticket 7 e 8** (`proposta-indice-*`,
  `parere-indice-*`) e per il 6 (risposte o decisioni SME);
- **colonna «Descrizione» nel registro iterazioni**, che deve dire che cosa è
  cambiato e perché (è la fonte del changelog); l'attore non-AI si scrive con il
  ruolo, mai `n/d`;
- **il contesto `contesto` non diventa una procedura**: le procedure chiedono il
  manuale come input, la scoperta e la validazione dei manuali sono in
  `tools/kitlib.py`.

Corrispondenza con i contesti di `/contesto` dell'origine: APPLICAZIONE e
PROCESSO diventano lavoro sul repository del kit; MANUALE diventa lavoro su un
repository di manuali che usa il kit.

Integrazioni esterne (D6): Jira (creazione e sincronizzazione ticket, epica per
prodotto) passa dall'MCP Atlassian della harness. Da censire le altre
integrazioni con lo stesso criterio (GitBook, sorgenti delle revisioni `.docx`).

## 7. Vincoli di estrazione

- **Si distilla, non si copia** (D5). Ogni elemento estratto si rilegge per
  togliere storia, transizioni, punti aperti e riferimenti all'origine; dove
  due fonti dell'origine divergono, si sceglie la regola corretta (es. i gate:
  vale `{6, 8, 22}` dell'hook, non l'elenco di `CLAUDE.md`).
- **Riferimenti incrociati per percorso.** Knowledge, procedure e tools si
  citano per path: nel kit serve una verifica dei link.
- **Layout dei manuali**: il kit adotta `<prodotto>/<manuale>/<versione>/` con
  versione in semver completo, senza la compatibilità per le cartelle `v1.0`
  dell'origine. L'export verso GitBook ha un bug noto sui path dei capitoli,
  da risolvere nel kit e non da ereditare.
- **Nessuna dipendenza dall'origine** (D10): l'origine continua per conto suo,
  le sue modifiche successive non vanno portate nel kit, e lo stato di commit
  dell'origine non riguarda il kit.

## 8. Domande aperte

1. ~~Come il repository dei manuali usa il kit~~ → **D7** (submodule in `kit/`).
2. ~~Versionamento del kit e manuali in corso~~ → **D8**.
3. ~~Confine brain / tools~~ → **D9**.
4. **Classificazione delle memorie** della §5: da confermare.
5. **Memoria personale**: convenzione `.memoria/` o solo memoria nativa della harness?
6. ~~Formato delle procedure~~ → **D11**.
7. **Manuale di prova** per testare i tools: con D10 non può essere un manuale
   dell'origine; serve un manuale fittizio di proprietà del kit (es. in
   `esempi/` o nei test).
8. ~~Versioni~~ → **D8**: la griglia segue la versione di processo.
9. **Governance del kit**: chi approva una modifica al processo, ora che diventa
   un rilascio del kit? Il RACI attuale copre le decisioni sui manuali; da
   verificare se copre anche le modifiche al processo stesso.
10. ~~Baseline e cutover~~ → **D10**: nessun cutover, nessuna baseline.

## 9. Prossimi passi

1. ~~Rispondere alle domande aperte 1–3~~ — fatto il 2026-10-07: D7, D8, D9.
2. Definire l'inventario completo del repository di origine: per ogni file, la
   destinazione (brain / dati / tools / adapter / repo manuali / memoria).
   Prima stesura il 2026-10-07: [`inventario.md`](inventario.md), rivista lo
   stesso giorno dopo D5 (distillazione) e D10 (nessun legame).
3. Estrarre il primo elemento verticale end-to-end (proposta: una procedura
   semplice, es. `indice`) e validarlo su **almeno due harness diverse da
   Claude Code** (es. Copilot CLI, già autenticata con l'MCP Atlassian, e
   Codex), possibilmente con modelli diversi, prima di estrarre il resto.
   Materiale pronto il 2026-10-07: `contratto/AGENTS.md`, `knowledge/01` e `02`,
   `procedure/indice/`, `template/manuale/`, `tools/installa.py` e il
   repository di prova con la guida di validazione in
   [`esempi/README.md`](../esempi/README.md). Validato il 2026-10-07: tutti gli
   scenari superati (riportato dall'utente).
4. Estrarre il resto in blocchi, nell'ordine delle dipendenze, con commit e
   scenari di validazione per ciascuno in `esempi/README.md`:
   - ~~**Blocco 1 — fondamenta del processo**~~ (`6c88ce4`): knowledge di
     processo, `dati/processo/1.0.toml`, template di stato, ticket e report,
     tools `stato.py` e `registra.py`. Scenari B1–B4;
   - ~~**Blocco 2 — creazione**~~ (`2291351`): `nuovo-manuale`,
     `nuova-versione`, `aggiorna-ticket`, tools `crea.py` e `ticket.py`.
     Scenari C1–C7;
   - ~~**Blocco 3 — fasi editoriali**~~ (`29fb69b`): `gap-analysis`, `redigi`,
     `knowledge/revisioni-docx.md`, `tools/oggi.py`. Scenari D1–D5;
   - ~~**Blocco 4 — revisione e chiusura**~~ (`c00f152`): `avvia-revisione`,
     `revisione`, `pubblicato-in-prod`, `valuta-conformita`,
     `tools/estrai_docx.py`. Scenari E1–E7;
   - ~~**Blocco 5 — esportazione**~~: progettato il 2026-10-08 (D12),
     procedura `esporta`, `tools/esporta.py`, `techdocs.toml`; aggiornati
     `knowledge/revisioni-docx.md`, contratto, template della gap analysis di
     revisione e ticket 16. Scenari F1–F7.
5. ~~Riscrivere il `README.md` del kit~~ — fatto il 2026-10-08: installazione,
   creazione di un manuale, processo con tutte le procedure, revisione con gli
   stakeholder, push su GitHub, tools.
