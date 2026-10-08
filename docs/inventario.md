# Inventario del repository di origine

> Passo 2 del §9 di [`architettura.md`](architettura.md). Per ogni file di
> `~/pagopa-manuali-copilot` (HEAD `a32f97a`, letto nel working tree del
> 2026-10-07) che cosa se ne distilla nel kit e che cosa resta nell'origine.
> Rilevato in sola lettura (D3). L'origine è una **fonte**, non un repository da
> migrare (D10): ogni elemento si distilla secondo D5, e le destinazioni seguono
> D7–D9. Le scelte non ancora decise sono in §5.

## 1. Legenda delle destinazioni

| Sigla | Destinazione | Note |
|---|---|---|
| **C** | `AGENTS.md` del kit | Contratto neutro |
| **K** | `knowledge/` | Ciò che è vero (stile, TechDocs, processo) |
| **P** | `procedure/` | Come si fa: una per flusso |
| **D** | `dati/` | Processo come dati (D8) |
| **T** | `template/` | Template di manuale, ticket, report, file del repository dei manuali |
| **S** | `tools/` | Script deterministici (D9) |
| **A** | `adapters/` → generati nel repository dei manuali | Mai scritti a mano (D7) |
| **O** | Resta nell'origine | Contenuti, decisioni e storia dei manuali esistenti (D10) |
| **U** | Personale, fuori da git | §5 dell'architettura |
| **X** | Non entra | Rigenerabile, di sistema, superato o storia (D5) |

## 2. File di livello applicazione

### 2.1 Contratto, documentazione, configurazione

| File | Righe | Dest. | Cosa ne esce |
|---|---|---|---|
| `CLAUDE.md` | 208 | **C** + O | Identità, tabella della knowledge, mappa delle 5 sezioni, processo a 3 fasi, identità e naming del manuale (semver, epica per prodotto), mappa cartelle, regole non negoziabili → `AGENTS.md`. Restano nell'origine l'elenco dei **tre manuali reali**, la nota sulle cartelle `v1.0` «legacy valide» e gli esempi `DPC-812`. La sezione «Lettura automatica dello stato» si riscrive come «a inizio sessione esegui `tools/stato`» (D9). Gate e versione di processo si correggono (§4.1, §4.2). |
| `.github/copilot-instructions.md` | 101 | **A** | Si rigenera, non si porta. La parte «build/test» (uso degli script, dipendenze esterne) → `tools/README.md`. |
| `README.md` | 108 | K + T | La parte di architettura → README del kit; il loop d'uso e la creazione di un manuale → README del repository dei manuali, fornito dal kit. Layout descritto con i tre livelli. |
| `.claude/commands/README.md` | 112 | **P** | Diventa `procedure/README.md` (catalogo e flusso tipico). La tabella «Approvazioni: chi vincola cosa» e il ciclo di vita duplicano `04-Processo-HITL.md`: si riducono a un rimando. |
| `.claude/settings.json` | 15 | A (opz.) | Registrazione dell'hook `SessionStart`: diventa, al più, un adapter opzionale per Claude Code che invoca `tools/stato`. Il requisito è nel contratto («a inizio sessione esegui `tools/stato`»). |
| `.claude/settings.local.json` | 7 | **U** | Permesso personale (`WebFetch` su developers.google.com). |
| `.gitignore` | 25 | T + kit | Le regole su `_pubblicazione/`, `_html/`, credenziali → `.gitignore` del repository dei manuali, fornito dal kit. `.preview-assets/`, `__pycache__/`, `.DS_Store` → anche nel kit. Le regole su `_sorgenti/` e `_lavorazione/` **non si ereditano**: sono una convenzione da decidere ex novo (§5.3). |

### 2.2 Script e hook

| File | Righe | Dest. | Cosa ne esce |
|---|---|---|---|
| `.claude/hooks/stato-ticket.py` | 460 | **S** + **D** + A | Logica → `tools/stato`. Le costanti di processo → `dati/processo/1.0.toml`: `GATE`, `GATE_OPZIONALI` (21.5.N), `ARTEFATTI` (mappa ticket → artefatto), `EREDITATI`, `CONCLUSI_DI_DEFAULT`, `ANNULLATI_DI_DEFAULT`. Radice da `CLAUDE_PROJECT_DIR` → argomento. L'aggancio `SessionStart` → adapter. I commenti che raccontano la storia («dalla v1.7 il 20 non è più qui») non entrano. |
| `esporta.py` | 198 | X | Pubblicazione GitBook (`_pubblicazione/`, `SUMMARY.md`): **non entra** (D12). Nel kit `tools/esporta.py` fa HTML locale e push delle sorgenti. |
| `genera_html.py` | 361 | **S** | Riscritto in `tools/esporta.py html` (D12): un file per manuale invece di uno per sezione, convertitore con la sola libreria standard al posto di `pandoc`, mermaid come codice con avviso al posto di `mermaid-cli`. Resta la **fonte di verità** del reverse-mapping usato da `revisione`/`redigi` (§3). |
| `preview.py` | 495 | X | **Non entra** (D12): l'HTML esportato basta. Analisi originale: | `tools/preview`. Oltre ai manuali, rende navigabili `knowledge/` e `_template-manuale/`: nel nuovo assetto servono **due radici** (manuali e kit). `find_manuals()` è la stessa scoperta di `/contesto`: candidata a modulo comune dei tools. |
| `.preview-assets/` | — | X | JS vendorizzati (marked, mermaid, 3,6 MB), rigenerabili; c'è il fallback CDN. |
| `__pycache__/`, `.DS_Store` | — | X | — |

