---
name: redigi
description: Fase 3 del processo dei manuali tecnici PagoPA — redige un capitolo dell'indice nella sezione corretta del manuale, secondo il framework TechDocs, i template e le regole di tracciabilità; integra anche le variazioni approvate di una revisione stakeholder. Usare solo su richiesta esplicita di un capitolo specifico.
---

# Redigi — Fase 3: redazione di un capitolo

Scrive **un capitolo alla volta**, su richiesta esplicita, nella cartella della
sezione a cui appartiene.

## Input

- **Il manuale**, nella forma `<prodotto>/<manuale>/<versione>`: indicato
  dall'utente o già stabilito nella conversazione. Se non è chiaro, elenca i
  candidati e chiedi quale.
- **Il capitolo** da redigere: una voce dell'indice (es. «il Tutorial "Come
  creare una prenotazione"»). Uno solo per volta.

## Precondizioni

Verificale **prima** di scrivere. Se una non è soddisfatta, fermati e di' che
cosa manca.

1. **Richiesta esplicita di un capitolo specifico.** Se la procedura si è
   attivata da sola, o la richiesta non indica un capitolo, chiedi quale.
2. **Indice proposto.** In `_lavorazione/indice/` c'è una proposta di indice.
3. **Parere raccolto.** In `_lavorazione/indice/` c'è il parere sull'indice
   (`parere-indice-v<N>.md`). Il parere è **obbligatorio ma non ostativo**: senza
   parere registrato la redazione non si apre; con rilievi aperti sì, purché
   registrati.
4. **Capitolo nell'indice.** Il capitolo corrisponde a una voce dell'indice più
   recente. Se non c'è, fermati e chiedi conferma: l'indice è un'ipotesi di
   lavoro e può evolvere, ma la divergenza va **tracciata** prima di procedere —
   aggiornando la proposta (nuova versione) o registrando la motivazione in
   `_lavorazione/indice/<data>-divergenza-<tema>.md`. Mai un capitolo fuori
   indice in silenzio.

## Prima di scrivere

Leggi `kit/knowledge/01-manuale-editoriale.md` (§5, §6, §7, §9 e la checklist
di §10) e classifica il contenuto con `kit/knowledge/02-framework-techdocs.md`.
Rileggi le fonti del capitolo: `_sorgenti/`, risposte alla gap analysis,
`_lavorazione/decisioni-sme/`.

## Cosa fare

1. **Collocazione.** Scrivi nella cartella della sezione corretta
   (`01..05`), in un file `<N>.<M> - <slug-del-titolo>.md` con `N` il numero
   della sezione e `M` la posizione del capitolo nell'indice. Il `1.1` è la
   pagina introduttiva del manuale.
2. **Forma.** Titolo secondo 01 §6, struttura secondo il template di 01 §9 per
   il tipo di contenuto, formattazione secondo 01 §7. **Mai mescolare**
   procedura, spiegazione e riferimento nella stessa unità: i dettagli di
   specifica si linkano dai Riferimenti Tecnici, non si copiano.
3. **Tracciabilità.** Ogni claim è [Confermato] (con la sigla della fonte),
   [Dedotto] o [Da verificare] (01, §8). I punti aperti si marcano inline nel
   formato standard. Niente invenzioni.
4. **Integrazione di una revisione.** Se stai recependo una gap analysis
   prodotta dalla procedura `revisione`: per ogni riga con la colonna
   «Costrutto» valorizzata, **ri-applica la variazione al costrutto sorgente**
   secondo `kit/knowledge/revisioni-docx.md`, non nella forma che ha nel
   documento revisionato. Se un costrutto è ambiguo, lascialo 🔴 e chiedi.
5. **Metadati.** Se il capitolo ha già un frontmatter di metadati (`metadati:`
   in testa al file), lascialo com'è: lo scrive solo `kit/tools/metadati.py`.
   Se la modifica ne cambia il titolo o il contenuto descritto, segnala che i
   metadati vanno rigenerati con la procedura `aggiungi-metadati`.
6. **Checklist pre-consegna** (01, §10) prima di consegnare.
7. **Solo se `stato: in-revisione`** e la redazione modifica o rigenera un
   capitolo a seguito di una revisione, registra l'iterazione:

   ```
   python3 kit/tools/registra.py iterazione --manuale <…> --tipo redazione \
       --riferimento <percorso del capitolo> \
       --descrizione "<che cosa è cambiato e perché>" --attore AI
   ```

   In `stato: redazione` (prima stesura) non si registra nulla.

## Al termine

Indica il file scritto e chiudi con il **blocco di tracciabilità** (01, §8):
che cosa è confermato, dedotto, non confermabile, e il livello di confidenza.
Il blocco è una nota di lavorazione e non va nel capitolo pubblicabile: salvalo
in `_lavorazione/redazione/<nome del file del capitolo>`, aggiornandolo se il
capitolo viene rigenerato.
