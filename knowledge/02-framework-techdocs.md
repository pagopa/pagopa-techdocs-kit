# Framework Diátaxis — Distillazione operativa per PagoPA

> **TechDocs** è il nome della personalizzazione PagoPA di questo framework: i 4
> tipi Diátaxis qui distillati, mappati sulle 5 sezioni del manuale PagoPA (§7)
> con il naming e le regole editoriali di `01-manuale-editoriale.md`.
> «Framework TechDocs» (usato nel processo HITL e nei report di conformità) e
> «Diátaxis PagoPA» sono sinonimi e indicano questo insieme di regole.
>
> Sintesi operativa del framework Diátaxis di Daniele Procida
> (https://diataxis.fr, licenza CC-BY-SA 4.0). Questo file condensa la fonte
> originale (~55k token) nelle sole parti azionabili per la produzione dei
> manuali PagoPA; sono state omesse teoria estesa, analogie narrative e parti
> tecniche del sito. Per approfondimenti, consultare diataxis.fr.
> La mappatura verso le sezioni PagoPA è in §7; le regole editoriali del
> progetto sono in `01-manuale-editoriale.md`.

## §1. Il principio: quattro tipi, due assi

La documentazione serve un praticante che si trova sempre in uno di quattro
stati, definiti da due assi:

- **Azione vs Cognizione** — il contenuto guida il *fare* (passi pratici)
  oppure il *sapere* (conoscenza teorica)?
- **Acquisizione vs Applicazione** — il lettore sta *studiando* (acquisire
  competenza) oppure *lavorando* (applicare competenza)?

L'incrocio dei due assi genera quattro — e solo quattro — tipi di
documentazione:

| | Serve lo **studio** (acquisizione) | Serve il **lavoro** (applicazione) |
| --- | --- | --- |
| **Guida l'azione** | Tutorial | How-to guide |
| **Guida la cognizione** | Explanation | Reference |

Ogni tipo ha scopo, forma e linguaggio propri. **Mescolarli nella stessa
unità di contenuto è la radice della maggior parte dei problemi di
documentazione.**

## §2. La bussola decisionale

Quando non sai che tipo di contenuto hai davanti (o stai per scrivere), poni
due domande: *azione o cognizione?* *acquisizione o applicazione?*

| Se il contenuto... | ...e serve al lettore per... | ...allora è |
| --- | --- | --- |
| guida l'azione | acquisire competenza | un tutorial |
| guida l'azione | applicare competenza | una how-to guide |
| guida la cognizione | applicare competenza | reference |
| guida la cognizione | acquisire competenza | explanation |

Applica la bussola sia all'intero documento sia a singoli paragrafi o frasi:
è così che si scoprono le contaminazioni (es. spiegazione infilata in una
procedura).

## §3. Tutorial (Diátaxis) — orientato all'apprendimento

*Nel manuale PagoPA: sezione **Casi d'uso** e il "Tutorial di base" di
**Per iniziare**.*

**Un tutorial è una lezione**: un'esperienza pratica in cui il lettore impara
facendo qualcosa di significativo, sotto la guida dell'autore. Lo scopo non è
completare un task, ma costruire competenza e fiducia. La responsabilità del
successo è dell'autore, non del lettore.

Regole di scrittura:

1. **Mostra subito la destinazione**: «In questo tutorial realizzeremo...»
   (mai «In questo tutorial imparerai...»).
2. **Risultati visibili, presto e spesso**: ogni passo produce un effetto
   comprensibile che il lettore può osservare.
3. **Mantieni la narrazione dell'atteso**: «La risposta conterrà...»,
   «Se l'output non mostra X, probabilmente...». Mostra output di esempio
   reali.
4. **Fai notare le cose**: chiudi i cicli di apprendimento indicando cosa
   osservare («Nota che lo stato è passato a...»).
5. **Minimizza la spiegazione, senza pietà**: basta «Usiamo HTTPS perché più
   sicuro» + link all'explanation. La spiegazione estesa spezza
   l'apprendimento.
6. **Concretezza assoluta**: *questo* problema, *questa* azione, *questo*
   risultato. Il generale emergerà da sé.
7. **Niente opzioni né alternative**: un solo percorso lineare verso la
   conclusione.
8. **Affidabilità totale**: deve funzionare per ogni utente, ogni volta. Un
   passo che fallisce distrugge la fiducia.

Linguaggio tipico: prima persona plurale («Creiamo ora...»), istruzioni senza
ambiguità, aspettative esplicite sull'output.

## §4. How-to guide — orientata al task

*Nel manuale PagoPA: sezione **Tutorial**.*

**Una how-to guide dirige il lavoro di un utente già competente** verso un
risultato specifico. È un contratto: «se sei in questa situazione, questi
passi ti portano al risultato». Come una ricetta: non insegna a cucinare,
guida chi sa già farlo.

Regole di scrittura:

1. **Parti dal problema dell'utente, non dalla meccanica del sistema**: «Come
   configurare le notifiche di esito» serve un bisogno; «Come premere il
   pulsante Salva» no.
2. **Solo azione**: niente digressioni didattiche, niente spiegazioni,
   niente completezza da reference. Se servono, linka.
3. **Sequenza logica con flusso**: ordina i passi secondo il modo in cui
   l'utente pensa e lavora; minimizza i cambi di contesto.
4. **Usabilità > completezza**: inizia e finisci in punti sensati; l'utente
   raccorda la guida al proprio lavoro.
5. **Prevedi il mondo reale**: dove serve, usa imperativi condizionali
   («Se X, allora Y») e segnala i punti in cui l'utente deve esercitare
   giudizio.
6. **Titolo esatto**: deve dire precisamente cosa la guida mostra come fare.
   Bene: «Come integrare il monitoraggio delle performance». Male:
   «Il monitoraggio delle performance».

Linguaggio tipico: «Questa guida mostra come...», imperativi, rimandi alla
reference per l'elenco completo delle opzioni.

## §5. Reference — orientata all'informazione

*Nel manuale PagoPA: sezioni **Riferimenti Tecnici** e **Riferimenti
Normativi**.*

**La reference descrive la macchina, in modo austero e autorevole.** Non si
legge: si consulta. Serve certezza a chi sta lavorando. È guidata dalla
struttura del prodotto, non dai bisogni narrativi.

Regole di scrittura:

1. **Descrivi e basta**: neutralità, oggettività, fattualità. Niente
   istruzioni, niente opinioni, niente spiegazioni — se servono, linka
   how-to ed explanation.
2. **Pattern standard e costanti**: il lettore deve trovare la stessa
   informazione nello stesso posto, nello stesso formato, ogni volta.
3. **Struttura speculare al prodotto**: la mappa deve rispecchiare il
   territorio (moduli, classi, endpoint nella stessa gerarchia del sistema).
4. **Esempi ammessi**: illustrano senza istruire né spiegare (come le
   illustrazioni di un'enciclopedia).
5. **Avvertenze dove necessario**: «Usare sempre X. Mai Y senza Z.»
6. **Nessuna ambiguità**: la reference deve essere totalmente affidabile,
   come l'etichetta di un prodotto alimentare.

Linguaggio tipico: enunciati di fatto («Il parametro X accetta i valori...»),
elenchi, tabelle.

## §6. Explanation — orientata alla comprensione

*Nel manuale PagoPA: la **Panoramica** di "Per iniziare" (e ovunque serva
contesto, sempre separato dalle procedure).*

**L'explanation fornisce contesto e background**: risponde a «perché?» e
collega le cose in un quadro d'insieme. È l'unico tipo che si legge lontano
dal prodotto, per riflettere.

Regole di scrittura:

1. **Fai connessioni**: collega decisioni di design, vincoli tecnici, storia,
   alternative.
2. **Spiega il perché**: ragioni e giustificazioni, non passi né specifiche.
3. **Delimita il tema**: un'explanation risponde a una domanda "perché/come
   mai" implicita; il titolo dovrebbe reggere un "Informazioni su..." /
   "About...".
4. **Non assorbire gli altri tipi**: la tentazione di infilare istruzioni o
   specifiche è forte; resistere e linkare.

## §7. Mappatura PagoPA ↔ Diátaxis

⚠️ **Il naming PagoPA diverge dal canone**: memorizza questa tabella prima di
classificare qualunque contenuto.

| Sezione PagoPA | Tipo Diátaxis | Regole da applicare |
| --- | --- | --- |
| Per iniziare | Explanation (Panoramica) + How-to essenziali (primi passi) | §6 + §4 |
| Tutorial | **How-to guide** | §4 |
| Casi d'uso | **Tutorial** | §3 |
| Riferimenti Tecnici | Reference | §5 |
| Riferimenti Normativi | Reference | §5 |

## §8. Le due confusioni più frequenti

### §8.1 Tutorial vs How-to guide (Casi d'uso vs Tutorial PagoPA)

Entrambi guidano l'azione con passi ordinati: per questo si confondono. La
differenza è il bisogno servito: **studio** contro **lavoro**.

| Tutorial (Diátaxis) = Caso d'uso PagoPA | How-to (Diátaxis) = Tutorial PagoPA |
| --- | --- |
| Fa acquisire competenza | Fa completare un task a chi è già competente |
| Percorso gestito, ambiente controllato | Mondo reale, imprevisti possibili |
| Nessuna scelta o alternativa | Può biforcarsi: «se X, allora Y» |
| Responsabilità dell'autore | Responsabilità dell'utente |
| Esplicito sulle cose basilari | Assume familiarità |
| Concreto e particolare | Generale e adattabile |

Attenzione: la distinzione **non** è "base vs avanzato". Esistono how-to
guide banali e tutorial avanzatissimi; conta solo se il lettore sta studiando
o lavorando.

### §8.2 Reference vs Explanation

Entrambe informano la cognizione. Il test: *il lettore la consulta mentre
lavora* (→ reference) *o la legge quando si è fermato a riflettere*
(→ explanation)?

Regole del pollice: elenchi e tabelle → reference; se risponde a «puoi
parlarmi di...?» → explanation. La deriva tipica: un esempio nella reference
che cresce fino a diventare spiegazione — spostarlo, non cancellarlo.

## §9. Metodo di lavoro

- **Usa Diátaxis come guida, non come piano**: non creare strutture vuote da
  riempire; migliora il materiale esistente e la struttura emergerà.
- **Itera a piccoli passi**: scegli un'unità di contenuto, valutala con la
  bussola (§2), decidi il singolo intervento migliorativo, eseguilo,
  ricomincia.
- **Diátaxis espone i difetti, non li corregge**: applicare il framework fa
  emergere lacune di completezza e accuratezza (es. la struttura speculare
  della reference rende visibili i buchi). La correzione dei contenuti resta
  compito della gap analysis (Fase 1 in `01`, §4.1).
- **Il criterio finale è l'esperienza del lettore**: se l'applicazione rigida
  del framework produce risultati scomodi per l'utente di riferimento, adatta
  la forma, mai la separazione dei tipi.
