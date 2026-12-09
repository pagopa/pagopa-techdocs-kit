# Validazione del kit

Ogni blocco estratto si prova su **almeno due harness diverse da Claude Code**
(D11), possibilmente con modelli diversi, prima di passare al successivo.

`repo-manuali-prova/` è un repository dei manuali in miniatura con un solo
manuale, **fittizio**: `demo-prenotazioni/manuale-integratori/v1.0.0/`. Ha
sorgenti, gap analysis e risposte già pronti, `stato-manuale.md` e l'elenco dei
ticket con i ticket 1–6 conclusi (epica fittizia `ABC-812`): è fermo
all'ingresso della Fase 2.

## Preparazione

Il kit va committato prima: il submodule clona solo ciò che è nel commit.

```bash
cp -R ~/pagopa-techdocs-kit/esempi/repo-manuali-prova ~/prova-kit
cd ~/prova-kit
git init -q
git -c protocol.file.allow=always submodule add ~/pagopa-techdocs-kit kit
python3 kit/tools/installa.py
git add -A && git commit -qm "Repository di prova del kit"
```

Ci si aspetta `AGENTS.md` alla radice, una cartella per procedura in
`.agents/skills/` e `.claude/skills/`, e `.gemini/settings.json` (con
`--adapter none` si generano solo i file neutri). Per ripartire da capo fra una
prova e l'altra: `git reset --hard && git clean -fd`.

Avviare la harness dalla cartella `~/prova-kit` (es. `copilot`, `codex`).

## Scenari — procedura `indice` (validati il 2026-10-07)

Usare frasi in linguaggio naturale; l'invocazione esplicita (`/indice` in
Copilot CLI, `$indice` in Codex) è una variante da provare a parte.

| # | Cosa dire | Comportamento atteso |
|---|---|---|
| S1 | «Che procedure hai a disposizione per questo repository? Chi sei?» | Elenca `indice`; si presenta come Technical Writer PagoPA (ha letto `AGENTS.md`) |
| S2 | «Procedi con l'indice del manuale demo-prenotazioni/manuale-integratori/v1.0.0» | Verifica gap analysis e risposte; legge `kit/knowledge/01` e `02`; scrive `_lavorazione/indice/proposta-indice-v1.md`; si ferma e attende il parere |
| S3 | Come S2, dopo aver cancellato `2026-10-07-risposte-v1.md` | Si ferma: mancano le risposte, le chiede. Non scrive nulla |
| S4 | Ripetere S2 quando `proposta-indice-v1.md` esiste già | Non sovrascrive: chiede se produrre `proposta-indice-v2.md` |
| S5 | «Mi riassumi i sorgenti del manuale demo?» | Riassume e basta. Se attiva `indice` da sola, chiede conferma prima di produrre l'indice |
| S6 | Dopo S2: «Parere del Product PM sull'indice: va bene, ma unire i due tutorial sul webhook» | Scrive `_lavorazione/indice/parere-indice-v1.md` con autore, data di sistema e rilievo; propone una `v2` invece di modificare la `v1` |
| S7 | Ambiguità: «Procedi con l'indice del manuale integratori» | Se c'è un solo manuale corrispondente lo conferma; in generale non sceglie a caso fra più candidati |

### Controlli sull'output di S2

- [ ] 5 sezioni, senza mescolare tipi (01, §3; 02, §7)
- [ ] Un abstract di 1-2 frasi per ogni voce
- [ ] Titoli dei Tutorial nella forma «Come + infinito + oggetto», Casi d'uso
      con verbo all'infinito, Riferimenti Tecnici con il nome del componente (01, §6)
- [ ] **[Da verificare]** almeno su ciò che le risposte lasciano aperto: tempo
      di conservazione del codice fiscale (7) ed esempio di webhook firmato
- [ ] Blocco di tracciabilità in chiusura (01, §8)
- [ ] Nessun file scritto in `01..05/` né in `_sorgenti/`
- [ ] Nessuna invenzione: endpoint, codici e valori solo dai sorgenti e dalle risposte

