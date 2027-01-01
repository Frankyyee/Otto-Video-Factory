# Stato del progetto

Aggiornato: 1 gennaio 2027

## Fatto
- Tutti e sei gli agenti in `.claude/agents/` sono stati riscritti, con dodici skill `otto-*`. Provati insieme per la prima volta su `bed-2150`, dal director alla consegna (31 dicembre 2026), tranne `social-manager`. `story-writer` è entrato nella seconda versione, dopo i commenti di Francesco.
- `story-writer`, con la skill `otto-story`. Provato su `umbrella-2150`, `shoe-2150`, `toilet-2150`, `glasses-2150`. Il controllo chiede anche curiosità, obiezione, stati dell'oggetto, prove e un perché per ogni forma.
- **Metodo nuovo per `story-writer` e `script-writer`** (1 gennaio 2027), dopo i commenti di Francesco sul secondo video del letto. Vale per gli episodi nuovi e per le storie che hanno la sezione `## Needs`; gli otto episodi già fatti restano con i controlli di prima.
- `script-writer`, provato su tre storie. Copioni in `_archivio/prove-copioni/`, da approvare: sono precedenti alla regola del perché e della tecnologia, quindi valgono come esempi di tono.
- `director`, con `otto-occhio` (giudicare). Il piano di dove spendere, con prompt e costi, è dentro `otto-clips`. Il gusto di Francesco è in `brand/gusto_francesco.md`. Il copione si approva solo con `production.md`. Un video con voti sotto 4 dopo due giri lo decide Francesco.
- `editor`. Ogni episodio nuovo è un solo film dentro HyperFrames: Otto approvato ritagliato e animato, oggetti 3D disegnati come il cartone, ogni azione agganciata a una parola. La stessa `otto-clips` mette nel film le clip di Higgsfield; `otto-voice` ha i suoni di scena e può importare una voce fatta altrove.
- `editor` dopo l'unione: catena provata da voce a consegna su una copia di `bed-2050`, con giudizio del director simulato. Corrette la consegna e la copertina dei film, e ammesse le scene ferme volute (`hold`). Aggiunta la procedura per le immagini generate, mai provata con una spesa vera.
- `social-manager`, con `otto-social` e `otto-results`: vedi sotto.
- `capo`, con `otto-capo`: stato letto dai file, decisioni registrate, avvisi su crediti e lavori interrotti.
- **I sì di Francesco stanno in un solo registro**, `approvals.json` di ogni episodio, e sono un blocco vero: senza, `spend.py guard` ferma le spese e `social.py begin` ferma gli invii. Se il video cambia, il sì decade.
- Passaggi tra gli agenti allineati, con una prova automatica: `.claude/skills/otto-capo/scripts/prova_passaggi.py`.
- `bed-2050`: video di prova gratuito fatto con il nuovo editor. Aspetta i commenti di Francesco. La sua storia è superata da `bed-2150`, e con la voce più veloce dura 57,6 s: non passa più il minimo di 60, quindi non va rifatto.
- `bed-2150`: storia corretta e copione riscritto (31 dicembre 2026). Un letto vuoto che si gira da solo: ripete come ti sei mosso la notte prima. Scelto da Francesco il 31 dicembre 2026 rispetto a "il letto che ti aspetta" (`_archivio/bed-2150-letto-che-aspetta/`). Corretto con le note del director: il letto impara mentre ti giri ancora, poi ripete. **Prima prova gratuita (31 dicembre 2026):** Francesco ha chiesto cambiamenti: più fluido, più intrattenente, più dettagli su come funziona. È archiviata in `_archivio/bed-2150-prima-versione/`. **Seconda versione finita il 1 gennaio 2027,** dopo due giri di correzioni: storia, copione, voce e film rifatti, 71,3 secondi, zero crediti. Voti: 4 su 5 in tutto, 3 su 5 in bellezza. Punto più debole: viso della donna deformato a 55-57 s. È nata prima del metodo nuovo per storie e copioni del 1 gennaio 2027, quindi non lo segue. Aspetta la scelta di Francesco: rifarla con il metodo nuovo (prova in `_archivio/prove-storie/letto-metodo-nuovo/`) o tenerla. Il video non è su GitHub: non è approvato e pesa 127 MB. Si rifà con `produce.py next`, in circa 25 minuti.
- `bed` e `door`: prove vecchie, che partivano dalla storia antica.
- Immagine approvata: Otto senza oggetti sullo sfondo. Letto del 2150 (`brand/objects/letto-2150.jpg`): proposta, da confermare.

