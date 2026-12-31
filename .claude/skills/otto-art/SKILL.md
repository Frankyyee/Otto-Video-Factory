---
name: otto-art
description: "Prepara le immagini di un episodio di Otto: ritaglia quelle approvate in pezzi animabili, ricostruisce gli sfondi, disegna oggetti e luoghi in 3D cartone nello stile ufficiale. Da usare per creare, correggere o riusare elementi visivi della serie."
---

# otto-art

Le immagini approvate sono il punto di partenza, non un'ispirazione: si ritagliano e si muovono. Ciò che deve trasformarsi si costruisce in 3D con lo stesso contorno e la stessa luce.

## Quando usarla
- Servono le immagini di un episodio, o una sembra semplice, bianca, da icona.
- Serve un luogo, una persona o un oggetto da riusare.

**Non usarla** per movimento e montaggio (`otto-animate`) né per le clip generate (`otto-clips`).

## File in ingresso
`scenes.json` con i tempi, `production.md`, `brand/stile_otto.md`, `brand/otto-reference.png`, `brand/objects/`, `brand/plates/`, `library/`.

## Procedura
`X` = `python3 .claude/skills/otto-art/scripts/cutout.py`

1. **Guarda** i riferimenti approvati e leggi le sezioni 2, 5, 6 e 7 di `brand/stile_otto.md`.
2. **Decidi per ogni elemento:**

| Elemento | Come si fa |
|---|---|
| Otto, persone, luoghi già approvati | ritaglio: già pronti in `brand/plates/` |
| Oggetto che si trasforma, si apre, si smonta | 3D cartone nel film: `solid`, `box`, `sheet` |
| Tessuti, liquidi, aria | superfici piegate: `sheet` |
| Qualcosa che manca e non si può costruire bene | dillo al director: serve un'immagine nuova da approvare |

3. **Prima l'oggetto del 2150.** Se non è forte lui, non lo è il video. Deve avere una cosa chiaramente impossibile oggi, un perché per ogni pezzo (campo `tech`) e pochi elementi, tutti curati.
4. **Ritaglia:** `X cut immagine.png --on x,y x,y --off x,y --width 900 -o episodes/<id>/film/assets/nome.webp`. I punti `--on` stanno dentro il soggetto, `--off` sullo sfondo. Guarda la `-prova.jpg`: riccioli, dita, spazi fra i pezzi.
5. **Ricostruisci lo sfondo** dietro al soggetto tolto: `X empty immagine.png --mask nome-maschera.png -o sfondo.webp`
6. **Se qualcuno poggia su qualcosa:** `X profile nome.webp` scrive le curve del corpo, così l'oggetto lo tocca davvero.
7. **Prova dentro il film**, mai da sola: `film.py frames <id> --at … --full`. Un'immagine bella da sola può stonare accanto al resto.
8. **Conserva** ciò che serve ancora: luoghi e oggetti in `library/sets/`, fondali approvati in `brand/plates/`. Cancella `-maschera.png` e `-prova.jpg` quando hai finito.

## Perché un'immagine sembra povera, e come si corregge

| Si vede | Si corregge |
|---|---|
| Bianco piatto | Colore dell'ombra diverso da quello della luce, sfumatura leggera, riflesso su un lato |
| Forma da icona | Spessore vero, spigoli arrotondati, un secondo materiale, una cucitura o un bordo |
| Galleggia | Ombra a contatto più scura, un po' di colore del pavimento riflesso sotto |
| Si perde nello sfondo | Fondo più scuro o più tenue, controluce sul bordo |
| Vuota | Primo piano e sfondo, non altri oggetti al centro |
| Oggetto già in vendita | Manca l'impossibile: qualcosa che cambia forma, si alza o sparisce, e si vede lavorare. Sospeso solo se la storia dice che cosa lo regge |

## Controlli prima di consegnare
- Otto è identico a `brand/otto-reference.png`: otto tentacoli, chiave, sguardo severo.
- Contorni dello stesso spessore ovunque e una sola direzione della luce.
- Blu solo sui problemi, oro solo sulle soluzioni.
- A 200 pixel di larghezza si riconoscono oggetto e azione.

## File in uscita
`episodes/<id>/film/assets/`, `library/sets/`, `brand/plates/`.

## Errori frequenti

| Sintomo | Soluzione |
|---|---|
| Il ritaglio prende anche lo sfondo | Aggiungi punti `--off` proprio lì |
| Manca un pezzo | Aggiungi un punto `--on` su quel pezzo |
| Lo sfondo ricostruito è macchiato | Zona troppo grande: ricostruisci metà e specchia, o coprila con un primo piano |
| Mancano OpenCV o i modelli | `bash scripts/setup.sh`; serve l'accesso a huggingface.co la prima volta |

## Episodi vecchi
`bed` e `door` usano disegni SVG a livelli: `references/linguaggio-scene.md`, `library.py`, `lint_svg.py`, `render_preview.py`.
