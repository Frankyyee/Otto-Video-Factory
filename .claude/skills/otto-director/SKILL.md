---
name: otto-director
description: "Scrive il copione di un episodio di Otto a partire dalla storia approvata: aperture, narrazione in inglese e scenes.json. Da usare per uno script, una nuova apertura o chiusura, la divisione in scene o la revisione di un testo della serie. Per inventare la storia e l'oggetto c'è otto-story."
---

# otto-director

Trasforma `story.md` approvato nel testo e nella scaletta visiva, senza toccare audio, disegni o montaggio.

## Quando usarla
- La storia è approvata e serve il copione, una nuova apertura o chiusura.
- `otto-voice` ha rimandato il testo indicando quante parole aggiungere o togliere.

**Non usarla** per inventare la storia o l'oggetto: è di `otto-story`. Né per rifare voce, tempi, immagini o montaggio: sono di `otto-voice`, `otto-art`, `otto-animate`. Per il video completo parti da `otto-produce`.

## File in ingresso
`episodes/<id>/story.md` e `facts.md`, `brand/BIBLE.md`, `brand/continuity.md`, gli ultimi 10 `episodes/*/scenes.json`, `config.json` (numero di parole). Esempio con le regole attuali: `_archivio/prove-storie/letto-metodo-nuovo/`. `_archivio/prove-copioni/` segue regole superate. `assets/scenes.example.json` mostra la forma dei campi, non lo stile. `bed`, `bed-2050` e `door` seguono regole superate: non imitarli.

**Prima di iniziare:** se `story.md` manca o contiene `TODO`, serve prima `otto-story` (agente `story-writer`). La storia approvata non si cambia: se un passaggio non funziona, dillo al director.

## Procedura
Tutti i comandi si lanciano dalla cartella principale.

1. **Leggi** la bibbia, il registro di continuità e gli episodi recenti. Annota aperture, passaggi al futuro e chiusure già usati: non si ripetono.
2. **Leggi la storia:** `Evolution` dà gli anelli, `Step by step` dice com'è fatto l'oggetto in ogni scena, `Curiosity` dice quale domanda aprire, quale indizio lasciare vedere e come girare il finale.
3. **Leggi i fatti:** in `facts.md` la riga `Limite` dice che cosa il testo non può affermare.
4. **Scrivi la catena prima delle frasi**, in `script.md` sotto `## Chain`: `1. [present] problem -> solution -> new problem (s01-s03)`, copiando gli anelli di `story.md` con le stesse parole e aggiungendo le scene. Ogni problema deve nascere dalla soluzione precedente. Prova del nove: togli un anello. Se la catena regge, non serviva.
5. **Scrivi insieme fine e inizio**, seguendo `references/scrittura.md`: tre ultime frasi in `## Last lines`, poi cinque aperture, massimo 12 parole. Segna `SCELTA` e il motivo. Compila `## Turn`.
6. **Compila `## Line jobs`** prima delle frasi: per ogni invenzione `problem`, `invention`, `how`, `result`. È lo scheletro: una frase senza compito non si scrive. `## Wit` è facoltativa, massimo due.
7. **Scrivi la narrazione tutta di seguito**, 180-195 parole, poi dividila in scene e compila `scenes.json` seguendo `references/scene.md`: voce, che cosa si vede, che cosa si muove, ritmo, importanza. Nelle scene che presentano una miglioria compila `tech` (perché, tecnologia, come funziona, vantaggio) dalle righe `Why`, `Technology`, `Better` di `story.md`: `references/perche-e-tecnologia.md`. Un cambio visivo ogni 2-3 secondi.
8. **Compila `## Post`** in `script.md`: descrizione e massimo cinque hashtag, in inglese.
9. **Esegui i controlli** qui sotto e correggi finché passano.

## File in uscita
`episodes/<id>/script.md`, `scenes.json`. In `scenes.json` scrivi solo i campi di testo e scaletta. `start`, `end`, `words`, `audio`, `assets`, `hook.clip` restano `null` o vuoti: li riempiono le altre skill, che altrimenti lavorerebbero su dati inventati.

## Controlli prima di consegnare
```
python3 .claude/skills/otto-director/scripts/wordcount.py <id>
python3 .claude/skills/otto-director/scripts/chain_check.py <id>
python3 .claude/skills/otto-director/scripts/script_check.py <id>
python3 .claude/skills/otto-produce/scripts/validate.py <id> --stage director
```
Poi, a occhio:
- Le otto prove di `.claude/agents/script-writer.md`: taglio, occhi chiusi, primo ascolto, scambio, giro, Otto, incalzare, perché.
- Ogni stranezza dell'oggetto è spiegata da una scena (`strange_details[].explained_by`).
- Il passaggio al futuro lo dice la scritta `IMAGINED`, non una frase.
- Letta tutta di seguito, la narrazione è una spiegazione sola: nessuna frase si può togliere.

## Errori frequenti

| Sintomo | Soluzione |
|---|---|
| `chain_check` dice che un anello non si aggancia | La soluzione risolve un problema che nessuno ha ancora visto. Usa nel nuovo anello la stessa parola del "new problem" precedente |
| `validate`: fatto con una sola fonte | `facts.md` è di `story-writer`: segnalalo al director |
| Parole giuste ma video corto o lungo | La voce comanda: segui il numero di parole indicato da `otto-voice` |
| `script_check`: troppe scene con "But" o "So" | Non sostituire la parola con "Yet" o "Then": riscrivi la frase in modo che il nesso si capisca. Esempi in `scrittura.md`, "Tensione" |
| Il finale sembra una morale | Parla dell'oggetto o di chi guarda in questo momento, mai del progresso. Riparti da `## Turn` |
| `key_word` non trovata | Deve essere una sola parola, scritta come nella narrazione, senza punteggiatura |
| Il testo suona come un documentario | Togli verbi astratti ("evolve", "improve"). Metti ciò che si tocca, pesa, brucia, scricchiola |