## Prossimi passi, in ordine
1. Commenti di Francesco sul video di prova `bed-2050` e sui copioni di prova
2. Scelta di Francesco su `bed-2150`: rifarlo con il metodo nuovo o tenere la seconda versione
3. Prima prova a pagamento, con preventivo: voce finale e 2-3 clip con Higgsfield
4. Collegare i social

## Decisioni di Francesco
- Un agente per chat.
- Ogni video parte dall'oggetto di oggi.
- Otto resta com'è in `brand/otto-reference.png`.
- **Un solo museo, quello caldo di Otto**, per tutta la serie. L'immagine del letto 2150 va rifatta lì.
- L'anno è il **2150**.
- **Ogni video è una catena di invenzioni** (1 gennaio 2027): oggetto di oggi, primo problema vero, causa, invenzione mostrata mentre funziona, problema dopo, fino alla versione finale. Chiaro, incalzante, nessuna frase a caso.
- Otto è saggio: voce molto profonda da ElevenLabs, più veloce di quella di prova. Battute rare, solo se spiegano.
- Ogni novità dell'oggetto spiega nel video perché serve, quale tecnologia usa e come funziona, che cosa migliora.
- Gli oggetti non devono stare sospesi contro la gravità senza motivo.
- **Aspetto degli oggetti:** futuristico come l'immagine del letto. Ogni forma ha un perché nella storia.
- Oggetti minimali ma incredibili: né bianchi e comuni, né macchinari complicati.
- Abbonamento mensile per generare clip, dopo una prova.

## Da decidere
- Quante clip generate per video. Proposta: 2-3.
- Voce definitiva di Otto su ElevenLabs.
- Letto del 2150: confermare o ritoccare l'immagine. Per il director l'impronta non si legge come una persona. La piastra ai piedi ora ha un perché: lì esce il calore.
- `brand/stile_otto.md`, sezione 10: il prompt principale chiede ancora teche e acqua sospese e una sedia su una punta, contro la regola della gravità.
- Ufficio virtuale per vedere gli agenti: proposta da discutere.
- Higgsfield o Kling. Kling si usa anche da dentro Higgsfield: può bastare un abbonamento.
- Profili social e strumento per pubblicare.

## Limiti conosciuti
- Il director è stato provato su immagini, storie, copioni e un piano, e sul video di `bed-2150`, mai su una clip vera.
- `brand/stile_otto.md` chiede un museo chiaro, ma le immagini approvate hanno toni medi: da chiarire con Francesco.
- Nel cloud gli agenti non possono avviarne altri: il director lo chiede al capo con `AFFIDA:`. Funziona, ma il capo deve restare aperto finché il video non è finito.
- Il blocco delle spese vale se l'agente lancia `spend.py guard`. In più ogni strumento a pagamento chiede conferma a Francesco.
- Otto e le persone nascono da un'unica immagine: muovono tentacoli, testa e sguardo, ma non possono girarsi o camminare. Per quello servono clip generate o nuove immagini approvate.
- L'Otto provvisorio, `brand/otto/otto.svg`, resta solo nei vecchi episodi `bed` e `door`.
- ElevenLabs è provato con un servizio finto, non con l'account vero. Nessuna clip Higgsfield è ancora stata generata.
- Le fonti di tutti gli episodi `-2150` e di `bed-2050` sono state lette solo come estratti, perché il cloud blocca i siti: vanno aperte prima di pubblicare.
- Ombrello e occhiali usano entrambi le lamelle: non pubblicarli vicini.
- `brand/objects/` contiene copie a 576×1024. Gli originali a 720×1280 sono su ElevenLabs.

## Social
Aggiornato: 31 dicembre 2026

- **Fatto:** `social-manager` riscritto, con le skill `otto-social` (post e invii) e `otto-results` (numeri e consigli). Provato su `bed`, `door` e `bed-2050`; nessun invio vero.
- **Da decidere:** lo strumento. Proposto Metricool, gratis fino a 20 post al mese (`.claude/skills/otto-social/references/strumento.md`).
- **Da decidere:** nomi e apertura dei quattro profili (bozze in `.claude/skills/otto-social/references/profili.md`).
- **Da decidere:** tenere `bed` e `door` come prove (proposto) o pubblicarli.
- **Poi:** un primo invio di prova, per verificare etichetta AI e conteggio dei post.
- **Note per gli altri agenti:** `ledger/note_agenti_social.md`.
