# Ticket JIRA — Manuale per gli Integratori v1.0.0 (Demo Prenotazioni)

| | |
| --- | --- |
| **Prodotto** | Demo Prenotazioni |
| **Manuale** | Manuale per gli Integratori |
| **Versione** | v1.0.0 |
| **Ruoli utente** | Partner Tecnologico |
| **Percorso** | `demo-prenotazioni/manuale-integratori/v1.0.0/` |
| **Prefisso ticket** | `[Manuale per gli Integratori v1.0.0]` |
| **Epica** | `ABC-812 - Documentazione Tecnica Demo Prenotazioni` |
| **Ciclo** | prima versione |
| **Processo** | 1.0 |
| **Generato il** | 2026-10-07 |

> Elenco dei ticket del ciclo di lavorazione di questa versione del manuale.
> Regole d'uso: `kit/knowledge/processo/ticket-jira.md`.
>
> - `ABC-XXX` segna un ticket **ancora da creare**: si sostituisce con la
>   chiave assegnata da JIRA (la procedura `aggiorna-ticket` lo fa uno alla
>   volta).
> - L'**epica esiste già** ed è quella indicata sopra: i ticket vi si agganciano,
>   non se ne crea una seconda.
> - La colonna `Stato` la aggiorna l'umano, con gli stati reali della board.
> - Il ticket 25 si crea solo con verdetto di conformità 🔴; le righe 20.N si
>   sostituiscono con una riga per ente dichiarato (o si eliminano, se non ce ne
>   sono); ogni nuova iterazione di revisione aggiunge una coppia 17.k/18.k.

---

## Epica — una per prodotto

**`ABC-812 - Documentazione Tecnica Demo Prenotazioni`**

- **Tipo:** Epic · **Accountable:** Product PM · **Coordinamento:** TDPM
- **Perimetro:** **tutti** i manuali del prodotto e **tutte** le loro versioni.
  Resta aperta e accoglie i cicli successivi (nuovi manuali, nuove versioni,
  manutenzione F5).
- **Obiettivo:** produrre e pubblicare i manuali del prodotto conformi al
  framework TechDocs e al processo HITL, con verdetto di conformità ✅.

**Definition of Done di questo ciclo** (non dell'epica): approvazione finale
del Product PM registrata, contenuti online sul Developer Portal,
`stato: pubblicato-in-prod` in `demo-prenotazioni/manuale-integratori/v1.0.0/_lavorazione/stato-manuale.md` e, **a
valle**, report di conformità con verdetto ✅ o 🟡. Con verdetto 🔴 il ciclo
resta aperto finché la remediation (ticket 25) non è conclusa.

---

### Legenda stati della board

Gli stati del workflow JIRA, con la categoria che decide se un ticket è chiuso.
Se sulla board ne compaiono altri, li aggiunge l'umano.

| Stato sulla board | Conta come | Note |
| --- | --- | --- |
| `—` | non creato | valore di partenza: nessun ticket aperto su JIRA |
| `Da completare` | da fare | ticket aperto, lavoro non concluso — **non** sblocca i dipendenti |
| `Completata` | concluso | sblocca i ticket dipendenti |

Uno stato di **annullamento** si aggiunge con «Conta come: annullato»: il ticket
esce dal conteggio dell'avanzamento. Annullare un **gate** del processo (6, 8,
20.N, 21) non lo rende superato: i ticket che ne dipendono restano scoperti, e
la cosa va sollevata.

## Riepilogo (ordine di esecuzione)

