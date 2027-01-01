# Ogni novità si spiega: perché, tecnologia, vantaggio

Decisione di Francesco (31 dicembre 2026): tutto ciò che è nuovo nell'oggetto deve avere un motivo, e il video deve spiegare anche la tecnologia usata e che cosa migliora. Vale per `story-writer` e `script-writer`.

## Le quattro risposte
| Domanda | Buona risposta | Risposta da rifare |
|---|---|---|
| **Perché serve?** | I motori ronzano e ti svegliano | Per essere più moderno |
| **Che tecnologia è?** | Muscolo artificiale | Tecnologia avanzata, intelligenza artificiale, nanotecnologia |
| **Come funziona?** | La corrente stringe un anello attorno a un gel morbido, e il gel si allunga | Si adatta in modo intelligente |
| **Che cosa migliora?** | Si muove senza rumore | È migliore |

Se "come funziona" non si può disegnare con tre pezzi e una freccia, la spiegazione non è ancora pronta.

## Da dove viene la tecnologia
1. **Parti da una tecnologia vera:** in commercio, in laboratorio o in uno studio. Cercala sul web e mettila in `facts.md` con due fonti.
2. **Portala avanti di 120 anni:** più piccola, più silenziosa, più diffusa. Il principio fisico resta lo stesso.
3. **Dichiara lo stato:** `exists` (si compra), `prototype` (provata in laboratorio), `imagined` (immaginata partendo da un principio vero).
4. **Una tecnologia per miglioria.** Due insieme non si capiscono in 60 secondi.
5. **Rispetta la gravità.** Se qualcosa sta sospeso, spiega che cosa lo regge e perché conviene. Se poggiato funziona uguale, poggialo.

"Smart", "AI", "nano" e "quantum" non sono spiegazioni: sono etichette. Scrivi che cosa si muove, si scalda, si stringe, si ricorda.

## In `story.md`, sezione Evolution
Sotto ogni miglioria quattro righe, in inglese. `story_check.py` rifiuta la storia se ne manca una.
```
3. [future] motors hum and wake you -> artificial muscles lift every column -> a bed this close traps your heat
   - Why: you wake up because a thousand small motors are never truly quiet
   - Technology: artificial muscle, a soft gel inside a gold ring
   - How: current runs into the gold ring > the ring squeezes the gel > the gel can only grow taller > the column lifts you
   - Better: the bed moves with you and makes no sound
```

## In `scenes.json`
Usa `"structure": "today-to-2150"`. Nella scena che presenta la miglioria compila `tech`:
```json
"tech": {"why": "motors hum and wake you", "name": "artificial muscle", "how": "current makes a gold ring squeeze soft gel, so the gel grows taller", "better": "silent movement", "word": "gel", "status": "imagined"}
```
- `word` è la parola della narrazione in cui la tecnologia **si sente**. `validate.py` controlla che ci sia.
- Il perché di solito è la scena del problema, subito prima. Il vantaggio può stare in tre parole: *No sound.*
- `on_screen_text` può mostrare il nome della tecnologia: *ARTIFICIAL MUSCLE*. Massimo 18 caratteri.
- `visual` deve mostrare il meccanismo mentre lavora, di solito in uno spaccato (`cutaway`).

## Quanto spazio
Con 180-195 parole bastano **4 o 5 migliorie**. Meglio quattro capite che sei elencate. Schema di una miglioria, circa 35 parole, con i quattro compiti di `scrittura.md`:

> *A thousand motors hum, and you wake.* (problem) *So motors became muscles.* (invention) *Current tightens a gold ring. It squeezes soft gel, and the gel rises.* (how) *No sound.* (result)

## Prova finale
Copri la voce e indica un pezzo qualsiasi dell'oggetto finale. Una persona che ha visto il video sa dire perché c'è e come funziona? Se no, manca una scena o c'è un pezzo di troppo.
