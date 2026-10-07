---
name: indice
description: Fase 2 del processo dei manuali tecnici PagoPA — propone l'indice strutturato di un manuale nelle 5 sezioni TechDocs, con un abstract per voce, e registra il parere non vincolante degli attori umani. Usare solo su richiesta esplicita dell'utente, dopo che le risposte alla gap analysis (Fase 1) sono disponibili.
---

# Indice — Fase 2: proposta di indice strutturato

Propone l'**indice strutturato** di un manuale e, in un secondo momento, ne
registra il **parere**. Non scrive nulla nei capitoli.

## Input

- **Il manuale** su cui lavorare, nella forma `<prodotto>/<manuale>/<versione>/`:
  indicato dall'utente o già stabilito nella conversazione. Se non è chiaro, o
  il riferimento corrisponde a più manuali, elenca i candidati e chiedi quale.
  Non sceglierne uno.
- Facoltativo: indicazioni dell'utente su sezioni o temi a cui dare priorità.

## Precondizioni

Verificale **prima** di produrre qualunque cosa. Se una non è soddisfatta,
fermati, di' quale manca e che cosa serve per soddisfarla.

1. **Richiesta esplicita.** L'utente ha chiesto di procedere con l'indice. Se
   questa procedura si è attivata senza una richiesta esplicita, chiedi
   conferma prima di continuare.
2. **Gap analysis presente.** In `_lavorazione/gap-analysis/` del manuale c'è
   almeno una gap analysis (esclusi i file `_TEMPLATE-*`).
3. **Risposte presenti.** Le risposte alla gap analysis ci sono, in una delle
   due forme previste: il campo **Risposta** compilato sotto le domande della
   gap analysis, oppure un file parallelo `*-risposte-*.md` con la stessa
   numerazione. Senza risposte la Fase 2 non parte: chiedile. Se mancano
   risposte solo ad alcune domande, segnalale e chiedi se procedere marcando
   **[Da verificare]** le voci che ne dipendono.
4. **Nessuna proposta da sovrascrivere.** Se in `_lavorazione/indice/` esiste
   già una proposta, non sovrascriverla: chiedi se produrne una nuova versione
   (`proposta-indice-v2.md`, `-v3`, …).

## Prima di scrivere

Leggi, nell'ordine:

- `kit/knowledge/01-manuale-editoriale.md`: §3 (le 5 sezioni), §4.2 (la Fase
  2), §6 (naming dei titoli), §8 (tracciabilità);
- `kit/knowledge/02-framework-techdocs.md`, §7 (mappatura PagoPA ↔ Diátaxis),
  e la bussola di §2 per ogni contenuto dalla classificazione incerta.

## Cosa fare

1. Rileggi `_sorgenti/` del manuale e le risposte alla gap analysis (con i
   materiali integrativi eventualmente consegnati).
2. Riorganizza il contenuto nelle **5 sezioni** del manuale, rispettando la
   mappatura PagoPA ↔ Diátaxis e **senza mescolare le categorie**.
3. Produci un **indice Markdown**. Per ogni voce:
   - un titolo conforme al naming di 01, §6;
   - un **abstract di 1-2 frasi** (contenuto + obiettivo).
   Marca **[Da verificare]** le voci per cui il materiale è ancora
   insufficiente.
4. Chiudi con il **blocco di tracciabilità** (01, §8).
5. Scrivi l'output in `_lavorazione/indice/proposta-indice-v1.md` (o nella
   nuova versione concordata, precondizione 4).
6. **Non** scrivere nulla nelle cartelle `01..05`.

## Al termine

Comunica il percorso del file prodotto e attendi il **parere** sull'indice, o
le richieste di modifica. Non passare alla Fase 3.

Il parere **non è un'approvazione**: è non vincolante e serve a sbloccare la
Fase 3, senza congelare l'architettura. Non attendere un'approvazione formale,
che non è prevista.

## Registrare il parere

Quando l'utente riporta il parere sull'indice:

1. Registralo in `_lavorazione/indice/parere-indice-v<N>.md`, dove `<N>` è la
   versione della proposta a cui si riferisce.
2. Riporta chi lo ha espresso, la data di sistema (`python3 kit/tools/oggi.py`) e
   **tutti** i rilievi, anche quelli rinviati alla redazione.
3. Se il parere chiede modifiche all'indice, proponi una nuova versione della
   proposta invece di modificare quella su cui il parere è stato espresso.
