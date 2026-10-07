---
name: pubblicato-in-prod
description: Attesta nel repository che la revisione di un manuale tecnico PagoPA è chiusa e che il manuale è stato pubblicato in produzione sul Developer Portal (stato pubblicato-in-prod). Non pubblica nulla. Usare quando l'utente comunica l'avvenuta pubblicazione; non va confusa con esporta, che produce solo una copia di lavoro.
---

# Pubblicato in produzione

Registra che il manuale ha **concluso la revisione** ed è **online in
produzione**. È una sola attestazione: aggiorna `_lavorazione/stato-manuale.md`
tramite `kit/tools/registra.py`. Non pubblica nulla e non modifica i capitoli.

Da non confondere con la procedura `esporta`, che genera la copia provvisoria per
la revisione.

## Input

- **Il manuale**, nella forma `<prodotto>/<manuale>/<versione>`: indicato
  dall'utente o già stabilito nella conversazione. Se non è chiaro, elenca i
  candidati e chiedi quale.
- Facoltativo, ma da chiedere: il riferimento all'**approvazione finale** del
  Product PM («visto si stampi», ticket 21) e alla pubblicazione (ticket 22), da
  riportare nella nota.

## Precondizioni

1. **Manuale registrato** (`_lavorazione/stato-manuale.md`). Se manca, dillo e
   fermati.
2. **Approvazioni esterne**: se `approvazioni_esterne` dichiara enti, ciascuno
   deve avere il suo ticket 20.k concluso. Lo verifica il tool, e **nessuna
   conferma lo sostituisce**: l'approvazione esterna è vincolante e precede il
   «visto si stampi». Non dedurre l'assenso da un silenzio.
3. L'attestazione di conformità viene **dopo** (procedura `valuta-conformita`):
   non è una precondizione. Se un report esiste già, perché eseguito fuori tempo,
   citalo nella nota.

## Cosa fare

1. Esegui:

   ```
   python3 kit/tools/registra.py stato --manuale <…> --nuovo pubblicato-in-prod \
       --nota "<visto si stampi: chi, quando, riferimento; URL o ticket di pubblicazione>"
   ```

2. Interpreta l'esito:
   - `0` → attestato: stato, data di sistema e riga di «Ciclo di vita» scritti;
   - `3` → già `pubblicato-in-prod`: riportalo e fermati;
   - `4` → il manuale è ancora in `redazione`: si chiuderebbe un ciclo di
     revisione mai aperto, senza iterazioni tracciate. Spiegalo e, **solo con
     conferma esplicita**, ripeti con `--conferma`;
   - `1` con approvazioni esterne mancanti → **fermati e segnalalo**, con gli
     enti scoperti. Non c'è opzione per procedere;
   - `1` per altri motivi → riporta l'errore così com'è.

## Al termine

Conferma lo stato `pubblicato-in-prod` con la data. Ricorda che il ciclo si
**chiude** con l'attestazione di conformità (procedura `valuta-conformita`,
ticket 24), che da ora ha tutto ciò che le serve per valutare il processo.
