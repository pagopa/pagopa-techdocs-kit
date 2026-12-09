---
name: nuova-versione
description: Apre una nuova versione di un manuale tecnico PagoPA esistente come cartella sorella della precedente — eredita capitoli e sorgenti, riparte con stato, registro iterazioni e ticket JIRA puliti. Usare quando l'utente chiede una nuova versione di un manuale già presente nel repository; per un manuale che non esiste si usa nuovo-manuale.
---

# Nuova versione

Crea `<prodotto>/<manuale>/<versione-nuova>/` accanto alla versione sorgente,
che **non si tocca e non si sposta**. La nuova versione nasce identica alla
precedente nei contenuti; il lavoro di aggiornamento comincia dopo, con la
Fase 1 sul delta. Il lavoro meccanico lo fa `kit/tools/crea.py`.

## Input

- **La versione sorgente**, nella forma `<prodotto>/<manuale>/<versione>`:
  indicata dall'utente o già stabilita nella conversazione. Se non è chiara, o
  il riferimento corrisponde a più manuali o a più versioni, elenca i candidati
  e chiedi quale. Non dedurla dall'unico manuale citato di recente.
- **La versione nuova**, dichiarata dall'utente. Se manca, **chiedila**: non
  incrementare la sorgente, non proporre un default, non dedurre l'entità del
  salto dalle modifiche previste. Il versionamento lo decide il Product PM.

## Che cosa si eredita

| Elemento | Nella nuova versione |
| --- | --- |
| `00-indice.md`, `01..05/`, `.gitbook/` | copiati dalla sorgente, se ci sono |
| `_sorgenti/` | copiata, **senza** `revisioni/` (la storia del ciclo precedente) |
| `_lavorazione/` | **non** copiata: riparte dal template |
| `stato-manuale.md` | nuovo: `stato: redazione`, `evoluzione_da` = versione sorgente, processo corrente del kit |
| `ticket-jira.md` | nuovo: catena completa dal ticket 1 |
| Epica | ereditata dalla sorgente: è del prodotto e non si duplica |
| `ruoli_utente` | ereditati dalla sorgente, salvo che l'utente li ridichiari (`--ruolo`, ripetibile) |
| `approvazioni_esterne` | **non** ereditate: si ri-dichiarano nel kick-off |

Lo scheletro del template si crea sempre per intero; le copie dalla sorgente
avvengono solo per ciò che esiste. Una sorgente nata **fuori da questo
processo** (senza `_sorgenti/`, senza `stato-manuale.md`) non è un errore: ciò
che manca nasce vuoto. **La sorgente non si sistema**: non si creano cartelle o
file dentro la versione precedente per completarla.

## Cosa fare

1. **Anteprima.** Dalla radice del repository dei manuali:

   ```
   python3 kit/tools/crea.py versione --sorgente <prodotto>/<manuale>/<versione> \
       --versione <versione-nuova> --dry-run
   ```

2. **Interpreta l'anteprima:**
   - **errore: identità incompleta** (la sorgente non ha `stato-manuale.md`) →
     chiedi all'utente prodotto, manuale in chiaro e slug, e ripeti con
     `--prodotto`, `--manuale`, `--slug`. Non ricavarli dai nomi di cartella;
   - **errore: epica non risolta** → chiedi la chiave all'utente e ripeti con
     `--epica`. Se un altro manuale dello stesso prodotto ne dichiara una,
     proponila. L'epica non si crea e non si inventa;
   - **errore: ruoli utente non dichiarati** (la sorgente non ha
     `ruoli_utente`) → chiedi all'utente i ruoli degli utenti del manuale e
     ripeti con un `--ruolo` per ciascuno. Non dedurli dal prodotto o dai
     capitoli ereditati;
   - **avviso: ruoli diversi dalla sorgente** → è un cambio di pubblico:
     riportalo e fallo confermare. Alla creazione il tool lo registra in
     «Ciclo di vita»;
   - **codice 4, conferme richieste** → riporta ogni conferma all'utente con il
     suo motivo: versione nuova non maggiore della sorgente (confronto numerico
     per componente: `v1.10.0` > `v1.9.0`); sorgente non ancora
     `pubblicato-in-prod`. Sono scelte legittime del Product PM, ma vanno
     confermate. Solo con la conferma esplicita ripeti con `--conferma-versione`
     o `--conferma-stato`. Un salto di numerazione (`v1.0.0` → `v1.2.0`) è lecito
     e non va segnalato;
   - **avvisi** → in particolare cartelle fuori convenzione nella sorgente, che
     non vengono copiate: chiedi come procedere, non rinominarle d'iniziativa.

3. **Mostra all'utente l'identità risolta** e chiedi conferma: sorgente →
   versione nuova, percorso, prefisso dei ticket, epica e ruoli utente con la
   loro origine (ereditati o dichiarati ora), stato della sorgente, stakeholder esterni
   dichiarati dalla sorgente (come promemoria per il kick-off, non da copiare).

4. **Crea**, con lo stesso comando senza `--dry-run` e con le opzioni confermate.

5. **Riferimenti alla versione precedente.** Il tool elenca le righe del
   contenuto ereditato che citano la versione sorgente (tipicamente l'occhiello
   di `00-indice.md`). Riportale all'utente e **chiedi** se correggerle: sono
   contenuto, e il contenuto si tocca in Fase 3. Nessuna correzione silenziosa.

## Al termine

Riepiloga, **distinguendo ciò che è stato ereditato da ciò che è nato vuoto**:
da quell'elenco dipende come si legge la catena dei ticket. Se `_sorgenti/` è
nata vuota, dillo: i ticket 2 e 3 sono una fornitura completa, non un delta.

Prossimi passi:

1. Su JIRA i nuovi ticket si agganciano all'epica del prodotto, che esiste già
   (procedura `aggiorna-ticket`). Nel kick-off (#01) si **ri-dichiarano** gli
   stakeholder esterni.
2. I nuovi materiali vanno in `<percorso>/_sorgenti/`, accanto a quelli
   ereditati.
3. La Fase 1 (procedura `gap-analysis`) isola il **delta**: che cosa è cambiato
   nel prodotto, nelle norme, nelle API, e quali capitoli ereditati ne sono
   impattati. I capitoli non impattati restano legittimamente com'erano.
