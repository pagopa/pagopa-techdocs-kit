---
name: aggiorna-ticket
description: Crea su JIRA, uno alla volta, i ticket del ciclo di un manuale tecnico PagoPA ancora marcati come da creare in _lavorazione/ticket-jira.md, agganciandoli all'epica del prodotto e scrivendo nel file le chiavi reali. Usare quando l'utente chiede di creare o sincronizzare i ticket JIRA di un manuale.
compatibility: Richiede una harness con la capacità di creare issue su JIRA (es. tramite un server MCP Atlassian).
---

# Aggiorna ticket

Crea su JIRA i ticket ancora marcati `<PROGETTO>-XXX` nell'elenco del manuale,
**uno alla volta**, e scrive nel file la chiave assegnata. Non crea mai epiche e
aggiorna la colonna `Stato` **solo** con lo stato reale letto dalla board JIRA.

## Capacità richiesta

**Creazione di issue su JIRA**, con collegamento a un'epica. La fornisce la
harness (es. un server MCP Atlassian), non il kit. Se la harness non ce l'ha,
dillo e fermati: non simulare la creazione e non scrivere chiavi inventate.

## Input

- **Il manuale**, nella forma `<prodotto>/<manuale>/<versione>`: indicato
  dall'utente o già stabilito nella conversazione. Se non è chiaro, elenca i
  candidati e chiedi quale.

## Precondizioni

1. Il manuale ha `_lavorazione/ticket-jira.md`.
2. L'epica è risolta nell'intestazione (chiave e titolo). Se non lo è, **il tool
   si ferma**: non creare l'epica, non dedurne la chiave, non proseguire — senza
   epica i ticket nascerebbero scollegati. Chiedi all'utente.

## Cosa fare

Ripeti, finché il tool non dice che non c'è più nulla da creare:

1. **Prossimo ticket:**

   ```
   python3 kit/tools/ticket.py prossimo --manuale <prodotto>/<manuale>/<versione>
   ```

   Restituisce titolo, tipo, fase, R, A, «bloccato da», epica e il testo del
   dettaglio del ticket.

2. **Crea il ticket su JIRA** con la capacità della harness: titolo esattamente
   come restituito, tipo indicato, **collegato all'epica** indicata, descrizione
   con il testo del dettaglio (e l'Accountable, che l'assegnatario non
   rappresenta). Le dipendenze «bloccato da» si collegano quando i ticket
   bloccanti hanno già una chiave.

3. **Scrivi la chiave (e lo stato reale) nel file:**

   ```
   python3 kit/tools/ticket.py imposta --manuale <…> --riga <riga> --chiave <CHIAVE> --stato "<Stato JIRA>"
   ```

   Per riallineare la colonna `Stato` di ticket già creati con lo stato reale
   letto dalla board JIRA:

   ```
   python3 kit/tools/ticket.py stato --manuale <…> --riga <riga> --stato "<Stato JIRA>"
   ```

   Non inventare stati né modificare la colonna `Stato` per nascondere o sanare
   un'incoerenza `❌` segnalata da `stato.py`.

4. Se la creazione su JIRA **fallisce**, fermati subito: non proseguire con i
   ticket successivi e non scrivere chiavi.

Esiti del tool da gestire:

- **codice 3, nulla da creare** → fine. Riporta i ticket saltati e perché: la
  riga `20.N` senza enti dichiarati, il ticket 25 che si crea solo con verdetto
  di conformità 🔴 (`--includi 25` quando si verifica);
- **codice 4** → serve un passo umano o una conferma. Tipicamente:
  `approvazioni_esterne` dichiara enti e la riga `20.N` va espansa con
  `ticket.py enti` (una riga per ente); oppure il kick-off ha dichiarato che non
  ci sono enti, e la riga si elimina con `ticket.py enti --nessuno` — solo se
  l'utente lo conferma;
- **codice 1** → chiavi ripetute, chiave di un altro progetto, riga già
  assegnata, elenco malformato: fermati e segnala prima di creare altro.

## Iterazioni di revisione

Ogni nuova iterazione di revisione aggiunge una coppia di ticket 17.k/18.k:

```
python3 kit/tools/ticket.py iterazione --manuale <…>
```

Poi si creano come gli altri.

## Al termine

Esito sintetico: quanti ticket creati, con le chiavi e gli stati sincronizzati
dalla board, e quelli saltati con il motivo.
