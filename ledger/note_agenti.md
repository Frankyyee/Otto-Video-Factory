# Note tra agenti

Cose da sistemare quando si migliorerà l'agente indicato. Chi risolve una nota la toglie.

## story-writer
- `story_check.py` accetta fonti inventate come `example.com`: conta i siti, non li apre.

## script-writer
- `chain_check.py` accetta immagini che non si possono disegnare ("comfort improves", "Technology wins").
- `bed-2150`: la parola "numb" (s13) parla di nervi compressi, i fatti (F8) di sangue. Da rivedere se si trova una fonte migliore.
- I modelli delle scene (`object-build`, `problem-hit`…) servono solo ai vecchi episodi. Per i film contano parola chiave e azione visibile.

## editor
- Le scene di `bed` e `door` sono icone piatte su fondi pallidi, quasi sempre viste di lato, con frecce al posto dell'azione. Non prenderle a modello.

## capo
- Dopo il sì a una spesa va acceso `final_enabled` in `config.json`, altrimenti nulla parte.
- `prova_passaggi.py` usa i file veri di `bed-2150` e si aspetta che non abbia ancora i voti: ora che li ha, fallisce su "video senza voti". Serve un episodio di prova pulito.

## director
- `final/video.mp4` di un film pesa circa 110 MB e GitHub non lo accetta: decidere una copia più leggera per i video approvati.

## Stile, da decidere con Francesco
- `stile_otto.md`, sezione 10: il prompt principale chiede ancora oggetti sospesi. Sezioni 5 e 6: "prima versione", mentre si parte dall'oggetto di oggi.
- `letto-2150.jpg` è "approvato" in `stile_otto.md` e "proposta" in `STATO.md`.
