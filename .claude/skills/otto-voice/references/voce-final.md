# Passare a ElevenLabs

Oggi la voce è quella gratuita. `config.json` ha `spend.final_enabled: false` e gli script si fermano da soli. Questa è la strada quando Francesco dice sì.

1. **Testi pronti:** `python3 .claude/skills/otto-voice/scripts/import_voice.py <id> --lines` mostra le righe e i caratteri totali, su cui si calcola il costo.
2. **Preventivo:** leggi sull'account il costo del modello scelto e chiedi il sì a una cifra unica. La prima volta comprende 2-3 voci da ascoltare sulla stessa frase: la voce poi resta la stessa per tutta la serie.
3. **Dopo il sì**, annotato in `approvals.json`: `spend.guard()` prima, una sola generazione per riga, `spend.record()` dopo, anche se fallisce. Mai ripetere da soli: controlla prima sull'account se è partita.
4. Salva i file in una cartella con i nomi delle righe: `hook.mp3`, `s01.mp3` … `closing.mp3`.
5. **Importa:** `import_voice.py <id> --dir cartella`. Misura i tempi delle parole con Parakeet, qui e gratis, e rifiuta le righe diverse dal copione.
6. `apply_timing.py`, `mix_audio.py`, `check_audio.py`. Il film segue da solo i tempi nuovi, perché ogni azione è agganciata alle parole: va comunque riguardato.

Se la chat ha gli strumenti ElevenLabs collegati, chiedono conferma a ogni chiamata: è voluto. Se si usa la chiave, sta solo in `.env` come `ELEVENLABS_API_KEY`.

Per tornare alla voce gratuita: `import_voice.py <id> --remove`, poi `build_audio.py`.
