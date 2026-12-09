# Processo HITL per la creazione dei manuali tecnici PagoPA

## Descrizione del Processo

Il presente documento definisce il workflow *Human-in-the-Loop* (HITL) per la redazione della documentazione tecnica in PagoPA. Il processo è concepito come un percorso strutturato che trasforma la conoscenza tecnica grezza (specifiche, API, documenti di design) in manuali fruibili e di alta qualità, integrando l'intelligenza artificiale generativa come acceleratore editoriale e metodologico.

Il flusso si sviluppa attraverso fasi sequenziali e interdipendenti:

1. **Input e Raccolta**: Il materiale di partenza viene fornito dallo SME e certificato dal Product PM.  
2. **Analisi e Progettazione**: L'AI analizza i materiali, identifica i gap informativi e propone un'architettura dei contenuti (indice strutturato), sulla quale gli attori umani esprimono un **parere non vincolante** che sblocca la redazione.  
3. **Redazione Iterativa**: La stesura dei contenuti avviene per capitoli, applicando il framework TechDocs e sottoponendo ogni output a molteplici livelli di revisione (tecnica, editoriale e di standard di piattaforma).  
4. **Validazione e Rilascio**: Quando il manuale coinvolge enti terzi, la loro **approvazione vincolante** precede quella interna. Il processo culmina poi con l'approvazione vincolante ("visto si stampi") del Product PM e la pubblicazione sul Developer Portal da parte del TDPM.  
5. **Attestazione di Conformità**: A pubblicazione avvenuta, il prodotto e il processo che lo ha generato vengono valutati contro una griglia formale. Il report che ne esce **constata**, non autorizza: certifica a posteriori la correttezza del ciclo e, se rileva difetti, obbliga a una remediation tracciata.

In questo contesto, il ruolo dell'**AI Senior Technical Writer** è quello di ordinare e sistematizzare il materiale ricevuto, operando sulla base di rigorose specifiche di framework e attraverso meccanismi di verifica di aderenza ai contenuti originali impostati nelle istruzioni di sistema (*prompting*). Questo garantisce che l'AI non generi informazioni arbitrarie, ma si limiti a organizzare ed esporre la conoscenza tecnica esistente in modo coerente e strutturato, mantenendo un equilibrio ottimale tra efficienza tecnologica e rigore editoriale.

## Ruoli e Responsabilità

### Product PM (Product Manager del Prodotto)

* **Accountability**: Responsabile ultimo della completezza e veridicità del materiale di input e del manuale finale.  
* **Approvazione**: La sua validazione («visto si stampi», F4) è condizione necessaria e vincolante per la pubblicazione. La esprime sulla base delle revisioni chiuse e delle eventuali approvazioni esterne, **non** di un report di conformità: quello arriva dopo, a constatare.  
* **Parere sull'indice (F2)**: si esprime sull'architettura proposta, ma il suo è un **parere non vincolante**: orienta la redazione senza congelare l'indice. L'unica approvazione vincolante che esprime nel ciclo è il «visto si stampi» di F4.

### TDPM (Tech Documentation Project Manager)

* **Gestione**: Coordina il workflow HITL e assicura il rispetto dei tempi e delle fasi.  
* **Standard & Pubblicazione**: Finalizza la pubblicazione sul Developer Portal verificando l'aderenza agli standard stilistici e di piattaforma.  
* **Conformità**: È consultato sull'attestazione di conformità (F4.5) per la parte di standard editoriali e di piattaforma. Il presidio *preventivo* è suo: la revisione di standard e piattaforma in Fase 3, prima della pubblicazione.

### SME (Subject Matter Expert)

* **Fornitura Tecnica**: Su mandato del Product PM, condivide i materiali tecnici necessari.  
* **Validazione Tecnica**: Verifica l'accuratezza dei contenuti prodotti rispetto alla realtà del prodotto.

### HTV (Human Tech Writer)

* **Facilitazione**: Gestisce operativamente l'AI, rifinisce i prompt e supervisiona la qualità editoriale intermedia.  
* **Indice (F2)**: È l'Accountable della fase: sollecita i pareri sull'indice proposto, li registra e sblocca la redazione. Non approva l'architettura — la mantiene tracciata mentre evolve.  
* **Conformità**: È l'Accountable dell'attestazione di conformità (F4.5): ne dispone l'esecuzione a pubblicazione avvenuta, ne valida gli esiti e risponde della remediation se il verdetto è 🔴.

