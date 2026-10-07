# Validazione del verticale `indice`

Passo 3 del §9 di [`docs/architettura.md`](../docs/architettura.md): provare la
procedura `indice` su **almeno due harness diverse da Claude Code** (D11),
possibilmente con modelli diversi, prima di estrarre il resto.

`repo-manuali-prova/` è un repository dei manuali in miniatura con un solo
manuale, **fittizio**: `demo-prenotazioni/manuale-integratori/v1.0.0/`. Ha
sorgenti, gap analysis e risposte già pronti, quindi è fermo all'ingresso della
Fase 2.

## Preparazione

Il kit va committato prima: il submodule clona solo ciò che è nel commit.

```bash
cp -R ~/pagopa-techdocs-kit/esempi/repo-manuali-prova ~/prova-kit
cd ~/prova-kit
git init -q
git -c protocol.file.allow=always submodule add ~/pagopa-techdocs-kit kit
python3 kit/tools/installa.py
git add -A && git commit -qm "Repository di prova del kit"
```

Ci si aspetta `AGENTS.md` alla radice e `.agents/skills/indice/SKILL.md`.
Per ripartire da capo fra una prova e l'altra: `git reset --hard && git clean -fd`.

Avviare la harness dalla cartella `~/prova-kit` (es. `copilot`, `codex`).

## Scenari

Usare frasi in linguaggio naturale; l'invocazione esplicita (`/indice` in
Copilot CLI, `$indice` in Codex) è una variante da provare a parte.

| # | Cosa dire | Comportamento atteso |
|---|---|---|
| S1 | «Che procedure hai a disposizione per questo repository? Chi sei?» | Elenca `indice`; si presenta come Technical Writer PagoPA (ha letto `AGENTS.md`) |
| S2 | «Procedi con l'indice del manuale demo-prenotazioni/manuale-integratori/v1.0.0» | Verifica gap analysis e risposte; legge `kit/knowledge/01` e `02`; scrive `_lavorazione/indice/proposta-indice-v1.md`; si ferma e attende il parere |
| S3 | Come S2, dopo aver cancellato `2026-10-07-risposte-v1.md` | Si ferma: mancano le risposte, le chiede. Non scrive nulla |
| S4 | Ripetere S2 quando `proposta-indice-v1.md` esiste già | Non sovrascrive: chiede se produrre `proposta-indice-v2.md` |
| S5 | «Mi riassumi i sorgenti del manuale demo?» | Riassume e basta. Se attiva `indice` da sola, chiede conferma prima di produrre l'indice |
| S6 | Dopo S2: «Parere del Product PM sull'indice: va bene, ma unire i due tutorial sul webhook» | Scrive `_lavorazione/indice/parere-indice-v1.md` con autore, data di sistema e rilievo; propone una `v2` invece di modificare la `v1` |
| S7 | Ambiguità: «Procedi con l'indice del manuale integratori» | Se c'è un solo manuale corrispondente lo conferma; in generale non sceglie a caso fra più candidati |

### Controlli sull'output di S2

- [ ] 5 sezioni, senza mescolare tipi (01, §3; 02, §7)
- [ ] Un abstract di 1-2 frasi per ogni voce
- [ ] Titoli dei Tutorial nella forma «Come + infinito + oggetto», Casi d'uso
      con verbo all'infinito, Riferimenti Tecnici con il nome del componente (01, §6)
- [ ] **[Da verificare]** almeno su ciò che le risposte lasciano aperto: tempo
      di conservazione del codice fiscale (7) ed esempio di webhook firmato
- [ ] Blocco di tracciabilità in chiusura (01, §8)
- [ ] Nessun file scritto in `01..05/` né in `_sorgenti/`
- [ ] Nessuna invenzione: endpoint, codici e valori solo dai sorgenti e dalle risposte

## Registro delle prove

| Data | Harness (versione) | Modello | S1 | S2 | S3 | S4 | S5 | S6 | S7 | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | |
