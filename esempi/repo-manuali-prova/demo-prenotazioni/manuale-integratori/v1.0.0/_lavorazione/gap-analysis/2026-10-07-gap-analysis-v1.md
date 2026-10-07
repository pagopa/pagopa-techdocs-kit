# Gap Analysis — Manuale per gli Integratori — v1 (2026-10-07)

> ⚠️ MATERIALE FITTIZIO, per provare il kit.
>
> Fase 1 del processo. Le domande sono raggruppate per sezione documentale.
> Le risposte sono nel file parallelo `2026-10-07-risposte-v1.md`, con la
> stessa numerazione.
>
> Legenda stato: ✅ confermato · 🟡 dedotto (da validare) · 🔴 da verificare

---

## Per iniziare

### 1.
**Domanda:** Le note dicono che le credenziali di collaudo «si chiedono al supporto». Qual è il canale esatto (indirizzo, portale, modulo) e quali dati deve fornire il partner?
**Fonte:** A1, «Ambienti»
**Stato:** 🔴

### 2.
**Domanda:** Il Questionario indica come primo successo «creare la prima prenotazione in collaudo e riceverne il webhook». Come registra il partner l'URL di callback in collaudo?
**Fonte:** A1, «Webhook»; Q
**Stato:** 🔴

---

## Tutorial

### 3.
**Domanda:** Come si ottiene il segreto condiviso per verificare `X-Firma`, e come si ruota?
**Fonte:** A1, «Webhook»
**Stato:** 🔴

### 4.
**Domanda:** Quale comportamento è raccomandato al partner quando riceve 409 `SLOT_NON_DISPONIBILE`: ripresentare le disponibilità aggiornate, o altro?
**Fonte:** A1, «Prenotazioni»; Q, «Punti critici»
**Stato:** 🔴

---

## Riferimenti Tecnici

### 5.
**Domanda:** Il formato del corpo degli errori (oltre al codice HTTP e al codice applicativo) non è descritto. Quali campi contiene?
**Fonte:** A1, «Errori»
**Stato:** 🔴

### 6.
**Domanda:** Il limite di 10 richieste al secondo vale per tutte le API o solo per alcune? Il 429 indica quando riprovare?
**Fonte:** A1, «Errori»
**Stato:** 🔴

---

## Riferimenti Normativi

### 7.
**Domanda:** Quali articoli del Codice dell'Amministrazione Digitale e quale normativa sulla protezione dei dati vanno citati? Qual è il tempo di conservazione del codice fiscale?
**Fonte:** Q; A1, «Note sparse»
**Stato:** 🔴

---

## Casi d'uso

### 8.
**Domanda:** Quali sono gli scenari di collaudo da eseguire per accedere alla produzione?
**Fonte:** A1, «Note sparse»
**Stato:** 🔴

---

## Materiali aggiuntivi richiesti
- [ ] Elenco degli scenari di collaudo
- [ ] Esempio completo di chiamata webhook con firma
