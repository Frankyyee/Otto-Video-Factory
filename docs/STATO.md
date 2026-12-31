# Stato del progetto

Aggiornato: 30 dicembre 2026

## Fatto
- Sei agenti in `.claude/agents/` e sette skill `otto-*`.
- `capo` riscritto, con la skill `otto-capo`: stato letto dai file, decisioni e sì registrati, avvisi su crediti e lavori interrotti.
- I sì di Francesco sono un blocco vero: senza, `spend.py guard` ferma le spese e `capo.py pubblicabile` ferma gli invii. Se video o testi cambiano, il sì decade.
- Passaggi tra gli agenti allineati, con una prova automatica: `.claude/skills/otto-capo/scripts/prova_passaggi.py`.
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
6. `social-manager`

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
- Nel cloud gli agenti non possono avviarne altri: il director lo chiede al capo con `AFFIDA:`. Funziona, ma il capo deve restare aperto finché il video non è finito.
- Il blocco delle spese vale se l'agente lancia `spend.py guard`. In più ogni strumento a pagamento chiede conferma a Francesco.
- Nei video c'è ancora l'Otto provvisorio, `brand/otto/otto.svg`. Quello definitivo va diviso in livelli per poterlo animare.
- ElevenLabs, Higgsfield, Kling e social non sono ancora collegati alla catena.
- Le fonti di `bed-2050` sono state lette solo come estratti: vanno aperte prima di pubblicare.
- `brand/objects/` contiene copie a 576×1024. Gli originali a 720×1280 sono su ElevenLabs.