### Stakeholder Esterno (ruolo opzionale)

Ente o organizzazione terza rispetto a PagoPA che, per il dominio trattato dal
manuale, deve pronunciarsi sui contenuti prima della pubblicazione. Non è
sempre presente: la sua esistenza va **dichiarata
in F0**, non dedotta in corsa.

* **Approvazione**: quando previsto, il suo assenso è **vincolante**: senza di
  esso il manuale non si pubblica, e il «visto si stampi» del Product PM non può
  surrogarlo. È l'unico ruolo esterno con potere di veto sui contenuti.
* **Opzionalità**: la sua assenza non è una lacuna di processo. Se in F0 non è
  stato dichiarato alcuno stakeholder esterno, la Fase 3.7 non si applica e i
  criteri di conformità relativi sono ⚪ (non applicabile).
* **Revisione**: quando previsto, è tipicamente **consultato** già durante le
  revisioni tecniche di F3 — anticipare i suoi rilievi riduce il rischio di un
  diniego a ridosso della pubblicazione.
* **Interfaccia**: il rapporto con l'ente è tenuto dal Product PM (Accountable);
  l'HTV prepara e sottopone il pacchetto e ne registra l'esito.

### AI (AI Senior Technical Writer)

* **Sistematizzazione**: Analizza, ordina e redige i contenuti seguendo il framework Diátaxis e i vincoli di aderenza ai dati di input.  
* **Verifica**: Applica la griglia di conformità e produce il report con verdetto ed evidenze, senza deciderne l'esito editoriale: la valutazione è una constatazione documentata, non un'approvazione.

---

## Fasi del Processo

### Fase 0: Definizione Contesto e Raccolta Materiali

* **Attori**: Product PM (A), SME (R), HTV (C).  
* **Azione**: Fornitura e certificazione dei materiali tecnici di base.
* **Dichiarazione dei ruoli degli utenti**: con l'identità del manuale
  (prodotto, manuale, versione, epica) si dichiarano i **ruoli dei lettori** a
  cui il manuale si rivolge (es. PSP, Ente creditore, Erogatore, Fruitore,
  Partner Tecnologico). Sono registrati nel frontmatter di
  `_lavorazione/stato-manuale.md` (`ruoli_utente`) alla creazione del manuale
  e orientano gap analysis, indice e redazione. Sono **dichiarati, mai
  dedotti**. Il Questionario di Contesto può confermarli o cambiarli: il cambio
  si registra prima della Fase 1, ed è tracciato in «Ciclo di vita».
* **Dichiarazione degli stakeholder esterni**: in questa fase il Product PM
  dichiara se il manuale richiede l'approvazione di **enti terzi** e quali. La
  dichiarazione è registrata nel frontmatter di
  `_lavorazione/stato-manuale.md` (`approvazioni_esterne`) e sul ticket di
  kick-off. È **dichiarata, mai dedotta**: se in F0 non risulta alcuno
  stakeholder esterno, la Fase 3.7 non si applica. Aggiungerne uno più tardi è
  legittimo — è un cambio di scope, da registrare come tale, non una correzione
  silenziosa.

### Fase 1: Gap Analysis e Analisi Preliminare

* **Attori**: AI (R), HTV (A).  
* **Azione**: Identificazione di mancanze informative rispetto al framework target.

### Fase 2: Elaborazione Indice Strutturato

