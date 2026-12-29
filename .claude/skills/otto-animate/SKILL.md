---
name: otto-animate
description: "Anima e monta un episodio di Otto con HyperFrames partendo da scenes.json, audio e immagini, con sottotitoli e transizioni. Da usare per montare, rifare una scena o correggere ritmo, sottotitoli e movimenti."
---

# otto-animate

Monta il video da `scenes.json`, disegni e audio usando sette modelli già pronti. Non si scrivono animazioni per un singolo episodio: se un modello non basta, si migliora per tutti.

## Quando usarla
- Voce, disegni e apertura sono pronti e serve il video.
- Una scena è cambiata, un sottotitolo o una transizione non funzionano.

**Non usarla** per cambiare testo, voce o disegni: correggi con la skill giusta e poi rimonta.

## File in ingresso
`scenes.json`, `assets/*.svg`, `audio/mix.wav`, `hook/hook.html`, `config.json`, `brand/`.

## Procedura
1. **Componi:** `python3 .claude/skills/otto-animate/scripts/build.py <id>`
   Genera `composition/index.html` e una composizione per scena. La durata sta scritta lì, perché HyperFrames non la può ricevere da una variabile.
2. **Controlla e rendi:** `python3 .claude/skills/otto-animate/scripts/render.py <id>`
   Esegue `hyperframes check`; se ci sono errori si ferma, altrimenti crea `composition/renders/video.mp4`. Con `--quality draft` è una prova.
3. **Guarda i fotogrammi**, non solo l'esito: `npx hyperframes snapshot --review` dentro `composition/`, oppure le tavole di `qc.py`.
4. **Per correggere una scena sola:** `python3 .claude/skills/otto-animate/scripts/render_scene.py <id> s04`, guarda `renders/s04.mp4`, poi aggiungi `--splice` per inserirla nel video.

## I modelli

| Modello | Che cosa aggiunge da solo |
|---|---|
| `object-build` | caduta in sequenza e polvere sotto ogni pezzo |
| `problem-hit` | lampo blu, onda e scossa della camera sulla parola chiave |
| `fix-snap` | raggi d'oro e piccolo avvicinamento quando il pezzo si aggancia |
| `cutaway` | guscio che svanisce, camera più vicina, velo ai bordi |
| `time-jump` | cerchio che si apre dall'oggetto e cambia il mondo intorno |
| `future-2050` | pulviscolo che sale e luce calda |
| `end-loop` | l'oggetto resta fermo, torna il museo, l'ultimo fotogramma è il primo |

Regole del movimento, struttura del motore e come aggiungere un modello: `references/motore.md`.

## Sottotitoli
1-3 parole, spezzate su punteggiatura e pause. Fraunces 800, 88 px, mai sotto 64. Testo scuro con bordo avorio: resta leggibile su qualsiasi fondo. La parola detta è in rame. Centrati tra y 1350 e 1465.

## File in uscita
`composition/` (rigenerabile, non si modifica a mano), `composition/captions.json`, `composition/check.json`, `composition/renders/video.mp4`. In `scenes.json` non scrive nulla.

## Controlli prima di consegnare
- `check`: zero errori. Leggi anche gli avvisi: `outside_safe_zone` è atteso, perché HyperFrames usa margini più prudenti dell'area libera scelta in `config.json`.
- L'azione principale cade entro 100 ms dalla parola chiave.
- Nessun salto tra una scena e l'altra; direzione delle spinte sempre uguale (a sinistra nel passato, in alto verso il futuro).

## Errori frequenti

| Sintomo | Soluzione |
|---|---|
| "Manca l'apertura" o "audio/mix.wav" | Esegui la skill indicata nel messaggio |
| Una scena resta vuota | Errore JavaScript: leggi `composition/check.json`, sezione `runtime`. Di solito un `data-act` sbagliato: esegui `lint_svg.py` |
| "Segnaposto non riempiti" | Un modello contiene un `{{NOME}}` che `compose.py` non conosce |
| Scena corretta ma video vecchio | Hai rifatto `build.py` senza `render.py` o `--splice` |
| Render lento o interrotto | Chiudi altri programmi: usa fino a 4 processi, circa 1-2 minuti per video |
