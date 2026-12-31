# Giudicare storia e copione

Leggi una volta sola di seguito, come uno spettatore. Segna dove avresti cambiato video. Poi controlla.

## Storia: si approva se passano tutte
1. **L'ho provato io.** Il primo difetto è un fastidio vissuto stanotte, stamattina o oggi, non un dato tecnico.
2. **La soluzione crea il guaio.** Per ogni passaggio completa la frase "proprio perché abbiamo aggiunto ___, adesso ___". Se viene fuori solo "inoltre", l'anello è finto. `story_check.py` guarda le parole in comune, non la logica: può passare e la storia essere comunque scollegata.
3. **Togli un anello.** Se la storia regge, era di troppo.
4. **Una sola cosa impossibile.** L'oggetto finale si racconta in una frase che fa dire "com'è possibile?". "Smart", "AI", "si connette", "si adatta" senza dire come non spiegano nulla.
5. **Ogni novità si spiega.** Perché serve, quale tecnologia usa e come funziona, che cosa migliora: se una manca, rimanda. "Come funziona" deve potersi disegnare con tre pezzi. Metodo: `otto-director/references/perche-e-tecnologia.md`.
6. **La gravità esiste.** L'oggetto poggia, pende o è fissato. Sospeso solo se la storia dice perché e che cosa lo regge.
7. **Si vede.** Ogni miglioria si aggiunge, si muove o sparisce. Se per mostrarla serve uno schermo, un'icona o una scritta, non è visiva.
8. **Vero e immaginato sono separati**, e ciò che è vero ha due fonti in `facts.md`.
9. **Non somiglia agli ultimi tre** oggetti di `brand/continuity.md`.

## Copione: si approva se passano tutte
1. **I primi 3 secondi** aprono una domanda anche a chi sente solo la voce.
2. **L'ultima frase** cambia il significato della prima. Non è una morale né un riassunto.
3. **Voce e immagine non dicono la stessa cosa.** Copri `line` e leggi `visual`: se la frase non aggiunge nulla, è da tagliare.
4. **Cambia oggetto con la mente.** Una frase che funziona anche per un frigorifero è generica.
5. **La tensione sale.** Metti in fila solo i problemi: ognuno è più intimo o più difficile del precedente?
6. **Il ritmo cambia.** Metti in fila la lunghezza delle frasi: tre uguali di seguito addormentano. Deve esserci un punto in cui ci si ferma.
7. **La tecnologia si sente e si vede.** Copri i campi `tech` e leggi: dalla voce capisci come funziona? Il `visual` mostra il meccanismo al lavoro?
8. **Ogni `visual` si può disegnare:** dice chi, dove, che cosa si muove. "The bed learns" non è un'immagine.
9. **Quattro immagini diverse in fila.** Leggi solo i `visual`: se per tutto il video si vede lo stesso oggetto di lato alla stessa distanza, chiedi almeno tre cambi di inquadratura (dettaglio, dall'alto, dentro, sull'intero museo).

## Come decidere
- Un solo "no" su storia 1, 2, 4, 5, 6 o copione 1, 2, 7, 8: rimanda.
- Altri "no": rimanda se sono due o più. Se è uno, approva scrivendo nella nota che cosa sistemare dopo.
- Se l'idea è debole ma eseguita bene, dillo: correggere le frasi non salva un'idea.
- Se il testo chiede un'immagine che la serie non sa ancora realizzare bene, è un problema del copione, non dell'editor.