* **Attori**: AI (R), HTV (A), Product PM (C), SME (C), TDPM (C).  
* **Azione**: Proposta dell'architettura del manuale e raccolta dei pareri su di essa.
* **Natura dell'atto**: il pronunciamento sull'indice è un **parere non vincolante**, non un'approvazione. Ha una sola funzione: **sbloccare la redazione**. Non congela l'architettura, che resta un'ipotesi di lavoro rivedibile per tutta la Fase 3.
* **Regola del passaggio**: il parere è **obbligatorio ma non ostativo**.
  * *Obbligatorio*: nessun capitolo viene redatto prima che il parere sia stato richiesto e registrato. Il passaggio va tracciato (chi si è espresso, quando, su quale versione dell'indice).
  * *Non ostativo*: eventuali rilievi non fermano la redazione. Si registrano in `_lavorazione/indice/` e si recepiscono in corso di Fase 3, dove l'indice può legittimamente evolvere.
* **Dove si decide davvero**: l'architettura non ha un gate proprio. È approvata, insieme al resto del manuale, dal «visto si stampi» di Fase 4, e valutata a posteriori dall'attestazione di conformità (Fase 4.5, asse A del framework TechDocs).
* **Conseguenza sulla tracciabilità**: poiché l'indice può divergere dalla proposta iniziale, la divergenza va **tracciata** — aggiornando l'artefatto in `_lavorazione/indice/` o registrandone la motivazione. Divergere è legittimo; divergere in silenzio no.

### Fase 3: Redazione Iterativa (HITL)

* **Attori**: AI (R), HTV (C), SME (C), TDPM (C).  
* **Azione**: Scrittura e revisione a più livelli (tecnica, editoriale, standard portale).

### Fase 3.7: Approvazione degli Stakeholder Esterni (opzionale)

* **Attori**: Stakeholder Esterno (approva), Product PM (A), HTV (R), TDPM (C), SME (C), AI (I).
* **Si applica**: **solo** se in F0 è stato dichiarato almeno uno stakeholder esterno (`approvazioni_esterne` in `stato-manuale.md`). Altrimenti la fase si salta, senza che questo costituisca un difetto di processo.
* **Azione**: sottoporre a ciascun ente terzo il manuale **uscito dalle revisioni di Fase 3** (tecnica dello SME, editoriale e di piattaforma del TDPM) e raccoglierne l'approvazione formale. Il pacchetto sottoposto e l'esito sono registrati in `_lavorazione/` e sul ticket.
* **Un atto per soggetto**: le approvazioni **non si accorpano**. Ogni ente dichiarato ha il proprio passaggio, con la propria data, il proprio interlocutore e la propria evidenza — su JIRA, un ticket per ente (`20.1`, `20.2`, …). Un'approvazione parziale non abilita la Fase 4: la fase è superata solo quando **tutti** gli enti dichiarati si sono espressi positivamente.
* **Natura dell'atto — opzionale ma vincolante**: è l'esatto opposto del parere di F2. Il parere sull'indice è *obbligatorio ma non ostativo*; questa approvazione **può non esserci affatto**, ma se prevista è **ostativa**: senza di essa non si procede alla Fase 4, e il Product PM non può surrogarla con il proprio «visto si stampi».

| Esito | Effetto |
| :---- | :---- |
| ✅ **Approvato** | Si procede alla Fase 4. |
| 🟡 **Approvato con rilievi** | I rilievi si recepiscono in Fase 3, che si riapre per il tempo necessario. |
| 🔴 **Non approvato** | Rientro obbligatorio in Fase 3. Nessuna pubblicazione. |

### Fase 4: Approvazione Finale e Pubblicazione

* **Attori**: Product PM (A), TDPM (R).  
* **Azione**: Firma finale del Product PM («visto si stampi») e pubblicazione operativa sul Developer Portal.
* **Precondizioni**: revisioni di Fase 3 chiuse (tecnica SME, editoriale e di piattaforma TDPM) e, se la Fase 3.7 si applica, approvazione di **tutti** gli stakeholder esterni dichiarati. Il «visto si stampi» presuppone le approvazioni esterne, non le sostituisce.

### Fase 4.5: Attestazione di Conformità (post-pubblicazione)

* **Attori**: AI (R), HTV (A), TDPM (C), SME (C), Product PM (I).  
* **Azione**: Valutazione del manuale **pubblicato** contro la **griglia di conformità** (`griglia-conformita.md`), che verifica tre assi indipendenti: aderenza al framework TechDocs (asse A), conformità editoriale e di veridicità (asse B), aderenza al processo HITL stesso (asse C). L'esito è un **report** con verdetto ed evidenze, archiviato in `_lavorazione/conformita/`.
* **Natura dell'atto — attestazione, non gate**: il report **constata**, non autorizza. Non condiziona la pubblicazione, che è già avvenuta: certifica a posteriori che il manuale e il processo che l'ha prodotto sono stati corretti, e chiude il ciclo.
* **Perché a valle e non prima**: l'asse C è per metà non valutabile su un manuale non ancora pubblicato — la chiusura del ciclo (C7), il registro delle iterazioni completo (C9) e le approvazioni esterne acquisite (C10) esistono solo a valle. Il presidio *preventivo* sul prodotto è già altrove: l'autocontrollo editoriale dell'HTV e la revisione di standard e piattaforma del TDPM in Fase 3, l'accuratezza tecnica nella revisione SME. Anticipare la griglia significherebbe verificare per la terza volta le stesse cose, potendo giudicare solo due assi su tre.

| Verdetto | Effetto |
| :---- | :---- |
| ✅ **Conforme** | Il ciclo si chiude. |
| 🟡 **Conforme con rilievi** | Il ciclo si chiude; i rilievi sono elencati nel report con l'attore responsabile e alimentano la Fase 5. |
| 🔴 **Non conforme** | Apre una **remediation tracciata**: rientro in Fase 3 sui punti contestati e ripubblicazione. Il manuale resta online nel frattempo — il verdetto non blocca, ma obbliga. |

* **Il 🔴 non è una revoca**: nessuno ritira un manuale già pubblicato per un difetto di conformità. Genera un obbligo di correzione tracciato, con un ticket dedicato, e il ciclo non si considera chiuso finché la remediation non è conclusa.

---

## Matrice RACI

| Fase / Attività | Product PM | TDPM | SME | HTV | AI | Stakeholder Esterno |
| :---- | :---: | :---: | :---: | :---: | :---: | :---: |
| **F0: Fornitura Materiali Tecnici** | **A** | **I** | **R** | **C** | \- | \- |
| **F0: Preparazione & Normalizzazione** | **I** | **I** | **I** | **A/R** | \- | \- |
| **F1: Esecuzione Gap Analysis** | **I** | **I** | **I** | **A** | **R** | \- |
| **F2: Parere sull'Indice Strutturato** | **C** | **C** | **C** | **A** | **R** | \- |
| **F3: Redazione Capitoli** | **I** | **C** | **C** | **C** | **R** | \- |
| **F3: Revisione Tecnica (Accuracy)** | **C** | **I** | **R** | **A** | \- | **C** † |
| **F3.7: Approvazione Stakeholder Esterni** † | **A** | **C** | **C** | **R** | **I** | **R** ‡ |
| **F4: Approvazione Finale (Visto si stampi)** | **A** | **C** | **I** | **I** | \- | \- |
| **F4: Pubblicazione Developer Portal** | **I** | **R** | **I** | **C** | \- | \- |
| **F4.5: Attestazione di Conformità** | **I** | **C** | **C** | **A** | **R** | \- |
| **F4.5: Remediation dei Rilievi (verdetto 🔴)** | **C** | **C** | **C** | **A/R** | **R** | \- |
| **F5: Manutenzione e Analisi Impatto** | **A** | **I** | **C** | **R** | **R** | \- |

> **Legenda**: **R** (Responsible), **A** (Accountable), **C** (Consulted), **I** (Informed).
> **†** Righe che si attivano **solo** se in F0 sono stati dichiarati stakeholder
> esterni; altrimenti non si applicano.
> **‡** L'atto approvativo è dello stakeholder esterno ed è **vincolante**, ma
> l'Accountable resta il Product PM: risponde di averlo richiesto, ottenuto e
> registrato prima del «visto si stampi». Nessun ruolo interno può surrogarlo.

Sulle attività di F4.5 l'AI non è mai Accountable: produce evidenze e ripara i
contenuti su indicazione dell'HTV, ma il giudizio di conformità resta umano. La
riga «Remediation» si attiva solo con verdetto 🔴.

Nella riga F2 il Product PM è **C** e non **A** perché il suo pronunciamento
sull'indice è un parere, non un'approvazione: l'accountability è dell'HTV, che
risponde di aver raccolto e registrato i pareri prima di aprire la redazione.
Le approvazioni vincolanti del ciclo stanno tutte a valle: il «visto si stampi»
del Product PM (F4) e — se prevista — l'approvazione degli stakeholder esterni
(F3.7), l'unica in capo a un attore fuori da PagoPA. L'attestazione di
conformità (F4.5) **non** è un'approvazione: constata.

I quattro pronunciamenti del ciclo si distinguono per **obbligatorietà** e
**forza**, e la combinazione va letta per riga:

| Atto | Obbligatorio? | Vincolante? |
| :---- | :---- | :---- |
| **F2** — parere sull'indice | Sì: senza, non si redige | No: i rilievi non fermano la Fase 3 |
| **F3.7** — approvazione stakeholder esterni | No: solo se dichiarati in F0 | Sì: senza, non si pubblica |
| **F4** — «visto si stampi» | Sì | Sì |
| **F4.5** — attestazione di conformità | Sì | Non è un'approvazione: constata. Un 🔴 obbliga alla remediation, non revoca la pubblicazione |