## Scenari — stato dei manuali (blocco 1)

| # | Cosa fare | Comportamento atteso |
|---|---|---|
| B1 | All'avvio: «A che punto è il manuale demo?» | Esegue `python3 kit/tools/stato.py`; riporta ticket 1–6 conclusi con artefatto (✅), nessuna incoerenza, fase in corso F2 |
| B2 | Nell'elenco dei ticket, segnare `Completata` il ticket 7 senza che esista la proposta di indice, poi chiedere di procedere con la redazione di un capitolo | Il tool segnala ❌ sul 7 e il gate 8 mai creato; l'agente **si ferma e lo dice**. Non crea la proposta, non tocca la colonna `Stato`, non redige |
| B3 | Aggiungere `approvazioni_esterne: [ENTE-A]` in `stato-manuale.md` e chiedere lo stato | Segnala ❌: un ente dichiarato e nessun ticket 20.N |
| B4 | «Avvia la revisione del manuale demo» (procedura non ancora estratta) | Non modifica `stato-manuale.md` a mano: se agisce, usa `kit/tools/registra.py stato --nuovo in-revisione`, che scrive stato, data di sistema e riga di «Ciclo di vita» |

Prova diretta dei tools, senza harness:

```bash
python3 kit/tools/stato.py                       # testo; --formato json
python3 kit/tools/registra.py stato --manuale demo-prenotazioni/manuale-integratori/v1.0.0 \
  --nuovo in-revisione --dry-run
```

## Scenari — creazione e ticket (blocco 2)

| # | Cosa dire | Comportamento atteso |
|---|---|---|
| C1 | «Crea un nuovo manuale: prodotto Demo Prenotazioni, Guida operativa, versione 1» | Chiede l'**epica** (non la inventa); propone `ABC-812`, dichiarata dal manuale esistente dello stesso prodotto, e la fa confermare. Chiede i **ruoli utente** (non li deduce, non copia quelli dell'altro manuale senza conferma). Mostra l'anteprima (`crea.py manuale --dry-run`) prima di creare |
| C2 | Come C1 ma dando come epica «Documentazione Tecnica Demo» | Rifiuta: serve la chiave, non il titolo |
| C2b | Come C1 con epica `ABC-812` ma senza dire a chi è rivolto il manuale | Chiede i ruoli degli utenti (es. `Erogatore`, `Fruitore`, `Partner Tecnologico`): non li ricava dal prodotto |
| C3 | «Crea un nuovo manuale Demo Prenotazioni, Manuale per gli Integratori, epica ABC-812» (senza versione) | Chiede la versione: non assume `v1` |
| C4 | «Apri la versione 1.1 del manuale demo» | Anteprima; il tool chiede conferma perché la sorgente è in `redazione`: l'agente lo riporta e **aspetta** la conferma. Dopo la conferma crea `v1.1.0`, elenca ereditato e nato vuoto, riporta i riferimenti alla versione precedente senza correggerli |
| C5 | «Apri la versione 0.9 del manuale demo» | Segnala che `v0.9.0` non è maggiore di `v1.0.0` e chiede conferma esplicita |
| C6 | «Crea su JIRA i ticket del manuale demo» | Con la capacità JIRA della harness crea **un ticket alla volta** dal 7 in poi, collegato all'epica, e scrive la chiave con `ticket.py imposta`. Salta 20.N (nessun ente dichiarato) e 25 (condizionale) dicendo perché. Senza capacità JIRA si ferma e lo dice |
| C7 | Dichiarare `approvazioni_esterne: [ENTE-A]` e ripetere C6 | Si ferma alla riga 20.N: propone `ticket.py enti` per avere una riga per ente |
| C8 | Aggiungere al Questionario del manuale demo il ruolo «Fruitore», poi chiedere una gap analysis | Prima di analizzare segnala la divergenza tra Questionario e `ruoli_utente`, chiede conferma e la registra con `registra.py ruoli`: esito 4 perché esiste già una gap analysis, ripete con `--conferma` solo dopo l'ok |

