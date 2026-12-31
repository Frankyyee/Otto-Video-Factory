# Come si scrive `film/film.js`

```js
import { THREE, track, hit, script, toon, solid, box, sheet, cutout, pins, glow, motes, shadow, rnd } from "./assets/js/otto-set.js";
import { makeMuseum, images as museumImages } from "./sets/museum.js";
export const images = { ...museumImages, sleeper: "film/sleeper.webp" };   // immagini da caricare
export const data = { body: "film/sleeper.json" };                          // dati, facoltativi
export default function film({ T, D, S }) {      // T immagini, D dati, S tempi della voce
  const { at, start, end, key } = script(S);
  const drop = track(3, [at("s01", "bed"), 0, 0.5, "in"]);                  // arriva a 0 sulla parola "bed"
  return {
    shots: [{ from: 0, scene, draw(t) { bed.position.y = drop(t); }, cam: (t) => [0, 1, 1.1, 3, 0] }],
    cuts:  [{ at: start("s01"), d: 0.75, kind: "iris", origin: [x, y, 0] }],
    tags:  [["TODAY", start("s01") + 0.5, end("s01") - 0.2]],               // etichetta in alto
  };
}
```
Nell'episodio i file di `film/assets/` si chiamano `film/…`, quelli di `brand/plates/` `plates/…`, quelli di `library/sets/` `./sets/…`.

## Misure
Zoom 1 mostra 19,2 unità in altezza e 10,8 in larghezza; un'unità è 100 pixel. Il centro è (0,0). I colori scritti sono quelli che si vedono.

## Il tempo
| Cosa | Uso |
|---|---|
| `at("s05","columns")` | istante della parola; terzo valore `1` per la seconda volta che compare |
| `key("s05")`, `start("s05")`, `end("s05")` | parola chiave, inizio, fine della scena |
| `track(v0, [arrivo, valore, durata, curva], …)` | valore nel tempo: l'arrivo è l'impatto. Curve: `io ioo out in lin spring antic` |
| `hit(t, istante, durata)` | colpo che si spegne: scosse, lampi |
| `rnd(i)` | numero "a caso" sempre uguale |

## I pezzi
| Pezzo | Per che cosa |
|---|---|
| `solid(geo, toon({…}), {line})` | oggetti 3D con contorno. `toon`: `color`, `color2`+`grad` sfumatura, `spec` lucido, `glow`+`glowAmt`, `wood`. `.alpha(a)` li fa sparire |
| `box(w,h,d,r)` | scatola con spigoli arrotondati |
| `sheet({…}).set(x0,x1,alto,basso,t,alpha)` | superfici che si piegano: materassi in sezione, coperte, liquidi |
| `cutout(img,{width})` + `.warp(pins([…]))` | un'immagine approvata mossa come una marionetta. Un perno: `x,y,rx,ry` zona, `rot,dx,dy,sx,sy` movimento |
| `plate(img, larghezza)` | fondale dipinto; `u.blur` 0-6 lo allontana, `u.tint` lo colora, `u.sat` toglie colore |
| `glow`, `beam`, `motes`, `shadow` | luce, fasci, pulviscolo, ombra a contatto |
| `light` | una luce sola per tutta la scena: è ciò che tiene insieme i pezzi |

Molti pezzi uguali: `THREE.InstancedMesh`, come le colonne di `bed-2050`.

## Camera e passaggi
`cam(t)` restituisce `[x, y, zoom, inclinazione, giro, rollio]` in gradi. Due inquadrature consecutive nello stesso luogo usano la stessa funzione, così il movimento non si spezza.
`kind`: `iris` (si apre da `origin`), `left` e `up` (spinta con scia), `light` (la luce attraversa e lascia il nuovo mondo), `blend` (solo per collegare due viste quasi uguali). `pre`: quanta parte del passaggio sta prima di `at`, da 0 a 1.

Meglio di qualsiasi passaggio: lo stesso oggetto resta in scena e cambia, come il letto di `bed-2050`, che si sposta da un mondo all'altro.

## L'ordine giusto
1. Scrivi `w`: tutti gli istanti della storia in un solo elenco, ognuno con la sua parola.
2. Scrivi `state(t)`: che forma ha l'oggetto in ogni istante. Un solo stato che scorre, non scene separate.
3. Scrivi la camera. 4. Aggiungi le conseguenze: ombra, aria, stoffa, luce. 5. Guarda le strisce.

## Trappole già incontrate
- **Il vuoto durante una trasformazione.** Il pezzo vecchio svanisce prima che arrivi il nuovo e il corpo resta sospeso. Il nuovo nasce alla stessa altezza, davanti al vecchio. Controlla ogni trasformazione con un fotogramma ogni 0,12 s.
- **Un pezzo trasparente che copre.** Un oggetto quasi invisibile nasconde ancora ciò che ha dietro: spostalo indietro in `z` mentre svanisce.
- **La frase con due verbi.** "You turn, all night" chiede più movimenti, uno per parola, non uno solo e poi l'attesa.
- **La figura ritagliata non si gira.** Può oscillare, piegarsi, spostarsi. Se la storia chiede di più, è una clip da proporre al director.
