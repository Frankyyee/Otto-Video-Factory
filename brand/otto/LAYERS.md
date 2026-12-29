# I livelli di Otto

`otto.svg` è una **sagoma provvisoria**, disegnata da `stile_otto.md` perché `otto-reference.png` non è mai arrivata. Apertura e chiusura cercano i livelli per nome: se il disegno definitivo usa gli stessi nomi, si sostituisce il file e basta.

## Regole del file
- `viewBox` uguale a quello attuale, Otto nella stessa posizione e grandezza.
- Colori solo `var(--nome)` da `brand/tokens.css`.
- Ogni livello è un `<g>` con l'`id` qui sotto. Livelli in più vanno bene, livelli mancanti no.

- Sistema di coordinate del file attuale: `viewBox="0 0 1000 1300"`, base di Otto a y 1240, centro x 530.

## Livelli

| `id` | Che cos'è | Attributi obbligatori |
|---|---|---|
| `tentacles-back` | tentacoli dietro il corpo: `t8`, `t2`, `t7` | |
| `body` | corpo | `data-pivot` alla base |
| `tentacles-front` | tentacoli davanti: `t3`, `t6`, `t4`, `t5` | |
| `head` | testa, contiene sifone, mantello e occhi | `data-pivot` al collo |
| `siphon` | sifone laterale, da cui esce il vapore | `data-pivot` |
| `eye-live` | occhio vivo a sinistra, con dentro `iris` (pupilla orizzontale) e la palpebra | `data-pivot` al centro dell'occhio |
| `eye-mech` | occhio meccanico a destra, con l'anello rame | `data-pivot` al centro dell'occhio |
| `arm` | tentacolo alzato `t1` | |
| `key` | catena e chiave, con dentro `pendant` | `data-pivot` all'aggancio |
| `pendant` | la chiave che oscilla e il cristallo che si accende | `data-pivot` al centro del cristallo |
| `vapor` | punto da cui esce il vapore | `data-at="x,y"` |

## Tentacoli
Sono otto: `t1`-`t5` vivi (rame), `t6`-`t8` meccanici (grafite). Non sono disegni, sono spine: il motore calcola spessore, ventose e placche.

- `data-spine="x,y x,y …"` dalla base alla punta, 5-7 punti
- `data-w="base,punta"` spessore
- `data-tentacle="skin|mech"`, `data-side="1|-1"` lato delle ventose, `data-phase` sfasamento, `data-lift` per quello alzato

## Sostituire Otto
1. Copia il file attuale in `_archivio/`.
2. Prepara il nuovo SVG con gli stessi `id` e salvalo come `brand/otto/otto.svg`.
3. `python3 .claude/skills/otto-art/scripts/lint_svg.py brand/otto/otto.svg`
4. `python3 .claude/skills/otto-hook/scripts/build_hook.py bed`, poi `check_hook.py bed`, e guarda `episodes/bed/hook/preview/sheet.png`.
5. `produce.py next bed` rifà da solo i passaggi interessati.
