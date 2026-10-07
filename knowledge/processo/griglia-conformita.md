# Griglia di conformità — Framework TechDocs + Processo HITL

> Rubrica di valutazione applicata a ciascun manuale **a pubblicazione
> avvenuta**, come attestazione di fine ciclo. Verifica due assi indipendenti: l'aderenza al **framework
> TechDocs** (la personalizzazione PagoPA di Diátaxis) e l'aderenza al
> **processo HITL** (Human-in-the-Loop) di redazione e validazione.
>
> Fonti di verità: `../01-manuale-editoriale.md` (regole editoriali),
> `../02-framework-techdocs.md` (i 4 tipi e la mappatura), `hitl.md` (fasi,
> ruoli e matrice RACI) e il contratto `AGENTS.md` (gate e regole non
> negoziabili). In caso di conflitto prevalgono quei documenti.
>
> Questa griglia è applicata dalla procedura `valuta-conformita` ed è lo
> strumento della **Fase 4.5 — Attestazione di Conformità** del processo HITL.
> Fa parte del processo: un manuale è valutato con la griglia della versione di
> processo che dichiara in `stato-manuale.md` (`processo`).
> **Constata, non autorizza**: non condiziona la pubblicazione, che è già
> avvenuta. Un verdetto 🔴 non revoca nulla — obbliga a una remediation
> tracciata.

## §1. Come si usa

1. Per ogni **criterio** si assegna uno **stato** e, dove serve, una nota con
   evidenza (file + sezione) o l'esempio di non conformità.
2. Ogni criterio ha una **severità** predefinita che determina l'impatto sul
   verdetto finale.
3. Dagli stati si deriva il **punteggio di dimensione** e il **verdetto di
   conformità** (§5).
4. Il report chiude con il **blocco di tracciabilità** di `01`, §8.

### Scala di stato

| Stato | Simbolo | Significato |
| --- | --- | --- |
| Conforme | ✅ | Il criterio è pienamente soddisfatto. |
| Parziale | 🟡 | Soddisfatto in parte; esistono eccezioni circoscritte. |
| Non conforme | 🔴 | Il criterio non è soddisfatto. |
| Non applicabile | ⚪ | Il criterio non si applica a questo manuale (motivare). |
| Non verificabile | ❔ | Manca l'evidenza per decidere (tratta come rischio). |

### Scala di severità

| Severità | Simbolo | Effetto sul verdetto |
| --- | --- | --- |
| Bloccante | 🚧 | Un solo 🔴 apre una **remediation obbligatoria**: il ciclo non si chiude finché non è risolto. |
| Rilevante | ⚠️ | Più 🔴/🟡 declassano il verdetto a «con rilievi». |
| Migliorativo | 💡 | Non blocca; alimenta le raccomandazioni. |

Regola d'oro: nel dubbio tra due stati, scegli il più severo e motiva. La
conformità è una dichiarazione verificabile, non un'impressione.

---

## §2. Asse A — Conformità al framework TechDocs (Diátaxis PagoPA)

Valuta il **prodotto** (i capitoli in `01..05`). Riferimenti: `01` §3, §6, §9;
`02` tutto.

