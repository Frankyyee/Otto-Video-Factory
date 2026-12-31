# Stato del progetto

Aggiornato: 31 dicembre 2026

## Fatto
- Sei agenti in `.claude/agents/` e otto skill `otto-*`.
- `story-writer` rifatto, con la nuova skill `otto-story`. Provato su `umbrella-2150`, `shoe-2150`, `toilet-2150`, `glasses-2150`.
- Il controllo delle storie chiede anche curiosità, obiezione, stati dell'oggetto, prove e un perché per ogni forma.
- `director` riscritto, con due skill nuove: `otto-occhio` (giudicare) e `otto-clip` (dove spendere, prompt, costi). Il gusto di Francesco è in `brand/gusto_francesco.md`.
- Un video con voti sotto 4 non si consegna più da solo dopo due giri: decide Francesco. Il copione si approva solo con `production.md`.
Aggiornato: 30 dicembre 2026

## Fatto
- Sei agenti in `.claude/agents/` e sette skill `otto-*`.
- `capo` riscritto, con la skill `otto-capo`: stato letto dai file, decisioni e sì registrati, avvisi su crediti e lavori interrotti.
- I sì di Francesco sono un blocco vero: senza, `spend.py guard` ferma le spese e `capo.py pubblicabile` ferma gli invii. Se video o testi cambiano, il sì decade.
- Passaggi tra gli agenti allineati, con una prova automatica: `.claude/skills/otto-capo/scripts/prova_passaggi.py`.
- Approvazioni del director, lavagna `ledger/board.html`, conferma prima delle spese.
- Episodi di prova `bed` e `door`, con la struttura vecchia che partiva dalla storia antica.
- `bed-2150`: storia e copione nuovi, con perché, tecnologia e vantaggio per ogni miglioria. Da giudicare. `bed-2050` è superato.
- Immagine approvata: Otto senza oggetti sullo sfondo. Letto del 2150 (`brand/objects/letto-2150.jpg`): proposta, da confermare.
- Collegamento a ElevenLabs per la voce finale e skill `otto-clips` per le clip di Higgsfield. Spenti: servono chiave, voce, piano e il sì alla spesa.
- `script-writer` riscritto e provato su tre storie. Copioni in `_archivio/prove-copioni/`, da approvare. Il copione di `bed-2150` va riscritto con le regole nuove: non passa `script_check.py`.

## Prossimi passi, in ordine
1. ~~Migliorare `story-writer`~~ fatto. Ombrello e occhiali usano entrambi le lamelle: non pubblicarli vicini
2. Migliorare `script-writer`
3. Migliorare `director`
4. Prova gratuita di `bed-2150`, poi migliorare `editor`
5. Prima prova a pagamento: 2-3 clip con Higgsfield (contiene anche i modelli Kling)
6. `social-manager`, poi `capo`

## Decisioni di Francesco
- Un agente per chat.
- Ogni video parte dall'oggetto di oggi.
- Otto resta com'è in `brand/otto-reference.png`.
- L'anno è il **2150**.
- Otto è brillante e saggio: voce profonda e sicura da ElevenLabs, ritmo veloce, battute intelligenti.
- Ogni novità dell'oggetto spiega nel video perché serve, quale tecnologia usa e come funziona, che cosa migliora.
- Gli oggetti non devono stare sospesi contro la gravità senza motivo.
- **Aspetto degli oggetti:** futuristico come l'immagine del letto. Ogni forma ha un perché nella storia.
- Oggetti minimali ma incredibili: né bianchi e comuni, né macchinari complicati.
- Abbonamento mensile per generare clip, dopo una prova.

## Da decidere
- Un solo museo per tutte le scene: quello caldo di Otto (proposto) o quello grigio-azzurro del letto.
- Quante clip generate per video. Proposta: 2-3.
- Voce definitiva di Otto su ElevenLabs.
- Ufficio virtuale per vedere gli agenti: proposta da discutere.
- Higgsfield o Kling. Kling si usa anche da dentro Higgsfield: può bastare un abbonamento.
- Profili social e strumento per pubblicare.

## Limiti conosciuti
- Il director è stato provato su immagini, storie, copioni e un piano, mai su un video finale né su una clip vera.
- `brand/stile_otto.md` chiede un museo chiaro, ma le immagini approvate hanno toni medi: da chiarire con Francesco.
- Gli agenti non hanno ancora lavorato insieme.
- Nel cloud gli agenti non possono avviarne altri: il director lo chiede al capo con `AFFIDA:`. Funziona, ma il capo deve restare aperto finché il video non è finito.
- Il blocco delle spese vale se l'agente lancia `spend.py guard`. In più ogni strumento a pagamento chiede conferma a Francesco.
- Nei video c'è ancora l'Otto provvisorio, `brand/otto/otto.svg`. Quello definitivo va diviso in livelli per poterlo animare.
- Il collegamento a ElevenLabs è provato con un servizio finto, non con l'account vero. Nessuna clip Higgsfield è ancora stata generata.
- I social non sono ancora collegati.
- Le fonti di `umbrella-2150`, `shoe-2150`, `toilet-2150` e `glasses-2150` sono solo estratti: il cloud blocca i siti.
- Le fonti di `bed-2150` sono state lette solo come estratti: vanno aperte prima di pubblicare.
- `brand/objects/` contiene copie a 576×1024. Gli originali a 720×1280 sono su ElevenLabs.

## Social
Aggiornato: 31 dicembre 2026

- **Fatto:** `social-manager` riscritto, con le skill `otto-social` (post e invii) e `otto-results` (numeri e consigli). Provato su `bed`, `door` e `bed-2050`; nessun invio vero.
- **Da decidere:** lo strumento. Proposto Metricool, gratis fino a 20 post al mese (`.claude/skills/otto-social/references/strumento.md`).
- **Da decidere:** nomi e apertura dei quattro profili (bozze in `.claude/skills/otto-social/references/profili.md`).
- **Da decidere:** tenere `bed` e `door` come prove (proposto) o pubblicarli.
- **Poi:** un primo invio di prova, per verificare etichetta AI e conteggio dei post.
- **Note per gli altri agenti:** `ledger/note_agenti_social.md`.
