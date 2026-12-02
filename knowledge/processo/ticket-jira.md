# Ticket JIRA del ciclo di lavorazione di un manuale

> Come si traccia su JIRA il ciclo di vita di **un singolo manuale**, dalla
> raccolta dei sorgenti alla pubblicazione sul Developer Portal e
> all'attestazione di conformità.
>
> Fonti: `hitl.md` (fasi, ruoli, matrice RACI), `griglia-conformita.md`
> (criteri A/B/C e verdetto), `../01-manuale-editoriale.md` §4 e il contratto
> `AGENTS.md` (gate e artefatti).
>
> L'elenco dei ticket, con descrizione e DoD di ciascuno, è nel template
> `kit/template/ticket-jira.md`. Gate, ticket ripetibili e artefatti attesi sono
> dati, in `kit/dati/processo/<versione>.toml`: le procedure e i tools li
> leggono da lì.

## Identità: prodotto / manuale / versione

Un manuale è identificato da tre coordinate, mai da una sola:

| Coordinata | Dove vive |
| --- | --- |
| **Prodotto** | Cartella di primo livello ed **epica** JIRA |
| **Manuale** | Cartella del manuale e quadre del titolo dei ticket |
| **Versione** | Cartella di versione in semver (`v1.0.0`) e quadre del titolo dei ticket |

Lo slug del manuale **non è univoco da solo**: due prodotti possono avere
manuali omonimi. È la coppia prodotto + manuale a identificarlo, la versione a
datarne il ciclo di lavorazione.

Su JIRA questo si traduce in **un'epica per prodotto**, che vive nel tempo e
raccoglie tutti i manuali di quel prodotto, e nel **contesto di lavoro fra
quadre** nel titolo di ogni ticket.

## L'istanza di un ciclo

Ogni ciclo di lavorazione — cioè ogni versione di un manuale — ha la propria
istanza dell'elenco in `<prodotto>/<manuale>/<versione>/_lavorazione/ticket-jira.md`.
La generano le procedure `nuovo-manuale` (prima versione) e `nuova-versione`
(versione successiva), con l'identità già risolta:

- **titolo dei ticket**: `<PROGETTO>-XXX - [<Manuale> <versione>] #NN descrizione`,
  con la versione in semver completo, la stessa stringa della cartella. La
  patch non si abbrevia: `v1.2.0` e `v1.2.1` sono due cicli distinti;
- **`<PROGETTO>-XXX`** segna un ticket **ancora da creare**. `<PROGETTO>` è la
  chiave del progetto JIRA, ricavata da quella dell'epica (`ABC-812` → `ABC`):
  i ticket di un ciclo stanno nel progetto della loro epica. Si sostituisce con
  la chiave reale man mano che i ticket nascono (procedura `aggiorna-ticket`);
- **l'epica** è già risolta alla generazione, con chiave e titolo: esiste prima
  del file (DoD del ticket #01) e non va duplicata.

**Il `#NN` è il numero del ticket nell'elenco** e resta nel titolo: è ciò che
rende una riga ritrovabile su JIRA anche quando il titolo reale diverge. Un
passo splittato in più ticket si numera `#NN.M` (`#02.1`, `#05.3`); un solo
ticket che ne copre più d'uno usa l'intervallo (`#09–13`). La colonna `#` del
riepilogo segue la stessa numerazione.

I ticket sono numerati **nell'ordine di esecuzione**, e i passaggi bloccanti
sono dipendenze JIRA vere e proprie (`is blocked by`), non convenzioni. Ogni
ticket dichiara la riga RACI che lo governa e i criteri di conformità
(A1–A8, B1–B6, C1–C10) che contribuisce a soddisfare: alla fine la procedura
`valuta-conformita` non deve trovare sorprese.

### Ticket ripetibili

- **17 e 18** — una coppia per ogni iterazione di revisione, come da «Registro
  iterazioni di revisione» in `stato-manuale.md`. L'istanza nasce con la prima
  coppia (`17.1`/`18.1`); ogni iterazione successiva aggiunge **due righe**
  (`17.2`/`18.2`, …), ciascuna con il proprio `Stato`: la coppia non si riusa sovrascrivendo lo stato precedente,
  altrimenti lo storico delle iterazioni si perde. Dopo l'ultima iterazione si
  procede con il 19.
- **20.N** — **un ticket per ogni ente** dichiarato in `approvazioni_esterne`,
  numerati `20.1`, `20.2`, … nell'ordine di dichiarazione, con il nome dell'ente
  nel titolo. Non si accorpano più enti in un solo ticket: ogni approvazione è
  un atto distinto, con una sua data e una sua evidenza. Quando gli enti sono
  dichiarati, la riga generica `20.N` del riepilogo si sostituisce con una riga
  per ente; se il kick-off dichiara che non ce ne sono, la riga si elimina.
- **25** — la remediation si crea su JIRA **solo** con verdetto di conformità 🔴.

Queste modifiche all'elenco si fanno con `kit/tools/ticket.py` (`enti`,
`iterazione`), non a mano.

