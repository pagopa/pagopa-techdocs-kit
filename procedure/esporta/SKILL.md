---
name: esporta
description: Esporta un manuale tecnico PagoPA in un unico file HTML locale, da copiare e incollare in un documento condiviso (Google Doc) per la verifica e la revisione, e fa il push del repository dei manuali su GitHub secondo la configurazione. Usare quando l'utente chiede la copia da far leggere ai revisori, l'HTML del manuale, o di salvare il lavoro su GitHub. Non pubblica sul Developer Portal.
---

# Esporta

Due operazioni, indipendenti, che l'utente può chiedere insieme o da sole:

- **copia di lavoro HTML**: un unico file HTML con tutti i capitoli del
  manuale, da aprire nel browser e copiare e incollare in un documento
  condiviso. È una copia **provvisoria e locale**: non va su nessun remote e non
  è una pubblicazione (la pubblicazione sul Developer Portal è il ticket 22,
  attestata dalla procedura `pubblicato-in-prod`);
- **push su GitHub**: il repository dei manuali (le sorgenti) va sul remote e
  sul branch indicati in `techdocs.toml`, alla radice del repository.

Entrambe passano da `kit/tools/esporta.py`. Questa procedura non modifica i
capitoli, `_sorgenti/` né `stato-manuale.md`.

## Input

- Per la copia HTML, **il manuale**, nella forma
  `<prodotto>/<manuale>/<versione>`: indicato dall'utente o già stabilito nella
  conversazione. Se non è chiaro, elenca i candidati e chiedi quale.
- Per il push, nessun input: remote e branch sono nella configurazione.

## Copia di lavoro HTML

### Precondizioni

1. **Capitoli presenti** nelle cartelle `01..05`. Se sono vuote non c'è niente
   da esportare: dillo e fermati.

### Cosa fare

1. Esegui:

   ```
   python3 kit/tools/esporta.py html --manuale <…>
   ```

2. Interpreta l'esito (JSON su standard output):
   - `0` → il file è in `_esportazione/<prodotto>-<manuale>-<versione>.html`,
     alla radice del repository. La cartella si esclude da git da sé:
     **non** aggiungerla ai commit;
   - `1` → errore: riportalo così com'è.

3. Riporta **tutti** gli `avvisi`, perché ognuno è un buco nella copia:
   - *nome fuori convenzione*: il capitolo **non** è nella copia. Proponi di
     rinominarlo `<N>.<M> - <slug>.md` (contratto, «Struttura di un manuale»);
     non rinominare senza conferma;
   - *diagramma mermaid esportato come codice*: nel documento condiviso va
     inserita a mano l'immagine del diagramma, nel punto segnalato da
     «⚠️ Diagramma (mermaid)»;
   - *immagine assente*: il riferimento nel capitolo è rotto; nella copia c'è
     il segnaposto «[Immagine assente: …]»;
   - *tag rimosso*: un tag `{% … %}` non previsto è stato tolto, con il suo
     eventuale contenuto lasciato com'è; verifica che la copia sia leggibile.

### Al termine

Indica il percorso del file e come si usa:

1. aprire il file nel browser;
2. selezionare tutto e copiare;
3. incollare in un nuovo documento condiviso (Google Doc);
4. inserire le immagini dei diagrammi mermaid, se segnalati;
5. condividere il documento con SME, TDPM e Product PM (ticket 16).

Ricorda che i revisori lavorano sul documento condiviso, e che il `.docx` che
ne esportano va in `_sorgenti/revisioni/` con il nome `<data>-<serie>.docx`
per la procedura `revisione` (`kit/knowledge/revisioni-docx.md`). Ricorda anche
che la copia è lossy: ciò che cambia forma è in quel documento.

## Push su GitHub

### Cosa fare

1. Esegui:

   ```
   python3 kit/tools/esporta.py push --dry-run
   ```

2. Interpreta l'esito:
   - `5` → manca `techdocs.toml`. Chiedi all'utente il **nome del remote**
     (proponi quelli di `git remote -v`, se ce ne sono), il **branch** di
     destinazione e, se il remote non esiste ancora, il suo **url** su GitHub.
     Poi scrivi la configurazione:

     ```
     python3 kit/tools/esporta.py configura --remote <…> --branch <…> [--url <…>]
     ```

     `techdocs.toml` è un file del repository: va committato (punto `3`) e si
     riparte dal punto 1;
   - `4` → il branch corrente non è quello configurato. Riportalo e chiedi
     all'utente come procedere: cambiare branch, o cambiare la configurazione.
     Non cambiare branch da solo;
   - `3` → ci sono modifiche non committate. Mostrale (raggruppate per
     manuale), proponi un messaggio di commit che dica **che cosa è cambiato e
     perché**, e fai il commit **solo con la conferma** dell'utente, che può
     correggere il messaggio o escludere dei file. Poi riparti dal punto 1;
   - `1` → errore. Se git ha rifiutato il push perché il remote ha commit che
     mancano in locale, spiegalo e proponi di integrarli (`git pull --rebase`)
     **solo con conferma**; in caso di conflitti fermati e mostrali. **Mai** un
     push forzato. Gli altri errori riportali così come sono;
   - `0` → la verifica è passata: riporta remote, branch, commit e avvisi, e
     chiedi conferma per il push.

3. Con la conferma, esegui senza `--dry-run`:

   ```
   python3 kit/tools/esporta.py push
   ```

### Avvisi

- *remote da aggiungere*: il push lo aggiunge con l'url della configurazione;
- *commit del kit non su nessun remote del kit*: il submodule `kit/` fissa un
  commit che solo questa macchina ha; chi clona il repository non potrà
  scaricarlo. Segnalalo: va spinto prima il kit, da chi lo sviluppa.

### Al termine

Conferma remote, branch e commit spinto.
