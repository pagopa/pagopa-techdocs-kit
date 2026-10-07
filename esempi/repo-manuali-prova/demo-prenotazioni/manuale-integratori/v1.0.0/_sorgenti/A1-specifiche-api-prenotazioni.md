# Demo Prenotazioni — note tecniche per gli integratori (bozza)

> ⚠️ MATERIALE FITTIZIO. Prodotto, API, valori ed esempi sono inventati per
> provare il kit: non descrivono alcun servizio reale.

Demo Prenotazioni permette ai sistemi dei partner di prenotare un appuntamento
presso gli sportelli di un ente aderente per conto di un cittadino. Il partner
interroga le disponibilità, crea la prenotazione e riceve gli aggiornamenti di
stato via webhook.

## Ambienti

- Collaudo: `https://collaudo.demo-prenotazioni.example/api/v1`
- Produzione: `https://api.demo-prenotazioni.example/api/v1`

Le credenziali di collaudo si chiedono al supporto; per la produzione serve il
collaudo superato (vedi sotto, in fondo).

## Autenticazione

Ogni chiamata porta l'header `X-Api-Key` con la chiave del partner. Le chiavi
di collaudo e di produzione sono diverse. Una chiave non valida restituisce 401.

## Sportelli e disponibilità

`GET /sportelli?comune={codiceIstat}` restituisce gli sportelli attivi di un
comune: `idSportello`, `nome`, `indirizzo`, `servizi` (lista di codici
servizio, es. `CIE`, `ANAGRAFE`).

`GET /sportelli/{idSportello}/disponibilita?servizio={codice}&dal={data}&al={data}`
restituisce gli slot liberi: `idSlot`, `inizio`, `fine` (ISO 8601, ora
italiana). L'intervallo massimo interrogabile è di 30 giorni.

## Prenotazioni

`POST /prenotazioni` con corpo:

```json
{
  "idSlot": "SL-000123",
  "servizio": "CIE",
  "cittadino": { "codiceFiscale": "...", "email": "..." }
}
```

Risposta 201 con `idPrenotazione` e `stato: CONFERMATA`. Se lo slot è stato
preso nel frattempo: 409.

`GET /prenotazioni/{idPrenotazione}` restituisce la prenotazione con il suo
stato.

`DELETE /prenotazioni/{idPrenotazione}` annulla: lo stato passa ad
`ANNULLATA`. Non si può annullare a meno di 24 ore dall'appuntamento (risposta
422).

Stati: `CONFERMATA`, `ANNULLATA`, `SCADUTA` (il cittadino non si è
presentato), `EROGATA`.

## Webhook

Il partner registra un URL di callback in fase di adesione. Ad ogni cambio di
stato la piattaforma invia `POST` con `idPrenotazione`, `statoPrecedente`,
`statoNuovo`, `timestamp`. Firma nell'header `X-Firma` (HMAC-SHA256 del corpo
con un segreto condiviso). Tentativi: fino a 5, con attesa crescente.

## Errori

| HTTP | Codice | Quando |
| --- | --- | --- |
| 400 | `RICHIESTA_NON_VALIDA` | Corpo o parametri non validi |
| 401 | `CHIAVE_NON_VALIDA` | Header `X-Api-Key` assente o errato |
| 404 | `RISORSA_NON_TROVATA` | Sportello, slot o prenotazione inesistente |
| 409 | `SLOT_NON_DISPONIBILE` | Slot già occupato |
| 422 | `ANNULLAMENTO_NON_CONSENTITO` | Annullamento entro 24 ore |
| 429 | `TROPPE_RICHIESTE` | Superato il limite di chiamate |

Limite: 10 richieste al secondo per chiave.

## Note sparse

- Il collaudo prevede un set di scenari da eseguire (TODO: elenco).
- Dati personali: il codice fiscale serve solo a identificare il cittadino
  allo sportello. Conservazione: da definire.