| # | Titolo ticket | Stato | Fase | Tipo | R | A | Bloccato da |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `ABC-901 - [Manuale per gli Integratori v1.0.0] #01 Kick-off manuale e definizione dello scope` | Completata | F0 | Task | TDPM | Product PM | — |
| 2 | `ABC-902 - [Manuale per gli Integratori v1.0.0] #02 Fornitura e certificazione dei materiali tecnici` | Completata | F0 | Task | SME | Product PM | 1 |
| 3 | `ABC-903 - [Manuale per gli Integratori v1.0.0] #03 Compilazione del Questionario di Contesto` | Completata | F0 | Task | Product PM | Product PM | 1 |
| 4 | `ABC-904 - [Manuale per gli Integratori v1.0.0] #04 Preparazione e normalizzazione dei materiali nel workspace` | Completata | F0 | Task | HTV | HTV | 2, 3 |
| 5 | `ABC-905 - [Manuale per gli Integratori v1.0.0] #05 Gap analysis sul materiale sorgente` | Completata | F1 | Task | AI | HTV | 4 |
| 6 | `ABC-906 - [Manuale per gli Integratori v1.0.0] #06 Risposte SME ai gap e consegna materiali mancanti` | Completata | F1 | Task | SME | Product PM | 5 |
| 7 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #07 Proposta di indice strutturato` | — | F2 | Task | AI | HTV | 6 |
| 8 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #08 Raccolta del parere sull'indice strutturato` | — | F2 | Task | HTV | HTV | 7 |
| 9 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #09 Redazione sezione "Per iniziare"` | — | F3 | Task | AI | HTV | 8 |
| 10 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #10 Redazione Tutorial` | — | F3 | Task | AI | HTV | 8 |
| 11 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #11 Redazione Riferimenti Tecnici` | — | F3 | Task | AI | HTV | 8 |
| 12 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #12 Redazione Riferimenti Normativi` | — | F3 | Task | AI | HTV | 8 |
| 13 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #13 Redazione Casi d'uso` | — | F3 | Task | AI | HTV | 10, 11 |
| 14 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #14 Autocontrollo editoriale e chiusura dei [Da verificare]` | — | F3 | Task | HTV | HTV | 9–13 |
| 15 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #15 Apertura della fase di revisione` | — | F3 | Task | HTV | HTV | 14 |
| 16 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #16 Esportazione per verifica e revisione` | — | F3 | Task | HTV | HTV | 15 |
| 17.1 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #17.1 Revisione tecnica di accuratezza SME — iterazione 1` | — | F3 | Task | SME | HTV | 16 |
| 18.1 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #18.1 Recepimento revisione — iterazione 1` | — | F3 | Task | AI | HTV | 17.1 |
| 19 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #19 Revisione standard editoriali e di piattaforma` | — | F3 | Task | TDPM | HTV | 18 |
| 20.N | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #20.N Approvazione stakeholder esterno — <ENTE>` *(uno per ente dichiarato in #01; nessuno se non ce ne sono)* | — | F3.7 | Task | HTV | Product PM | 19 |
| 21 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #21 Approvazione finale` | — | F4 | Task | Product PM | Product PM | 19, **tutti** i 20.N |
| 22 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #22 Pubblicazione sul Developer Portal` | — | F4 | Task | TDPM | Product PM | 21 |
| 23 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #23 Attestazione di pubblicazione nel workspace` | — | F4 | Task | HTV | TDPM | 22 |
| 24 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #24 Attestazione di conformità (post-pubblicazione)` | — | F4.5 | Task | AI | HTV | 23 |
| 25 | `ABC-XXX - [Manuale per gli Integratori v1.0.0] #25 Remediation dei rilievi di conformità` *(solo con verdetto 🔴)* | — | F4.5 | Task | HTV | HTV | 24 |

---

## Dettaglio dei ticket

### 1. Kick-off manuale e definizione dello scope

- **Fase:** F0 · **RACI:** R TDPM · A Product PM · C HTV, SME
- **Descrizione:** definire l'identità del manuale (prodotto, titolo del
  manuale, versione, ruoli degli utenti), obiettivo, quali delle 5 sezioni sono in scope e
  quali escluse (con motivazione), release di riferimento, attori nominali per
  ciascun ruolo, tempi delle fasi.
- **DoD:**
  - identità decisa e scritta nel ticket: `prodotto` + `manuale` + `versione`,
    che diventano il percorso del manuale e il prefisso dei ticket;
  - **dichiarati i ruoli degli utenti** del manuale (es. PSP, Service provider
    del creditore, Ente creditore, Erogatore, Fruitore, Partner Tecnologico):
    almeno uno, **dichiarati, mai dedotti** dal prodotto. Sono un input di
    `nuovo-manuale` e finiscono nel frontmatter `ruoli_utente` di
    `stato-manuale.md`;
  - scope delle sezioni scritto nel ticket (le sezioni escluse valgono come ⚪
    giustificato in A1, non come omissione);
  - nominati Product PM, TDPM, SME, HTV per questo manuale;
  - **dichiarati gli stakeholder esterni** che dovranno approvare il manuale
    prima della pubblicazione, o dichiarato esplicitamente che non ce ne sono:
    la dichiarazione va nel frontmatter `approvazioni_esterne` di
    `stato-manuale.md` e determina quanti ticket 20.N vanno creati — **uno per
    ente** (F3.7). È **dichiarata, mai dedotta**; aggiungerne una dopo è un
    cambio di scope da registrare, non una correzione silenziosa;
  - **epica del prodotto individuata** (o creata su JIRA se è il primo manuale
    del prodotto) e **la sua chiave scritta nel ticket**: è l'input con cui il
    ticket #04 genera questo file. L'epica copre il **prodotto**, non questo
    manuale: se l'unica disponibile è stata aperta per un manuale specifico,
    decidere qui se riusarla o aprirne una di prodotto;
  - ticket collegati, date di fase definite.
