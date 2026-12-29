# Prove delle skill

- `evals.json`: richieste vere con il risultato atteso e affermazioni controllabili.
- `trigger_evals.json`: 5 richieste che devono attivare la skill e 5 simili che non devono.

Per provarle usa `skill-creator`, oppure un processo nuovo per ogni richiesta: `claude -p "<richiesta>" --output-format stream-json --verbose`, e guarda quale skill viene chiamata per prima.

## Ultimo esito dell'attivazione (28/12/2026)
60 richieste, 55 corrette. Nessuna attivazione sbagliata: tutte le 30 richieste "non deve" sono rimaste fuori.

| Richiesta | Che cosa è successo | Conseguenza |
|---|---|---|
| "Quali personaggi abbiamo già in libreria?" | ha letto i file senza la skill | la risposta arriva dai file, senza la procedura della skill |
| "A che punto è l'episodio door?" | ha letto i file senza la skill | più sicuro `/otto-produce status door` |
| "Verifica le date storiche dello script di Otto" | ha letto i file senza la skill | per una ricerca completa nomina `otto-director` |
| "L'apertura del video sul letto è debole, riscrivila" | `otto-hook` invece di `otto-director` | frase ambigua: scrivi "la frase di apertura" |
| "C'è uno scatto tra l'apertura e la prima scena" | `otto-animate` invece di `otto-hook` | rimanda da sola alla skill giusta |

`/otto-produce batch 3` carica la skill direttamente dal comando: conta come corretta.

## Prova da zero in una sessione nuova (28/12/2026)
Tre sessioni avviate con `claude -p`, ciascuna in una copia senza l'episodio richiesto, senza connettori e senza interventi.

| Comando | Esito | Tempo totale | Che cosa ha insegnato |
|---|---|---|---|
| `/otto-produce door` | MP4 di 66,8 s, controlli superati, voti 4/5 | 19 min | ha ripetuto l'idea dell'aria di `bed`: ora `chain_check.py` la rifiuta |
| `/otto-produce bed` | MP4 di 66,9 s, controlli superati, voti 4-5/5 | 23 min | ha creato l'inquadratura `balcony`, ora disponibile per tutti |
| `/otto-produce bed`, con le skill corrette | MP4 di 67 s, controlli superati, voti 4-5/5 | 19 min | nessuna correzione: ha inventato un oggetto nuovo, un letto di dita che si danno il cambio |

I tempi sono più alti del normale: le sessioni giravano insieme sullo stesso computer. Le pagine delle fonti non si aprivano da quell'ambiente: i fatti sono confrontati solo con gli estratti di ricerca.

## Interruzione e ripresa
`door` è stato ucciso durante il controllo. `resume` ha rifatto solo quel passaggio e ha lasciato intatti voce, disegni, apertura e montaggio.
