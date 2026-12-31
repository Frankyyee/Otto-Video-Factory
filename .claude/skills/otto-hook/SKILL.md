---
name: otto-hook
description: "Crea l'apertura di 5 secondi di un episodio di Otto: oggetto del 2150, chiave che si accende, ingresso nell'oggetto e ritorno indietro nel tempo. Da usare per generare o rifare l'inizio di un video."
---

# otto-hook

Costruisce i primi 5 secondi: l'oggetto del 2150 già in movimento, la chiave che si accende, Otto che si comprime ed entra. L'ultimo fotogramma è identico al primo della scena seguente.

## Quando usarla
- Serve l'apertura di un episodio, o va rifatta con un'altra inquadratura.
- È cambiato l'oggetto del 2150 o la prima scena.

**Non usarla** per cambiare la frase (`otto-director`), il disegno dell'oggetto (`otto-art`) o altre scene (`otto-animate`).

## File in ingresso
`scenes.json` con tempi e immagini, `assets/object-2050.svg`, il disegno della prima scena, `brand/otto/otto.svg`, `library/museum/stage.svg`.

## Procedura
1. **Costruisci:** `python3 .claude/skills/otto-hook/scripts/build_hook.py <id>`
   Con `hook.variant: "auto"` sceglie la prima inquadratura non usata negli ultimi tre episodi: due aperture uguali di fila sembrano lo stesso video.
2. **Controlla:** `python3 .claude/skills/otto-hook/scripts/check_hook.py <id>`
3. **Guarda** `episodes/<id>/hook/preview/sheet.png`. Il dettaglio strano deve vedersi subito e non essere coperto da Otto.
4. Se l'inquadratura non valorizza l'oggetto, prova un'altra: `build_hook.py <id> --list`, poi `build_hook.py <id> --variant pullback`. Per renderla definitiva, `otto-director` la scrive in `hook.variant`.

## Sequenza

| Secondi | Che cosa succede |
|---|---|
| 0-3 | L'oggetto respira dal primo fotogramma, la camera si muove piano |
| 3-3,7 | La chiave si accende, lo sguardo di Otto va all'oggetto |
| 3,7-4,6 | Otto si allunga come un vero polpo ed entra nel punto `data-lock` |
| 4,2-4,94 | Da quel punto si apre un'iride: dentro c'è già la prima scena, ferma al suo primo fotogramma |

## File in uscita
`hook/hook.html`, `hook/hook.json` (inquadratura e tempi), `hook/preview/`. In `scenes.json`: solo `hook.clip`.

## Controlli prima di consegnare
`check_hook.py` li misura su fotogrammi veri: 5,0 s ±0,1; frase completa; movimento entro 0,3 s; chiave che si accende; differenza tra l'ultimo fotogramma e il primo della scena seguente sotto 1,0 su 255.
A occhio: otto tentacoli, nessuno fuso; sguardo severo; oggetto riconoscibile in piccolo.

## Nuove inquadrature
Un file JSON in `assets/variants/`: posizione e scala di Otto (`otto`) e dell'oggetto (`object`), pedana (`dais`), chi sta davanti (`front`), camera (`cam`: tempo, scala, x, y del punto al centro). `tall` contiene i valori diversi per oggetti alti, come una porta: si attiva da solo quando l'oggetto supera y 760. Vale per tutti gli episodi, quindi provala con almeno due oggetti.

## Clip generate
Mai nell'apertura: il motivo è in `references/kling-final.md`. Per le altre scene c'è la skill `otto-clips`.

## Errori frequenti

| Sintomo | Soluzione |
|---|---|
| "salto nell'aggancio" | La prima scena è stata modificata dopo: riesegui `build_hook.py` |
| "movimento quasi invisibile" | Aggiungi `bob` o `breathe` in `object-2050.svg` |
| Otto copre il dettaglio strano | Cambia inquadratura, oppure alza `otto.y` e usa la pedana |
| "già negli ultimi tre episodi" | Usa una di quelle elencate nel messaggio o `auto` |
| Otto entra nel punto sbagliato | Imposta `data-lock="x,y"` sulla radice di `object-2050.svg` |