- **Conformità:** A1, C8.

### 2. Fornitura e certificazione dei materiali tecnici

- **Fase:** F0 · **Riga RACI:** «F0: Fornitura Materiali Tecnici»
- **RACI:** R SME · A Product PM · C HTV · I TDPM
- **Descrizione:** lo SME, su mandato del Product PM, condivide i materiali
  tecnici (specifiche, OpenAPI, documenti di design, normative); il Product PM
  ne **certifica** completezza e veridicità. È la base di verità di ogni claim
  [Confermato].
- **DoD:**
  - file consegnati e certificati dal Product PM (certificazione registrata sul
    ticket: chi, quando, quali versioni);
  - per ogni fonte: titolo, versione/data, owner;
  - dichiarate esplicitamente le aree senza documentazione disponibile.
- **Conformità:** C1, B4, B6.

### 3. Compilazione del Questionario di Contesto

- **Fase:** F0 · **Riga RACI:** «F0: Fornitura Materiali Tecnici»
- **RACI:** R Product PM · A Product PM · C SME, HTV
- **Descrizione:** compilare il Questionario di Contesto (prodotto, pubblico e
  ruoli degli utenti, obiettivi, «primo successo» atteso dall'integratore,
  punti critici noti). È materiale strategico, non tecnico: la lente con cui
  l'AI interpreta i sorgenti.
- **DoD:**
  - questionario compilato e consegnato all'HTV per il deposito in
    `_sorgenti/`;
  - **ruoli degli utenti confermati o aggiornati** rispetto a quelli dichiarati
    alla creazione del manuale: se il questionario li cambia (ruoli aggiunti,
    tolti o rinominati), `ruoli_utente` di `stato-manuale.md` si aggiorna con
    `kit/tools/registra.py ruoli`, che traccia il cambio in «Ciclo di vita».
- **Nota:** la sua assenza è formalmente un gap (`01` §4.1) e va aperta come
  domanda in Fase 1, non aggirata.
- **Conformità:** C1.

### 4. Preparazione e normalizzazione dei materiali nel workspace

- **Fase:** F0 · **Riga RACI:** «F0: Preparazione & Normalizzazione»
- **RACI:** A/R HTV · I Product PM, TDPM, SME
- **Descrizione:** creare la struttura del manuale dal template e normalizzare i
  materiali ricevuti (formati, naming, deduplicazione).
- **Procedura:** `nuovo-manuale` per la prima versione di un manuale, con la
  chiave dell'epica presa dal ticket #01; `nuova-versione` per una versione
  successiva di un manuale esistente.
- **DoD:**
  - esiste `demo-prenotazioni/manuale-integratori/v1.0.0/` con `_sorgenti/`, `_lavorazione/`, `01..05/`;
  - `_lavorazione/stato-manuale.md` inizializzato con l'identità completa,
    `stato: redazione` e data di creazione reale;
  - `_lavorazione/ticket-jira.md` generato con il prefisso corretto e la chiave
    dell'epica;
  - materiali dei ticket 2 e 3 depositati in `_sorgenti/` (da lì in poi in sola
    lettura). In un ciclo di **nuova versione** i materiali della versione
    precedente sono ereditati: si depositano solo quelli nuovi.
- **Conformità:** C1, C4, C9.

### 5. Gap analysis sul materiale sorgente

- **Fase:** F1 · **Riga RACI:** «F1: Esecuzione Gap Analysis»
- **RACI:** R AI · A HTV · I Product PM, TDPM, SME
- **Descrizione:** analizzare sorgenti e Questionario contro i requisiti delle 5
  sezioni e produrre domande mirate, numerate e raggruppate per sezione.
