---
name: otto-director
description: "Progetta e scrive un episodio della serie di Otto: difetti dell'oggetto di oggi, evoluzione fino al 2150, ricerca verificata, script in inglese e scenes.json. Da usare quando si chiede un nuovo episodio, uno script, un'idea di oggetto o la revisione di un testo della serie."
---

# otto-director

Parte dall'oggetto di oggi, ne mostra i difetti e lo migliora fino a quello del 2150. Produce il testo e la scaletta visiva, senza toccare audio, disegni o montaggio.

## Quando usarla
- Serve un nuovo episodio, uno script, un'idea di oggetto, una nuova apertura o chiusura.
- `otto-voice` ha rimandato il testo indicando quante parole aggiungere o togliere.

**Non usarla** per rifare voce, tempi, immagini o montaggio: sono di `otto-voice`, `otto-art`, `otto-animate`. Per il video completo parti da `otto-produce`.

## File in ingresso
`brand/BIBLE.md`, `brand/continuity.md`, gli ultimi 10 `episodes/*/scenes.json`, `config.json` (numero di parole). `assets/scenes.example.json` mostra la forma dei campi, non lo stile. `bed` e `door` usano la struttura vecchia, che partiva dalla storia: non imitarla.

**Chi fa che cosa:** i passi 1-3 e l'evoluzione in `story.md` sono dell'agente `story-writer`; dal passo 4 in poi lavora `script-writer`, a storia approvata.

## Procedura
Tutti i comandi si lanciano dalla cartella principale.

1. **Leggi** la bibbia, il registro di continuità e gli episodi recenti. Annota aperture, passaggi al futuro e chiusure già usati: non si ripetono.
2. **Crea la cartella:** `python3 .claude/skills/otto-director/scripts/new_episode.py <id>`. Se esiste già, non sovrascrive nulla.
3. **Ricerca** sul web: difetti misurati dell'oggetto di oggi, soluzioni già in commercio, e almeno un prototipo o uno studio reale che indichi il futuro. Scrivi `facts.md` nel formato di `references/ricerca.md`: due siti diversi per ogni fatto. Un fatto incerto si toglie o si riscrive in modo prudente, perché una data sbagliata toglie credibilità a tutto il video.
4. **Oggetto del 2150:** se `story.md` è approvato, è già deciso. Altrimenti inventane tre e vota ciascuno da 1 a 5: si riconosce subito, incuriosisce, è plausibile, si spiega in 2-3 passaggi, si disegna con forme semplici. Scegli il totale più alto. La funzione si capisce in un secondo, ma manca una cosa che oggi sembra indispensabile. Il principio che lo fa funzionare (aria, luce, pavimento che si muove…) è diverso da quello degli ultimi tre oggetti in `brand/continuity.md`: due oggetti con la stessa trovata sembrano lo stesso video.
   Ogni pezzo nuovo dell'oggetto ha un perché, una tecnologia e un vantaggio, e rispetta la gravità: `references/perche-e-tecnologia.md`.
5. **Scrivi la catena prima delle frasi**, in `script.md` sotto `## Chain`: `1. [present] problem -> solution -> new problem (s01-s03)`, copiando gli anelli di `story.md` con le stesse parole e aggiungendo le scene. Ogni problema deve nascere dalla soluzione precedente. Prova del nove: togli un anello. Se la catena regge, non serviva.
6. **Scrivi insieme fine e inizio**, seguendo `references/scrittura.md`: tre ultime frasi in `## Last lines`, poi cinque aperture, massimo 12 parole. Segna `SCELTA` e il motivo. Compila `## Turn`: che cosa si capisce all'inizio, che cosa dopo il finale, quale dubbio resta.
7. **Compila `## Wit`**, poi **`## Tension`:** un livello da 1 a 5 per ogni problema. Se la scala scende, cambia come il problema colpisce chi guarda, non la storia.
8. **Scrivi la narrazione tutta di seguito**, 165-195 parole, poi dividila in scene e compila `scenes.json` seguendo `references/scene.md`: voce, che cosa si vede, che cosa si muove, ritmo, importanza. Nelle scene che presentano una miglioria compila `tech`: perché, tecnologia, come funziona, vantaggio. Un cambio visivo ogni 2-4 secondi.
9. **Compila `## Post`** in `script.md`: descrizione e massimo cinque hashtag, in inglese.
10. **Esegui i controlli** qui sotto e correggi finché passano.

## File in uscita
`episodes/<id>/facts.md`, `script.md`, `scenes.json`. In `scenes.json` scrivi solo i campi di testo e scaletta. `start`, `end`, `words`, `audio`, `assets`, `hook.clip` restano `null` o vuoti: li riempiono le altre skill, che altrimenti lavorerebbero su dati inventati.

## Controlli prima di consegnare
```
python3 .claude/skills/otto-director/scripts/wordcount.py <id>
python3 .claude/skills/otto-director/scripts/chain_check.py <id>
python3 .claude/skills/otto-director/scripts/script_check.py <id>
python3 .claude/skills/otto-produce/scripts/validate.py <id> --stage director
```
Poi, a occhio:
- Le otto prove di `.claude/agents/script-writer.md`: pollice, occhi chiusi, primo ascolto, scambio, giro, Otto, sorriso, perché.
- Ogni stranezza dell'oggetto è spiegata da una scena (`strange_details[].explained_by`).
- Il passaggio al futuro è dichiarato con parole mai usate prima.

## Errori frequenti

| Sintomo | Soluzione |
|---|---|
| `chain_check` dice che un anello non si aggancia | La soluzione risolve un problema che nessuno ha ancora visto. Usa nel nuovo anello la stessa parola del "new problem" precedente |
| `validate`: fatto con una sola fonte | Cerca un secondo sito indipendente. Due pagine dello stesso sito contano uno |
| Parole giuste ma video corto o lungo | La voce comanda: segui il numero di parole indicato da `otto-voice` |
| `script_check`: troppe scene con "But" o "So" | Non sostituire la parola con "Yet" o "Then": riscrivi la frase in modo che il nesso si capisca. Esempi in `scrittura.md`, "Tensione" |
| Il finale sembra una morale | Parla dell'oggetto o di chi guarda in questo momento, mai del progresso. Riparti da `## Turn` |
| `key_word` non trovata | Deve essere una sola parola, scritta come nella narrazione, senza punteggiatura |
| Il testo suona come un documentario | Togli verbi astratti ("evolve", "improve"). Metti ciò che si tocca, pesa, brucia, scricchiola |
