---
name: otto-voice
description: "Genera voce, musica ed effetti di un episodio di Otto e scrive i tempi parola per parola in scenes.json. Da usare dopo lo script, per rifare la voce, cambiare ritmo o correggere la sincronizzazione."
---

# otto-voice

Trasforma lo script in una colonna sonora finita. Fissa i tempi di tutto il video, perché immagini e sottotitoli seguono la voce e non il contrario.

## Quando usarla
- Il testo è pronto o è cambiato.
- La voce va rifatta, il ritmo è sbagliato, audio e immagini non coincidono.

**Non usarla** per cambiare le parole (è `otto-director`) o la posizione dei sottotitoli (è `otto-animate`).

## File in ingresso
`episodes/<id>/scenes.json` completo di testi, `config.json` (voce, velocità, limiti), `library/index.json` ed `library/sfx/`.

## Procedura
Dalla cartella principale:

1. **Voce:** `python3 .claude/skills/otto-voice/scripts/build_audio.py <id>`
   Scrive `audio/audio_request.json` e usa il motore di `media-use`, una riga per scena. Rifà solo le righe cambiate. Se la durata esce da 60-75 s prova prima le pause, poi la velocità, al massimo del 6%: oltre, la voce suona finta.
2. **Tempi:** `python3 .claude/skills/otto-voice/scripts/apply_timing.py <id>`
   Scrive in `scenes.json` inizio, fine, parole e file di ogni scena.
3. **Mix:** `python3 .claude/skills/otto-voice/scripts/mix_audio.py <id>`
   Crea `audio/mix.wav`: voce, stanza, musica abbassata sotto la voce, un effetto per scena sulla parola chiave.
4. **Controllo:** `python3 .claude/skills/otto-voice/scripts/check_audio.py <id>`
5. Se `build_audio.py` chiede di aggiungere o togliere parole, fermati e passa il numero a `otto-director`. Non toccare tu il testo.

## Come suona
- **Voce:** sempre la stessa, indicata in `config.json`. Il fornitore è scritto in modo esplicito nella richiesta: senza, il motore potrebbe scegliere da solo un servizio a pagamento.
- **Spazio:** nel museo la voce ha un riverbero lungo; dentro l'oggetto è asciutta e vicina; nel futuro si riapre.
- **Pause:** 0,6 s prima del futuro e prima della chiusura. In quei punti anche la musica quasi si ferma.
- **Musica:** generata da `mix_audio.py`, quindi senza licenze. Cambia tonalità per episodio e diventa maggiore quando inizia il futuro.
- **Effetti:** solo quelli in `library/index.json` con licenza annotata.

## File in uscita
`audio/audio_request.json`, `audio/audio_meta.json`, `audio/assets/voice/*.wav`, `audio/mix.wav`, `audio/mix.json`. In `scenes.json`: solo `start`, `end`, `words`, `audio`.

## Controlli prima di consegnare
- Parole trascritte uguali allo script almeno al 97%.
- Tempi scritti e suono vero distano al massimo 0,15 s.
- -14 LUFS ±1, picco sotto -1 dBTP, nessun silenzio oltre 1,2 s.
- Tu misuri il suono, non lo ascolti: dillo quando consegni e invita l'utente ad ascoltare almeno apertura e chiusura.

## Modalità final
Spenta finché l'utente non approva un preventivo complessivo. Vedi `references/voce-final.md` prima di attivarla.

## Errori frequenti

| Sintomo | Soluzione |
|---|---|
| "L'apertura dura X s" | Oltre 4,45 s la frase non sta nei 5 secondi: `otto-director` toglie le parole indicate |
| "senza tempi delle parole" | Manca la trascrizione locale: `npx hyperframes models install parakeet` |
| Una parola non viene riconosciuta | Ascolta quella riga in `audio/assets/voice/`. Se è pronunciata male, chiedi un sinonimo a `otto-director` |
| Un effetto non è in archivio | Il messaggio elenca quelli disponibili. Per aggiungerne uno: file in `library/sfx/` e licenza con `library.py add` |
| Motore non trovato o Kokoro assente | Esegui `bash scripts/setup.sh` |