### 2.3 Comandi (`.claude/commands/`)

Ogni comando produce una procedura **P** e i suoi adapter **A**; la colonna
«Tools» è la parte che esce dalla prosa (D9, §4.1 dell'architettura).

| Comando | Righe | Tools (S) | Resta nel brain (P) | Altro |
|---|---|---|---|---|
| `contesto` | 124 | scoperta e validazione dei manuali (comune con `preview`) | interpretazione dell'argomento, ambiguità, conferma | I contesti APPLICAZIONE e PROCESSO diventano lavoro sul repository del kit (§6 dell'architettura): nel repository dei manuali resta il contesto MANUALE. Il perimetro del contesto PROCESSO → `CONTRIBUTING` del kit. |
| `nuovo-manuale` | 184 | scaffold: slug, semver, copia del template, `stato-manuale.md`, `ticket-jira.md` | parsing dell'input, conferma dell'epica, messaggi finali | Non entra la nota «`epica` ha cambiato significato». |
| `nuova-versione` | 329 | passi 4–9: copie condizionate, rigenerazione stato e ticket, epica ereditata, traccia nella versione precedente; passo 10 in rilevazione | identità mostrata prima di creare, «sorgente incompleta», decisione sui riferimenti | «Sorgente incompleta» resta come caso generale (manuale nato fuori dal processo). |
| `aggiorna-ticket` | 44 | prossimo `DPC-XXX`, scrittura della chiave | sequenza uno-alla-volta, controlli su epica e ambiguità | Capacità richiesta: **scrittura su Jira** (D6). Non entra il caso «file nato prima di questa convenzione». |
| `gap-analysis` | 26 | riga del registro iterazioni | tutta l'analisi | — |
| `indice` | 22 | — | tutto | — |
| `redigi` | 32 | riga del registro iterazioni | tutta la redazione | Cita come fonte `.claude/commands/revisione.md`: il riferimento passa a `knowledge/` (§3). |
| `revisione` | 117 | estrazione dal `.docx` (pandoc + `comments.xml`/`document.xml`), baseline-diff, riga del registro | classificazione delle variazioni, costrutti, tracciabilità | La tabella «Costrutti trasformati» è **knowledge**, non procedura → `knowledge/` (§3). |
| `esporta` | 112 | HTML e push in `tools/esporta.py` (D12); un solo repository, il secondo era `_pubblicazione/` | messaggio di commit, conferme, divergenze, configurazione mancante | Il trailer fisso `Co-Authored-By: Claude Opus 4.8` non entra: l'attribuzione è della harness. |
| `avvia-revisione` | 61 | riga «Ciclo di vita» con data di sistema, cambio di `stato:` | precondizioni (rilevate dal tool), conferma | — |
| `pubblicato-in-prod` | 68 | come sopra | blocco se restano approvazioni esterne non acquisite | — |
| `valuta-conformità` | 98 | — | tutta la valutazione | Diventa `valuta-conformita`: lo standard non ammette `à` nel `name` (D11). |

La riga del **registro iterazioni** è scritta oggi da tre comandi diversi
(`gap-analysis`, `redigi`, `revisione`), ciascuno con la propria prosa: è il
primo candidato a un tool condiviso, insieme alla riga del «Ciclo di vita»
(`avvia-revisione`, `pubblicato-in-prod`, `nuova-versione`).

### 2.4 Knowledge e template

