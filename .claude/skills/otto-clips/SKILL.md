---
name: otto-clips
description: "Prepara, controlla e inserisce nel film di Otto le clip generate con Kling o Higgsfield, facendole sembrare lo stesso cartone. Da usare quando il director ha deciso una clip generata, per chiedere un preventivo o per valutare una clip arrivata."
---

# otto-clips

Una clip generata serve solo dove un movimento organico è difficile da animare: Otto che nuota o si comprime, una persona che si alza. Oggetti che si trasformano, spaccati e spiegazioni si fanno in casa: lì servono precisione e continuità.

## Regola d'oro
Prima esiste la versione fatta in casa, già nel film. La clip la copre soltanto. Se manca, costa troppo o è brutta, il video è comunque completo.

## Procedura
`C` = `python3 .claude/skills/otto-clips/scripts/clips.py`

1. **Piano.** Il director decide in `production.md`; tu scrivi `episodes/<id>/film/clips.json` con inizio e fine agganciati alle parole. Formato: `C --help`. `C status <id>` mostra tutto.
2. **Fotogrammi.** `C frames <id> <clip>` salva `first.png` e `last.png` dal nostro film, senza scritte. Guardali: se sono deboli, correggi prima il film.
3. **Richiesta.** `C brief <id> <clip>`. Un solo soggetto, una sola azione, camera ferma o un solo movimento lento. Regole in `references/richieste.md`.
4. **Preventivo.** Leggi il costo vero sull'account, mai a memoria. Riferisci al director una cifra unica per tutte le clip. **Fermati e aspetta il sì di Francesco.**
5. **Via libera.** Il capo annota il sì in `approvals.json`. `C guard <id> <clip> --credits N` lo verifica: senza "VIA LIBERA" non si genera.
6. **Genera una volta sola**, alla qualità approvata. Se fallisce: `C failed <id> <clip> --credits N`, controlla sull'account se è partita, riferisci. Non riprovare da solo.
7. **Importa.** `C ingest <id> <clip> file.mp4 --credits N` registra la spesa, porta a 30 fotogrammi, toglie l'audio, uniforma i colori ai nostri e misura i difetti.
8. **Guarda** `film/clips/<clip>/sheet.png`, poi `C accept` oppure `C reject` con una nota. Solo le clip accettate entrano nel video.

`approvals.json` nell'episodio: `{"clips":[{"id":"turn","max_credits":35,"said":"parole di Francesco","date":"2026-12-30"}]}`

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
| "Nessun sì per la clip" | Serve la risposta di Francesco a una cifra. Non scriverla tu |
| "I tempi della voce sono cambiati" | Ripeti `ingest` sul file originale: non serve rigenerare |
| "la fine non combacia" | Accorcia la clip nel piano, o torna alla versione in casa |
