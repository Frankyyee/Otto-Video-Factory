# Come funziona il motore

## Il principio
HyperFrames non riproduce il video: salta a ogni fotogramma, in ordine qualsiasi e in più processi. Quindi ogni posizione dipende solo dal tempo. `Otto.drive()` lega una funzione `draw(t)` alla timeline GSAP tramite un setter, che viene chiamato anche nei salti senza eventi. Vietati: `Math.random`, `Date`, timer, transizioni CSS.

## I file
| File | Compito |
|---|---|
| `assets/js/otto-engine.js` | azioni `data-act`, camera, giunzioni, effetti, tentacoli |
| `assets/templates/*.html` | i sette modelli: poche righe ciascuno, usano il motore |
| `assets/captions.html` | sottotitoli |
| `otto-hook/assets/otto-museum.js` | museo, apertura e chiusura |
| `scripts/compose.py` | legge `scenes.json` e riempie i segnaposto |

## Tempi dei gesti
Caricamento 0,11 s, azione 0,3-0,6 s, assestamento circa 0,25 s: funzione `gesture()`. L'azione finisce 50 ms dopo l'attacco della parola chiave. Prima sembrerebbe in anticipo, oltre 100 ms in ritardo.

## Camera e giunzioni
- Ogni scena parte dalla posizione in cui è finita la precedente: il movimento non si interrompe mai.
- `fade` 0,2 s se l'oggetto resta nello stesso luogo; `left` 0,34 s con sfocatura se cambia il luogo; `up` quando inizia il futuro; `cut` solo dopo l'apertura, dove i fotogrammi coincidono.
- Ogni scena continua sotto la successiva per la durata della giunzione.

## Aggiungere o cambiare un modello
1. Il file va in `assets/templates/`, con i segnaposto `{{ID}}`, `{{DATA}}`, `{{BACKDROP}}`, `{{ART}}`.
2. Dentro la funzione passata a `Otto.mount` usa `c.role("nome")`, `c.act(gruppo, "azione")`, `c.add(t => …)`, `c.FX`.
3. Aggiungi i gruppi richiesti in `ROLES` di `otto-art/scripts/lint_svg.py` e il nome in `scenes.schema.json`.
4. Se cambia il primo fotogramma, aggiorna anche `RECIPES` nel motore: lo usa l'apertura per agganciarsi.
5. Non usare `querySelector` con testo fra accenti gravi: HyperFrames lo rifiuta. Mai nomi o misure di un singolo episodio.
6. Riprova con almeno due episodi diversi.
