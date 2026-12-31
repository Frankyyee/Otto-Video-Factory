# Dividere in scene

Lo schema completo è in `otto-produce/assets/scenes.schema.json`. Un esempio vero è in `assets/scenes.example.json`.

## Quante e quanto lunghe
- 12-16 scene più apertura e chiusura. Una scena dura quanto la sua frase: 4-13 parole, circa 1,8-5 secondi.
- Una scena = un problema oppure una soluzione. Se la frase ha due immagini ("stretch ropes, and lay straw"), possono stare insieme solo se la seconda si aggiunge alla prima.
- Oltre 5 secondi serve un secondo movimento visibile: indicalo in `visual`.

## Scegliere il modello

| `template` | Quando | Che cosa scrivere in `visual` |
|---|---|---|
| `object-build` | nasce una versione | i pezzi, in ordine di montaggio |
| `problem-hit` | la frase inizia con "But" | la causa (sarà blu) e che cosa fa all'oggetto |
| `fix-snap` | la frase inizia con "So" | il pezzo nuovo e quale problema elimina |
| `cutaway` | bisogna vedere dentro | che cosa appare e le una o due indicazioni |
| `time-jump` | si passa a oggi o al futuro | l'oggetto che resta fermo, i due mondi intorno |
| `future-2050` | parte immaginata | che cosa sparisce o si alleggerisce |
| `end-loop` | solo la chiusura | è fisso |

Alterna: mai più di due scene di fila con lo stesso modello. La sequenza deve essere diversa dagli ultimi episodi: `qc.py` la confronta.

## Campi che contano
- `key_word`: la parola su cui cade l'azione. Una sola, presente nella narrazione, meglio un verbo o la parola che si vede. Evita le prime due parole della frase: serve almeno mezzo secondo per preparare il gesto.
- `visual`: una o due frasi concrete in inglese, che `otto-art` disegnerà. Descrivi ciò che si vede, non ciò che significa.
- `on_screen_text`: una data o una parola, massimo 18 caratteri, solo quando aggiunge qualcosa. Nella prima scena immaginata scrivi `IMAGINED`.
- `sfx`: massimo uno, solo su un movimento visibile. Nomi: `python3 .claude/skills/otto-art/scripts/library.py search sfx`.
- `structure`: sempre `today-to-2150`. Le scene che presentano una miglioria hanno il campo `tech`, spiegato in `perche-e-tecnologia.md`.
- `period`: `present` per l'oggetto di oggi e per ciò che esiste o è stato provato, `future` per ciò che è immaginato. Al massimo una scena `past`. Ogni scena `present` ha almeno un `fact_refs`, tranne il `time-jump`.
- Il `time-jump` che passa al futuro ha `period: present`: è l'ultima scena di oggi.
- `hold`: `true` solo se la scena deve restare quasi ferma di proposito.
- `hook.variant`: lascia `auto`. L'inquadratura la sceglie `otto-hook`.
