<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo/pagopa-techdocs-kit-dark.svg">
    <img src="docs/assets/logo/pagopa-techdocs-kit-light.svg" alt="PagoPA TechDocs Kit" width="560">
  </picture>
</p>

<p align="center">
  <strong>Il kit per scrivere la documentazione tecnica PagoPA con agenti AI e controllo umano.</strong>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Zero dipendenze" src="https://img.shields.io/badge/dipendenze-solo%20stdlib-00C5CA">
  <img alt="AGENTS.md" src="https://img.shields.io/badge/standard-AGENTS.md-0066CC">
  <img alt="Agent Skills" src="https://img.shields.io/badge/Agent%20Skills-13%20procedure-0066CC">
  <img alt="Processo HITL 1.0" src="https://img.shields.io/badge/processo%20HITL-1.0-17324D">
  <a href="LICENSE"><img alt="Licenza CC BY-NC 4.0" src="https://img.shields.io/badge/licenza-CC%20BY--NC%204.0-EF9421?logo=creativecommons&logoColor=white"></a>
  <a href="https://developer.pagopa.it"><img alt="Developer Portal" src="https://img.shields.io/badge/pubblica%20su-Developer%20Portal-0066CC"></a>
</p>

<p align="center">
  <a href="#come-funziona">Come funziona</a> ·
  <a href="#installazione-in-un-repository-dei-manuali">Installazione</a> ·
  <a href="#creare-un-manuale">Creare un manuale</a> ·
  <a href="#il-processo">Il processo</a> ·
  <a href="#struttura-del-kit">Struttura</a> ·
  <a href="#licenza">Licenza</a>
</p>

---

# PagoPA TechDocs Kit

