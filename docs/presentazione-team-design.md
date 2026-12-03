# TechDocs Kit PagoPA
## Un framework editoriale e un processo HITL, portabili tra harness e modelli

**Presentazione per il team di design** · 9 slide · Dicembre 2026

---

## 1. Il problema che risolve

Un manuale tecnico non è un contenitore di pagine: è un percorso che aiuta una persona a **imparare**, **portare a termine un task**, **consultare un dato** o **capire una scelta**.

Il kit organizza il lavoro per trasformare fonti tecniche in manuali:

- **coerenti** nella struttura e nel linguaggio;
- **verificabili** rispetto alle fonti e alle decisioni SME;
- **tracciabili** lungo revisione, approvazione e pubblicazione;
- **riutilizzabili** senza dipendere da un singolo assistente AI.

> **Idea chiave:** il framework guida l’esperienza di lettura; il processo governa come quella esperienza viene prodotta e validata.

*Fonti: `README.md`; `knowledge/02-framework-techdocs.md`; `knowledge/processo/hitl.md`.*

---

## 2. Framework: quattro bisogni, quattro forme

TechDocs è la personalizzazione PagoPA di **Diátaxis**. Due domande classificano ogni contenuto: guida all’azione o alla comprensione? Serve a studiare o a lavorare?

| | **Acquisire competenza** | **Applicare competenza** |
|---|---|---|
| **Guidare l’azione** | **Tutorial** — imparare facendo, in un percorso guidato | **How-to** — completare un task nel mondo reale |
| **Guidare la comprensione** | **Explanation** — capire il perché e il contesto | **Reference** — trovare un dato preciso mentre si lavora |

**Regola editoriale:** non mescolare istruzioni, spiegazioni e specifiche nella stessa unità. Collegarle con rimandi, non fonderle.

*Fonti: `knowledge/02-framework-techdocs.md`, §§1–2, 8.*

---

## 3. La mappa PagoPA: attenzione ai nomi

Il naming delle sezioni PagoPA **non coincide sempre** con quello canonico Diátaxis.

| Sezione del manuale | Tipo di contenuto prevalente | La domanda del lettore |
|---|---|---|
| **Per iniziare** | Explanation + how-to essenziali | «Che cos’è e come muovo i primi passi?» |
| **Tutorial** | How-to guide | «Come completo questo task?» |
| **Casi d’uso** | Tutorial | «Come imparo un flusso end-to-end?» |
| **Riferimenti Tecnici** | Reference | «Qual è il parametro / comportamento esatto?» |
| **Riferimenti Normativi** | Reference | «Quale fonte o regola si applica?» |

> **Trappola da evitare:** un “Tutorial” PagoPA è una how-to; un “Caso d’uso” PagoPA è un tutorial Diátaxis. La distinzione è il bisogno — lavorare o imparare — non il livello base o avanzato.

*Fonti: `knowledge/02-framework-techdocs.md`, §7; `contratto/AGENTS.md`, “Le 5 sezioni del manuale”.*

---

## 4. Dal materiale grezzo alla struttura leggibile

```text
Fonti tecniche + Questionario di Contesto
                    ↓
F1 · Gap analysis → domande numerate, risposte dello SME
                    ↓
F2 · Proposta d’indice → parere umano obbligatorio, non vincolante
                    ↓
F3 · Redazione per capitoli → revisione tecnica, editoriale e di piattaforma
                    ↓
F3.7 · Approvazione esterna (solo se dichiarata in F0)
                    ↓
F4 · Visto si stampi del Product PM → pubblicazione TDPM
                    ↓
F4.5 · Attestazione di conformità → evidenze e remediation se necessaria
```

Le fasi non sono una catena automatica: **ogni procedura verifica le precondizioni e si ferma in attesa di una richiesta esplicita** prima di procedere.

*Fonti: `knowledge/processo/hitl.md`; `README.md`, “Fasi del processo (F0–F5)”.*

---

## 5. Governance: accelerare senza cedere il controllo

| Momento | Chi contribuisce | Natura della decisione |
|---|---|---|
| **Indice (F2)** | HTV raccoglie i pareri di PM, SME e TDPM | Necessario per iniziare la redazione; non congela l’indice |
| **Revisione (F3)** | SME verifica l’accuratezza; HTV cura l’editoriale; TDPM gli standard di piattaforma | Correzioni prima della pubblicazione |
| **Stakeholder esterni (F3.7)** | Solo gli enti dichiarati in avvio | Opzionale nel processo, vincolante se previsto |
| **Pubblicazione (F4)** | Product PM dà il “visto si stampi”; TDPM pubblica | Approvazione vincolante |
| **Conformità (F4.5)** | AI raccoglie evidenze; HTV è accountable | Attestazione a posteriori, non autorizzazione |

