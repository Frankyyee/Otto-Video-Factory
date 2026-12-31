# Voce definitiva con ElevenLabs

Il collegamento c'è: `scripts/elevenlabs.py`. Lo usa `build_audio.py` quando l'episodio è in modalità `final`. Resta spento finché mancano chiave, voce e sì di Francesco.

## Preparazione, una volta sola (la fa Francesco)
1. Su elevenlabs.io: icona del profilo, **API Keys**, crea una chiave. Permessi: Text to Speech, lettura di Voices e User. Metti anche un limite mensile di crediti.
2. **Nel cloud:** impostazioni dell'ambiente "Otto Museo", **Network secrets**: sito `api.elevenlabs.io`, header `xi-api-key`, nessun prefisso, valore la chiave. Aggiungi `api.elevenlabs.io` ai siti permessi. **Sul computer:** `ELEVENLABS_API_KEY=` nel file `.env`.
3. **Mai incollare la chiave in chat.**
4. Prova, gratis: `python3 .claude/skills/otto-voice/scripts/elevenlabs.py check`
5. Voce fissa di Otto: scrivi il suo codice in `config.json`, `voice.final.voice`. Resta la stessa per tutta la serie.

## Per ogni episodio
1. `produce.py quote <id>`: preventivo. Portalo a Francesco.
2. Il suo sì lo registra il capo: `capo.py si <id> spesa --servizio elevenlabs --crediti … --per "voce" --parole "…"`.
3. `spend.final_enabled: true` in `config.json`, poi `produce.py final <id>`.

## Come funziona
- Ogni riga si paga una volta. Se cambi una frase, si rifà solo quella. La velocità si corregge sul file, senza nuovi crediti.
- I tempi delle parole arrivano insieme all'audio (`with-timestamps`): non serve la trascrizione.
- Il modello è `eleven_multilingual_v2`. Se lo cambi, prova prima una riga: deve restituire i tempi.
- Costo stimato: un credito per carattere, circa 900 per episodio. Il valore vero si legge sull'account.
- Se la risposta non arriva, lo script segna `failed` e si ferma: controlla la cronologia su elevenlabs.io prima di riprovare.

## Se la voce è già stata fatta altrove
Quando i file arrivano da elevenlabs.io o dal connettore in chat, non serve la chiave:
1. `python3 .claude/skills/otto-voice/scripts/import_voice.py <id> --lines` mostra le righe e i caratteri totali.
2. Se la generazione si paga, vale lo stesso sì: `spend.py guard` prima, `spend.py record` dopo. Una sola generazione per riga.
3. Salva i file con i nomi delle righe: `hook.mp3`, `s01.mp3` … `closing.mp3`.
4. `import_voice.py <id> --dir cartella`: misura i tempi delle parole con Parakeet, qui e gratis, e rifiuta le righe diverse dal copione.
5. `apply_timing.py`, `mix_audio.py`, `check_audio.py`. Il film segue da solo i tempi nuovi, ma va riguardato.

Per tornare alla voce gratuita: `import_voice.py <id> --remove`, poi `build_audio.py`.
