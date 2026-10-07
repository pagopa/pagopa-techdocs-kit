---
name: revisione
description: Ingerisce un .docx di revisione stakeholder (commenti e modifiche tracciate) di un manuale tecnico PagoPA e ne produce una gap analysis di revisione tracciabile, riga per riga, con autore, capitolo target e costrutto sorgente. Analizza e propone, non modifica i capitoli. Usare quando arriva un drop di revisione in _sorgenti/revisioni/.
---

# Revisione — gap analysis di una revisione stakeholder

Trasforma un drop `.docx` in una tabella di variazioni da decidere. **Analizza e
propone, non redige**: si ferma prima dei capitoli `01..05`, come la Fase 1.
L'integrazione delle variazioni approvate avviene con la procedura `redigi`.

## Input

- **Il manuale**, nella forma `<prodotto>/<manuale>/<versione>`: indicato
  dall'utente o già stabilito nella conversazione. Se non è chiaro, elenca i
  candidati e chiedi quale.
- Facoltativo: il nome del `.docx`, o un tema.

## Precondizioni

1. Il `.docx` è in `_sorgenti/revisioni/` del manuale. Se manca, dillo e indica
   dove depositarlo. Non inventare il contenuto.
2. Nome nella convenzione `<data>-<serie>.docx` (`kit/knowledge/revisioni-docx.md`):
   abilita il confronto con il drop precedente della stessa serie. Se il nome è
   fuori convenzione, segnalalo: si estraggono solo commenti e modifiche
   pendenti.

## Prima di cominciare

Leggi `kit/knowledge/revisioni-docx.md` (costrutti trasformati, punti ciechi,
attribuzione) e `kit/knowledge/02-framework-techdocs.md` per collocare ogni
variazione nella sezione e nel tipo giusto.

## Cosa fare

1. **Individua il file.** Senza nome, elenca i drop:

   ```
   python3 kit/tools/estrai_docx.py --manuale <…>
   ```

   Se ce n'è più d'uno, chiedi quale.

2. **Estrai** commenti, modifiche tracciate e differenze dal drop precedente:

   ```
   python3 kit/tools/estrai_docx.py --manuale <…> --file <drop>.docx
   ```

   - `commenti` e `modifiche` sono il canale di verità per **chi** ha scritto
     cosa;
   - `diff_da_base` sono modifiche già fuse nel documento: autore `n/d`, e
     nascono **sempre** 🔴 [Da verificare];
   - se non c'è un drop precedente della serie, dillo: le modifiche già
     accettate non sono ricostruibili.

3. **Costruisci la gap analysis di revisione** da
   `_lavorazione/gap-analysis/_TEMPLATE-revisione.md`. Una riga per variazione:
   tipo (💬 commento, ✏️ modifica tracciata, 🔀 differenza dal drop precedente),
   **autore**, estratto, **capitolo target** in `01..05`, sezione e tipo
   Diátaxis, **costrutto sorgente** se la variazione cade su una zona trasformata
   (hint, step, tab, allegato, mermaid, link, titolo, immagine), stato. Il
   documento revisionato è una proiezione dell'esportazione, non il sorgente:
   per collocare una variazione confronta il testo con i capitoli in `01..05`.
   Le variazioni che non trovano un capitolo vanno in «non collocabili / da
   chiarire».

4. **Regole non negoziabili:** ogni variazione parte 🔴 o 🟡 finché il
   committente non la conferma; niente invenzioni; i punti ciechi si segnalano
   sempre. Chiudi con il blocco di tracciabilità del template (conteggi e
   verifica dell'attribuzione).

5. **Salva** in `_lavorazione/gap-analysis/<data>-revisione-<tema>-v1.md`, con la
   data di sistema (`python3 kit/tools/oggi.py`). **Non** scrivere in `01..05` e
   non modificare il `.docx`.

6. **Registra l'iterazione:**

   ```
   python3 kit/tools/registra.py iterazione --manuale <…> --tipo revisione \
       --riferimento _lavorazione/gap-analysis/<file> \
       --descrizione "<drop analizzato, quante variazioni, temi principali>" \
       --attore <ruolo di chi ha prodotto il drop, es. SME>
   ```

   L'attore è un **ruolo**, mai `n/d`. Se il tool risponde «nulla da scrivere»
   (codice 3), il manuale non è in revisione: non registrare e segnala che
   potrebbe servire la procedura `avvia-revisione`.

## Al termine

Riporta il file prodotto, i conteggi per tipo e stato, i punti ciechi e le
variazioni non collocabili. Fermati e **attendi le decisioni** sulle righe:
l'integrazione approvata si fa con la procedura `redigi`, un capitolo alla
volta. Ogni nuovo giro di revisione corrisponde a una coppia di ticket 17.k/18.k
(`kit/tools/ticket.py iterazione`).
