---
name: gap-analysis
description: Fase 1 del processo dei manuali tecnici PagoPA — analizza il materiale grezzo in _sorgenti/ contro le 5 sezioni TechDocs e produce domande numerate per lo SME, raggruppate per sezione. Usare su richiesta esplicita dell'utente, all'avvio di un manuale, su una nuova versione (sul delta) o durante la revisione.
---

# Gap analysis — Fase 1

Individua le informazioni mancanti, ambigue, incoerenti o duplicate nel
materiale grezzo e le trasforma in **domande mirate** per lo SME. Non scrive
nulla nei capitoli.

## Input

- **Il manuale**, nella forma `<prodotto>/<manuale>/<versione>`: indicato
  dall'utente o già stabilito nella conversazione. Se non è chiaro, o
  corrisponde a più manuali, elenca i candidati e chiedi quale.
- Facoltativo: una **sezione o un tema** su cui concentrarsi.

## Precondizioni

1. **Richiesta esplicita.** Se la procedura si è attivata senza che l'utente
   abbia chiesto una gap analysis, chiedi conferma prima di continuare.
2. **Sorgenti presenti.** `_sorgenti/` contiene materiale (esclusi `.gitkeep` e
   `revisioni/`). Se è vuota, fermati: la Fase 1 parte dal materiale grezzo.
3. Il **Questionario di Contesto** non è obbligatorio: se manca, la sua assenza
   è la **prima domanda** della gap analysis (01, §4.1).
4. **Ruoli utente coerenti.** Confronta `ruoli_utente` di
   `_lavorazione/stato-manuale.md` con il pubblico indicato nel Questionario.
   Se divergono (ruoli aggiunti, tolti o rinominati), fermati e mostra
   all'utente le due liste: il Questionario può cambiare i ruoli, ma il cambio
   lo decide l'umano. Se lo conferma, registralo prima di analizzare:

   ```
   python3 kit/tools/registra.py ruoli --manuale <…> --ruolo "<ruolo 1>" \
       --ruolo "<ruolo 2>" --nota "Questionario di Contesto"
   ```

   Esito `4` (esiste già una gap analysis, che il cambio rende da rivedere):
   riportalo e ripeti con `--conferma` solo dopo conferma esplicita. Se
   `ruoli_utente` manca del tutto, chiedi i ruoli all'utente: non dedurli dal
   Questionario senza conferma.

## Prima di scrivere

Leggi `kit/knowledge/01-manuale-editoriale.md` (§3 e §4.1) e
`kit/knowledge/02-framework-techdocs.md`. In `_lavorazione/stato-manuale.md`
controlla:

- `evoluzione_da` valorizzato → è una **nuova versione**: l'analisi riguarda il
  **delta** (che cosa è cambiato nel prodotto, nelle norme, nelle API, e quali
  capitoli ereditati ne sono impattati), non l'intero materiale;
- `stato: in-revisione` → è una gap analysis **di revisione**, da registrare
  (passo 6).

## Cosa fare

1. Leggi tutto il materiale in `_sorgenti/` (escluso `revisioni/`, che è
   materia della procedura `revisione`), usando il Questionario come lente.
2. Confronta il contenuto con i requisiti delle 5 sezioni (01, §3) e con il
   framework (02).
3. Identifica informazioni mancanti, ambigue, incoerenti o duplicate.
4. Scrivi le domande seguendo `_lavorazione/gap-analysis/_TEMPLATE-gap-analysis.md`:
   **numerate**, **raggruppate per sezione**, ciascuna con la sigla della fonte
   pertinente (es. `A1`, `Q`) e lo stato 🔴; in coda i materiali aggiuntivi
   richiesti. Il livello di precisione atteso è negli esempi di 01, §4.1.
   Chiudi con il **blocco di tracciabilità** (01, §8).
5. Salva in `_lavorazione/gap-analysis/<data>-gap-analysis-v1.md`, con la data
   di sistema (`python3 kit/tools/oggi.py`). Con un tema:
   `<data>-gap-analysis-<tema>-v1.md`. Se il file esiste già, non sovrascriverlo:
   usa la versione successiva (`-v2`).
6. **Solo se `stato: in-revisione`**, registra l'iterazione:

   ```
   python3 kit/tools/registra.py iterazione --manuale <…> --tipo gap-analysis \
       --riferimento _lavorazione/gap-analysis/<file> \
       --descrizione "<che cosa indaga e perché>" --attore AI
   ```

   In `stato: redazione` non si registra nulla (il tool risponde «nulla da
   scrivere», codice 3).
7. **Non** scrivere nulla nelle cartelle `01..05`.

## Al termine

Comunica il file prodotto e **attendi le risposte**. Non passare alla Fase 2.

Le risposte si danno in uno dei due modi previsti dal template: compilando il
campo **Risposta** sotto ogni domanda, oppure in un file parallelo
`<data>-risposte-v1.md` con la stessa numerazione. Una domanda senza risposta
disponibile si marca «non disponibile» e diventa un [Da verificare] tracciato,
non un'invenzione.
