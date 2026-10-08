# Revisione stakeholder — <Nome manuale> <versione> — <data>

> Deriva da un drop `.docx` in `_sorgenti/revisioni/`. Ogni riga è una variazione
> (modifica tracciata o commento) proposta dagli stakeholder, con la sua origine
> tracciabile. Compilare **Decisione** e portare lo **Stato** a ✅ prima di
> integrare. L'integrazione nei capitoli `01..05` avviene con la procedura
> `redigi` (Fase 3), non in questo file.
>
> Legenda stato: ✅ confermato · 🟡 dedotto (da validare) · 🔴 da verificare
> Legenda tipo: ✏️ modifica tracciata (pendente, con autore) · 💬 commento ·
> 🔀 diff da baseline (suggerimento accettato / modifica diretta, autore n/d)
> Colonna «Costrutto»: se la variazione tocca una zona trasformata
> nell'esportazione (hint, step, tab, allegato, embed, mermaid, details, link,
> titolo, immagine: vedi `kit/knowledge/revisioni-docx.md`), indicala, così la
> procedura `redigi` la ri-applica al sorgente traducendola. Vuota = testo
> normale.

**Fonte:** `_sorgenti/revisioni/<file>.docx`
**Base di confronto:** `_sorgenti/revisioni/<file>.docx` (o «nessuna: primo drop della serie»)
**Estratto il:** <data>

---

## Variazioni

| # | Tipo | Autore | Variazione (estratto) | Capitolo target | Sezione / Tipo Diátaxis | Costrutto | Stato | Decisione |
|---|------|--------|-----------------------|-----------------|-------------------------|-----------|-------|-----------|
| 1 | 💬 | \<autore\> | \<estratto testuale\> | `03-riferimenti-tecnici/...` | Reference | — | 🔴 | _\<da compilare\>_ |
| 2 | ✏️ | \<autore\> | \<estratto testuale\> | `02-tutorial/...` | How-to | hint | 🔴 | _\<da compilare\>_ |
| 3 | 🔀 | n/d | \<hunk dal baseline-diff\> | `01-per-iniziare/...` | Explanation | step | 🔴 | _\<da compilare\>_ |

---

## Variazioni non collocabili / da chiarire

Variazioni che non mappano su un capitolo esistente o richiedono una decisione
di scope prima di poter essere integrate.

- [ ] \<variazione + motivo\>

---

## Blocco di tracciabilità

- **Variazioni totali:** \<n\> — di cui commenti 💬 \<n\>, modifiche tracciate ✏️ \<n\>, diff da baseline 🔀 \<n\>
- **Distribuzione stato:** ✅ \<n\> · 🟡 \<n\> · 🔴 \<n\>
- **Ogni variazione ha un autore e un estratto verificabili dal `.docx` di origine?** Sì / No (se No, elencare le righe prive di attribuzione)