| File | Righe | Dest. | Cosa ne esce |
|---|---|---|---|
| `knowledge/01-istruzioni-di-sistema-pagopa.md` | 374 | **K** | Distillato: riletto per eventuali riferimenti all'origine. |
| `knowledge/02-framework-diataxis.md` | 222 | **K** | Nessun riferimento esterno: entra quasi com'è. |
| `knowledge/03-griglia-conformita.md` | 182 | **K** (`processo/`) | Distillato; le procedure si citano per nome (D11). |
| `knowledge/04-Processo-HITL.md` | 206 | **K** (`processo/`) | Distillato: diventa la **versione 1.0** del processo del kit (D8). Non entrano lo «Storico delle versioni», le note di rinumerazione («fino alla v1.6 era F3.5») e i punti aperti. |
| `knowledge/_template-report-conformita.md` | 78 | **T** | Distillato. |
| `knowledge/_template-ticket-jira.md` | 887 | **T** + **D** + K | Si scompone direttamente (§5.1): **dati** (ticket-tipo, gate, mappa ticket → RACI, mappa ticket → stato) → `dati/processo/1.0.toml`; istruzioni d'uso (epica, stato di avanzamento, legenda, cicli di prima e nuova versione) → `knowledge/processo/`; testo dei ticket da istanziare → `template/`. Non entrano la cronologia 3.5–3.7, `DPC-750` come evidenza, la «decisione del committente del 2026-07-30», le divergenze motivate dalla RACI. |
| `_template-manuale/` (versionato) | 6 file | **T** | `00-indice.md` e le cartelle `01..05` con `.gitkeep`. |
| `_template-manuale/_lavorazione/`, `_sorgenti/` | 4 file | **T** | `stato-manuale.md` (frontmatter dell'identità, di `evoluzione_da` e, nuovo, di `processo`), `_TEMPLATE-gap-analysis.md`, `_TEMPLATE-revisione.md`, `.gitkeep`. Nell'origine non sono versionati: si leggono dal disco. Il riferimento a `/pubblica`, comando che non esiste, non entra. |

## 3. Conoscenza oggi intrappolata in un comando

| Dove sta | Cosa | Dove va |
|---|---|---|
| `revisione.md`, «Costrutti trasformati (reverse-mapping)» | Come le trasformazioni di `genera_html.py` si traducono all'indietro sul Markdown; punti ciechi | `knowledge/` (es. `knowledge/revisioni-docx.md`), citato da `revisione` e `redigi` |
| `nuova-versione.md`, «Che cosa si eredita e che cosa riparte da zero» | Regole di eredità fra versioni (anche per l'epica) | `knowledge/processo/` (regole) + `dati/` (elenco degli elementi copiati, letto da `tools/`) |
| `nuovo-manuale.md`, «Regole» | Derivazione degli slug, semver, epica obbligatoria | Regole in `AGENTS.md`, applicazione in `tools/` |
| `contesto.md`, «Manuali non registrati», «Cartelle fuori convenzione» | Come trattare cartelle fuori schema | `knowledge/` o `AGENTS.md`; la rilevazione in `tools/` |
| `stato-ticket.py`, costanti | Gate, gate opzionali, mappa ticket → artefatto, ticket ereditati | `dati/processo/1.0.toml` (D8) |

## 4. Incoerenze dell'origine e regola adottata nel kit

Nel kit si sceglie la regola corretta senza annotare la divergenza (D5);
nell'origine restano com'è (D3).

1. **Gate.** `CLAUDE.md:173` elenca «8, 20, 22»; `stato-ticket.py` applica
   `{6, 8, 22}`, coerente con il template ticket e con `04`. **Nel kit: 6, 8,
   22 più i 21.5.N**, con il 20 come attestazione post-pubblicazione.
2. **Versione di processo citata.** `CLAUDE.md:66` cita «processo HITL v1.6».
   **Nel kit**: nessuna citazione di versione nella prosa, il processo è il 1.0.
3. **Comandi in sintassi Claude nella knowledge.** `03`, `04`, il template
   ticket e `stato-manuale.md` citano `/valuta-conformità`, `/nuova-versione`…
   e percorsi `.claude/`. **Nel kit**: la procedura si cita per nome (D11).
4. **Layout descritto in due modi.** `README.md` e `copilot-instructions.md`
   descrivono `<prodotto>/manuale-<slug>-<versione>/`; `CLAUDE.md` e i comandi i
   tre livelli. **Nel kit**: i tre livelli, versione in semver completo.
5. **Comando inesistente.** `_TEMPLATE-revisione.md` cita `/pubblica`. **Nel
   kit**: `esporta`.

## 5. Scelte che l'inventario fa emergere

1. **Template dei ticket.** Con D5 non c'è più una fase «sposta intero»: si
   scompone subito in dati, knowledge e template (§2.4), e il testo del ticket da
   istanziare legge gate e numerazione dai dati. Proposta: il template resta
   Markdown scritto a mano, con un controllo che verifica che numeri e gate
   coincidano con `dati/processo/1.0.toml`; generarlo dai dati è un
   miglioramento successivo.
2. ~~Convenzione per nominare le procedure~~ → D11 (d): per nome, senza
   sintassi d'invocazione.
3. **`_sorgenti/` e `_lavorazione/` nei repository dei manuali.** Il kit decide
   ex novo la propria convenzione per chi lo adotta, senza ereditare la scelta
   dell'origine (che li ignora entrambi). Elementi da pesare: `_lavorazione/`
   contiene lo **stato del processo** letto da `tools/stato` ed è testo
   piccolo; `_sorgenti/` contiene materiale grezzo, spesso binario e
   potenzialmente riservato. I tools devono funzionare in entrambi i casi.

## 6. Ciò che resta nell'origine

| Cosa | Dest. | Note |
|---|---|---|
| `it-wallet/`, `srtp/`, `data-vault/`, `send/` | O | Manuali, con i loro `_sorgenti/` e `_lavorazione/` locali |
| `_pubblicazione/`, `_html/` | O | Output dei manuali dell'origine |
| Memoria Claude Code (6 voci) | O / kit / U | Le regole condivise si distillano nel kit; le decisioni sui manuali dell'origine restano lì. Classificazione al §5 dell'architettura (domanda 4) |
