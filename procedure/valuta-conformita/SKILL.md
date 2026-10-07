---
name: valuta-conformita
description: Fase 4.5 del processo dei manuali tecnici PagoPA — valuta un manuale pubblicato contro la griglia di conformità (framework TechDocs, editoriale e veridicità, processo HITL) e produce un report con verdetto ed evidenze. Constata, non autorizza, e non corregge il manuale. Usare dopo pubblicato-in-prod, su richiesta esplicita.
---

# Valuta conformità — Fase 4.5

Applica la griglia `kit/knowledge/processo/griglia-conformita.md` al manuale
**pubblicato** e scrive un report in `_lavorazione/conformita/`. È
un'attestazione a posteriori: **constata, non autorizza**, e chiude il ciclo.
Non modifica i capitoli né i sorgenti.

Dove la harness lo permette, conviene eseguirla in un contesto separato da
quello che ha scritto il manuale (un agente o una sessione nuova): la
valutazione guadagna indipendenza.

## Input

- **Il manuale**, nella forma `<prodotto>/<manuale>/<versione>`: indicato
  dall'utente o già stabilito nella conversazione. Se non è chiaro, elenca i
  candidati e chiedi quale.

## Precondizioni

1. **Richiesta esplicita.** Se la procedura si è attivata da sola, chiedi
   conferma.
2. **Manuale pubblicato** (`stato: pubblicato-in-prod`). Se è ancora
   `in-revisione` o `redazione`, l'attestazione girerebbe **fuori tempo**: dillo.
   Se l'utente conferma, procedi, dichiaralo nel report e tratta C7 come ❔.

## Prima di valutare

- Leggi la griglia per intero (criteri, severità, scale di stato, calcolo del
  verdetto) e la **versione di processo** dichiarata dal manuale
  (`processo` in `stato-manuale.md`): la griglia è quella di quella versione.
- Tieni a portata `kit/knowledge/01-manuale-editoriale.md` e
  `kit/knowledge/02-framework-techdocs.md`, fonti di verità dei criteri.
- Raccogli lo stato dei ticket come evidenza per l'asse C:

  ```
  python3 kit/tools/stato.py --manuale <…>
  ```

## Cosa fare

1. **Mappa il manuale**: identità dal frontmatter di `stato-manuale.md` (deve
   coincidere con il percorso: un disallineamento è un difetto C9); capitoli in
   `01..05` e `00-indice.md` (assi A e B); `_sorgenti/` (con `revisioni/`) e
   `_lavorazione/` (asse C).
2. **Valuta ogni criterio** dei tre assi, con stato (✅ 🟡 🔴 ⚪ ❔) ed
   **evidenza** citabile (file e sezione) o l'esempio di non conformità:
   - **A2, A4, A5** — applica la bussola di 02 §2 e i template di 01 §9 a
     campione, con almeno un'unità per ogni tipo presente;
   - **B4–B6** — cerca `[Da verificare]` nei capitoli; confronta endpoint,
     codici e parametri con `_sorgenti/` e le decisioni SME. Un elemento tecnico
     non rintracciabile è 🔴 bloccante;
   - **asse C** — incrocia frontmatter, «Ciclo di vita» e «Registro iterazioni»
     con gli artefatti reali e con l'esito del tool `stato`. C10: senza enti
     dichiarati vale ⚪, non è una lacuna;
   - **nuova versione** (`evoluzione_da` valorizzato): i capitoli non toccati in
     questo ciclo sono ereditati per scelta, non lacune. Gli assi A e B valutano
     il manuale pubblicato per intero; per l'asse C verifica che la decisione di
     non aggiornarli sia registrata.
   - Ciò che non è verificabile senza input umano (es. il «visto si stampi» non
     annotato) è **❔**, non ✅. Nel dubbio fra due stati, il più severo, motivato.
3. **Calcola il verdetto** con il §5 della griglia: livello di ogni asse e
   verdetto **guidato dai bloccanti** (un solo 🔴 o ❔ su un criterio 🚧 → 🔴 Non
   conforme).
4. **Scrivi il report** da `kit/template/report-conformita.md`: intestazione,
   sintesi, difetti da sanare con attore RACI responsabile, dettaglio dei tre
   assi, raccomandazioni, blocco di tracciabilità riferito alla valutazione
   stessa. Salva in `_lavorazione/conformita/<data>-report-conformita.md`, con la
   data di sistema (`python3 kit/tools/oggi.py`).
5. **Richiama il report nel «Ciclo di vita»:**

   ```
   python3 kit/tools/registra.py ciclo --manuale <…> \
       --evento "Attestazione di conformità: <verdetto>" \
       --nota "_lavorazione/conformita/<file>"
   ```

## Al termine

Riporta il **verdetto**, i difetti da sanare in sintesi e il percorso del
report. Con verdetto 🔴 il ciclo resta aperto: serve una **remediation
tracciata** (ticket 25, `kit/tools/ticket.py prossimo --includi 25`), con le
azioni e l'attore responsabile di ciascuna — SME per l'accuratezza tecnica,
HTV e AI per le correzioni editoriali, TDPM per gli standard di piattaforma. Il
manuale resta online. **Non correggere il manuale**: attendi istruzioni.