**Ruolo dell’AI:** analizza, propone, redige e documenta evidenze. **Non** certifica la verità delle fonti né approva il rilascio; le affermazioni restano collegate a fonti o marcate come dedotte / da verificare.

*Fonti: `knowledge/processo/hitl.md`; `knowledge/01-manuale-editoriale.md`; `procedure/valuta-conformita/SKILL.md`.*

---

## 6. Installazione: un bootstrap, poi si lavora

### Nuovo repository dei manuali

```bash
mkdir repo-manuali && cd repo-manuali
git init
git submodule add <url-del-kit> kit
python3 kit/tools/installa.py --init
```

`--init` genera anche `.gitignore` e `README.md` se assenti. Il kit va montato in `kit/`; l’installer genera il contratto `AGENTS.md`, le skill e gli adapter selezionati.

### Repository che usa già il kit

```bash
git clone --recurse-submodules <url-repo-manuali>
# oppure, dopo un clone ordinario:
git submodule update --init
```

Non serve reinstallare file già versionati. Per verificare prima le modifiche: `python3 kit/tools/installa.py --dry-run`.

**Avvio di un manuale:** la procedura `nuovo-manuale` raccoglie prodotto, nome, versione dichiarata ed epica JIRA; prepara lo scheletro e poi si avvia la gap analysis.

*Fonti: `README.md`, “Installazione in un repository dei manuali” e “Creare un manuale”; `tools/installa.py`.*

---

## 7. Indipendenza dalla harness: nucleo comune, adapter sottili

```text
                 AGENTS.md + Agent Skills (SKILL.md)
                   standard aperti, unica fonte
                              ↓
       ┌──────────────────────┼──────────────────────┐
   Copilot / Codex        Gemini CLI / OpenCode     Claude Code
      formato nativo        formato nativo           adapter
```

- **Nucleo neutro:** contratto `AGENTS.md` e procedure Agent Skills; l’invocazione specifica (per esempio `/indice`) è una comodità, non un requisito.
- **Adattamento solo dove serve:** adapter opzionali per cartelle o configurazioni che una harness richiede. Gli output generati non si modificano a mano.
- **Integrazioni esterne tramite harness:** il kit dichiara capacità richieste, non nomi di tool fissi e non gestisce credenziali.
- **Nessun modello di riferimento:** i passaggi di giudizio restano nelle procedure; i risultati meccanici e verificabili vanno nei tools.

La compatibilità descritta nel repository è stata verificata sulle documentazioni ufficiali il **7 ottobre 2026**; capacità e modalità d’invocazione dipendono dalla singola harness e possono cambiare.

*Fonti: `docs/architettura.md`, D6–D11 e §4; `adapters/README.md`; `README.md`, “Harness compatibili”.*

---

## 8. Indipendenza dal modello: separare giudizio e determinismo

| Strato | Cosa contiene | Perché è portabile |
|---|---|---|
| **Brain** | Contratto, knowledge, procedure, dati di processo | Testo neutro: il modello applica regole e chiede decisioni umane |
| **Tools** | Script Python deterministici per stato, date, ticket, scaffold e verifiche | A parità di input producono esiti verificabili, indipendenti dall’LLM |
| **Adapters** | File sottili generati per harness specifiche | Traducono il punto d’ingresso senza duplicare il processo |

Il processo è versionato separatamente dal kit: ogni manuale dichiara la versione HITL che segue. Gate e mappa ticket → artefatto risiedono nei dati TOML, non sono reinterpretati da ogni modello.

**Nota di design:** “indipendente” non significa che ogni modello dia sempre la stessa prosa. Significa ridurre il giudizio implicito e togliere al modello i passaggi che devono essere riproducibili.

*Fonti: `docs/architettura.md`, §§4 e 6; `dati/processo/1.0.toml`; `tools/verifica.py`.*

---

## 9. Cosa significa per il design dei manuali

1. **Partire dal contesto d’uso:** che cosa sta cercando di fare o capire il lettore?
2. **Scegliere una forma alla volta:** tutorial, how-to, reference o explanation; rendere evidente il tipo con struttura e linguaggio.
3. **Progettare una navigazione stabile:** sezioni e titoli riflettono il bisogno, non la storia interna del team.
4. **Rendere visibili fiducia e limiti:** fonti, claim da verificare, responsabilità e approvazioni non sono dettagli nascosti.
5. **Progettare iterativamente:** l’indice è un’ipotesi tracciata; può evolvere con le evidenze e i feedback.

### Takeaway

**Il kit standardizza il metodo, non appiattisce i contenuti.** Il team mantiene il controllo editoriale e tecnico; harness e LLM restano sostituibili; il lettore riceve contenuti più coerenti e adatti al proprio compito.

*Fonti: `knowledge/02-framework-techdocs.md`, §§2 e 9; `knowledge/processo/hitl.md`; `docs/architettura.md`.*