## Ruoli

| Sigla | Ruolo | In una riga |
| --- | --- | --- |
| **Product PM** | Product Manager del Prodotto | Accountable su veridicità dell'input e del manuale finale; la sua approvazione finale è vincolante |
| **TDPM** | Tech Documentation Project Manager | Coordina il workflow HITL, presidia gli standard e pubblica sul Developer Portal |
| **SME** | Subject Matter Expert | Fornisce i materiali tecnici e ne valida l'accuratezza |
| **HTV** | Human Tech Writer | Gestisce operativamente l'AI e la qualità editoriale intermedia |
| **AI** | AI Senior Technical Writer | Analizza, ordina e redige entro i vincoli di aderenza alle fonti |
| **Stakeholder Esterno** | Ente terzo rispetto a PagoPA *(opzionale)* | Se dichiarato in #01, la sua approvazione è **vincolante** e precede il «visto si stampi» |

R = Responsible (esegue) · A = Accountable (risponde del risultato) ·
C = Consulted · I = Informed.

## Ciclo di prima versione e ciclo di nuova versione

L'elenco descrive un ciclo **completo, dal ticket 1**, e vale per entrambi i
casi. In un ciclo di **nuova versione** di un manuale esistente (procedura
`nuova-versione`) alcuni ticket si leggono però come **delta**: la nuova
versione eredita capitoli e `_sorgenti/` dalla precedente e riparte con
`_lavorazione/`, stato e registro iterazioni puliti.

| # | Prima versione | Nuova versione |
| --- | --- | --- |
| 2 | Fornitura dell'intera base documentale | Fornitura dei **soli materiali nuovi** (release, norme, API cambiate), accanto a quelli ereditati |
| 3 | Compilazione del Questionario di Contesto | Questionario ereditato: si **rivede**, non si compila da zero |
| 4 | `nuovo-manuale` — struttura dal template vuoto | `nuova-versione` — struttura e contenuto ereditati |
| 5 | Gap analysis sull'intero materiale | Gap analysis **sul delta**: cosa è cambiato e quali capitoli ereditati ne sono impattati |
| 7–8 | Indice proposto ex novo | Indice ereditato che **evolve**; la divergenza si traccia in `_lavorazione/indice/` |
| 9–13 | Redazione integrale delle 5 sezioni | Redazione dei **soli capitoli impattati**. I capitoli non impattati restano com'erano: è una decisione motivata da registrare, non un'omissione |
| 14 | Autocontrollo su tutto | Autocontrollo sui capitoli toccati, più la verifica che i riferimenti alla versione precedente siano aggiornati |

Dal 15 in poi (revisione, approvazioni, pubblicazione, conformità) i due cicli
coincidono.

**La lettura «delta» vale solo per ciò che è stato davvero ereditato.** Se la
versione precedente è nata **fuori da questo processo**, può non avere
`_sorgenti/` né `_lavorazione/` da lasciare: `nuova-versione` crea quelle
cartelle vuote, e i ticket **2 e 3 tornano a essere una fornitura completa**.
La procedura riporta l'elenco di ciò che è nato vuoto proprio perché la catena
si legga di conseguenza.

**In un ciclo di nuova versione una parte della verifica automatica non fa
fede.** Il tool `stato` verifica ogni ticket concluso cercando l'artefatto
atteso sul filesystem. I ticket **2, 3, 4 e 9–13** puntano a contenuto
**ereditato**, presente fin dal primo giorno: quella verifica passerebbe sempre,
e un ✅ non dimostrerebbe che il lavoro di *questo* ciclo sia stato fatto.
Quando `stato-manuale.md` dichiara `evoluzione_da`, il tool li marca
**`➖ ereditato`**: l'evidenza va cercata sul ticket JIRA. Il `➖` significa «c'è
ma non prova nulla», **non** «non guardo»: se l'artefatto manca davvero resta un
`❌`.

