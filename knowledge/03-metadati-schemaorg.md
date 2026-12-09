# Metadati semantici delle pagine (schema.org)

> Regole per arricchire le pagine pubblicabili di un manuale (cartelle `01..05`)
> con un frontmatter di **metadati strutturati**: una classificazione TechDocs e
> un blocco JSON-LD con il vocabolario [schema.org](https://schema.org). Servono
> a motori di ricerca e motori generativi (SEO tecnica e Generative Engine
> Optimization) per capire che cosa è la pagina, a chi si rivolge e di quale
> manuale fa parte.
>
> La procedura `aggiungi-metadati` applica queste regole; i campi, le sezioni e
> i valori fissi sono dati in `dati/metadati.toml`; il tool
> `tools/metadati.py` scarica il vocabolario, valida e scrive.

## §1. Chi decide che cosa

Il frontmatter si divide in due parti, con un solo responsabile ciascuna:

| Parte | Chi la scrive | Campi |
| --- | --- | --- |
| **Scelte** (richiedono di leggere la pagina) | la procedura, che le passa al tool in un file JSON | `tipo_diataxis` (solo dove la sezione ne ammette più d'uno), `livello`, `ruoli_utente`, `tecnologie`, `parole_chiave`, `argomenti_correlati`, e nel blocco `schema`: `@type`, `description` e le proprietà specifiche del tipo |
| **Valori fissi o derivati** (un solo risultato corretto) | il tool | `metadati` (profilo), `sezione` (dalla cartella), `prodotto` (dall'identità in `stato-manuale.md`), e nel blocco `schema`: `@context`, `name` e `headline` (dal titolo `#` della pagina), `inLanguage`, `keywords` (da `parole_chiave`), `audience` (da `ruoli_utente`), `proficiencyLevel` (da `livello`), `author`, `publisher`, `isPartOf`, `version`, `dateModified` (data di sistema) |

Il frontmatter **non si scrive a mano**: si scrive solo con
`kit/tools/metadati.py scrivi`, che rifiuta metadati non validi. Le chiavi di un
frontmatter preesistente che il kit non gestisce restano dove sono.

Non ci sono un campo di stato della pagina né una data di pubblicazione: lo
stato è quello del manuale (`stato-manuale.md`), e un'informazione vive in un
solo posto.

## §2. Classificazione TechDocs

- **`sezione`** — la sezione del manuale in cui sta la pagina: la determina la
  cartella.
- **`tipo_diataxis`** — il tipo Diátaxis della pagina
  (`02-framework-techdocs.md`, §7). È fisso per ogni sezione tranne
  **Per iniziare**, dove si sceglie fra `explanation` (la Panoramica) e `how-to`
  (i primi passi). Nel dubbio, la bussola di `02-framework-techdocs.md`, §2.
- **`livello`** — la competenza che la pagina **presuppone** nel lettore, non
  la difficoltà dell'argomento:
  - `principiante`: nessuna conoscenza del prodotto (Panoramica, primi passi);
  - `intermedio`: conosce il prodotto e ne usa le funzioni comuni (la maggior
    parte dei Tutorial e dei Casi d'uso);
  - `avanzato`: integrazioni complesse, configurazioni non comuni, casi limite.

  I Riferimenti si classificano per la competenza richiesta a usarli, di
  solito `intermedio` o `avanzato`.

## §3. Ruoli, tecnologie, parole chiave, argomenti correlati

- **`ruoli_utente`** — i destinatari della pagina, scelti **solo** fra i
  `ruoli_utente` dichiarati in `stato-manuale.md`, scritti come lì: mai
  inventati, mai dedotti dal prodotto. Se nel testo sono rilevanti più ruoli,
  includili tutti. Se nessun ruolo dichiarato è chiaramente destinatario della
  pagina, la lista resta vuota e lo segnali: può essere un segnale che il
  pubblico del manuale va rivisto (`registra.py ruoli`), non un motivo per
  forzare un ruolo.
- **`tecnologie`** — protocolli, formati, standard e linguaggi **citati nella
  pagina** (es. `REST`, `OAuth 2.0`, `JSON`, `mTLS`). Niente che il testo non
  nomini.
- **`parole_chiave`** — da 3 a 8 termini con cui un lettore cercherebbe la
  pagina, in italiano, con la terminologia del manuale (casing e nomi di
  prodotto come in `01-manuale-editoriale.md`). Diventano anche le `keywords`
  di schema.org.
- **`argomenti_correlati`** — altre pagine **dello stesso manuale** collegate
  logicamente: quelle che la pagina linka e, per Tutorial e Casi d'uso, i
  Riferimenti Tecnici da cui dipendono. Percorsi relativi alla cartella del
  manuale (`03-riferimenti-tecnici/3.1 - api-prenotazioni.md`); il tool
  verifica che esistano.

## §4. Il blocco `schema` (JSON-LD)

### §4.1 Il tipo

Una pagina di manuale è un'**opera** (`CreativeWork` o un suo discendente):
servizi, API e prodotti di cui parla sono il suo oggetto, non il suo tipo, e si
descrivono in `about` o `mainEntity` (es. `{"@type": "WebAPI", "name": …}`).
Scegli il tipo **più specifico che il contenuto giustifica**, partendo dai tipi
consigliati per la sezione (`dati/metadati.toml`):

| Sezione | Tipo Diátaxis | Tipi consigliati, in ordine | Quando |
| --- | --- | --- | --- |
| Per iniziare | explanation / how-to | `TechArticle`, `HowTo` | Panoramica → `TechArticle`; primi passi in sequenza → `HowTo` |
| Tutorial | how-to | `HowTo`, `TechArticle` | `HowTo` se la pagina ha passaggi numerati (è la regola: 01, §9.1) |
| Casi d'uso | tutorial | `HowTo`, `LearningResource`, `TechArticle` | `HowTo` con un `step` per fase; `LearningResource` se il percorso è soprattutto formativo |
| Riferimenti Tecnici | reference | `APIReference`, `TechArticle`, `DefinedTermSet` | `APIReference` per un'API; `DefinedTermSet` per il glossario; `TechArticle` per modelli dati, errori, configurazioni |
| Riferimenti Normativi | reference | `TechArticle` | con `citation` per le fonti normative citate |

Un tipo fuori da questa tabella è ammesso se il contenuto lo richiede davvero:
il tool lo segnala con un avviso, e la scelta va motivata all'utente. Per
trovarlo usa `metadati.py cerca`; prima di sceglierlo, `metadati.py descrivi`
per vederne antenati e sottotipi.

### §4.2 Le proprietà

- Usa **solo proprietà applicabili al tipo** scelto, ereditate comprese, come
  le elenca `metadati.py descrivi --tipo <tipo>`: il tool rifiuta le proprietà
  inesistenti, quelle di un altro dominio e quelle superate (`supersededBy`), e
  segnala quelle ancora in `pending.schema.org`.
- `description` è obbligatoria: 1-2 frasi, in italiano, su **che cosa la pagina
  permette di fare o di sapere**, coerenti con l'abstract dell'indice. Non è il
  primo paragrafo copiato.
- Ogni oggetto annidato ha il suo `@type` (es. `HowToStep`, `WebAPI`,
  `DefinedTerm`).
- Si compila solo ciò che **è nella pagina**: niente invenzioni (contratto,
  regola 2). Valori come `totalTime`, `dependencies`, `programmingModel` si
  mettono solo se il testo li dichiara. Nessun claim `[Da verificare]` della
  pagina diventa un metadato.

Proprietà tipiche, per tipo:

| Tipo | Proprietà da valutare |
| --- | --- |
| `HowTo` | `step` (un `HowToStep` per passaggio numerato, con `position` e `text`, e `name` se il passaggio ha un titolo), `tool` / `supply` (prerequisiti come `HowToTool` / `HowToSupply`), `totalTime` (solo se dichiarato), `about` |
| `TechArticle` | `about`, `dependencies` (prerequisiti tecnici dichiarati), `mentions`, `citation` (fonti normative) |
| `APIReference` | come `TechArticle`, più `programmingModel`, `targetPlatform`, `assemblyVersion` (versione dell'API, se dichiarata), `about` con l'API come `WebAPI` |
| `DefinedTermSet` | `hasDefinedTerm` (un `DefinedTerm` per voce, con `name` e `description`) |
| `LearningResource` | `teaches`, `learningResourceType`, `educationalLevel` |

### §4.3 Il vocabolario

Il vocabolario è sempre **l'ultima versione di schema.org**, all'URL di
`dati/metadati.toml`: la procedura lo aggiorna all'inizio di ogni esecuzione
(`metadati.py vocabolario`), e il tool lo tiene nella cache locale
`_cache/schemaorg/` del repository dei manuali, fuori da git. Se schema.org non
è raggiungibile si lavora sulla cache, segnalandolo; senza cache non si scrive
nulla.

## §5. Quando i metadati vanno rigenerati

I metadati descrivono la pagina com'è: se il contenuto cambia, vanno rivisti.
`metadati.py valida` segnala come errore il caso meccanico (titolo cambiato,
ruoli non più dichiarati, pagine correlate sparite); gli altri (passaggi
aggiunti, nuovo argomento) li valuta chi modifica la pagina, rigenerandoli con
la procedura `aggiungi-metadati`.

Nella copia HTML per la revisione (`revisioni-docx.md`) il frontmatter non
compare: i metadati esistono solo nel sorgente.
