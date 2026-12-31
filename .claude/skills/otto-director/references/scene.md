# Dividere in scene

Lo schema completo è in `otto-produce/assets/scenes.schema.json`. La forma dei campi è in `assets/scenes.example.json`.

## Quante e quanto lunghe
- 12-16 scene più apertura e chiusura. Una scena dura quanto la sua frase: 4-16 parole, circa 1,6-5 secondi.
- Una scena = un problema oppure una soluzione. Se la frase ha due immagini ("stretch ropes, and lay straw"), possono stare insieme solo se la seconda si aggiunge alla prima.
- Oltre 5 secondi serve un secondo movimento visibile: indicalo in `motion`.

## Le cinque cose che ogni scena deve dire
Valgono anche per `hook` e `closing`.

| Che cosa | Campo | Come si scrive |
|---|---|---|
| Voce | `narration` o `line` | la frase, in inglese |
| Che cosa si vede | `visual` | il quadro, in inglese: soggetto, dove, il dettaglio che conta. Si può disegnare |
| Che cosa si muove | `motion` | **un** movimento principale, in inglese: chi, da dove a dove, quando rispetto alla voce. Se la scena supera circa 5 secondi, un secondo movimento introdotto da "then" |
| Ritmo | `pace` | `fast` si accumula, si colpisce, si scherza; `steady` si procede; `slow` una cosa pesa. Il video è svelto: **almeno 5 `fast` e al massimo 5 `slow`** |
| Importanza | `importance` | `alta`, `media`, `bassa`: quanto il video perde se questa scena è mediocre |

- **Ritmo:** mai più di tre scene di fila con lo stesso valore, e una `fast` prima del colpo più forte. Il contrasto si sente, la velocità costante no.
- **Importanza:** da 3 a 4 `alta` in tutto, apertura compresa, e almeno 3 `bassa`. Il director decide dove spendere leggendo questo campo: se tutto è importante, non gli serve. Di solito `alta` è l'apertura, la miglioria più forte, l'oggetto finale.
- In `visual` e `motion` niente strumenti, prompt o tecniche di montaggio.

Esempio:
```
"narration": "You lean back. It was already there.",
"visual": "Side view. A person sits on one thin steel ribbon, no legs, anchored to the floor at a single point.",
"motion": "On 'already' the ribbon has curled up behind the back. The person stays still for one long second, then leans.",
"pace": "slow",
"importance": "alta"
```

## Scegliere il modello

| `template` | Quando | Che cosa scrivere in `visual` |
|---|---|---|
| `object-build` | nasce una versione | i pezzi, in ordine di montaggio |
| `problem-hit` | nasce un problema | la causa (sarà blu) e che cosa fa all'oggetto |
| `fix-snap` | arriva una soluzione | il pezzo nuovo e quale problema elimina |
| `cutaway` | bisogna vedere dentro | che cosa appare e le una o due indicazioni |
| `time-jump` | si passa a oggi o al futuro | l'oggetto che resta fermo, i due mondi intorno |
| `future-2050` | parte immaginata | che cosa sparisce o si alleggerisce |
| `end-loop` | solo la chiusura | è fisso |

Alterna: mai più di due scene di fila con lo stesso modello. La sequenza deve essere diversa dagli ultimi episodi: `qc.py` la confronta.

## Campi che contano
- `key_word`: la parola su cui cade l'azione. Una sola, presente nella narrazione, meglio un verbo o la parola che si vede. Evita le prime due parole della frase: serve almeno mezzo secondo per preparare il gesto.
- `on_screen_text`: una data o una parola, massimo 18 caratteri, solo quando aggiunge qualcosa. Nella prima scena immaginata scrivi `IMAGINED`; dove l'oggetto è finito, `2150 AD`.
- `sfx`: massimo uno, solo su un movimento visibile. Nomi: `python3 .claude/skills/otto-art/scripts/library.py search sfx`.
- `structure`: sempre `today-to-2150`. Le scene che presentano una miglioria hanno il campo `tech`, spiegato in `perche-e-tecnologia.md`.
- `period`: `present` per l'oggetto di oggi e per ciò che esiste o è stato provato, `future` per ciò che è immaginato. Al massimo una scena `past`. Ogni scena `present` ha almeno un `fact_refs`, tranne il `time-jump`.
- Il `time-jump` che passa al futuro ha `period: present`: è l'ultima scena di oggi.
- `hold`: `true` solo se la scena deve restare quasi ferma di proposito, come il silenzio.
- **Se nessun fatto copre una scena `present`,** cita il più vicino e scrivi che cosa manca in `script.md`, `## Facts to check`. Non blocca il lavoro: il director lo gira allo story-writer.
- `hook.variant`: lascia `auto`. L'inquadratura la sceglie `otto-hook`.
