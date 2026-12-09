---
prodotto: {{prodotto}}
manuale: {{manuale}}
versione: {{versione}}
slug: {{slug}}
ruoli_utente: {{ruoli_utente}}
processo: "{{processo}}"
evoluzione_da: {{evoluzione_da}}
stato: redazione
avvio_revisione: null
pubblicazione_prod: null
approvazioni_esterne: []
---

# Stato di lavorazione — {{manuale}} {{versione}} ({{prodotto}})

> **File di stato del ciclo di vita del manuale.** Rende tracciabile il processo
> HITL di redazione e revisione iterativa. È la fonte di verità dei flag di ciclo
> di vita e dell'**identità del manuale** (prodotto / manuale / versione).
>
> L'identità sta nel frontmatter, non nel percorso: `prodotto` e `manuale` sono i
> nomi in chiaro usati nei ticket JIRA, `slug` è il nome della cartella del
> manuale. La `versione` è **dichiarata**, mai dedotta: si aggiorna solo con un
> nuovo ciclo di lavorazione.
>
> `ruoli_utente`: i **ruoli degli utenti** a cui il manuale si rivolge (es.
> `PSP`, `Ente creditore`, `Partner Tecnologico`, `Erogatore`, `Fruitore`). Fa
> parte dell'identità: si **dichiara** alla nascita del manuale insieme a
> prodotto, manuale, versione ed epica, **mai si deduce** dal prodotto o dai
> sorgenti, e vincola il pubblico di tutte le fasi (gap analysis, indice,
> redazione). Il **Questionario di Contesto** (ticket #03) può confermarla o
> cambiarla: il cambio si registra con `kit/tools/registra.py ruoli`, solo in
> `stato: redazione`, e se esiste già una gap analysis va confermato perché la
> rende da rivedere. Una nuova versione la eredita, salvo ridichiararla
> (`nuova-versione` traccia il cambio in «Ciclo di vita»). Sono i ruoli dei
> **lettori**, non quelli del processo HITL (Product PM, TDPM, SME, HTV).
>
> `processo`: la versione del processo HITL che questo ciclo segue
> (`kit/dati/processo/<versione>.toml`). Si scrive alla nascita del manuale e non
> cambia a metà ciclo: un aggiornamento del kit non cambia i gate di un manuale
> in corso.
>
> `evoluzione_da`: la versione da cui questa **evolve** (`v1.0.0`), o `null` se è
> la prima. La valorizza la procedura `nuova-versione` e non si tocca a mano. Sola
> versione, non un percorso: una nuova versione è sempre una cartella sorella
> dentro lo stesso manuale. Serve a due cose: rende **navigabile la catena delle
> versioni** (`v1.2.0` → `v1.1.0` → `v1.0.0` → `null`), che delimita il
> changelog — il cui contenuto viene dal **Registro iterazioni**, sotto; e
> permette al tool `stato` di marcare `➖ ereditato` i ticket il cui artefatto
> viene dalla versione precedente, invece di darli per verificati.
>
> Chi lo aggiorna:
> - `nuovo-manuale` → crea il file con l'identità (ruoli utente compresi) e
>   `evoluzione_da: null`.
> - `nuova-versione` → crea il file della nuova versione valorizzando
>   `evoluzione_da`, e appende una riga di «Ciclo di vita» **anche** allo
>   `stato-manuale.md` della versione precedente (solo quella riga: stato e
>   frontmatter della precedente non cambiano).
> - Questionario di Contesto con ruoli diversi → `registra.py ruoli` aggiorna
>   `ruoli_utente` e appende una riga a «Ciclo di vita».
> - `avvia-revisione` → `stato: in-revisione` + `avvio_revisione`.
> - `pubblicato-in-prod` → `stato: pubblicato-in-prod` + `pubblicazione_prod`.
> - Durante `stato: in-revisione`, ogni iterazione (`revisione`, `gap-analysis`,
>   `redigi`) appende una riga al **Registro iterazioni**.
>
> Valori di `stato`: `redazione` (generazione capitoli in corso) →
> `in-revisione` (revisione iterativa tracciata) → `pubblicato-in-prod`
> (revisione chiusa, pubblicazione in produzione avvenuta).
>
> `approvazioni_esterne`: elenco degli **stakeholder esterni** la cui
> approvazione è necessaria prima della pubblicazione (Fase 3.7 del processo
> HITL). Lista **vuota** = nessuno, la fase non si applica e C10 vale ⚪.
> Si dichiara in F0 (ticket di kick-off), **mai si deduce**: quando è
> valorizzata, ciascuna approvazione è **vincolante** e precede il «visto si
> stampi» del Product PM, che non può surrogarla. Aggiungerne una dopo il
> kick-off è un cambio di scope: va registrato in «Ciclo di vita».
> Contiene **solo i nomi degli enti** — un array, in linea (`[ENTE-A, ENTE-B]`)
> o a trattini. Esito, data ed evidenza di ciascuna approvazione **non** stanno
> qui: vivono sul ticket 20.N dell'ente (uno per soggetto) e in `_lavorazione/`,
> e la riga di avvenuta approvazione va in «Ciclo di vita». Un solo posto per
> ogni informazione.

## Ciclo di vita

| Evento | Data | Attore / Nota |
| --- | --- | --- |
| {{evento_creazione}} | {{data}} | {{origine}} |

## Registro iterazioni di revisione

> Popolato **solo** quando `stato: in-revisione`. Ogni riga è un'iterazione
> tracciata tra l'avvio della revisione e la pubblicazione in produzione.
> Tipi: `revisione` (drop stakeholder ingerito dalla procedura `revisione`),
> `gap-analysis` (ulteriore gap analysis di revisione), `redazione`
> (modifica o rigenerazione di capitolo a seguito di revisione).
>
> ⚠️ **Questo registro è la fonte del changelog.** Il changelog di una versione si
> genera elaborando le righe qui sotto; `evoluzione_da` fornisce solo i confini
> (da quale versione a quale), il contenuto viene da qui. Ne discende un requisito
> sulle righe: devono dire **che cosa è cambiato e perché**, non solo che
> qualcosa è cambiato. «Recepita revisione SME» non produce un changelog
> leggibile; «rimossa la stima di durata dai Tutorial, su richiesta dello
> stakeholder» sì. Vale per tutte le righe, comprese quelle scritte a mano.
> Ciò che non è AI si traccia con il ruolo (es. `TDPM`, `SME`), mai `n/d`.

| Data | Tipo | Riferimento (file) | Descrizione | Attore |
| --- | --- | --- | --- | --- |
