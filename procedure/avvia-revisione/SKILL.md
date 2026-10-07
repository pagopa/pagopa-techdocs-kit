---
name: avvia-revisione
description: Chiude la generazione dei capitoli di un manuale tecnico PagoPA e apre la fase di revisione tracciata (stato in-revisione), da cui ogni iterazione viene registrata. Usare quando l'utente dichiara conclusa la redazione e chiede di aprire la revisione, o di riaprirla su un manuale già pubblicato.
---

# Avvia revisione

Porta il manuale da `redazione` a `in-revisione`. Da quel momento le procedure
`revisione`, `gap-analysis` e `redigi` registrano ogni iterazione nel
«Registro iterazioni di revisione». Non modifica i capitoli: aggiorna solo
`_lavorazione/stato-manuale.md`, tramite `kit/tools/registra.py`.

## Input

- **Il manuale**, nella forma `<prodotto>/<manuale>/<versione>`: indicato
  dall'utente o già stabilito nella conversazione. Se non è chiaro, elenca i
  candidati e chiedi quale.
- Facoltativo: una nota per il «Ciclo di vita» (chi apre la revisione, es. HTV).

## Precondizioni

1. **Manuale registrato**: esiste `_lavorazione/stato-manuale.md`. Se manca, il
   manuale è nato fuori dal processo: dillo e fermati. Non creare il file per
   registrarlo — la registrazione passa da `nuovo-manuale` o `nuova-versione`.
2. **Capitoli presenti**: le cartelle `01..05` contengono capitoli. Se sono
   vuote, segnalalo e chiedi conferma prima di procedere.

## Cosa fare

1. Esegui:

   ```
   python3 kit/tools/registra.py stato --manuale <…> --nuovo in-revisione --nota "<nota>"
   ```

2. Interpreta l'esito:
   - `0` → revisione aperta: stato, data di sistema e riga di «Ciclo di vita»
     scritti;
   - `3` → la revisione è già aperta: riportalo, con la data di
     `avvio_revisione`;
   - `4` → il manuale è già `pubblicato-in-prod`: riaprire la revisione è un
     aggiornamento entro la versione corrente (F5). Spiegalo all'utente e,
     **solo con la sua conferma esplicita**, ripeti con `--conferma`. Se
     l'intervento è sostanziale, ricorda che l'alternativa è una nuova versione
     (procedura `nuova-versione`): la scelta è del Product PM;
   - `1` → errore: riportalo così com'è.

3. **Non** scrivere nei capitoli `01..05` né in `_sorgenti/`.

## Al termine

Conferma il nuovo stato e ricorda che:

- da ora ogni iterazione (revisione stakeholder, gap analysis, rigenerazione di
  un capitolo) si registra, con una descrizione che dica che cosa è cambiato e
  perché;
- la copia da far leggere ai revisori si genera con la procedura `esporta`;
- il ciclo si chiude con la procedura `pubblicato-in-prod`.
