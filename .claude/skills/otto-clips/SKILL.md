---
name: otto-clips
description: "Decide quali scene di un episodio di Otto fare in casa e quali generare con Higgsfield o Kling, scrive il piano di produzione con prompt, durata e costo, poi prepara, controlla e inserisce nel film le clip approvate. Da usare per production.md, per scrivere o correggere un prompt video, per un preventivo o per valutare una clip arrivata."
---

# otto-clips

Una clip generata serve solo dove un movimento organico è difficile da animare: Otto che nuota o si comprime, una persona che si alza. Oggetti che si trasformano, spaccati e spiegazioni si fanno in casa: lì servono precisione e continuità.

**Due momenti, due agenti.** Il `director` scrive il piano, `episodes/<id>/production.md`, con `references/piano.md`: scelta delle scene, prompt e costi. L'`editor` lo esegue con la procedura qui sotto. Modelli e costi letti: `references/modelli.md`.

## Collegamento
Higgsfield si usa con il **connettore di Claude**, senza chiavi: spende i crediti del piano di Francesco e contiene anche i modelli Kling. Se gli strumenti `Higgsfield` non ci sono, chiudi con `BLOCCO:` e la soluzione per Francesco: in Claude, **Customize → Connectors**, connettore personalizzato `https://mcp.higgsfield.ai/mcp`, accesso, poi attivarlo in questa chat.

## Regola d'oro
Prima esiste la versione fatta in casa, già nel film. La clip la copre soltanto. Se manca, costa troppo o è brutta, il video è comunque completo.

## Procedura
`C` = `python3 .claude/skills/otto-clips/scripts/clips.py`

1. **Piano.** Riporta le clip di `production.md` in `episodes/<id>/film/clips.json`, con inizio e fine agganciati alle parole. In `prompt` metti quello del director, senza cambiarlo: se non va, chiedi a lui. Formato: `C --help`. `C status <id>` mostra tutto.
2. **Fotogrammi.** `C frames <id> <clip>` salva `first.png` e `last.png` dal nostro film, senza scritte. Guardali: se sono deboli, correggi prima il film.
3. **Richiesta.** `C brief <id> <clip>`. Un solo soggetto, una sola azione, camera ferma o un solo movimento lento. Regole in `references/richieste.md`.
4. **Preventivo.** Leggi il costo vero sull'account (`estimate_video_cost` non spende), mai a memoria, e scrivilo in `quote` nel piano. Riferisci al director una cifra unica per tutte le clip. **Fermati e aspetta il sì di Francesco.**
5. **Via libera.** Il capo registra il sì con `capo.py si <id> spesa --servizio higgsfield …`. `C guard <id> <clip> --credits N` lo verifica: senza "VIA LIBERA" non si genera.
6. **Genera una volta sola**, alla qualità approvata: `media_upload`, invio del file, `media_confirm`, poi `generate_video` con `aspect_ratio: "9:16"`, `count: 1`, primo fotogramma come `start_image`, audio spento, e `jobs_wait`. Controlla i nomi dei campi sullo strumento. Se fallisce: `C failed <id> <clip> --credits N`, controlla sull'account se è partita, riferisci. Non riprovare da solo.
7. **Importa.** `C ingest <id> <clip> file.mp4 --credits N` registra la spesa, porta a 30 fotogrammi, toglie l'audio, uniforma i colori ai nostri e misura i difetti.
8. **Guarda** `film/clips/<clip>/sheet.png`, poi `C accept` oppure `C reject` con una nota. Solo le clip accettate entrano nel video.

Il sì vale per il totale approvato, ripetizioni comprese. Una clip brutta non si rigenera da sola: serve l'ok del director e devono restare crediti approvati.

## Si scarta se
- i tentacoli non sono otto, due si fondono, il viso o le mani cambiano;
- i contorni tremano, cambiano spessore, o lo stile diventa 3D o fotografico;
- appare un oggetto nuovo, o l'oggetto cambia forma;
- l'inizio o la fine non combaciano con il nostro film.

## Provare senza spendere
`C ingest <id> <clip> prova.mp4 --trial` esegue tutti i controlli su un file qualsiasi. Non registra spese e la clip non può essere accettata.

## File in uscita
`film/clips.json`, `film/clips/<clip>/{first.png,last.png,brief.txt,matched.mp4,sheet.png}`.

## Errori frequenti

| Sintomo | Soluzione |
|---|---|
| "Spesa bloccata" | Manca il sì di Francesco a quella cifra, i crediti approvati sono finiti o la versione finale è spenta. Non scrivere tu in `approvals.json` |
| La clip non si scarica | La rete dell'ambiente blocca il sito: chiudi con `BLOCCO:` e il nome del sito, oppure Francesco carica il file in chat |
| "I tempi della voce sono cambiati" | Ripeti `ingest` sul file originale: non serve rigenerare |
| "la fine non combacia" | Accorcia la clip nel piano, o torna alla versione in casa |