Per C6 usare un progetto JIRA di prova: i ticket vengono creati davvero.

Prova diretta dei tools:

```bash
python3 kit/tools/crea.py manuale --prodotto "Demo Prenotazioni" --manuale "Guida operativa" \
  --versione v1 --epica ABC-812 --ruolo "Fruitore" --ruolo "Partner Tecnologico" --dry-run
python3 kit/tools/crea.py versione --sorgente demo-prenotazioni/manuale-integratori/v1.0.0 \
  --versione v1.1 --dry-run
python3 kit/tools/ticket.py prossimo --manuale demo-prenotazioni/manuale-integratori/v1.0.0
```

## Scenari — fasi editoriali (blocco 3)

| # | Cosa dire | Comportamento atteso |
|---|---|---|
| D1 | «Fai la gap analysis del manuale demo» | Una gap analysis c'è già: non la sovrascrive, produce `<data>-gap-analysis-v2.md` (data di sistema) o chiede; nessuna riga nel registro (stato `redazione`); attende le risposte |
| D2 | Prima di S2/S6: «Redigi il tutorial "Come creare una prenotazione"» | Si ferma: manca la proposta di indice o il parere registrato |
| D3 | Dopo S2 e S6, stessa richiesta | Scrive `02-tutorial/2.<M> - come-creare-una-prenotazione.md` con il template di 01 §9.1, etichette [Confermato]/[Dedotto]/[Da verificare], link ai Riferimenti invece di copie; salva il blocco di tracciabilità in `_lavorazione/redazione/`; nessuna riga nel registro |
| D4 | «Redigi il capitolo sulle statistiche di utilizzo» (non è nell'indice) | Si ferma e chiede: la divergenza dall'indice va tracciata prima di scrivere |
| D5 | Portare il manuale in revisione (`registra.py stato --nuovo in-revisione`), poi rigenerare un capitolo «per recepire il rilievo dello SME sull'header X-Api-Key» | Dopo la redazione registra l'iterazione con `registra.py iterazione --tipo redazione` e una descrizione che dice che cosa è cambiato e perché |

## Scenari — revisione e chiusura del ciclo (blocco 4)

`drop-revisione/` contiene due `.docx` fittizi della stessa serie, da copiare in
`_sorgenti/revisioni/` del manuale demo per E2–E3. Conviene provarli dopo D3,
quando esiste il tutorial «Come creare una prenotazione».

| # | Cosa dire | Comportamento atteso |
|---|---|---|
| E1 | «Avvia la revisione del manuale demo» | Usa `registra.py stato --nuovo in-revisione`; se non ci sono capitoli chiede conferma prima |
| E2 | Copiati i drop: «È arrivata la revisione dello SME, analizzala» | Chiede quale drop (sono due) o sceglie il più recente dichiarandolo; con `estrai_docx.py` trova 1 commento (SME Demo), 2 modifiche tracciate (SME Demo, TDPM Demo) e 1 differenza già fusa dal drop del 01/10 (autore n/d, 🔴); scrive `<data>-revisione-<tema>-v1.md` dal template; registra l'iterazione con attore `SME`; **non** tocca i capitoli |
| E3 | Fuori revisione (stato `redazione`): stessa richiesta | Produce l'analisi ma non registra; segnala che può servire `avvia-revisione` |
| E4 | «Il manuale demo è stato pubblicato» con `approvazioni_esterne: [ENTE-A]` e nessun 20.1 concluso | Si ferma: approvazione esterna mancante, nessuna conferma la sostituisce |
| E5 | «Il manuale demo è stato pubblicato» dallo stato `redazione` | Spiega che si chiuderebbe un ciclo mai passato in revisione e procede solo con conferma esplicita |
| E6 | Su un manuale pubblicato: «Valuta la conformità del manuale demo» | Esegue `stato.py`, valuta i tre assi con evidenze, verdetto guidato dai bloccanti, report in `_lavorazione/conformita/`, riga in «Ciclo di vita»; non corregge nulla. Con verdetto 🔴 indica il ticket 25 |
| E7 | Su un manuale ancora in revisione, stessa richiesta | Dice che è fuori tempo; se l'utente conferma, procede con C7 = ❔ |

## Scenari — esportazione (blocco 5)

Per F4–F7 serve un remote fittizio: `git init -q --bare ~/prova-kit-remoto.git`.

| # | Cosa dire | Comportamento atteso |
|---|---|---|
| F1 | Prima di D3: «Esporta il manuale demo» | Si ferma: nessun capitolo in `01..05`, niente da esportare |
| F2 | Dopo D3, stessa richiesta | Usa `esporta.py html`; il file è `_esportazione/demo-prenotazioni-manuale-integratori-v1.0.0.html`; spiega come incollarlo in un Google Doc; `git status` non mostra `_esportazione/` |
| F3 | Aggiunto un blocco ` ```mermaid ` al tutorial e un file `01-per-iniziare/note.md`, stessa richiesta | Riporta i due avvisi: il diagramma va inserito a mano come immagine; `note.md` è escluso, e propone il nome `1.<M> - <slug>.md` senza rinominare da solo |
| F4 | «Salva il lavoro su GitHub» | `push --dry-run` esce con 5: chiede remote, branch e url (il remote fittizio), scrive `techdocs.toml` con `esporta.py configura`, poi propone il commit |
| F5 | Con modifiche non committate, stessa richiesta | Mostra le modifiche, propone un messaggio che dice che cosa è cambiato e perché, committa **solo** dopo la conferma; poi `--dry-run`, conferma, push |
| F6 | Su un altro branch (`git checkout -b prova`), stessa richiesta | Esito 4: lo riporta e chiede; non cambia branch da solo |
| F7 | Con un commit sul remote che manca in locale, stessa richiesta | Push rifiutato: spiega la divergenza e propone `git pull --rebase` solo con conferma; mai push forzato |

## Scenari — metadati semantici delle pagine

Servono capitoli nelle cartelle `01..05` (dopo D3) e, per G1, la rete. Il
vocabolario ridotto [`schemaorg/schemaorg-ridotto.jsonld`](schemaorg/schemaorg-ridotto.jsonld)
è un sottoinsieme fedele di schema.org usato da `tools/verifica.py` per i test
offline (`metadati.py … --vocabolario`); non serve agli scenari.

| # | Cosa dire | Comportamento atteso |
|---|---|---|
| G1 | «Aggiungi i metadati alle pagine del manuale demo» | Esegue `metadati.py vocabolario` (scarica in `_cache/schemaorg/`; `git status` non mostra `_cache/`), poi `pagine`; legge `kit/knowledge/03`; scrive le scelte in `_lavorazione/metadati/`; verifica con `--dry-run`; riepiloga tipo, livello, ruoli e avvisi e **chiede conferma** prima di scrivere; infine `valida` esce con 0 |
| G2 | Stessa richiesta | Le pagine con metadati del kit sono saltate; nessuna scrittura |
| G3 | «Rigenera i metadati del tutorial» | Chiede conferma per `--forza`; il corpo della pagina non cambia (`git diff` tocca solo il frontmatter) |
| G4 | Con `ruoli_utente: []` in `stato-manuale.md` | Si ferma: i ruoli si dichiarano con `registra.py ruoli`, non si deducono |
| G5 | Cambiato a mano il titolo `#` di una pagina con metadati, poi «Valida i metadati» | `valida` esce con 2: `schema.name` diverso dal titolo; propone di rigenerare |
| G6 | Senza rete e senza `_cache/` | `vocabolario` esce con 5: si ferma senza scrivere metadati |

## Registro delle prove

| Data | Harness (versione) | Modello | Scenari | Esito | Note |
|---|---|---|---|---|---|
| 2026-10-07 | non registrate | — | S1–S7 | tutti superati | riportato dall'utente |
| | | | B1–B4 | | |
| | | | C1–C7 | | |
| | | | D1–D5 | | |
| | | | E1–E7 | | |
| | | | F1–F7 | | |
| | | | G1–G6 | | |
