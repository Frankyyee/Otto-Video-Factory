---
name: otto-art
description: "Disegna in SVG gli oggetti, i personaggi e gli ambienti di un episodio di Otto, nello stile ufficiale e già divisi in livelli animabili. Da usare per creare, correggere o riusare elementi visivi della serie."
---

# otto-art

Disegna una scena SVG per ogni momento del racconto, con i pezzi già separati e le istruzioni di movimento scritte accanto. Il montaggio la anima senza codice nuovo.

## Quando usarla
- Servono i disegni di un episodio, o uno va corretto.
- Serve un elemento riutilizzabile: persona, luogo, oggetto del museo.

**Non usarla** per cambiare tempi, sottotitoli o transizioni (`otto-animate`), né per l'inquadratura dell'apertura (`otto-hook`).

## File in ingresso
`episodes/<id>/scenes.json` con i tempi già scritti da `otto-voice`, `brand/stile_otto.md`, `brand/tokens.css`, `library/index.json`.

## Procedura
1. **Leggi** `references/linguaggio-scene.md`: coordinate, gruppi obbligatori, azioni. È il contratto con il montaggio. Per lo stile leggi le sezioni 2, 5, 6 e 7 di `brand/stile_otto.md`.
2. **Elenca** per ogni scena gli elementi necessari. Cerca prima quelli pronti: `python3 .claude/skills/otto-art/scripts/library.py search bed night`.
3. **Disegna prima l'oggetto del 2050** in `episodes/<id>/assets/object-2050.svg`. Compare in apertura, nell'ultima scena futura e in chiusura: se non è forte lui, non lo è il video. Il dettaglio strano sta al centro, con spazio vuoto attorno.
4. **Fissa la griglia dell'oggetto:** stesso centro, stesso ingombro, stessi punti d'appoggio in tutte le versioni. Così passato, oggi e 2050 si trasformano l'uno nell'altro senza salti.
5. **Disegna le scene** `s01.svg`, `s02.svg`… Una scena che continua la precedente parte da dove l'altra è finita: stessi pezzi, stesse posizioni. I pezzi ripetuti vanno in `assets/parts/` o in `library/` e si richiamano con `data-include`.
6. **Collega e controlla:**
   ```
   python3 .claude/skills/otto-art/scripts/library.py assign <id>
   python3 .claude/skills/otto-art/scripts/lint_svg.py <id>
   python3 .claude/skills/otto-art/scripts/render_preview.py <id>
   ```
7. **Guarda davvero** `assets/preview/sheet.png` (inizio, azione, fine di ogni scena) e `assets/preview/small.png` (a 200 pixel). Apri a grandezza piena almeno tre scene, compreso l'oggetto del 2050 in `closing.png`. Correggi e ripeti finché la storia si capisce senza audio.
8. **Registra** ciò che può servire ancora: `library.py add file.svg --id places/forge --tags forge,past --description "…"`.

## File in uscita
`episodes/<id>/assets/s*.svg`, `object-2050.svg`, eventuali `parts/`, `preview/`. In `scenes.json`: solo `assets`.

## Controlli prima di consegnare
- `lint_svg.py` senza errori: colori di palette, gruppi del modello, niente testo o immagini, meno di 300 KB.
- A 200 pixel si riconoscono oggetto e azione.
- L'oggetto del 2050 si capisce senza spiegazioni.
- Il blu compare solo sui problemi, l'oro solo sulle soluzioni.
- Le persone si posano o si alzano con calma: se cadono dall'alto diventano comiche e la tensione si rompe.
- Niente di importante sopra y 420 (c'è l'etichetta) né sotto y 1230 (ci sono i sottotitoli).

## Errori frequenti

| Sintomo | Soluzione |
|---|---|
| Un pezzo sparisce o parte dal punto sbagliato | Manca `data-pivot`, oppure il `transform` è sullo stesso gruppo di `data-act`: mettili su due gruppi annidati |
| "comandi diversi" in una fusione | `d` e `data-to` devono avere gli stessi comandi nello stesso ordine: dividi una curva in due |
| Salto tra due scene | La seconda non parte dallo stato finale della prima: copia le posizioni dopo le `move` |
| Tutto fermo a metà scena | Aggiungi un movimento continuo leggero: `breathe`, `bob`, `pulse` |
| Il disegno sembra un'icona | Aggiungi una sola ombra e un solo riflesso per materiale, non altri dettagli |
| L'etichetta copre un arredo | Sposta l'arredo di lato, non l'etichetta |
