# Note per gli altri agenti

Problemi trovati mentre si migliorava il director. Li sistema la chat dedicata a ciascun agente.

## story-writer
- `story_check.py` accetta una storia fatta di AI, sensori e app, e fonti inventate come `example.com`. Il controllo conta gli agganci, non le idee.
- `bed-2050`: il cuscino sparisce, ma nessuna miglioria dice perché.

## script-writer
- `chain_check.py` accetta immagini che non si possono disegnare ("comfort improves", "Technology wins").
- `bed-2050`, s09: il calore è blu come il freddo di s11. A voce spenta si confondono.
- `bed-2050`: il cuscino di s01 non esce mai di scena. In s13 coperta e base spariscono insieme.
- `bed-2050`: nessuna scena ha `hold`. Candidata: s06.

## editor
- Le scene di `bed` e `door` sono icone piatte su fondi pallidi, quasi sempre viste di lato, con frecce al posto dell'azione.

## capo
- Dopo il sì a una spesa va sbloccato `config.json` (`final_enabled`, limite giornaliero), altrimenti nulla parte.
- Se Francesco accetta un video con voti bassi, la sua frase va in `approvals.json`, voce `weak`.
