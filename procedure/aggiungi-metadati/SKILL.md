---
name: aggiungi-metadati
description: Arricchisce le pagine pubblicabili di un manuale tecnico PagoPA (cartelle 01..05) con un frontmatter di metadati semantici — classificazione TechDocs, ruoli utente, parole chiave e un blocco JSON-LD schema.org validato sull'ultima versione del vocabolario. Usare su richiesta esplicita dell'utente, per una pagina o per tutto il manuale, quando i capitoli sono scritti.
---

# Aggiungi metadati — frontmatter schema.org delle pagine

Legge le pagine di un manuale e ne sceglie i **metadati semantici**: che cosa
è ogni pagina (tipo schema.org e tipo Diátaxis), per chi è (ruoli utente), a che
livello, con quali parole chiave e pagine correlate. Il resto — valori fissi,
validazione sul vocabolario, scrittura del frontmatter — lo fa
`kit/tools/metadati.py`. Non modifica il testo delle pagine.

## Input

- **Il manuale**, nella forma `<prodotto>/<manuale>/<versione>`: indicato
  dall'utente o già stabilito nella conversazione. Se non è chiaro, o il
  riferimento corrisponde a più manuali, elenca i candidati e chiedi quale.
- Facoltativo: **le pagine** da trattare (una, alcune, o una sezione). In
  assenza, tutte le pagine senza metadati del kit.
- Facoltativo: la richiesta di **rigenerare** metadati già presenti.

## Precondizioni

Verificale **prima** di scrivere. Se una non è soddisfatta, fermati e di' che
cosa manca.

1. **Richiesta esplicita.** Se la procedura si è attivata senza che l'utente
   abbia chiesto i metadati, chiedi conferma.
2. **Pagine presenti.** Nelle cartelle `01..05` del manuale c'è almeno una
   pagina (passo 2). Senza capitoli non c'è niente da descrivere: la redazione
   è la procedura `redigi`.
3. **Ruoli utente dichiarati.** `ruoli_utente` in `stato-manuale.md` non è
   vuoto: i ruoli si scelgono solo fra quelli. Se è vuoto, fermati: i ruoli si
   dichiarano (`kit/tools/registra.py ruoli`), non si deducono.
4. **Manuale non pubblicato.** Se `stato` è `pubblicato-in-prod`, le pagine
   sono già in produzione: dillo e chiedi se procedere comunque (il tool lo
   richiede con `--conferma`) o farlo in una nuova versione (procedura
   `nuova-versione`). Non decidere da solo.

## Prima di scegliere

Leggi `kit/knowledge/03-metadati-schemaorg.md` (tutto) e, per classificare le
pagine dubbie, `kit/knowledge/02-framework-techdocs.md`, §2 e §7.

## Cosa fare

1. **Aggiorna il vocabolario** all'ultima versione di schema.org:

   ```
   python3 kit/tools/metadati.py vocabolario
   ```

   - `0` → riporta lo `stato` (`scaricato`, `invariato`, o `cache` con
     l'avviso se schema.org non era raggiungibile: in quel caso dillo
     all'utente e prosegui sulla cache);
   - `5` → nessun vocabolario disponibile (offline e senza cache): fermati e
     riportalo. Non scrivere metadati senza vocabolario.

2. **Elenca le pagine**:

   ```
   python3 kit/tools/metadati.py pagine --manuale <…>
   ```

   Per ogni pagina: titolo, sezione, tipi Diátaxis ammessi, tipi schema.org
   consigliati e `metadati` (`assenti`, `kit`, `estranei`). Considera solo le
   pagine richieste; salta quelle con metadati `kit`, salvo richiesta di
   rigenerarli. Le pagine con frontmatter `estranei` si trattano, ma segnala che
   il loro frontmatter verrà integrato (o, se il tool non lo riconosce,
   sostituito solo con conferma).

3. **Per ogni pagina**, leggi il testo per intero e scegli i metadati secondo
   `03-metadati-schemaorg.md`:
   - il **tipo schema.org** (§4.1). Se esiti fra più tipi o ne serve uno fuori
     dai consigliati, interroga il vocabolario:

     ```
     python3 kit/tools/metadati.py cerca --termine <termine in inglese> [--termine …]
     python3 kit/tools/metadati.py descrivi --tipo <Tipo>
     ```

   - le **proprietà** del tipo, solo fra quelle che `descrivi` elenca e solo
     con valori presenti nella pagina (§4.2);
   - `tipo_diataxis` (solo in Per iniziare), `livello`, `ruoli_utente`,
     `tecnologie`, `parole_chiave`, `argomenti_correlati` (§2, §3).

   Scrivi le scelte in `_lavorazione/metadati/<nome del file della pagina senza
   .md>.json`, nel formato descritto nell'intestazione di
   `kit/tools/metadati.py` (solo le scelte: i valori fissi li aggiunge il tool).

4. **Verifica senza scrivere**:

   ```
   python3 kit/tools/metadati.py scrivi --manuale <…> --pagina "<sezione>/<file>.md" \
       --dati _lavorazione/metadati/<…>.json --dry-run
   ```

   - `0` → valido: tieni da parte il frontmatter e gli `avvisi`;
   - `2` → la risposta elenca gli `errori` (proprietà inesistenti o non
     applicabili, ruoli non dichiarati, tipo non ammesso…): correggi le scelte
     e ripeti. Non aggirare un errore cambiando proprietà a caso: se il
     contenuto non sostiene una proprietà valida, toglila;
   - `3` → metadati identici a quelli presenti: niente da fare per la pagina;
   - `4` → la pagina ha già metadati del kit, un frontmatter non riconosciuto o
     chiavi in conflitto, oppure il manuale è pubblicato: serve la decisione
     dell'utente (passo 5);
   - `1` → errore: riportalo così com'è.

5. **Riepiloga e chiedi conferma.** Mostra all'utente, per ogni pagina: tipo
   schema.org, tipo Diátaxis, livello, ruoli, parole chiave e gli avvisi (in
   particolare i tipi fuori dai consigliati, con il motivo della scelta, e i
   `ruoli_utente` vuoti). Elenca a parte le pagine che richiedono `--forza` o
   `--conferma` e perché. Scrivi **solo dopo la conferma**, anche parziale.

6. **Scrivi** le pagine confermate, con lo stesso comando senza `--dry-run`
   (più `--forza` o `--conferma` solo dove l'utente li ha autorizzati).

7. **Valida il manuale**:

   ```
   python3 kit/tools/metadati.py valida --manuale <…>
   ```

   L'esito `2` elenca le pagine con errori: riportali. Le pagine senza
   metadati compaiono come avviso.

8. **Solo se `stato: in-revisione`**, registra l'iterazione (i metadati
   cambiano le pagine pubblicabili):

   ```
   python3 kit/tools/registra.py iterazione --manuale <…> --tipo redazione \
       --riferimento _lavorazione/metadati/ \
       --descrizione "<metadati aggiunti o rigenerati: quali pagine e perché>" --attore AI
   ```

   In `stato: redazione` non si registra nulla.

## Al termine

Indica le pagine scritte, quelle saltate (e perché) e quelle con avvisi aperti.
Ricorda che i metadati descrivono la pagina com'è: se la pagina cambia, vanno
rigenerati con questa procedura (`03-metadati-schemaorg.md`, §5).
