---
name: nuovo-manuale
description: Crea un nuovo manuale tecnico PagoPA (prima versione) dal template del kit — cartelle prodotto/manuale/versione, file di stato con l'identità (prodotto, manuale, versione, epica, ruoli degli utenti) ed elenco dei ticket JIRA del ciclo HITL. Usare quando l'utente chiede di creare o avviare un manuale che non esiste ancora nel repository; per una versione successiva di un manuale esistente si usa nuova-versione.
---

# Nuovo manuale

Crea `<prodotto>/<manuale>/<versione>/` dal template, inizializza
`_lavorazione/stato-manuale.md` (con l'identità del manuale, ruoli degli utenti
compresi) e genera `_lavorazione/ticket-jira.md`. Il
lavoro meccanico lo fa `kit/tools/crea.py`: questa procedura raccoglie gli
input, li fa confermare e interpreta l'esito.

## Input

Cinque dati **obbligatori e senza default**, dichiarati dall'utente:

| Dato | Esempio | Note |
| --- | --- | --- |
| Prodotto | `Prodotto A` | Nome in chiaro: diventa la cartella di primo livello e il titolo dell'epica |
| Manuale | `Manuale per gli Integratori` | Titolo in chiaro: diventa la cartella del manuale e le quadre dei ticket |
| Versione | `v1`, `v1.0.0` | Dichiarata, **mai dedotta**: non assumere `v1`, non incrementare l'ultima trovata |
| Epica | `ABC-812` | **Chiave** JIRA dell'epica del prodotto, già esistente sulla board |
| Ruoli utente | `PSP`, `Ente creditore` | Uno o più ruoli dei **lettori** del manuale: vanno nel frontmatter `ruoli_utente` |

Facoltativi: titolo dell'epica (se diverso da `Documentazione Tecnica
<Prodotto>`), slug del manuale (se quello derivato dal titolo non convince),
versione precedente **non presente nel repository** (manuale vissuto solo sul
portale), per non perdere la catena delle versioni.

Se manca un dato obbligatorio, elenca quali mancano e chiedili. Non dedurli.

## Regole sull'epica

- **È dichiarata, preesistente e mai creata qui.** Individuarla o crearla è un
  DoD del kick-off (ticket #01): se l'utente non ha la chiave, il kick-off non
  è chiuso. Dillo e fermati.
- Deve avere la **forma di una chiave JIRA** (`ABC-812`). Se l'utente fornisce un
  titolo invece della chiave, non indovinare: chiedi la chiave.
- Non ricavarla dal nome del prodotto e non prenderla per buona perché nel
  repository ce n'è una sola plausibile.
- **L'epica è del prodotto**: se un altro manuale dello stesso prodotto ne
  dichiara una, quella è la candidata giusta — proponila e falla confermare.
  L'anteprima del tool la mostra.
- La procedura non può verificare che la chiave esista su JIRA: per questo la
  mostra all'utente, che deve riconoscerla.

## Regole sui ruoli utente

I ruoli dicono **a chi si rivolge il manuale**: sono la lente con cui si
valutano i gap, si costruisce l'indice e si scrivono i capitoli. Esempi di
ruoli nell'ecosistema PagoPA: PSP (prestatori di servizi di pagamento),
Service provider del creditore, Service provider del debitore, Erogatore,
Fruitore, Ente creditore, Partner Tecnologico.

- **Sono dichiarati, mai dedotti.** Non ricavarli dal nome del prodotto o del
  manuale («Manuale per gli Integratori» non dice quali integratori), né dai
  sorgenti. Se l'utente non li indica, chiedili mostrando gli esempi sopra come
  suggerimento, non come default.
- **Almeno uno.** Un manuale senza ruoli non si crea.
- **Nomi in chiaro, come li usa il prodotto.** Riportali come li dichiara
  l'utente (`Ente creditore`, non `EC` se l'utente non usa la sigla). Se due
  nomi sembrano lo stesso ruolo (`PSP` e `Prestatore di servizi di
  pagamento`), chiedi quale tenere invece di scegliere.
- **Sono del manuale, non del prodotto.** Manuali diversi dello stesso
  prodotto possono avere ruoli diversi: quelli di un altro manuale si possono
  proporre come spunto, non copiare senza conferma.
- **Non sono i ruoli del processo HITL** (Product PM, TDPM, SME, HTV): quelli
  si nominano nel kick-off e non vanno qui.

## Cosa fare

1. **Anteprima.** Dalla radice del repository dei manuali:

   ```
   python3 kit/tools/crea.py manuale --prodotto "<prodotto>" --manuale "<manuale>" \
       --versione <versione> --epica <CHIAVE> \
       --ruolo "<ruolo 1>" --ruolo "<ruolo 2>" --dry-run
   ```

   Un `--ruolo` per ciascun ruolo dichiarato.

   Aggiungi `--epica-titolo`, `--slug` o `--evoluzione-da` se dichiarati.

2. **Mostra all'utente l'identità risolta** e chiedi conferma prima di creare:
   percorso, prodotto, manuale, versione (normalizzata in semver completo:
   `v1` → `v1.0.0` è forma, non deduzione), slug, ruoli utente, prefisso dei
   ticket, epica nella forma `<chiave> - <titolo>`. Riporta ogni **avviso** del tool — in
   particolare un'epica diversa da quella degli altri manuali dello stesso
   prodotto.

3. **Crea**, con lo stesso comando senza `--dry-run`.

4. **Interpreta l'esito:**
   - `0` → creato: riporta l'albero delle cartelle;
   - `1` → errore: riportalo così com'è. Se la cartella esiste già, non forzare:
     ricorda che la versione la dichiara l'umano. Se la versione precedente
     dichiarata è nel repository, serve la procedura `nuova-versione`.

## Al termine

Riepiloga l'identità (ruoli utente compresi) e indica i prossimi passi:

1. Su JIRA i ticket si agganciano all'epica indicata, senza crearne una
   seconda. La procedura `aggiorna-ticket` li crea uno alla volta; i primi sono
   1–3 (kick-off, fornitura materiali, Questionario di Contesto).
2. Nel kick-off si dichiarano gli **stakeholder esterni**, in
   `approvazioni_esterne` di `stato-manuale.md`: la lista nasce vuota e non si
   deduce dal prodotto né dal dominio.
3. I ruoli utente dichiarati qui sono il **punto di partenza** del pubblico:
   il Questionario di Contesto (ticket #03) può confermarli o cambiarli. Se
   cambiano, si aggiornano con `kit/tools/registra.py ruoli`, che ne lascia
   traccia in «Ciclo di vita»: non si modifica il frontmatter a mano.
4. I documenti grezzi vanno in `<percorso>/_sorgenti/`; poi si avvia la Fase 1
   (procedura `gap-analysis`).