Le altre verifiche restano pienamente significative: quelle che puntano a
`_lavorazione/` e `_sorgenti/revisioni/`, azzerate all'apertura della versione;
quelle su `stato:`, che riparte da `redazione`; e il 14, regola di *assenza*
che trova ancora un «[Da verificare]» dimenticato in un capitolo riscritto.

## Epica — una per prodotto

- **Perimetro:** **tutti** i manuali del prodotto e **tutte** le loro versioni.
  L'epica non si chiude con la pubblicazione di un manuale: resta aperta e
  accoglie i cicli successivi (nuovi manuali, nuove versioni, manutenzione F5).
- **Esiste già quando l'istanza nasce.** Individuarla o crearla è un DoD del
  ticket **#01** (kick-off, F0); l'istanza è un DoD del ticket **#04**, che dal
  #01 dipende. Le procedure ne chiedono la chiave, non la inventano e non
  creano l'epica al posto dell'umano.
- **Una per prodotto, non per manuale né per versione.** Il riuso fra manuali
  dello stesso prodotto è la norma. Un'epica aperta per un singolo *manuale* non
  è quella giusta: se è l'unica disponibile, la scelta (allargarne il
  perimetro, aprirne una di prodotto) è del Product PM sulla board.

## Stato di avanzamento — come si legge e chi lo aggiorna

La colonna **`Stato`** del riepilogo è lo specchio locale della board JIRA:

- **La aggiorna l'umano oppure l'AI in sincronia con la board JIRA.** JIRA resta
  la fonte di verità; l'istanza ne è una copia consultabile senza aprire la
  board. L'AI la aggiorna tramite `kit/tools/ticket.py` solo con lo stato reale
  letto da JIRA (mai con valori dedotti o inventati, e mai per sanare
  d'iniziativa un'incoerenza `❌`).
- **I valori sono gli stati reali della board**, scritti come appaiono su JIRA.
  Non esiste un vocabolario parallelo.
- **Valore iniziale `—`**: ticket non ancora creato su JIRA.
- **L'AI la usa per valutare l'avanzamento** — quale fase è in corso, quali gate
  sono chiusi, cosa è sbloccato — incrociandola con «Bloccato da» e con
  `stato-manuale.md`. Se i due divergono, **prevale la board** e la divergenza
  va segnalata, non risolta d'iniziativa.
- **La colonna è l'unico posto dove lo stato vive**: il dettaglio dei ticket non
  lo ripete.
- **La legge il tool `stato`**, che per ogni ticket concluso verifica l'esistenza
  dell'artefatto di processo corrispondente e segnala le incoerenze.

La **«Legenda stati della board»** dell'istanza associa a ogni stato una
categoria (non creato, da fare, concluso, annullato). La si completa con gli
stati reali osservati sul progetto JIRA di destinazione.