Prodotto della **Service Line Portals & Tools** di **PagoPA**, creato per
sviluppare in modalità Human-in-the-loop la documentazione tecnica dei prodotti PagoPA per il **[Developer Portal](https://developer.pagopa.it)**.

<table>
  <tr>
    <td width="33%" valign="top">
      <h3>🧠 Brain</h3>
      Contratto operativo dell'agente, knowledge editoriale (framework TechDocs) e di processo (HITL), tredici procedure come Agent Skills.
    </td>
    <td width="33%" valign="top">
      <h3>🛠️ Tools</h3>
      Script Python deterministici, solo libreria standard: stesso risultato con qualunque harness e modello.
    </td>
    <td width="33%" valign="top">
      <h3>🔌 Adapters</h3>
      Claude Code, Gemini CLI, GitHub Copilot, Codex e OpenCode partono dagli stessi sorgenti.
    </td>
  </tr>
</table>


Il kit è **indipendente dalla harness e dal modello**: lo stesso impianto
funziona con qualunque ambiente che legga gli standard aperti `AGENTS.md` e
[Agent Skills](https://agentskills.io) — GitHub Copilot CLI, Codex, Gemini CLI,
Claude Code, OpenCode e altri.

Contiene il *come si lavora*: il contratto operativo dell'agente AI, la
knowledge editoriale (framework TechDocs) e di processo (workflow HITL), le
procedure, i template e i tools deterministici. **Non contiene manuali**: i
manuali vivono in repository separati che includono il kit come submodule.

> [!NOTE]
> **Stato: estrazione completa.** Contratto, knowledge, processo HITL 1.0, le
> tredici procedure e i tools sono nel kit. La procedura `indice` è validata su
> più harness; gli scenari dei blocchi 1–5 e dei metadati sono da provare (vedi
> [`esempi/README.md`](esempi/README.md)).

## Indice

- [Come funziona](#come-funziona)
- [Requisiti](#requisiti)
- [Harness compatibili](#harness-compatibili)
- [Installazione in un repository dei manuali](#installazione-in-un-repository-dei-manuali)
- [Creare un manuale](#creare-un-manuale)
- [Il processo](#il-processo)
- [Revisione con gli stakeholder](#revisione-con-gli-stakeholder)
- [Metadati semantici delle pagine](#metadati-semantici-delle-pagine)
- [Salvare il lavoro su GitHub](#salvare-il-lavoro-su-github)
- [Stato dei manuali](#stato-dei-manuali)
- [Aggiornare il kit](#aggiornare-il-kit)
- [Struttura del kit](#struttura-del-kit)
- [Per chi sviluppa il kit](#per-chi-sviluppa-il-kit)

## Come funziona

```
repository-manuali/
├── kit/                    ← questo repository, come git submodule
├── AGENTS.md               ← generato dal kit: il contratto che l'agente legge a ogni sessione
├── .agents/skills/         ← generato dal kit: le procedure, una cartella ciascuna
├── .claude/skills/         ← generato di default (adapter Claude Code)
├── .gemini/settings.json   ← generato di default (adapter Gemini CLI: punta ad AGENTS.md)
├── techdocs.toml           ← configurazione del push su GitHub (facoltativo)
├── _esportazione/          ← copie HTML dei manuali, solo locali (fuori da git)
├── _cache/                 ← cache locale dei tools (vocabolario schema.org, fuori da git)
└── <prodotto>/<manuale>/<versione>/   ← i manuali
```

1. Il repository dei manuali include il kit come **submodule** nella cartella
   `kit/`, fissato a una versione.
2. `kit/tools/installa.py` genera alla radice i file che le harness leggono:
   `AGENTS.md`, `.agents/skills/` e, di default, gli adapter per Claude Code
   (`.claude/skills/`) e Gemini CLI (`.gemini/settings.json`).
3. L'agente legge il contratto all'avvio, consulta la knowledge in `kit/` quando
   serve e usa le procedure quando gliele chiedi.

```mermaid
flowchart TB
    KIT[("📦 kit/ · submodule")] -->|installa.py| GEN["📄 AGENTS.md · 📁 .agents/skills/<br/>🔌 adapter"]
    U(["👤 HTV · SME · TDPM · Product PM"]) <-->|richieste e approvazioni| H
    GEN --> H{{"🤖 Harness · Copilot · Codex · Gemini<br/>Claude Code · OpenCode"}}
    H -->|procedure| M["📚 &lt;prodotto&gt;/&lt;manuale&gt;/&lt;versione&gt;"]
    H -->|tools deterministici| M

    classDef kit fill:#0066CC,stroke:#004C99,color:#fff
    classDef gen fill:#E6F0FA,stroke:#0066CC,color:#17324D
    classDef human fill:#00C5CA,stroke:#00A3A8,color:#0B1F33
    class KIT kit
    class GEN,M gen
    class U human
```

`AGENTS.md`, `.agents/skills/`, `.claude/skills/` e la voce `context.fileName`
in `.gemini/settings.json` sono **generati**: non si modificano a mano nel
repository dei manuali. Ogni modifica si fa nel kit e si propaga reinstallando.

Le procedure si occupano di leggere, scegliere e chiedere; i passi meccanici
(date, stato, ticket, esportazione) li fanno i tools in `kit/tools/`, che danno
lo stesso risultato con qualunque harness e modello.

## Requisiti

- `git` (con supporto ai submodule).
- Python 3.11 o successivo, senza pacchetti aggiuntivi: i tools usano solo la
  libreria standard.
- Una harness compatibile (sotto), con un modello a scelta.
- Per creare i ticket JIRA: una harness con accesso in scrittura a Jira (es.
  l'MCP Atlassian). Il kit non gestisce credenziali.

## Harness compatibili

Una harness è compatibile se legge `AGENTS.md` e le Agent Skills da
`.agents/skills/`. Verificato il 2026-10-07 sulle documentazioni ufficiali:

| Harness | Legge `AGENTS.md` | Legge `.agents/skills/` | Invocazione esplicita di una procedura |
|---|---|---|---|
| GitHub Copilot CLI | ✅ sì | ✅ sì | `/indice` |
| GitHub Copilot IDE | 🔌 tramite `--adapter copilot` (`.github/copilot-instructions.md`) | — | istruzioni di repository |
| Codex | ✅ sì | ✅ sì | `$indice` (metadati `agents/openai.yaml` con `--adapter codex`) |
| Gemini CLI | ✅ sì (`.gemini/settings.json` predefinito) | ✅ sì | no: la propone il modello, l'utente conferma |
| Claude Code | ✅ sì, se manca `CLAUDE.md` | 🔌 tramite adapter predefinito (`.claude/skills/`) | `/indice` |
| OpenCode | ✅ sì | ✅ sì | `@indice` (`/indice` con `--adapter opencode`) |

✅ supporto nativo · 🔌 tramite adapter generato da `installa.py`

I dettagli sugli adapter (`claude` e `gemini` attivi di default; `copilot`,
`codex` e `opencode` opzionali) sono in [`adapters/README.md`](adapters/README.md).

In tutte le harness **basta chiedere in linguaggio naturale** («procedi con
l'indice del manuale …»): l'invocazione esplicita è una comodità. Le procedure
verificano da sé le proprie precondizioni, quindi funzionano anche quando è la
harness ad attivarle.

## Installazione in un repository dei manuali

### Nuovo repository dei manuali

```bash
mkdir repo-manuali && cd repo-manuali
git init
git submodule add <url-del-kit> kit
cd kit && git checkout <versione-del-kit> && cd ..   # facoltativo: fissa una versione
python3 kit/tools/installa.py --init
git add -A
git commit -m "Installazione del kit"
```

> [!IMPORTANT]
> Il kit **deve** stare in `kit/`: il contratto cita i percorsi `kit/…`, e
> `installa.py` si rifiuta di procedere se trova il kit altrove.

Con `--init` crea anche `.gitignore` e `README.md` da `template/repo/` (solo se non
esistono già).

Se il kit è un repository locale, `git submodule add` richiede
`git -c protocol.file.allow=always submodule add <percorso> kit`.

### Repository dei manuali esistente

Chi clona un repository che usa già il kit deve scaricare anche il submodule:

```bash
git clone --recurse-submodules <url-repo-manuali>
# oppure, se già clonato:
git submodule update --init
```

Non serve reinstallare: `AGENTS.md` e `.agents/skills/` (e gli eventuali
adapter generati) sono già nel repository.

### Opzioni di `installa.py`

```bash
python3 kit/tools/installa.py --dry-run                 # mostra cosa farebbe, senza scrivere
python3 kit/tools/installa.py --init                    # crea anche .gitignore e README.md se assenti
python3 kit/tools/installa.py --aggiorna                # riapplica l'installazione con gli adapter già configurati
python3 kit/tools/installa.py --adapter all             # installa tutti gli adapter (claude, gemini, copilot, codex, opencode)
python3 kit/tools/installa.py --adapter none            # solo base (AGENTS.md + .agents/skills/)
python3 kit/tools/installa.py --forza                   # sovrascrive file generabili non prodotti dal kit
python3 kit/tools/installa.py --radice /percorso/repo-manuali
```

Per ogni file stampa `creato`, `aggiornato`, `invariato`, `saltato` o
`rimosso`; esce con codice 1 se una verifica blocca l'installazione. Di default
vengono attivati gli adapter `claude` e `gemini`. Le skill presenti in
`.agents/skills/` e `.claude/skills/` che il kit non ha installato non vengono
mai toccate.

## Creare un manuale

Un manuale è identificato da **prodotto / manuale / versione**, che diventano
tre livelli di cartella: `<prodotto>/<manuale>/<versione>/`. Si crea con la
procedura `nuovo-manuale`, dando cinque dati, tutti obbligatori:

> Crea un nuovo manuale: prodotto «Prodotto A», manuale «Manuale per gli
> Integratori», versione v1, epica ABC-812, ruoli utente: Ente creditore,
> Partner Tecnologico

| Dato | Esempio | Diventa |
|---|---|---|
| Prodotto | `Prodotto A` | cartella `prodotto-a/` e titolo dell'epica |
| Manuale | `Manuale per gli Integratori` | cartella `manuale-integratori/` |
| Versione | `v1` | cartella `v1.0.0/` (semver completo) |
| Epica | `ABC-812` | epica JIRA, già esistente, a cui si agganciano i ticket |
| Ruoli utente | `Ente creditore`, `Partner Tecnologico` | campo `ruoli_utente` in `stato-manuale.md`: orienta gap analysis, indice e redazione |

Versione e ruoli utente sono **dichiarati, mai dedotti**: l'agente non li
sceglie al posto tuo. Il risultato:

```
prodotto-a/manuale-integratori/v1.0.0/
├── 00-indice.md
├── 01-per-iniziare/   02-tutorial/   03-riferimenti-tecnici/
├── 04-riferimenti-normativi/   05-casi-duso/      ← capitoli pubblicabili
├── _sorgenti/                                     ← materiale grezzo (sola lettura)
│   └── revisioni/                                 ← .docx delle revisioni
└── _lavorazione/                                  ← artefatti di processo
    ├── stato-manuale.md                           ← identità, ruoli utente e ciclo di vita
    ├── ticket-jira.md                             ← ticket del ciclo HITL
    ├── gap-analysis/   indice/   redazione/   decisioni-sme/
```

Poi:

1. **Deposita il materiale grezzo** in `_sorgenti/`: specifiche, documentazione
   esistente e, se disponibile, il **Questionario di Contesto** (prodotto,
   pubblico e ruoli utente, obiettivi, primo successo dell'utente, punti
   critici). Se il questionario conferma o modifica i ruoli dichiarati alla
   creazione, l'aggiornamento si registra in `stato-manuale.md` (solo in stato
   `redazione`, con `registra.py ruoli`, prima di avviare la Fase 1).
2. **Crea i ticket JIRA** del ciclo con la procedura `aggiorna-ticket`: li crea
   uno alla volta sotto l'epica e scrive le chiavi in `ticket-jira.md`.
3. **Comincia dalla Fase 1**, indicando sempre il manuale per esteso:

   > Fai la gap analysis del manuale prodotto-a/manuale-integratori/v1.0.0

Una **nuova versione** di un manuale esistente si apre con la procedura
`nuova-versione`: è una cartella sorella (`v1.1.0` accanto a `v1.0.0`), che
eredita capitoli, sorgenti e ruoli utente (salvo ridichiararli esplicitamente)
e riparte con stato, registro e ticket puliti.

## Il processo

Il ciclo di produzione segue un workflow **Human-in-the-Loop (HITL)**: l'AI
agisce come acceleratore editoriale e metodologico (ordina, struttura e redige
senza inventare contenuti, tracciando ogni claim rispetto alle fonti), mentre il
controllo, le scelte tecniche ed editoriali e le approvazioni restano in capo ai
ruoli umani. La specifica completa (ruoli, fasi e matrice RACI) è in
[`knowledge/processo/hitl.md`](knowledge/processo/hitl.md); le regole JIRA e di
conformità sono in [`knowledge/processo/ticket-jira.md`](knowledge/processo/ticket-jira.md)
e [`knowledge/processo/griglia-conformita.md`](knowledge/processo/griglia-conformita.md).

Ogni manuale dichiara in `stato-manuale.md` la versione di processo che segue
(`dati/processo/1.0.toml`): un aggiornamento del kit non cambia i gate di un
manuale in corso.

> [!IMPORTANT]
> **Non si passa mai alla fase successiva senza una richiesta esplicita** di chi
> lavora con l'agente.

```mermaid
flowchart TB
    subgraph S1["1 · Preparazione e redazione"]
        direction LR
        F0["<b>F0</b><br/>Kick-off<br/>e materiali"] --> F1["<b>F1</b><br/>Gap analysis"]
        F1 -->|"🔒 #06 risposte SME"| F2["<b>F2</b><br/>Indice"]
        F2 -->|"💬 #08 parere"| F3["<b>F3</b><br/>Redazione<br/>e revisioni"]
    end

    subgraph S2["2 · Validazione, pubblicazione e manutenzione"]
        direction RL
        F37["<b>F3.7</b><br/>Stakeholder esterni<br/>(se dichiarati in F0)"] -.->|"🔒 #20.N"| F4["<b>F4</b><br/>🔒 #21 visto si stampi<br/>e pubblicazione"]
        F4 -->|"pubblicato"| F45["<b>F4.5</b><br/>Conformità"]
        F45 -->|"✅ / 🟡"| F5["<b>F5</b><br/>Manutenzione"]
    end

    S1 -->|"da F3 → F4 (via F3.7 se prevista)"| S2
    S2 -.->|"🔴 remediation (F4.5 → F3) · nuova versione (F5 → F0)"| S1

    classDef ai fill:#E6F0FA,stroke:#0066CC,color:#17324D
    classDef gate fill:#0066CC,stroke:#004C99,color:#fff
    classDef opt fill:#fff,stroke:#00C5CA,stroke-dasharray:4 3,color:#17324D
    class F0,F1,F2,F3,F5 ai
    class F4,F45 gate
    class F37 opt
    style S1 fill:none,stroke:#8CA8C4,stroke-dasharray:4 3
    style S2 fill:none,stroke:#8CA8C4,stroke-dasharray:4 3
```

🔒 gate vincolante · 💬 parere non vincolante · tratteggio: percorso opzionale o di rientro

### Ruoli HITL

| Ruolo | Responsabilità nel ciclo |
|---|---|
| **Product PM** | Accountable su completezza/veridicità dei materiali e del manuale finale; dichiara eventuali stakeholder esterni in F0; esprime il **«visto si stampi»** vincolante in F4. |
| **TDPM** | Tech Documentation Project Manager: coordina il workflow HITL, presidia standard editoriali e di piattaforma in F3 e pubblica il manuale sul Developer Portal in F4. |
| **SME** | Subject Matter Expert: fornisce i materiali tecnici (F0), risponde ai gap informativi (F1) e valida l'accuratezza tecnica in revisione (F3). |
| **HTV** | Human Tech Writer: guida operativamente l'AI, cura la qualità editoriale intermedia, è Accountable su F2 (raccolta/registrazione pareri sull'indice) e su F4.5 (conformità ed eventuale remediation). |
| **Stakeholder Esterno** *(opzionale)* | Ente terzo dichiarato in F0 (`approvazioni_esterne`): se previsto, la sua approvazione in F3.7 è **vincolante** e precede il «visto si stampi». |
| **AI** | AI Senior Technical Writer: esegue gap analysis, propone l'indice, redige i capitoli secondo il framework TechDocs con aderenza rigorosa alle fonti ed esegue la verifica della griglia di conformità (senza potere decisionale). |

### Fasi del processo (F0–F5)

| Fase | Cosa succede | Procedura | Dove finisce |
|---|---|---|---|
| **F0** | Kick-off, fornitura/certificazione materiali (`SME`, `Product PM`), Questionario di Contesto, dichiarazione dei **ruoli utente** (`ruoli_utente`) e di eventuali `approvazioni_esterne`, creazione manuale e ticket JIRA | `nuovo-manuale`, `nuova-versione`, `aggiorna-ticket` | cartella del manuale, `_sorgenti/`, `stato-manuale.md`, JIRA |
| **F1** | Gap analysis sul materiale sorgente con domande numerate per lo SME; risposte SME a chiusura del gate (#06) | `gap-analysis` *(AI)* · risposte SME *(umano)* | `_lavorazione/gap-analysis/` |
| **F2** | Proposta di indice strutturato con abstract; raccolta e registrazione del **parere non vincolante** (Accountable `HTV`, consultati `Product PM`, `SME`, `TDPM`; gate #08) | `indice` | `_lavorazione/indice/` |
| **F3** | Redazione per capitoli (framework TechDocs), autocontrollo (nessun `[Da verificare]` irrisolto), avvio revisione tracciata, esportazione HTML locale per revisioni **tecnica (`SME`)**, **editoriale (`HTV`)** e **standard/piattaforma (`TDPM`)**, analisi dei `.docx` e integrazione modifiche | `redigi`, `avvia-revisione`, `esporta`, `revisione` | `01..05/`, `stato-manuale.md`, `_esportazione/`, `_lavorazione/gap-analysis/` |
| **F3.7** *(opzionale)* | Solo se in F0 sono stati dichiarati stakeholder esterni: approvazione formale **un atto/ticket per ente** (`20.1`, `20.2`, …); eventuale rientro in F3 su rilievi o diniego | *(lavoro umano su pacchetto esportato + JIRA)* | `_lavorazione/`, JIRA |
| **F4** | Approvazione finale vincolante («visto si stampi» del `Product PM`, gate #21), pubblicazione operativa sul Developer Portal (`TDPM`) e attestazione dello stato | `pubblicato-in-prod` | `stato-manuale.md`, Developer Portal |
| **F4.5** | Attestazione post-pubblicazione su tre assi (framework TechDocs, qualità editoriale/veridicità, processo HITL): **constata, non autorizza**. Verdetto `✅` chiude il ciclo; `🟡` chiude con rilievi verso F5; `🔴` obbliga a **remediation tracciata** (rientro in F3, ticket #25) senza revocare la pubblicazione | `valuta-conformita` | `_lavorazione/conformita/` |
| **F5** | Manutenzione post-rilascio e analisi di impatto (nuove release, cambi API/normativi, feedback) per decidere tra aggiornamento nella versione corrente o nuova versione | `avvia-revisione` oppure `nuova-versione` | `_lavorazione/`, nuova versione sorella |

### Gate e natura delle validazioni

| Atto | Obbligatorio? | Vincolante? |
|---|---|---|
| **F1** — Risposte SME ai gap (#06) | Sì: sblocca la proposta di indice | Sì come gate operativo di passaggio a F2 |
| **F2** — Parere sull'indice (#08) | Sì: senza parere registrato non si redige | **No**: i rilievi non bloccano F3; l'indice resta un'ipotesi di lavoro rivedibile tracciandone le divergenze |
| **F3.7** — Approvazione stakeholder esterni (#20.N) | **No**: si applica solo se dichiarati in F0 | **Sì**: un'approvazione per ente; senza l'assenso di tutti non si pubblica e il Product PM non può surrogarla |
| **F4** — «Visto si stampi» del Product PM (#21) | Sì | **Sì**: presuppone chiuse le revisioni F3 e le eventuali F3.7, ed è necessario per pubblicare |
| **F4.5** — Attestazione di conformità (#24) | Sì | **Non è un gate autorizzativo**: constata a posteriori; un `🔴` non ritira il manuale online ma impone una remediation tracciata |

Esempio, Fase 2:

> Procedi con l'indice del manuale prodotto-a/manuale-integratori/v1.0.0

L'agente verifica che la gap analysis abbia le risposte, scrive
`_lavorazione/indice/proposta-indice-v1.md` e si ferma in attesa del parere.
Quando lo riporti («Parere del Product PM: …»), lo registra in
`_lavorazione/indice/parere-indice-v1.md`.

Durante la revisione ogni iterazione (analisi di un drop, gap analysis,
rigenerazione di un capitolo) viene registrata in `stato-manuale.md`, con data
di sistema e descrizione di che cosa è cambiato e perché.

## Revisione con gli stakeholder

I revisori non lavorano sul Markdown ma su un documento condiviso:

```mermaid
flowchart TB
    subgraph R1["Esportazione e condivisione"]
        direction LR
        A["📝 Markdown<br/>del manuale"] -->|esporta| B["🌐 HTML<br/>locale"]
        B -->|copia e incolla| C["📄 Google Doc<br/>condiviso"]
    end

    subgraph R2["Analisi e integrazione"]
        direction RL
        D["⬇️ .docx in<br/>_sorgenti/revisioni/"] -->|revisione| E["🔍 Gap analysis<br/>di revisione"]
    end

    R1 -->|"commenti e suggerimenti (C → D)<br/>SME · TDPM · Product PM"| R2
    R2 -->|"redigi (E → A)"| R1

    classDef step fill:#E6F0FA,stroke:#0066CC,color:#17324D
    classDef human fill:#00C5CA,stroke:#00A3A8,color:#0B1F33
    class A,B,D,E step
    class C human
    style R1 fill:none,stroke:#8CA8C4,stroke-dasharray:4 3
    style R2 fill:none,stroke:#8CA8C4,stroke-dasharray:4 3
```

1. **Esporta** il manuale:

   > Esporta il manuale prodotto-a/manuale-integratori/v1.0.0

   La procedura `esporta` scrive un unico file HTML in
   `_esportazione/prodotto-a-manuale-integratori-v1.0.0.html`. Il file è
   **locale**: la cartella è esclusa da git.
2. **Apri il file nel browser**, seleziona tutto, copia e incolla in un nuovo
   Google Doc. Dove l'esportazione segnala «⚠️ Diagramma (mermaid)», inserisci
   a mano l'immagine del diagramma.
3. **Condividi il documento** con SME, TDPM e Product PM (ticket 16), che
   lavorano con commenti e modifiche suggerite.
4. **Scarica il documento come `.docx`** e mettilo in `_sorgenti/revisioni/`
   con il nome `<data>-<serie>.docx` (es. `2026-10-08-revisione-sme.docx`). I
   drop successivi della stessa serie vengono confrontati con il precedente.
5. **Chiedi l'analisi** (procedura `revisione`): ne esce una gap analysis di
   revisione riga per riga, con autore e capitolo. Le variazioni approvate si
   integrano con `redigi`.

La copia esportata cambia la forma di alcuni costrutti (hint, step, tab, link
relativi, titoli): come si riportano le modifiche sul sorgente è spiegato in
[`knowledge/revisioni-docx.md`](knowledge/revisioni-docx.md).

## Metadati semantici delle pagine

> Aggiungi i metadati alle pagine del manuale prodotto-a/manuale-integratori/v1.0.0

Con la procedura `aggiungi-metadati` l'agente legge i capitoli e scrive in testa
a ciascuno un frontmatter con i **metadati semantici** della pagina, per
motori di ricerca e motori generativi:

- la classificazione TechDocs: sezione, tipo Diátaxis, livello;
- i destinatari, scelti **solo** fra i `ruoli_utente` dichiarati del manuale;
- tecnologie, parole chiave e pagine correlate;
- un blocco **JSON-LD [schema.org](https://schema.org)** (`HowTo`,
  `TechArticle`, `APIReference`, …) con le proprietà del tipo scelto.

```yaml
---
metadati: "1.0"
sezione: "tutorial"
tipo_diataxis: "how-to"
livello: "intermedio"
ruoli_utente: ["Partner Tecnologico"]
parole_chiave: ["prenotazione", "API"]
schema:
  "@context": "https://schema.org"
  "@type": "HowTo"
  name: "Come creare una prenotazione"
  description: "Guida passo passo per creare una prenotazione tramite API."
  step:
    - "@type": "HowToStep"
      position: 1
      text: "Ottieni il token."
  # … prodotto, audience, author, isPartOf, version, dateModified: li scrive il tool
---
```

L'agente sceglie, il tool `metadati.py` verifica: a ogni esecuzione scarica
l'**ultima versione** del vocabolario schema.org
(`https://schema.org/version/latest/schemaorg-current-https.jsonld`, in cache
locale in `_cache/`, fuori da git) e rifiuta tipi e proprietà inesistenti, non
applicabili al tipo o superati, ruoli non dichiarati e pagine correlate che non
esistono. Prima di scrivere, l'agente riepiloga le scelte e chiede conferma;
il testo delle pagine non cambia, e nella copia HTML per la revisione il
frontmatter non compare. Se una pagina cambia, i metadati si rigenerano con la
stessa procedura, e `metadati.py valida` verifica l'allineamento con titolo,
ruoli e pagine correlate. Regole complete:
[`knowledge/03-metadati-schemaorg.md`](knowledge/03-metadati-schemaorg.md).

## Salvare il lavoro su GitHub

> Salva il lavoro su GitHub

La procedura `esporta` fa il push del repository dei manuali sul remote e sul
branch indicati in `techdocs.toml`. La prima volta chiede remote, branch ed
eventuale url, e scrive il file:

```toml
[github]
remote = "origin"
branch = "main"
url = "git@github.com:organizzazione/repo-manuali.git"   # facoltativo
```

> [!TIP]
> Il push non è mai automatico né forzato.

Prima del push l'agente mostra le modifiche non committate e propone un
messaggio di commit, che fa **solo con la tua conferma**. Il push fallisce,
senza scrivere nulla, se il branch corrente non è quello configurato o se il
remote punta a un url diverso. Se il remote ha commit che mancano in locale,
l'agente propone di integrarli; non fa mai push forzati.

## Stato dei manuali

```bash
python3 kit/tools/stato.py                                  # tutti i manuali
python3 kit/tools/stato.py --manuale prodotto-a/manuale-integratori/v1.0.0
```

Confronta la colonna `Stato` di `ticket-jira.md`, specchio della board JIRA
(aggiornato dall'umano o sincronizzato dall'agente via `ticket.py`), con gli
artefatti presenti nel manuale, e segnala le incoerenze (esce con 2 se ne
trova). L'agente lo usa per sapere a che punto è il lavoro; le incoerenze le
segnala, non le risolve da solo.

## Aggiornare il kit

Gli adapter predefiniti (`claude` e `gemini`) configurano un hook
`SessionStart` che controlla automaticamente all'avvio se `kit/` ha
aggiornamenti remoti o se i file generati sono disallineati; sulle altre harness
il controllo è previsto da `AGENTS.md` (prima di lanciarlo, l'agente spiega
all'utente che si tratta di una verifica in sola lettura con `git fetch` su
`kit/` e che nessun file viene modificato senza conferma).

### Con il comando `/aggiorna-kit` (aggiornamento guidato)

> /aggiorna-kit

Puoi avviare verifica e aggiornamento guidato con la procedura `aggiorna-kit`:
usa `/aggiorna-kit` (Claude Code, GitHub Copilot CLI e OpenCode con
`--adapter opencode`), `$aggiorna-kit` (Codex) oppure chiedilo in linguaggio
naturale in qualunque harness («Aggiorna il kit»).

La procedura:

1. Esegue `kit/tools/verifica_kit.py --formato json` (supporta anche la sola
   verifica locale senza remoto) senza modificare alcun file.
2. Se c'è un aggiornamento o un disallineamento, mostra versione/commit attuale,
   target disponibile, file da rigenerare e comando proposto, chiedendo
   **conferma esplicita** prima di intervenire.
3. Aggiorna `kit/` (`git -C kit ...`), rigenera `AGENTS.md`, `.agents/skills/` e
   gli adapter configurati con `kit/tools/installa.py --aggiorna` (senza toccare
   i manuali, `stato-manuale.md` né `_sorgenti/`) e verifica l'allineamento
   finale.
4. Ricorda quali file committare per fissare l'aggiornamento nel repository dei
   manuali.

### Da terminale

```bash
python3 kit/tools/verifica_kit.py          # verifica remoto e allineamento locale
cd kit
git fetch
git checkout <nuova-versione>              # oppure: git pull, per seguire il ramo principale
cd ..
python3 kit/tools/installa.py --aggiorna   # rigenera AGENTS.md, .agents/skills/ e gli adapter configurati
git add kit AGENTS.md .agents .claude .gemini
git commit -m "Aggiornamento del kit a <nuova-versione>"
```

Il commit registra la versione del kit in uso: chi clona il repository dei
manuali lavora con la stessa. I manuali in corso continuano a seguire la
versione di processo dichiarata alla loro nascita.

## Struttura del kit

```
pagopa-techdocs-kit/
├── AGENTS.md                 istruzioni per chi sviluppa SUL kit (non il contratto dei manuali)
├── contratto/AGENTS.md       contratto dei repository dei manuali (copiato alla loro radice)
├── knowledge/                manuale editoriale, framework TechDocs, metadati schema.org, revisioni su .docx
│   └── processo/             processo HITL, ticket JIRA, griglia di conformità
├── dati/processo/            il processo come dati: gate, ticket, artefatti (una versione per file)
├── dati/metadati.toml        profilo dei metadati delle pagine (vocabolario, sezioni, tipi schema.org)
├── procedure/<nome>/         una Agent Skill per procedura (SKILL.md)
├── template/                 template di manuale, repo (.gitignore, README.md), ticket, report
├── adapters/                 generatori specifici per harness (claude, gemini, copilot, codex, opencode)
├── tools/                    script deterministici, solo libreria standard
├── esempi/                   repository di prova con un manuale fittizio e scenari di validazione
└── docs/                     progettazione: architettura, decisioni, inventario
```

| Tool | Cosa fa |
|---|---|
| `installa.py` | genera `AGENTS.md`, `.agents/skills/`, gli adapter harness e (con `--init`) i file di bootstrap |
| `verifica_kit.py` | verifica se il submodule `kit/` ha aggiornamenti remoti e se i file generati sono allineati |
| `crea.py` | crea un manuale o una nuova versione dal template, dichiarandone o ereditandone i ruoli utente |
| `ticket.py` | gestisce l'elenco dei ticket JIRA di un manuale |
| `stato.py` | stato dei manuali: ruoli utente, ticket, artefatti, incoerenze |
| `registra.py` | scrive ciclo di vita, registro iterazioni, stato e ruoli utente in `stato-manuale.md` |
| `estrai_docx.py` | estrae commenti, modifiche tracciate e differenze da un `.docx` di revisione |
| `esporta.py` | file HTML del manuale, configurazione e push su GitHub |
| `metadati.py` | scarica l'ultima versione del vocabolario schema.org, lo interroga, valida e scrive il frontmatter di metadati delle pagine |
| `oggi.py` | data di sistema, uguale su ogni sistema operativo |
| `verifica.py` | verifica automatica del kit: link interni, conformità `SKILL.md`, coerenza processo/template e test end-to-end dei tools |

Ogni tool che opera sul repository dei manuali va eseguito dalla sua radice
(oppure passando `--radice`) e, se scrive, accetta `--dry-run`; restituisce un
codice di uscita documentato nella sua intestazione. Fa eccezione
`verifica.py`, pensato per chi sviluppa il kit (`python3 tools/verifica.py`
dalla radice del kit).

## Per chi sviluppa il kit

- Le istruzioni operative per lavorare su questo repository sono in [`AGENTS.md`](AGENTS.md);
  le decisioni di progetto (D1–D13) e le domande aperte sono in
  [`docs/architettura.md`](docs/architettura.md); da dove viene ogni elemento è
  in [`docs/inventario.md`](docs/inventario.md).
- Dopo ogni modifica al kit esegui la verifica automatica:
  ```bash
  python3 tools/verifica.py
  ```
- Ogni nuova procedura va provata con il repository di prova in
  [`esempi/`](esempi/README.md) su **almeno due harness diverse**, possibilmente
  con modelli diversi; l'esito va nel «Registro delle prove».
- Regole di scrittura delle procedure (D11): solo i campi standard di Agent
  Skills nel frontmatter; input descritto a parole, senza segnaposto di una
  harness; precondizioni verificate nel testo; procedure citate per nome, mai
  con una sintassi d'invocazione; ciò che deve dare sempre lo stesso risultato
  va in `tools/` (D9).
- Un cambiamento ai gate, ai ticket o agli artefatti attesi è una **nuova
  versione di processo** (`dati/processo/<versione>.toml`), non una modifica di
  quella in uso (D8).

## Licenza

Il kit è distribuito con licenza
[Creative Commons Attribuzione - Non commerciale 4.0 Internazionale (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/deed.it):
puoi condividerlo e adattarlo citando la fonte, ma non per scopi commerciali.
Il testo completo è nel file [`LICENSE`](LICENSE).

Il logo PagoPA e i segni distintivi di PagoPA S.p.A. non sono coperti dalla
licenza.

---

<p align="center">
  <img src="docs/assets/logo/techdocs-kit-mark.svg" alt="" width="40"><br>
  <sub><strong>PagoPA TechDocs Kit</strong> · Service Line Portals &amp; Tools · <a href="https://developer.pagopa.it">developer.pagopa.it</a></sub>
</p>
