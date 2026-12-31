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
`episodes/<id>/story.md` e `facts.md`, `brand/BIBLE.md`, `brand/continuity.md`, gli ultimi 10 `episodes/*/scenes.json`, `config.json` (numero di parole). Esempio completo: `episodes/bed-2150/`. `bed` e `door` usano la struttura vecchia, che partiva dalla storia: non imitarla.

**Prima di iniziare:** se `story.md` manca o contiene `TODO`, serve prima `otto-story` (agente `story-writer`). La storia approvata non si cambia: se un passaggio non funziona, dillo al director.

## Procedura
Tutti i comandi si lanciano dalla cartella principale.

1. **Leggi** la bibbia, il registro di continuità e gli episodi recenti. Annota aperture, passaggi al futuro e chiusure già usati: non si ripetono.
2. **Leggi la storia:** `Evolution` dà gli anelli, `Step by step` dice com'è fatto l'oggetto in ogni scena, `Curiosity` dice quale domanda aprire, quale indizio lasciare vedere e come girare il finale.
3. **Leggi i fatti:** in `facts.md` la riga `Limite` dice che cosa il testo non può affermare.
4. **Scrivi la catena prima delle frasi**, in `script.md` sotto `## Chain`: `1. [present] problem -> solution -> new problem (s01-s03)`, riprendendo gli anelli di `story.md` e aggiungendo le scene. Ogni problema deve nascere dalla soluzione precedente. Prova del nove: togli un anello. Se la catena regge, non serviva.
5. **Scrivi cinque aperture** con meccanismi diversi (assenza, contraddizione, minaccia, domanda, promessa). Massimo 12 parole: devono stare in 5 secondi con una voce lenta. Segna `SCELTA` e il motivo.
6. **Scrivi il testo** seguendo `references/scrittura.md`, 140-175 parole. Poi rileggilo con la lista "Revisione" della stessa guida. Massimo due revisioni.
7. **Dividi in scene** e compila `scenes.json` seguendo `references/scene.md`: un cambio visivo ogni 2-4 secondi, un solo problema o una sola soluzione per scena. Nelle scene che presentano una miglioria compila `tech` (perché, tecnologia, come funziona, vantaggio) dalle righe `Why`, `Technology`, `Better` di `story.md`: `references/perche-e-tecnologia.md`.
8. **Compila `## Post`** in `script.md`: descrizione e massimo cinque hashtag, in inglese.
9. **Esegui i controlli** qui sotto e correggi finché passano.

## File in uscita
`episodes/<id>/script.md`, `scenes.json`. In `scenes.json` scrivi solo i campi di testo e scaletta. `start`, `end`, `words`, `audio`, `assets`, `hook.clip` restano `null` o vuoti: li riempiono le altre skill, che altrimenti lavorerebbero su dati inventati.

## Controlli prima di consegnare
```
python3 .claude/skills/otto-director/scripts/wordcount.py <id>
python3 .claude/skills/otto-director/scripts/chain_check.py <id>
python3 .claude/skills/otto-produce/scripts/validate.py <id> --stage director
```
Poi, a occhio:
- La prima frase funziona senza immagini.
- Di ogni novità si sente perché serve, che tecnologia usa e che cosa migliora.
- Nessuna frase resterebbe identica cambiando oggetto.
- Ogni stranezza dell'oggetto è spiegata da una scena (`strange_details[].explained_by`).
- Il passaggio al futuro è dichiarato con parole mai usate prima.

## Errori frequenti

| Sintomo | Soluzione |
|---|---|
| `chain_check` dice che un anello non si aggancia | La soluzione risolve un problema che nessuno ha ancora visto. Usa nel nuovo anello la stessa parola del "new problem" precedente |
| `validate`: fatto con una sola fonte | `facts.md` è di `story-writer`: segnalalo al director |
| Parole giuste ma video corto o lungo | La voce comanda: segui il numero di parole indicato da `otto-voice` |
| `key_word` non trovata | Deve essere una sola parola, scritta come nella narrazione, senza punteggiatura |
| Il testo suona come un documentario | Togli verbi astratti ("evolve", "improve"). Metti ciò che si tocca, pesa, brucia, scricchiola |
