# Note per gli altri agenti

Problemi trovati mentre si migliorava il director. Li sistema la chat dedicata a ciascun agente.

## story-writer
- `story_check.py` accetta una storia fatta di AI, sensori e app, e fonti inventate come `example.com`. Il controllo conta gli agganci, non le idee.

- `story-writer.md` dice ancora 2050 e usa come esempio `bed-2050`, superato.
- `bed-2150`, da rifare per il director: l'invecchiamento del corpo non nasce dalla pompa di calore, è un "inoltre". Non si sa chi decide l'altezza delle colonnine prima dei sensori.

## script-writer
- `chain_check.py` accetta immagini che non si possono disegnare ("comfort improves", "Technology wins").
- `bed-2150`: il cuscino di s01 non esce mai di scena. Da controllare anche il blu, usato per rumore (s07), aria fresca (s10-s11), piedi freddi (s09) e forma sbagliata (s12).

- `bed-2150`, da rifare per il director: s13 non dice come funziona il sensore; tre età in 3 secondi (s12) non si leggono; apertura troppo simile a `bed` e `bed-2050`.

## editor
- Le scene di `bed` e `door` sono icone piatte su fondi pallidi, quasi sempre viste di lato, con frecce al posto dell'azione.

- Manca la procedura per generare, registrare e inserire un'immagine a pagamento: `otto-clips` copre solo i video.

## capo
- Dopo il sì a una spesa va acceso `spend.final_enabled` in `config.json`, altrimenti nulla parte.
- Se Francesco accetta un video con voti bassi, la sua frase va in `approvals.json`, voce `weak`.

## Stile e apertura, da decidere con Francesco
- `stile_otto.md`, sezione 10: il prompt principale chiede ancora teche sospese, acqua sospesa e una sedia su una punta. Contraddice la regola della gravità.
- `stile_otto.md`, sezioni 5 e 6: "prima versione", mentre si parte dall'oggetto di oggi. `otto-hook` parla ancora di ritorno indietro nel tempo.
- `letto-2150.jpg` è "approvato" in `stile_otto.md` e "proposta" in `STATO.md`. Per il director è da ritoccare: l'impronta non si legge come una persona, la piastra ai piedi non ha un perché.
