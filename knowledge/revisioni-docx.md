# Revisioni su documento: dal `.docx` al sorgente Markdown

> Come si legge una revisione stakeholder consegnata come `.docx` e come la si
> riporta sui capitoli Markdown. Serve alla procedura `revisione`, che ne fa
> l'analisi, e alla procedura `redigi`, che integra le variazioni approvate.

## Da dove viene il documento revisionato

I revisori non lavorano sul Markdown: lavorano su una **proiezione** del
manuale: il file HTML prodotto da `kit/tools/esporta.py html` (procedura
`esporta`), copiato e incollato in un documento condiviso, da cui esce il
`.docx` con commenti e modifiche tracciate.

La proiezione è **lossy**: alcuni costrutti del sorgente cambiano forma, altri
spariscono. Una variazione che cade su uno di questi costrutti va **tradotta**
quando la si integra, mai reincollata nella forma del documento. Alcune
informazioni — l'indirizzo dei link, i confini degli step — **non esistono nel
documento**: si recuperano solo dal sorgente.

Fonte di verità delle trasformazioni: il codice di `kit/tools/esporta.py`. Se
cambia lì, questa tabella va aggiornata.

## Costrutti trasformati (reverse-mapping)

| Costrutto sorgente | Nel documento diventa | Recepibile | Regola di ri-applicazione al Markdown |
|---|---|---|---|
| `{% hint %}…{% endhint %}` | tabella 1×1 (bordo 0,5px) | modifiche e commenti | modifica **il corpo dell'hint**; non inserire una tabella Markdown |
| `{% stepper %}` / `{% step %}` | tag rimossi, contenuto appiattito | solo contenuto | reinserisci la modifica **dentro lo step giusto**, con i confini presi dal sorgente |
| `{% tabs %}` / `{% tab title="X" %}` | tag rimossi; il titolo della tab resta come etichetta in grassetto | modifiche al contenuto | riporta la modifica **nella tab con quel titolo**; i confini delle tab si prendono dal sorgente |
| `{% file src="…" %}` | riga «**Allegato:** `nome-file`» | solo commenti | il file allegato non è nel documento: un commento sull'allegato si traduce in una modifica al riferimento o al file in `.gitbook/assets/` |
| `{% embed url="U" %}` | link a `U` | modifiche all'indirizzo | riporta l'indirizzo nell'attributo `url` del tag |
| altri tag `{% … %}` | rimossi | — | il tag esiste solo nel sorgente: non ricostruirlo dal documento |
| blocco ` ```mermaid ` | avviso «⚠️ Diagramma (mermaid)» seguito dal codice; l'immagine la inserisce a mano chi crea il documento | solo commenti | traduci il commento in una **modifica al codice mermaid**; nessun incolla, né dell'immagine né dell'avviso |
| `<details>` / `<summary>X</summary>` | «**X**» in grassetto, contenuto sempre visibile | modifiche al contenuto | riporta la modifica **dentro il blocco `<details>`**; un'etichetta in grassetto seguita da contenuto può essere un ex-`<details>` |
| link relativo `[testo](percorso)` | testo stilizzato come un link, indirizzo perso | modifiche al testo | conserva l'indirizzo **dal sorgente**, aggiorna solo il testo |
| link esterno `[testo](https://…)` | link | modifiche | riporta testo e indirizzo |
| frontmatter `---…---` del capitolo | rimosso | — | esiste solo nel sorgente |
| titolo `# Titolo` | `N.M Titolo` (prefisso dal nome del file), un livello sotto il titolo di sezione «N. Sezione» | modifiche | **togli il prefisso `N.M`** prima di riportare il titolo |
| titoli interni `##`, `###`, … | un livello più in basso | modifiche | il livello nel sorgente è quello del documento **meno uno**; il titolo «N. Sezione» non esiste nel sorgente |
| immagine `../.gitbook/assets/…` | immagine incorporata; se il file manca, «[Immagine assente: nome]» | solo commenti | riferisci il commento all'**immagine nel sorgente** |

I blocchi di codice passano invariati: un `{% %}` dentro un esempio di codice è
codice, non sintassi da tradurre.

## Punti ciechi

Da segnalare sempre nell'analisi di una revisione:

- **mermaid, immagini e allegati** sono un canale *solo commento*: nessun
  confronto testuale è possibile;
- **struttura degli step e delle tab, indirizzi dei link** esistono *solo nel
  sorgente*;
- una **tabella 1×1** può essere un ex-hint **oppure** una tabella vera inserita
  dal revisore: se il caso è ambiguo, la variazione resta 🔴 e si chiede.

## Attribuzione

Nel `.docx` le modifiche tracciate e i commenti portano autore e data. Le
modifiche **già accettate** nel documento, e quelle fatte senza revisioni
tracciate, non lasciano traccia: si ricostruiscono solo per confronto con il
drop precedente della stessa serie, e la loro attribuzione è persa (`n/d`).
Per questo nascono sempre 🔴 [Da verificare].

## Convenzione dei drop

I `.docx` di revisione si depositano in `_sorgenti/revisioni/` con il nome
`<data>-<serie>.docx`, dove `<serie>` identifica lo stesso documento nel tempo
(`2026-07-24-revisione-sme.docx`, poi `2026-08-10-revisione-sme.docx`). I drop
della stessa serie sono istantanee successive dello stesso documento: il
precedente fa da base per il confronto.