| ID | Criterio | Come verificare | Severità |
| --- | --- | --- | --- |
| **A1** | **Copertura e collocazione delle 5 sezioni.** Le sezioni presenti sono mappate sulle cartelle corrette (`01` Per iniziare, `02` Tutorial, `03` Riferimenti Tecnici, `04` Riferimenti Normativi, `05` Casi d'uso). | Confronta l'albero cartelle e `00-indice.md` con `01` §3. Sezioni assenti giustificate dallo scope (⚪), non mancanti per omissione. | ⚠️ |
| **A2** | **Purezza dei tipi (no mescolanza).** Nessuna unità di contenuto mescola procedura, spiegazione e reference. | Applica la bussola di `02` §2 a ogni capitolo e ai paragrafi sospetti. Cerca spiegazioni infilate nei Tutorial, procedure nei Riferimenti, specifiche complete nei Casi d'uso. | 🚧 |
| **A3** | **Mappatura sezione ↔ tipo Diátaxis.** Ogni sezione applica le regole del tipo Diátaxis corretto (`02` §7): Tutorial→how-to, Casi d'uso→tutorial, Riferimenti→reference, Panoramica→explanation. | Verifica che i Casi d'uso siano tutorial end-to-end (non how-to) e i Tutorial siano how-to atomici (non tutorial). Attenzione alla confusione di `02` §8.1. | ⚠️ |
| **A4** | **Naming dei titoli.** I titoli rispettano `01` §6 (Tutorial: «Come» + infinito + oggetto; Casi d'uso: infinito + scenario; Riferimenti: nome del componente). | Scorri i titoli H1 dei capitoli. Un titolo ambiguo è un difetto bloccante per la how-to (`02` §4). | ⚠️ |
| **A5** | **Aderenza ai template di unità (`01` §9).** Tutorial: Obiettivo→Prerequisiti→Passaggi→Risultato atteso. Caso d'uso: Scenario→Prerequisiti→Flusso→Risultato finale. Reference: Caratteristiche→**Ciclo di vita**→Errori→Esempio. | Verifica la presenza delle sezioni obbligatorie dei template. Il **Ciclo di vita** nei Riferimenti Tecnici è obbligatorio (`01` §3.4). | ⚠️ |
| **A6** | **Progressive disclosure e link.** I dettagli di specifica sono link ai Riferimenti Tecnici, non copie; contenuti lunghi in `<details>`. | Cerca duplicazioni di parametri/errori tra Tutorial/Casi d'uso e Riferimenti (`01` §7.1). La duplicazione è non conformità. | ⚠️ |
| **A7** | **Regole per tipo.** Tutorial (how-to): parte dal problema, solo azione, imperativi condizionali dove serve. Casi d'uso (tutorial): destinazione mostrata subito, percorso lineare senza alternative, risultati osservabili. Reference: austera, descrittiva, struttura speculare al prodotto. Explanation: spiega il «perché», separata dalle procedure. | Campiona 1-2 unità per tipo e verifica le regole di `02` §3–§6. | 💡 |
| **A8** | **Formattazione markdown (`01` §7.2).** Heading gerarchici senza salti, blocchi di codice con linguaggio esplicitato, tabelle per i dati strutturati, grassetto per parametri/UI. | Ispeziona i sorgenti markdown. Codice senza linguaggio o salti di heading = 🟡. | 💡 |

---

## §3. Asse B — Conformità editoriale e di veridicità

Valuta stile, tracciabilità e le **regole non negoziabili** del contratto.
Riferimenti: `01` §5, §8; `AGENTS.md` «Regole non negoziabili».

| ID | Criterio | Come verificare | Severità |
| --- | --- | --- | --- |
| **B1** | **Forma allocutiva impersonale.** Impersonale di default; imperativo ammesso nei passaggi numerati; seconda persona solo se richiesta dal committente (`01` §5). | Cerca «devi/puoi/tu» fuori dai casi ammessi. | ⚠️ |
| **B2** | **Stile.** Presente indicativo, forma attiva, frasi brevi, niente teoria scollegata da un'esigenza pratica (`01` §2, §5). | Lettura a campione dei capitoli. | 💡 |
| **B3** | **Acronimi e glossario.** Acronimi definiti alla prima occorrenza; i ricorrenti presenti nel glossario dei Riferimenti Tecnici (`01` §3.4, §5). | Verifica prima occorrenza + presenza in glossario. | 💡 |
| **B4** | **Tracciabilità dei claim.** Ogni claim tecnico è [Confermato] (fonte citata), [Dedotto] (inferenza segnalata) o [Da verificare] — o le etichette sono state risolte a valle come da `01` §8. | Verifica che i capitoli pubblicati non presentino [Da verificare] come fatti e che le fonti dei confermati siano rintracciabili in `_lavorazione/`. | 🚧 |
| **B5** | **Nessun [Da verificare] irrisolto pubblicato come fatto.** Nei capitoli `01..05` non restano marcatori [Da verificare] spacciati per informazione confermata. | `grep` di `[Da verificare]` nei capitoli; ogni occorrenza va giustificata o risolta. | 🚧 |
| **B6** | **Niente invenzioni.** Nessun endpoint, parametro, codice di errore, valore, evento, persona, studio o citazione non presente nelle fonti (`AGENTS.md`, regola non negoziabile 2). | Spot-check degli elementi tecnici (endpoint, codici, payload) contro `_sorgenti/` e le decisioni SME. Un elemento non rintracciabile = 🔴 bloccante. | 🚧 |

---

## §4. Asse C — Conformità al processo HITL

Valuta il **processo** che ha prodotto il manuale (le fasi, i gate, gli
artefatti, le validazioni umane). Riferimenti: `hitl.md` (fasi F0–F5 e
matrice RACI); `AGENTS.md` «Processo a 3 fasi» e «Mappa cartelle».

**Corrispondenza fasi:** le 3 fasi operative di `AGENTS.md`/`01` §4 sono un
sottoinsieme delle fasi HITL — F0 (materiali) → C1; F1 (gap analysis) → C2;
F2 (indice) → C3; F3 (redazione + revisioni) → C4, C5, C6; F3.7 (approvazioni
esterne, se previste) → C10; F4 (approvazione e pubblicazione) → C7.

**Che cosa NON verifica l'asse C sull'indice:** il pronunciamento di F2 è un
**parere non vincolante**, non un'approvazione.
L'asse C verifica quindi che il parere sia stato *raccolto e registrato* prima
della redazione (C3, C5), non che l'indice sia stato *approvato* né che i
capitoli gli aderiscano alla lettera. La qualità dell'architettura si valuta
sull'**asse A** (A1, A3, A4), non qui. L'applicazione di **questa griglia** è la Fase 4.5 del
processo (`hitl.md`), attestazione che segue la pubblicazione. La ripartizione
in ticket JIRA è in `ticket-jira.md`.

**Fonte del ciclo di vita:** `<prodotto>/<manuale>/<versione>/_lavorazione/stato-manuale.md` —
frontmatter di identità (`prodotto`, `manuale`, `versione`, `slug`), di stato
(`stato`, `avvio_revisione`, `pubblicazione_prod`) e di scope approvativo
(`approvazioni_esterne`, dichiarato in F0 e letto da C10), «Ciclo di vita»
e «Registro iterazioni di revisione». L'identità dichiarata deve essere coerente
con il path in cui il file si trova: un disallineamento fra frontmatter e cartella
è un difetto di tracciabilità (C9), perché rompe la corrispondenza con i ticket
JIRA di quel ciclo. Rende tracciabile la revisione iterativa,
altrimenti opaca. La valutazione di conformità va eseguita
**dopo** l'approvazione finale e la procedura `pubblicato-in-prod`: è la Fase
4.5, attestazione di fine ciclo (HTV Accountable, AI Responsible).

| ID | Criterio | Come verificare | Severità |
| --- | --- | --- | --- |
| **C1** | **Fase 0 — Materiali certificati.** Il materiale grezzo è in `_sorgenti/` e, se previsto, esiste il Questionario di Contesto. | Presenza di `_sorgenti/` popolata; il Questionario è citato o presente. La sua assenza è un gap (`01` §4.1). | ⚠️ |
| **C2** | **Fase 1 — Gap analysis eseguita.** Esiste una gap analysis in `_lavorazione/gap-analysis/`, con domande numerate e raggruppate per sezione. | Presenza dell'artefatto e chiusura dei gap rilevanti (o loro tracciamento). | ⚠️ |
| **C3** | **Fase 2 — Indice proposto e parere raccolto.** Esiste un indice strutturato in `_lavorazione/indice/` ed esiste traccia del **parere non vincolante** su di esso (chi si è espresso, quando, su quale versione), raccolto prima dell'apertura della redazione. | Verifica l'artefatto in `_lavorazione/indice/` e la registrazione del parere (ticket #8, `parere-indice-v<N>.md` in `_lavorazione/indice/`). Le divergenze fra indice e capitoli **non** sono di per sé una non conformità — l'indice è un'ipotesi di lavoro rivedibile: sono 🟡 solo se non tracciate (né indice aggiornato, né motivazione registrata). Indice assente = 🔴; parere mai richiesto = 🔴. | ⚠️ |
| **C4** | **Fase 3 — Redazione tracciabile.** I capitoli stanno solo in `01..05`; gli artefatti di processo (gap analysis, indici, decisioni) solo in `_lavorazione/`. Nessun materiale di lavorazione pubblicato tra i capitoli. | Verifica la separazione cartelle di `AGENTS.md` «Mappa cartelle». File di lavorazione in `01..05` = 🔴. | 🚧 |
| **C5** | **Rispetto dei gate (nessun salto di fase).** Esistono le tracce che ogni fase ha preceduto la successiva (gap analysis prima dell'indice, indice **e relativo parere** prima della redazione). | Coerenza cronologica/logica degli artefatti in `_lavorazione/`. Il parere di F2 è obbligatorio ma **non ostativo**: la redazione avviata a fronte di rilievi aperti è legittima, purché i rilievi risultino registrati e poi recepiti; la redazione avviata **senza** che il parere sia stato richiesto è un salto di fase. | ⚠️ |
| **C6** | **Validazione tecnica SME (RACI F3).** Esiste traccia della revisione tecnica di accuratezza dello SME (es. decisioni in `_lavorazione/decisioni-sme/`, drop di revisione in `_sorgenti/revisioni/`, righe `revisione` nel Registro iterazioni). | Presenza di decisioni SME registrate o di revisioni ingerite con la procedura `revisione`; incrocia col Registro iterazioni di `stato-manuale.md`. | ⚠️ |
| **C7** | **Chiusura del ciclo e pubblicazione in produzione (RACI F4).** L'avvenuta pubblicazione in produzione è attestata dal flag `stato: pubblicato-in-prod` (+ `pubblicazione_prod`), impostato dalla procedura `pubblicato-in-prod`; la nota di «Ciclo di vita» riporta, se disponibile, l'approvazione Product PM («visto si stampi»). | Leggi `stato-manuale.md`. La griglia si applica a valle della pubblicazione, quindi lo stato atteso è `pubblicato-in-prod`: se manca ogni traccia di approvazione, → 🔴/❔. Uno stato ancora `in-revisione` significa che l'attestazione è stata eseguita **fuori tempo**, prima della F4: dillo nel report e tratta C7 come ❔. | 🚧 |
| **C8** | **Coerenza con la matrice RACI.** I passaggi chiave hanno l'Accountable/Responsible previsti; l'AI ha solo sistematizzato, non deciso in autonomia su contenuti tecnici. | Incrocia gli artefatti con la matrice RACI di `hitl.md`: certificazione materiali → Product PM (A) / SME (R); gap analysis → HTV (A) / AI (R); parere sull'indice → HTV (A) / AI (R), Product PM consultato (**C**: parere non vincolante, non approvazione — non segnalare l'assenza di un'approvazione del Product PM in F2); revisione tecnica → HTV (A) / SME (R); valutazione di conformità → HTV (A) / AI (R); remediation dei rilievi 🔴 → HTV (A/R), AI (R); approvazione degli stakeholder esterni, se prevista → Product PM (A) / HTV (R), atto approvativo dell'ente terzo; «visto si stampi» → Product PM (A); pubblicazione portale → TDPM (R). Segnala i punti dove manca l'attore Accountable. | 💡 |
| **C9** | **Ciclo di vita tracciato (con date coerenti).** Esiste `_lavorazione/stato-manuale.md`; lo `stato` è coerente con gli artefatti (capitoli presenti se ≥ `in-revisione`); se `in-revisione`/`pubblicato-in-prod` il **Registro iterazioni** riflette revisioni, gap analysis e rigenerazioni presenti in `_lavorazione/` e `_sorgenti/revisioni/`; le **date** sono valorizzate e in ordine cronologico. | Confronta frontmatter, «Ciclo di vita» e «Registro iterazioni» con gli artefatti reali. Verifica l'ordine: `avvio_revisione` ≤ date del registro ≤ `pubblicazione_prod`. Date mancanti, incoerenti o fuori sequenza = 🟡/🔴. Registro vuoto a fronte di revisioni presenti = 🟡/🔴. File assente = 🔴 (processo non tracciato). | 🚧 |
| **C10** | **Fase 3.7 — Approvazione degli stakeholder esterni (se prevista).** Se in `stato-manuale.md` è dichiarato almeno uno stakeholder esterno (`approvazioni_esterne`), per **ciascuno** esiste traccia dell'approvazione formale, ottenuta **prima** dell'approvazione finale e della pubblicazione. | Leggi `approvazioni_esterne` nel frontmatter. **Nessuno dichiarato → ⚪** (la fase non si applica: non è una lacuna). Se dichiarati: per **ciascun** ente cerca l'esito registrato sul proprio ticket (`20.N`, uno per soggetto) con l'evidenza in `_lavorazione/`. Un ente dichiarato senza ticket, o con ticket ma senza esito, non è coperto dagli altri: le approvazioni non si accorpano. Approvazione mancante o non tracciata = 🔴: a valle della pubblicazione non esistono approvazioni «ancora pendenti», perché la F4 non doveva aprirsi senza. Approvazione con rilievi: 🟡 finché i rilievi non risultano recepiti. | 🚧 |

---

## §5. Calcolo del verdetto

### Punteggio di dimensione

Per ogni asse (A, B, C) calcola la distribuzione degli stati e assegna un
livello di dimensione:

- **Solido** — nessun 🔴; al più 🟡 su criteri 💡.
- **Adeguato** — nessun 🔴 bloccante; 🟡/🔴 solo su criteri ⚠️/💡.
- **A rischio** — presenza di 🔴 su criteri ⚠️, oppure ❔ su criteri 🚧.
- **Non conforme** — almeno un 🔴 su criterio 🚧.

### Verdetto di conformità

| Verdetto | Condizione | Effetto |
| --- | --- | --- |
| ✅ **Conforme** | Nessun 🔴/❔ su criteri 🚧; asse più debole ≥ «Adeguato». | Il ciclo si chiude. |
| 🟡 **Conforme con rilievi** | Nessun 🔴 su criteri 🚧, ma presenza di 🟡/🔴 su criteri ⚠️. Elencare i rilievi e le azioni. | Il ciclo si chiude; i rilievi alimentano la F5. |
| 🔴 **Non conforme** | Almeno un 🔴 (o ❔) su un criterio 🚧. Elencare i difetti da sanare. | **Remediation tracciata**: rientro in F3 sui punti contestati e ripubblicazione. Il manuale resta online nel frattempo. |

Il verdetto è **guidato dai bloccanti**, non dalla media: un solo criterio
bloccante non soddisfatto obbliga alla remediation, per quanto buono sia il
resto. «Bloccante» non significa più «impedisce la pubblicazione» — la
pubblicazione è già avvenuta — ma «impedisce di considerare chiuso il ciclo».

---

## §6. Struttura del report generato

La procedura `valuta-conformita` produce un markdown con:

1. **Intestazione** — manuale, slug, data, versione di processo seguita, verdetto.
2. **Sintesi esecutiva** — verdetto + 2-3 frasi + tabella dei 3 assi con
   livello di dimensione.
3. **Difetti da sanare** — elenco puntato dei 🔴/❔ su criteri 🚧, con azione
   richiesta, attore responsabile (RACI) e ticket di remediation. Vuoto se
   conforme.
4. **Dettaglio per asse** — le tre tabelle (A, B, C) con colonne:
   ID · Criterio · Stato · Severità · Evidenza/Nota.
5. **Raccomandazioni** — miglioramenti su criteri 💡/⚠️ non bloccanti.
6. **Blocco di tracciabilità** — nel formato di `01` §8 (Confermato / Dedotto /
   Da verificare / Livello di confidenza), riferito alla **valutazione stessa**:
   cosa è stato verificato con evidenza diretta, cosa dedotto, cosa non
   verificabile.

Il template concreto è in `kit/template/report-conformita.md`; la procedura lo
usa come scheletro.