- **Procedura:** `gap-analysis`
- **DoD:**
  - artefatto in `_lavorazione/gap-analysis/`, datato;
  - domande numerate per sezione, con indicazione dei materiali richiesti;
  - blocco di tracciabilità in coda al documento;
  - HTV ha rivisto e validato le domande prima di inoltrarle (è l'Accountable);
  - domande riportate o collegate nel ticket 6.
- **Gate:** non si passa a F2 finché il ticket 6 non è chiuso.
- **Conformità:** C2, C5.

### 6. Risposte SME ai gap e consegna materiali mancanti

- **Fase:** F1 → rientro in «F0: Fornitura Materiali Tecnici» *(le risposte sono
  nuovo input tecnico certificato)*
- **RACI:** R SME · A Product PM · C HTV · I TDPM
- **Descrizione:** rispondere punto per punto alle domande della gap analysis e
  consegnare i materiali mancanti.
- **DoD:**
  - ogni domanda ha risposta o è marcata esplicitamente «non disponibile»
    (diventa un [Da verificare] tracciato, non un'invenzione);
  - risposte archiviate in `_lavorazione/` (campo «Risposta» della gap analysis
    o file parallelo `*-risposte-*.md`; decisioni in `decisioni-sme/`);
  - nuovi materiali in `_sorgenti/`.
- **Conformità:** C2, C6, B4, B6.

### 7. Proposta di indice strutturato

- **Fase:** F2 · **Riga RACI:** «F2: Parere sull'Indice Strutturato»
- **RACI:** R AI · A HTV · C Product PM, SME, TDPM
- **Descrizione:** riorganizzare tutto il materiale (originale + integrazioni)
  nelle 5 sezioni e proporre l'indice con abstract di 1-2 frasi per voce.
  L'indice è un'**ipotesi di lavoro**: orienta la redazione, non la vincola.
- **Procedura:** `indice`
- **DoD:**
  - artefatto in `_lavorazione/indice/`;
  - titoli conformi alle regole di naming (`01` §6);
  - voci con materiale insufficiente marcate **[Da verificare]**;
  - classificazione Diátaxis corretta per ogni voce (Tutorial = how-to atomica,
    Casi d'uso = tutorial end-to-end).
- **Conformità:** A1, A3, A4, C3.

### 8. Raccolta del parere sull'indice strutturato

- **Fase:** F2 · **Riga RACI:** «F2: Parere sull'Indice Strutturato»
- **RACI:** R HTV · A HTV · C Product PM, SME, TDPM
- **Descrizione:** sollecitare e registrare i pareri sull'indice proposto —
  Product PM (impianto e priorità), SME (fattibilità tecnica), TDPM (standard di
  piattaforma) — e sbloccare la redazione. Quello che si raccoglie è un
  **parere non vincolante**, non un'approvazione dell'architettura: il ticket
  ha una sola funzione, **sbloccare 9–13**.
- **Natura del passaggio — obbligatorio ma non ostativo:**
  - *obbligatorio*: nessun capitolo si redige prima che il parere sia stato
    richiesto e registrato;
  - *non ostativo*: i rilievi **non** bloccano la chiusura del ticket né
    l'apertura della redazione. Si registrano e si recepiscono in corso di F3.
- **Procedura:** `indice` (registrazione del parere)
- **DoD:**
  - parere registrato: chi si è espresso, quando, su quale versione dell'indice
    (o l'annotazione «parere non pervenuto»), in
    `_lavorazione/indice/parere-indice-v<N>.md`;
  - rilievi trascritti, con l'indicazione se sono già recepiti nell'indice o
    rinviati alla F3;
  - **non** si attende un'approvazione formale del Product PM: l'unica
    approvazione vincolante interna del ciclo è il ticket 21.
- **Conformità:** C3, C5, C8.

> L'architettura del manuale non ha un gate proprio: è approvata, con il resto
> del manuale, dal «visto si stampi» del ticket 21, e valutata a posteriori
> dall'attestazione di conformità (ticket 24, asse A).

### 9–13. Redazione (un ticket per sezione)

Tutti: **Fase** F3 · **Riga RACI** «F3: Redazione Capitoli» ·
**R** AI · **A** HTV · **C** SME, TDPM · **I** Product PM ·
**Procedura** `redigi` · **Bloccati da** ticket 8.

| Ticket | Cartella | Tipo Diátaxis | Note specifiche |
| --- | --- | --- | --- |
| #09 Redazione sezione "Per iniziare" | `01` | Explanation + how-to essenziali | Panoramica prodotto + primi passi; il «perché» resta separato dalle procedure |
| #10 Redazione Tutorial | `02` | How-to guide | Guide atomiche, titolo «Come» + infinito + oggetto; template Obiettivo→Prerequisiti→Passaggi→Risultato atteso |
| #11 Redazione Riferimenti Tecnici | `03` | Reference | Template Caratteristiche→**Ciclo di vita**→Errori→Esempio; il Ciclo di vita è obbligatorio; include il glossario |
| #12 Redazione Riferimenti Normativi | `04` | Reference | Per voce: titolo fonte, estremi, link ufficiale, 1-2 frasi sull'aspetto informato |
| #13 Redazione Casi d'uso | `05` | Tutorial | Scenario end-to-end che combina più Tutorial; da redigere **dopo** Tutorial e Riferimenti Tecnici, che linka |

- **DoD comune a 9–13:**
  - ogni capitolo corrisponde a una voce dell'indice proposto in 7, **oppure** la
    divergenza è tracciata (indice aggiornato o motivazione registrata in
    `_lavorazione/indice/`);
  - file solo in `01..05/`, nessun artefatto di lavorazione tra i capitoli;
  - purezza dei tipi rispettata (nessuna mescolanza procedura/spiegazione/reference);
  - nessuna duplicazione di parametri o codici di errore: link ai Riferimenti;
  - forma impersonale, presente indicativo, acronimi definiti alla prima occorrenza;
  - claim etichettati [Confermato] / [Dedotto] / [Da verificare];
  - checklist pre-consegna (`01` §10) applicata dall'HTV.
- **Conformità:** A2, A4, A5, A6, A7, A8, B1, B2, B3, B4, C3, C4.

### 14. Autocontrollo editoriale e chiusura dei [Da verificare]

- **Fase:** F3 · **RACI:** R HTV · A HTV · C AI
- **Descrizione:** passata trasversale su tutti i capitoli prima di aprire la
  revisione: coerenza fra sezioni, link interni, glossario, marcatori residui.
  È la «qualità editoriale intermedia» presidiata dall'HTV.
- **DoD:**
  - nessun `[Da verificare]` nei capitoli `01..05`: ogni occorrenza è risolta,
    oppure escalata come domanda allo SME (nuovo sotto-task), mai pubblicata
    come fatto;
  - spot-check degli elementi tecnici (endpoint, codici, payload) contro
    `_sorgenti/`: nessun elemento non rintracciabile;
  - `01..05` contiene solo capitoli; `_lavorazione/` solo artefatti di processo.
- **Conformità:** B4, B5, B6, C4.

### 15. Apertura della fase di revisione

- **Fase:** F3 · **RACI:** R HTV · A HTV · I TDPM, SME
- **Descrizione:** chiudere la generazione dei capitoli e aprire la revisione
  tracciata; da qui ogni iterazione va registrata.
- **Procedura:** `avvia-revisione`
- **DoD:** `stato: in-revisione` e `avvio_revisione` valorizzati in
  `_lavorazione/stato-manuale.md`.
- **Conformità:** C9.

### 16. Esportazione per verifica e revisione

- **Fase:** F3 · **RACI:** R HTV · A HTV · I SME, TDPM, Product PM
- **Descrizione:** esportare il manuale in un unico file HTML locale e
  incollarlo in un documento condiviso da mandare in verifica e revisione. È
  una **copia di lavoro provvisoria**, non una pubblicazione: la pubblicazione
  sul Developer Portal è il ticket 22, a valle delle approvazioni.
- **Procedura:** `esporta`
- **DoD:** documento condiviso creato dall'esportazione HTML, con le immagini
  dei diagrammi inserite, e link condiviso con SME, TDPM e Product PM.
- **Conformità:** —

### 17. Revisione tecnica di accuratezza SME — iterazione N

- **Fase:** F3 · **Riga RACI:** «F3: Revisione Tecnica (Accuracy)»
- **RACI:** R SME · A HTV · C Product PM · I TDPM
- **Descrizione:** verifica dell'accuratezza dei contenuti rispetto alla realtà
  del prodotto, con commenti e modifiche tracciate.
- **DoD:**
  - `.docx` con commenti e revisioni consegnato in `_sorgenti/revisioni/`, con
    nome `<data>-<serie>.docx` (es. `2026-08-10-revisione-sme.docx`), che
    abilita il confronto con il drop precedente della stessa serie;
  - revisore e data identificabili nel documento;
  - esito dichiarato: «accurato» oppure «rilievi da recepire».
- **Conformità:** C6, C9.

### 18. Recepimento revisione — iterazione N

- **Fase:** F3 · **Riga RACI:** «F3: Redazione Capitoli»
- **RACI:** R AI · A HTV · C SME
- **Descrizione:** ingerire il drop di revisione, produrne la gap analysis di
  revisione e rigenerare i capitoli impattati.
- **Procedure:** `revisione`, poi `redigi` per ogni capitolo impattato.
- **DoD:**
  - gap analysis di revisione in `_lavorazione/gap-analysis/`, con ogni commento
    tracciato a una decisione (recepito / non recepito con motivazione /
    domanda aperta);
  - capitoli impattati rigenerati;
  - riga dell'iterazione aggiunta al «Registro iterazioni di revisione» in
    `stato-manuale.md`;
  - punti ancora aperti → nuova coppia di ticket 17/18.
- **Conformità:** C6, C9, B4.

### 19. Revisione standard editoriali e di piattaforma

- **Fase:** F3 · **RACI:** R TDPM · A HTV · C AI
- **Descrizione:** terzo livello di revisione della Fase 3 («tecnica,
  editoriale, standard portale»): il TDPM verifica l'aderenza agli standard
  stilistici e ai vincoli della piattaforma prima del passaggio in F4.
- **DoD:**
  - rilievi del TDPM elencati sul ticket e recepiti (o motivati);
  - verificati i vincoli di piattaforma del Developer Portal (struttura file,
    metadati, asset, link).
- **Conformità:** A8, B1, B2, B3.

### 20.N. Approvazione stakeholder esterno — <ENTE>

**Uno per ogni ente dichiarato nel ticket 1**, numerati `20.1`, `20.2`, …
nell'ordine di dichiarazione. Se `approvazioni_esterne` è vuoto non esiste
alcun ticket di questa famiglia e la riga del riepilogo si elimina: la loro
assenza non è una lacuna di processo (C10 vale ⚪).

- **Fase:** F3.7 · **Riga RACI:** «F3.7: Approvazione Stakeholder Esterni»
- **RACI:** R HTV · A Product PM · C TDPM, SME · I AI — l'**atto approvativo è
  dell'ente terzo**, che non è assegnatario JIRA: sul ticket se ne registra
  l'esito.
- **Descrizione:** sottoporre **all'ente indicato nel titolo** il manuale
  **uscito dalle revisioni di Fase 3** (ticket 19) e raccoglierne
  l'approvazione formale. Un ticket, un ente.
- **Natura del passaggio — opzionale ma vincolante:** può non esistere affatto;
  ma ogni ticket di questa famiglia che esiste è **ostativo**: il ticket 21 non
  si apre finché **tutti** non sono chiusi con esito positivo, e il «visto si
  stampi» del Product PM **non può surrogarli**.
- **Esiti** (per singolo ente):
  - ✅ approvato → concorre a sbloccare il ticket 21, che parte solo con tutti;
  - 🟡 approvato con rilievi → i rilievi rientrano in F3 (ticket 18);
  - 🔴 non approvato → rientro in F3, nessuna pubblicazione.
- **DoD:**
  - esito, data, riferimento del pacchetto sottoposto (quale versione del
    manuale) e persona o unità dell'ente che si è espressa;
  - evidenza archiviata in `_lavorazione/` (comunicazione formale, verbale o
    equivalente) — non basta un «ok» riferito a voce;
  - rilievi tracciati e, se recepiti, il riferimento al ticket 18 che li ha
    chiusi;
  - riga nella sezione «Ciclo di vita» di `stato-manuale.md`.
- **Conformità:** C10, C5, C8.

### 21. Approvazione finale

- **Fase:** F4 · **Riga RACI:** «F4: Approvazione Finale (Visto si stampi)»
- **RACI:** A Product PM · C TDPM · I SME, HTV
- **Descrizione:** firma finale del Product PM («visto si stampi»),
  **condizione necessaria e vincolante** per la pubblicazione, espressa sulla
  base delle revisioni chiuse e delle eventuali approvazioni esterne. Non attende
  un report di conformità: quello arriva dopo (ticket 24), a constatare.
- **Precondizioni:** revisioni di F3 chiuse (ticket 19) **e**, se esistono
  ticket 20.N, la chiusura con esito positivo di **tutti**.
- **DoD:**
  - approvazione esplicita registrata (chi, quando, su quale versione);
  - se previste, approvazioni esterne tutte acquisite e richiamate nel ticket;
  - riga nella sezione «Ciclo di vita» di `stato-manuale.md`.
- **Conformità:** C7, C8.

### 22. Pubblicazione sul Developer Portal

- **Fase:** F4 · **Riga RACI:** «F4: Pubblicazione Developer Portal»
- **RACI:** R TDPM · A Product PM · C HTV · I SME
- **Descrizione:** pubblicazione operativa dei contenuti approvati sul
  Developer Portal, con verifica finale di aderenza agli standard di
  piattaforma.
- **DoD:**
  - contenuti online e raggiungibili;
  - link interni e ancore verificati in produzione;
  - URL pubblici riportati nel ticket.
- **Conformità:** C7.

### 23. Attestazione di pubblicazione nel workspace

- **Fase:** F4 · **RACI:** R HTV · A TDPM · I Product PM, SME
- **Descrizione:** attestare nel workspace la chiusura della revisione e
  l'avvenuta pubblicazione, così che la tracciabilità del processo resti
  verificabile. **Non chiude il ciclo**: lo chiude il ticket 24.
- **Procedura:** `pubblicato-in-prod`
- **DoD:**
  - `stato: pubblicato-in-prod` e `pubblicazione_prod` valorizzati in
    `stato-manuale.md`;
  - date in ordine cronologico: creazione ≤ `avvio_revisione` ≤ iterazioni ≤
    `pubblicazione_prod`.
- **Conformità:** C7, C9.

### 24. Attestazione di conformità (post-pubblicazione)

- **Fase:** F4.5 · **Riga RACI:** «F4.5: Attestazione di Conformità»
- **RACI:** R AI · A HTV · C TDPM, SME · I Product PM
- **Descrizione:** applicare la griglia di conformità (assi A, B, C) al manuale
  **già pubblicato** e produrre il report. **Constata, non autorizza**: è
  l'ultimo passo del ciclo, non un gate. Va eseguita **dopo** il ticket 23 —
  prima di allora l'asse C non è valutabile per intero (C7, C9, C10 guardano il
  ciclo chiuso).
- **Procedura:** `valuta-conformita`
- **DoD:**
  - report in `_lavorazione/conformita/`, con verdetto e blocco di
    tracciabilità;
  - verdetto ✅ o 🟡 → il ciclo si chiude; i rilievi 🟡 restano elencati nel
    report e alimentano la F5;
  - verdetto 🔴 → si apre il ticket 25 (remediation) e il ciclo **non** si
    chiude finché non è concluso;
  - report richiamato nella sezione «Ciclo di vita» di `stato-manuale.md`.
- **Conformità:** l'intera griglia.

### 25. Remediation dei rilievi di conformità

**Da creare solo con verdetto 🔴** sul ticket 24.

- **Fase:** F4.5 · **Riga RACI:** «F4.5: Remediation dei Rilievi (verdetto 🔴)»
- **RACI:** A/R HTV · R AI (rigenerazione dei contenuti) · C Product PM,
  SME (difetti tecnici), TDPM (standard)
- **Descrizione:** sanare i 🔴/❔ su criteri bloccanti (🚧) elencati nel report e
  **ripubblicare**. Un sotto-task per difetto, con l'attore responsabile indicato
  dal report. Il manuale resta online durante la remediation.
- **DoD:**
  - tutti i difetti bloccanti sanati e le correzioni ripubblicate sul portale;
  - `valuta-conformita` rieseguita con verdetto ✅ o 🟡;
  - riga in «Ciclo di vita» di `stato-manuale.md` con data e riferimento.
- **Conformità:** criteri 🚧 dell'asse coinvolto.
