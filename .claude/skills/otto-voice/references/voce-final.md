# Passare a ElevenLabs

Non ancora collegato: `config.json` ha `spend.final_enabled: false` e gli script si fermano. Ordine da seguire quando l'utente vorrà attivarlo.

1. Preventivo: `python3 .claude/skills/otto-produce/scripts/spend.py quote <id>`. Leggi sull'account il costo del modello scelto e mostra una cifra unica per tutto il lotto. Aspetta il sì.
2. La chiave sta solo in `.env`, come `ELEVENLABS_API_KEY`. Non chiederla mai in chat.
3. Scrivi `voice.final.voice` e `voice.final.model` in `config.json`. La voce resta la stessa per tutta la serie.
4. **Tempi delle parole:** verifica sulla documentazione attuale di ElevenLabs se il modello scelto restituisce i tempi insieme all'audio. Se non arrivano, usa `npx hyperframes transcribe`: `apply_timing.py` accetta entrambi, perché riallinea sempre le parole allo script.
5. Collega la spesa: `spend.guard()` prima della chiamata, `spend.record()` dopo, anche se fallisce.
6. Una generazione fallita non si ripete da sola. Controlla prima sull'account se è partita.
