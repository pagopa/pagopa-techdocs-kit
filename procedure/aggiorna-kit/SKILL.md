---
name: aggiorna-kit
description: Verifica se il submodule kit/ ha aggiornamenti remoti o file generati disallineati e guida l'aggiornamento con conferma dell'utente. Usare quando l'utente chiede di verificare o aggiornare il kit nel repository dei manuali.
---

# Aggiorna kit

Verifica se il submodule `kit/` ha una nuova versione disponibile sul remoto e
se `AGENTS.md`, `.agents/skills/` e gli adapter configurati nel repository dei
manuali sono allineati a `kit/`, tramite `kit/tools/verifica_kit.py` e
`kit/tools/installa.py`. Non modifica mai i manuali, `stato-manuale.md` né
`_sorgenti/`.

## Input

- Nessun input obbligatorio: la verifica riguarda l'intero repository dei
  manuali dalla sua radice.
- Facoltativo: controllo solo locale senza interrogare il remoto
  (`--no-fetch`), se richiesto dall'utente o in assenza di rete.

## Precondizioni

1. **Richiesta esplicita.** L'utente ha chiesto di verificare o aggiornare il
   kit. Se la procedura si è attivata da sola, segnala l'eventuale avviso di
   `verifica_kit` e chiedi conferma prima di applicare qualsiasi modifica.
2. **Repository con `kit/` alla radice.** I comandi vanno eseguiti dalla
   radice del repository dei manuali (oppure passando `--radice <percorso>`).
   Se `kit/` manca o non si trova alla radice, fermati e segnalalo.

## Cosa fare

1. **Esegui la verifica** (non modifica alcun file):

   ```
   python3 kit/tools/verifica_kit.py --formato json
   ```

   Se l'utente ha chiesto una verifica solo locale, aggiungi `--no-fetch`.
   Prima di lanciare il comando (e nell'eventuale descrizione dello strumento),
   spiega brevemente all'utente che stai eseguendo una **verifica in sola
   lettura** (`git fetch` su `kit/` e controllo di allineamento di `AGENTS.md`,
   `.agents/skills/` e adapter) e che nessun file verrà modificato senza sua
   conferma esplicita.

2. **Interpreta l'esito** dal codice di uscita e dal JSON su standard output:
   - **esito `1`** → errore strutturale (es. `kit/` non alla radice): riportalo
     così com'è e fermati;
   - **esito `0`** → nessuna azione richiesta:
     - se `avvisi` è vuoto, conferma che il kit è aggiornato (`kit_versione`)
       e allineato con `AGENTS.md`, `.agents/skills/` e gli adapter attivi
       (`adapter_attivi`);
     - se `avvisi` non è vuoto (es. remoto non raggiungibile o timeout),
       riporta gli avvisi chiarendo che l'allineamento locale è verificato ma
       il controllo remoto non è riuscito: non affermare che il remoto è
       aggiornato;
   - **esito `2`** → aggiornamento remoto disponibile (`aggiornamento_disponibile`)
     e/o disallineamento locale (`reinstallazione_necessaria`): passa al punto 3.

3. **Presenta il riepilogo e chiedi conferma esplicita.** Prima di modificare
   `kit/`, `AGENTS.md`, `.agents/skills/` o qualsiasi adapter, mostra
   all'utente:
   - la versione o il commit attuale di `kit/` (`kit_versione`, `kit_commit`,
     eventuale `kit_branch`) e, se disponibile, il target dell'aggiornamento
     (`target_aggiornamento`);
   - gli eventuali `file_disallineati` (o `non_installato`), gli `adapter_attivi`
     e gli eventuali `avvisi`;
   - il comando esatto da eseguire (`comando_proposto`).

   Se `blocco` è valorizzato o il comando proposto contiene `--forza`, avvisa
   esplicitamente che verranno sovrascritti file non marcati come generati dal
   kit (mostrando quali) e ottieni un assenso esplicito prima di usare
   `--forza`.

4. **Esegui l'aggiornamento solo dopo la conferma:**
   - Se `aggiornamento_disponibile` è `true`, esegui prima la parte `git -C kit`
     del `comando_proposto` (es. `git -C kit checkout <tag>` oppure
     `git -C kit pull --ff-only`). Se `git` fallisce (es. modifiche locali non
     committate in `kit/` o divergenza del branch), **fermati**, riporta
     l'errore e non usare comandi distruttivi o forzati (`--force`,
     `reset --hard`).
   - Riallinea i file generati alla radice del repository:
     - se `non_installato` è `true`: `python3 kit/tools/installa.py` (oppure
       con gli `--adapter` indicati dall'utente);
     - altrimenti: `python3 kit/tools/installa.py --aggiorna` (mantiene gli
       adapter salvati nel repository).
     - Se `installa.py` blocca l'operazione con codice `1` per un file
       personalizzato non generato dal kit, fermati, mostra il file segnalato
       e chiedi una nuova conferma esplicita prima di rilanciare con `--forza`.

5. **Verifica finale:** riesegui il controllo locale per confermare il pieno
   allineamento:

   ```
   python3 kit/tools/verifica_kit.py --no-fetch
   ```

   Deve uscire con `0`.

## Al termine

Riporta in sintesi:
- la versione o il commit di `kit/` risultante;
- i file creati, aggiornati, rimossi o invariati da `installa.py` e gli
  adapter attivi;
- che per fissare l'aggiornamento nel repository dei manuali occorre
  committare il submodule `kit/` e i file generati (`AGENTS.md`, `.agents/`
  e le cartelle degli adapter configurati), senza fare commit o push senza
  richiesta (per il push su GitHub si usa la procedura `esporta`).

Ricorda inoltre che i manuali già in lavorazione continuano a seguire la
versione di processo dichiarata nel proprio `_lavorazione/stato-manuale.md`.
