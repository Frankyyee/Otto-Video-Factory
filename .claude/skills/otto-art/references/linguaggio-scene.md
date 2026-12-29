# Il linguaggio delle scene

Ogni scena è un SVG `viewBox="0 0 1080 1920"`. Il montaggio aggiunge da solo fondo dell'epoca, camera, etichetta, effetti e sottotitoli.

## Coordinate
- **Terra:** y 1212. L'oggetto ci poggia sopra, con un'ombra: `<ellipse cx="540" cy="1216" rx="430" ry="20" fill="var(--contorno)" opacity=".28"/>`.
- **Zona dell'oggetto:** x 130-950, y 430-1212, centro x 540. Riempila: un oggetto piccolo al centro sembra perso.
- **Sotto y 1212** solo terreno o ciò che sale da sotto. I sottotitoli stanno tra y 1350 e 1465.

## Tratto e colore
- Classi: `class="o"` contorno 10, `class="o2"` contorno 6, `class="l"` solo linea (aggiungi `stroke` e `stroke-width`).
- Colori solo `var(--nome)` da `brand/tokens.css`. Un materiale = base + una ombra + al massimo un riflesso.
- Una linea colorata con contorno si fa con due tracciati uguali: sotto `var(--contorno)` più spesso, sopra il colore.
- Tracciati solo con comandi maiuscoli `M L H V C Q Z`.

## Gruppi obbligatori

| Modello | `id` richiesti |
|---|---|
| `object-build` | `part-1`, `part-2`, `part-3`… (almeno 3), in ordine di montaggio |
| `problem-hit` | `obj` ciò che subisce, `threat` la causa, in blu |
| `fix-snap` | `obj`, `fix` il pezzo nuovo |
| `cutaway` | `inside`, uno o due `callout-1`, `callout-2`; facoltativo `shell`, che svanisce |
| `time-jump` | `obj` fermo, `world-a`, `world-b` (può essere vuoto: arriva il fondo dell'epoca seguente) |
| `future-2050` | `obj` |
| `object-2050.svg` | `obj` |

I pezzi senza `data-act` ricevono il movimento predefinito del modello. Se dentro il gruppo c'è già un'azione d'ingresso, il predefinito non si aggiunge.

## Azioni: `data-act`
`verbo(argomenti)@quando~durata`, separate da `;`.

**Quando** è l'istante in cui l'azione *finisce* (l'impatto): `key` (parola chiave), `word:legs`, `start`, `end`, `50%`, secondi, con `+0.2` o `-0.3`. Senza `@` vale `key`.

| Entrare | |
|---|---|
| `drop(altezza)` | cade e si assesta. Per oggetti pesanti, mai per persone |
| `rise(dist)` `slide(dx,dy)` | sale o arriva di lato |
| `pop` `grow` `growx` | nasce dal centro, dal basso, da sinistra |
| `draw` | la linea si disegna (solo tracciati con stroke) |
| `wipe(up\|left\|right\|down)` | si scopre in quella direzione: liquidi, terra, luce |
| `fade` | appare. Per una persona: `drop(110)@key; fade@key-0.2~0.3` |

| Cambiare | |
|---|---|
| `move(x,y)` `rot(gradi)` `scale(sx,sy)` | si sposta, ruota, cambia misura |
| `bend(x0,x1,giù)` oppure `bend(x0,x1,da,a)` | piega tutto ciò che sta tra x0 e x1: corde, assi, materassi |
| `morph` | fonde `d` in `data-to`, sul gruppo o sul tracciato |
| `dim(opacità)` `out(fade\|drop\|rise\|pop)` | si spegne, esce |

| Restare vivo | |
|---|---|
| `breathe(quanto,periodo)` `bob(px,periodo)` `sway(gradi,periodo)` | respiro, galleggiamento, oscillazione |
| `pulse(min,max,periodo,fase)` `flow(velocità)` | luce che pulsa, tratteggio che scorre |
| `jitter(px)@key` `spin(secondi)` `drift(px)` | tremito dal colpo in poi, rotazione, deriva lenta |
| `turn(secondi,fase)` | gira attorno a un asse verticale: porta girevole, moneta, insegna |

Più azioni sullo stesso gruppo si sommano. `data-pivot="x,y"` è il punto fermo di rotazione e scala; se manca si usa il centro in basso.

**Attenzione:** non mettere `transform` e `data-act` sullo stesso gruppo. Usa un gruppo dentro l'altro.

## Riuso
`<g id="sleeper" data-include="library/characters/sleeper.svg" transform="translate(220 930)"/>` inserisce il contenuto del file. Il percorso si cerca accanto al disegno e poi dalla cartella del progetto.

## Profondità, camera, giunzioni
- `data-depth="0.7"` su un gruppo di primo livello: si muove meno della camera, quindi sembra lontano. I luoghi in `library/places/` ce l'hanno già.
- Sulla radice `<svg>`: `data-cam="1.3,0,-120"` cambia l'arrivo della camera (scala, x, y); `data-seam="left|up|fade"` forza la transizione d'ingresso; in `object-2050.svg` `data-lock="540,1040"` è il punto in cui Otto entra: mettilo sul dettaglio strano.
- Se due scene vicine usano luoghi diversi il montaggio passa con una spinta laterale; se il luogo è lo stesso, con una dissolvenza sull'oggetto fermo.

## Esempio minimo, `problem-hit`
```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920">
  <g data-include="library/places/cabin.svg"/>
  <ellipse cx="540" cy="1216" rx="430" ry="20" fill="var(--contorno)" opacity=".28"/>
  <g id="obj" data-act="bend(170,872,84)@key"> … </g>
  <g id="threat" data-act="slide(0,-120)@key~0.35; bob(9,0.9)@key+0.2">
    <path d="M505 640 H555 V730 H600 L530 810 L460 730 H505 Z" fill="var(--blu)" class="o"/>
  </g>
</svg>
```
Per vedere scene complete, apri `episodes/bed/assets/`, se c'è.