**Gate** del processo: 6 (risposte SME prima dell'indice), 8 (parere prima della
redazione), 20.N (approvazioni esterne prima dell'approvazione finale), 21
(approvazione finale prima della pubblicazione). Annullare un gate non lo rende
superato, e un gate **mai creato** mentre i ticket che ne dipendono risultano
conclusi è un'incoerenza: in entrambi i casi la cosa va sollevata, non
aggirata.

## Mappa ticket → righe RACI

Righe nell'ordine della matrice di `hitl.md`.

| Riga RACI | Ticket |
| --- | --- |
| F0: Fornitura Materiali Tecnici | 2, 3, 6 |
| F0: Preparazione & Normalizzazione | 4 |
| F1: Esecuzione Gap Analysis | 5 |
| F2: Parere sull'Indice Strutturato | 7, 8 |
| F3: Redazione Capitoli | 9–13, 18 |
| F3: Revisione Tecnica (Accuracy) | 17 |
| F3.7: Approvazione Stakeholder Esterni † | 20.N, uno per ente dichiarato in 1 |
| F4: Approvazione Finale (Visto si stampi) | 21 |
| F4: Pubblicazione Developer Portal | 22 |
| F4.5: Attestazione di Conformità | 24 |
| F4.5: Remediation dei Rilievi (verdetto 🔴) | 25 |
| F5: Manutenzione e Analisi Impatto | appendice |
| *(nessuna riga dedicata)* | 1 (kick-off), 14, 15, 16, 19, 23 |

**†** Riga condizionale: si attiva solo se in F0 sono stati dichiarati
stakeholder esterni.

I ticket senza riga RACI dedicata coprono attività operative (kick-off,
tracciamento dello stato, esportazione per revisione, attestazione di
pubblicazione) e la revisione di standard e piattaforma del TDPM (19), che il
processo descrive in Fase 3. Le loro attribuzioni seguono i ruoli di `hitl.md`:
«qualità editoriale intermedia» → HTV; «Standard & Pubblicazione» e
coordinamento del workflow → TDPM.

## Mappa ticket → stato del manuale

| Stato in `stato-manuale.md` | Ticket attivi |
| --- | --- |
| *(non ancora creato)* | 1–3 |
| `redazione` | 4–14 |
| `in-revisione` | 15–22 |
| `pubblicato-in-prod` | 23 (lo imposta), 24, 25 + appendice F5 |

## Convenzioni JIRA

- **Label per fase:** `hitl-f0`, `hitl-f1`, `hitl-f2`, `hitl-f3`, `hitl-f37`,
  `hitl-f4`, `hitl-f45`, `hitl-f5`.
- **Label di identità** (una per coordinata, così i filtri funzionano su tutti e
  tre gli assi): `prodotto-<prodotto>`, `<manuale>`, `<versione>`, più
  `techdocs` come label trasversale del programma.
- **Epica:** una per prodotto (`<CHIAVE> - Documentazione Tecnica <Prodotto>`),
  riusata da tutti i manuali e da tutte le versioni. Il ciclo si riconosce dal
  prefisso fra quadre, non da un'epica dedicata. La chiave si scrive per esteso
  nell'istanza, così il file dice a quale epica appartiene senza aprire la
  board.
- **Dipendenze:** i passaggi bloccanti (6→7, 8→9, 19→21, ciascun 20.N→21,
  21→22, 22→23, 23→24) si modellano come `is blocked by`, non si lasciano
  all'ordine in board. Le dipendenze **non** attraversano i cicli: i ticket di
  `v2.0.0` non bloccano quelli di `v1.0.0`.
- **Tipo di issue:** `Task` per tutti i ticket, approvazioni comprese; la natura
  di approvazione sta nel titolo, nella RACI e nel DoD. Il 25 può essere un
  `Bug`, se il progetto lo prevede.
- **Assegnatario vs Accountable:** l'assegnatario JIRA è la R; la A si annota
  nella descrizione (o in un campo «Accountable»), altrimenti la RACI si perde.
  Per i ticket con R = AI, l'assegnatario operativo è l'HTV che guida l'AI ed è
  comunque l'Accountable.
- **Chiusura dei passaggi chiave:** su 21 si allega l'approvazione; su ciascun
  20.N l'evidenza formale dell'approvazione di quell'ente (non basta un assenso
  riferito a voce); su 24 il verdetto e il collegamento al report di
  conformità; su 8 non un'approvazione ma la **registrazione del parere** (chi,
  quando, su quale versione dell'indice, con i rilievi): è quella la traccia che
  C3 e C5 cercano.

## Appendice — F5: Manutenzione e analisi di impatto

Dopo il rilascio, ogni evoluzione del prodotto richiede un'analisi di impatto
sul manuale pubblicato. Resta dentro l'epica del prodotto, che non si chiude: è
questo il ticket che, se l'impatto è sostanziale, apre il **ciclo della
versione successiva** (nuova cartella di versione sorella della precedente e
nuova istanza dell'elenco).

**`<PROGETTO>-XXX - [<Manuale> <versione>] Analisi di impatto e aggiornamento del manuale`**

- **Fase:** F5 · **Riga RACI:** «F5: Manutenzione e Analisi Impatto»
- **RACI:** R HTV + AI · A Product PM · C SME · I TDPM
- **Trigger:** nuova release del prodotto, modifica di API, cambio normativo,
  feedback dagli integratori.
- **Descrizione:** valutare quali capitoli sono impattati e riaprire il ciclo
  sulle sole parti coinvolte (gap analysis mirata → redazione → revisione SME →
  pubblicazione → conformità).
- **DoD:**
  - elenco dei capitoli impattati con decisione (aggiornare / non aggiornare,
    motivata);
  - decisa e registrata la **versione** dell'intervento: aggiornamento entro la
    versione corrente (procedura `avvia-revisione` per riaprire il ciclo
    tracciato, e nuovi ticket a partire dal 15) **oppure** nuova versione del
    manuale (procedura `nuova-versione`, catena completa dal ticket 1, letta
    come **delta**). La scelta è del Product PM: il versionamento è dichiarato,
    non dedotto.
- **Conformità:** C9.
