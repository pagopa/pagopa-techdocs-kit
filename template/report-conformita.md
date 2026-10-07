# Report di conformità — <MANUALE> <VERSIONE> (<PRODOTTO>)

- **Prodotto:** <nome in chiaro>
- **Manuale:** <titolo in chiaro>
- **Versione:** <es. v1.0.0>
- **Path:** `<prodotto>/<manuale>/<versione>/`
- **Data valutazione:** <AAAA-MM-GG>
- **Processo e griglia:** versione <processo dichiarato in `stato-manuale.md`> (`kit/knowledge/processo/griglia-conformita.md`)
- **Fase:** F4.5 — attestazione post-pubblicazione
- **Verdetto:** <✅ Conforme | 🟡 Conforme con rilievi | 🔴 Non conforme>

## Sintesi esecutiva

<2-3 frasi che spiegano il verdetto e il rischio principale.>

| Asse | Livello | Note sintetiche |
| --- | --- | --- |
| A — Framework TechDocs | <Solido/Adeguato/A rischio/Non conforme> | <…> |
| B — Editoriale e veridicità | <…> | <…> |
| C — Processo HITL | <…> | <…> |

## Difetti da sanare (remediation tracciata)

<Elenco dei 🔴/❔ su criteri 🚧. Se nessuno: «Nessun difetto bloccante rilevato.»
Il manuale resta online: la remediation è dovuta e tracciata, non è una revoca.>

- **[<ID>]** <descrizione> → **Azione:** <cosa fare> · **Responsabile:** <attore RACI> · **Ticket:** <chiave JIRA della remediation>

## Dettaglio — Asse A · Framework TechDocs

| ID | Criterio | Stato | Sev. | Evidenza / Nota |
| --- | --- | :---: | :---: | --- |
| A1 | Copertura e collocazione 5 sezioni | | ⚠️ | |
| A2 | Purezza dei tipi (no mescolanza) | | 🚧 | |
| A3 | Mappatura sezione ↔ tipo Diátaxis | | ⚠️ | |
| A4 | Naming dei titoli | | ⚠️ | |
| A5 | Aderenza ai template di unità | | ⚠️ | |
| A6 | Progressive disclosure e link | | ⚠️ | |
| A7 | Regole per tipo | | 💡 | |
| A8 | Formattazione markdown | | 💡 | |

## Dettaglio — Asse B · Editoriale e veridicità

| ID | Criterio | Stato | Sev. | Evidenza / Nota |
| --- | --- | :---: | :---: | --- |
| B1 | Forma allocutiva impersonale | | ⚠️ | |
| B2 | Stile (presente, attivo, conciso) | | 💡 | |
| B3 | Acronimi e glossario | | 💡 | |
| B4 | Tracciabilità dei claim | | 🚧 | |
| B5 | Nessun [Da verificare] pubblicato come fatto | | 🚧 | |
| B6 | Niente invenzioni | | 🚧 | |

## Dettaglio — Asse C · Processo HITL

| ID | Criterio | Stato | Sev. | Evidenza / Nota |
| --- | --- | :---: | :---: | --- |
| C1 | Fase 0 — Materiali certificati | | ⚠️ | |
| C2 | Fase 1 — Gap analysis eseguita | | ⚠️ | |
| C3 | Fase 2 — Indice proposto e parere raccolto | | ⚠️ | |
| C4 | Fase 3 — Redazione tracciabile | | 🚧 | |
| C5 | Rispetto dei gate | | ⚠️ | |
| C6 | Validazione tecnica SME | | ⚠️ | |
| C7 | Chiusura ciclo / pubblicazione in prod (F4) | | 🚧 | |
| C8 | Coerenza con matrice RACI | | 💡 | |
| C9 | Ciclo di vita tracciato (stato-manuale.md) | | 🚧 | |
| C10 | Fase 3.7 — Approvazioni esterne (se previste; ⚪ se nessuna dichiarata) | | 🚧 | |

## Raccomandazioni (non bloccanti)

- <miglioramento su criterio 💡/⚠️>

---

**Tracciabilità (della valutazione)**
- Confermato: <criteri verificati con evidenza diretta — file/sezione>
- Dedotto: <valutazioni inferite e motivazione>
- Da verificare: <criteri non verificabili senza input umano — es. C7 approvazione PM>
- Livello di confidenza complessivo: <alto | medio | basso + motivo>
