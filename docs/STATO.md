# Stato del progetto

Aggiornato: 29 dicembre 2026

## Fatto
- Sei agenti in `.claude/agents/` e sei skill `otto-*`.
- Approvazioni del director, lavagna `ledger/board.html`, conferma prima delle spese.
- Episodi di prova `bed` e `door`, con la struttura vecchia che partiva dalla storia antica.
- `bed-2050`: storia e copione pronti, video non ancora prodotto.
- Immagini approvate: Otto senza oggetti sullo sfondo, letto del 2050.

## Prossimi passi, in ordine
1. Migliorare `story-writer`
2. Migliorare `script-writer`
3. Migliorare `director`
4. Prova gratuita di `bed-2050`, poi migliorare `editor`
5. Provare Higgsfield e Kling sulle stesse 2-3 scene e scegliere
6. `social-manager`, poi `capo`

## Decisioni di Francesco
- Un agente per chat.
- Ogni video parte dall'oggetto di oggi.
- Otto resta com'è in `brand/otto-reference.png`.
- Letto: onda di colonnine sospese, senza struttura.
- Oggetti minimali ma incredibili: né bianchi e comuni, né macchinari complicati.
- Abbonamento mensile per generare clip, dopo una prova.

## Da decidere
- Un solo museo per tutte le scene: quello caldo di Otto (proposto) o quello grigio-azzurro del letto.
- Quante clip generate per video. Proposta: 2-3.
- Higgsfield o Kling.
- Profili social e strumento per pubblicare.

## Limiti conosciuti
- Gli agenti non hanno ancora lavorato insieme.
- Nei video c'è ancora l'Otto provvisorio, `brand/otto/otto.svg`. Quello definitivo va diviso in livelli per poterlo animare.
- ElevenLabs, Higgsfield, Kling e social non sono ancora collegati alla catena.
- Le fonti di `bed-2050` sono state lette solo come estratti: vanno aperte prima di pubblicare.
- `brand/objects/` contiene copie a 576×1024. Gli originali a 720×1280 sono su ElevenLabs.

## Social
Aggiornato: 31 dicembre 2026

- **Fatto:** `social-manager` riscritto, con le skill `otto-social` (post e invii) e `otto-results` (numeri e consigli). Provato su `bed`, `door` e `bed-2050`; nessun invio vero.
- **Da decidere:** lo strumento. Proposto Metricool, gratis fino a 20 post al mese (`.claude/skills/otto-social/references/strumento.md`).
- **Da decidere:** nomi e apertura dei quattro profili (bozze in `.claude/skills/otto-social/references/profili.md`).
- **Da decidere:** tenere `bed` e `door` come prove (proposto) o pubblicarli.
- **Poi:** un primo invio di prova, per verificare etichetta AI e conteggio dei post.
- **Note per gli altri agenti:** `ledger/note_agenti_social.md`.
