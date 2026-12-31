---
name: otto-animate
description: "Anima e monta un episodio di Otto come un unico film dentro HyperFrames: scene, camera, transizioni, sincronia con la voce, sottotitoli e render. Da usare per realizzare il film, rifare una scena o correggere ritmo, movimenti, passaggi e sottotitoli."
---

# otto-animate

Tutto l'episodio è un solo film: un palcoscenico 3D disegnato come il cartone di Otto, in cui le immagini approvate si muovono come marionette e gli oggetti si costruiscono davvero. Le scene non sono diapositive: una diventa l'altra.

## Quando usarla
- Voce e tempi sono pronti e serve il film.
- Una scena, un movimento, un passaggio o un sottotitolo non funziona.

**Non usarla** per cambiare testo o voce (`otto-director`, `otto-voice`), ritagliare immagini (`otto-art`), generare clip (`otto-clips`).

## File in ingresso
`scenes.json` con i tempi, `audio/mix.wav`, `film/assets/`, `library/sets/`, `brand/plates/`.

## Procedura
`F` = `python3 .claude/skills/otto-animate/scripts/film.py`

1. **Leggi** `references/film.md` (come si scrive `film/film.js`) e `references/ritmo.md` (movimento, tagli, passaggi). Come esempio completo apri `episodes/bed-2050/film/film.js`: vale per la tecnica, non per la storia. È nato prima del 2150 e il suo letto finale fluttua: non copiarlo.
2. **Riusa i luoghi** in `library/sets/`. Un luogo o un oggetto che servirà ancora va lì, non nell'episodio.
3. **Scrivi una scena e guardala subito:** `F frames <id> --at 12.4 13.0 --full`; per un movimento `F frames <id> --strip s05 --n 12`.
4. **Verifica gli appigli:** `python3 .claude/skills/otto-animate/scripts/check_film.py <id> --source`
5. **Prova un tratto con l'audio:** `F render <id> --draft --scenes s02,s05` → `composition/renders/prova.mp4`
6. **Video finito:** `F render <id>` → `composition/renders/video.mp4`. Dura parecchi minuti: lancialo in sottofondo e aspetta la fine. Non usare altri comandi `F` mentre gira: riscrivono la stessa cartella.
7. **Se cambiano solo i suoni:** rifai il mix, poi `F sound <id>` lo mette nel video in pochi secondi.
8. **Controlla:** `python3 .claude/skills/otto-animate/scripts/check_film.py <id>`, poi guarda le strisce attorno a ogni passaggio.

## Regole che non si saltano
- Ogni fotogramma dipende solo da `t`. Vietati `Math.random`, `Date`, timer e valori che si accumulano: usa `rnd(i)`.
- Ogni azione è agganciata a una parola: `at("s05","columns")`. Mai secondi scritti a mano.
- Il primo fotogramma è già vivo. L'ultimo torna al primo, se la storia lo permette.
- Niente di importante sopra y 290, sotto y 1230 o negli ultimi 130 pixel a destra: ci sono l'interfaccia e i sottotitoli.

## File in uscita
`film/film.js` (si modifica), `composition/` (si rigenera, non toccarla), `composition/renders/video.mp4`. In `scenes.json` non scrive nulla.

## Controlli prima di consegnare
- `check_film.py` senza difetti: scene legate alla voce, fotogrammi ripetibili, nessun tratto fermo, nessun bordo vuoto, accento visibile sulla parola chiave.
- A occhio: otto tentacoli, contorni uguali ovunque, nessun pezzo che attraversa un altro, il soggetto stacca dal fondo.

## Errori frequenti

| Sintomo | Soluzione |
|---|---|
| "la parola … non è nel copione" | Usa la parola come sta in `scenes.json`. Seconda volta che compare: `at("closing","you",1)` nel film, `closing.you#2` nei suoni |
| Angoli neri | La camera esce dal fondale: allargalo o riduci lo spostamento |
| Un tratto quasi fermo | Aggiungi un'azione secondaria motivata, non uno zoom |
| L'accento non si vede | L'azione è troppo piccola o parte in ritardo: anticipo più marcato, picco sulla parola |
| Render lento | Meno sfocature e luci; poligoni condivisi con `InstancedMesh` |
| "usa Math.random" | Sostituisci con `rnd(numero)` |

## Episodi vecchi
`bed` e `door` usano disegni SVG e modelli: `build.py`, `render.py`, `render_scene.py`, spiegati in `references/motore.md`. Non fare così gli episodi nuovi.
