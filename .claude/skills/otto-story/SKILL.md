---
name: otto-story
description: "Inventa la storia di un episodio di Otto: difetti dell'oggetto di oggi, ricerca di prototipi veri, oggetto del 2150, catena di migliorie, curiosità. Da usare quando serve l'idea di un episodio, un oggetto del futuro, story.md o facts.md, o quando il director rimanda la storia."
---

# otto-story

Dall'oggetto di oggi a quello del 2150, un pezzo alla volta. **Ogni soluzione crea il problema dopo**, e l'ultima toglie qualcosa che sembrava indispensabile.

**Non usarla** per copione, apertura e scene (`otto-director`), né per immagini, voce o montaggio.

**File:** `episodes/<id>/story.md` e `facts.md`. Esempio completo: `episodes/bed-2150/`. Da dove vengono le regole: `references/autori.md`, da leggere solo se una regola non convince o va cambiata.

## Procedura

### 1. Prepara
`python3 .claude/skills/otto-director/scripts/new_episode.py "<oggetto> 2150"` crea la cartella con i modelli. Leggi `brand/continuity.md`: il principio che fa funzionare il nuovo oggetto (aria, suono, peso, luce…) è diverso da quelli degli ultimi tre.

### 2. Difetti: cerca i gesti di rimedio
Un difetto che nessuno nota più lascia una traccia: **il piccolo gesto che facciamo per rimediare**. Giri il cuscino dal lato fresco: ecco il difetto.

Ripercorri la vita dell'oggetto e fermati a ogni passo: lo cerchi, lo prendi, lo apri, lo usi, qualcosa va storto, lo usi in due, lo posi, lo pulisci, lo metti via, lo butti. Guardalo anche come un bambino che chiede "perché è fatto così?".

Scrivi almeno otto difetti nel formato `- difetto → gesto di rimedio`. Segna `SCELTO` quelli usati nella catena. Il primo deve far dire "è vero, lo faccio anch'io" a chiunque abbia quell'oggetto, e almeno uno degli altri deve far dire "non ci avevo mai pensato".

### 3. Ricerca
Segui `references/ricerca.md`. Cerca due cose: prova dei difetti scelti, e **chi ha già costruito il primo pezzo del futuro**. Un prototipo vero e strano vale più di dieci dati: rende credibile tutto ciò che inventi dopo.

La ricerca può cambiare l'idea. Se trovi qualcosa di più sorprendente di ciò che avevi pensato, parti da lì.

### 4. Oggetto del 2150: parti dalla fine
Decidilo prima della catena, così ogni miglioria porta lì. **Guarda davvero `brand/objects/letto-2150.jpg`**: è il livello e il linguaggio da raggiungere. Mancano più di 120 anni: tra il 1900 e oggi c'è la stessa distanza. Se l'oggetto potrebbe uscire tra dieci anni, è troppo timido.

1. **Il risultato ideale:** come sarebbe se la funzione avvenisse da sola, senza l'oggetto? Scrivi la risposta anche se è impossibile, poi torna indietro del minimo.
2. **Il pezzo colpevole:** quale parte dà la funzione *e* causa i difetti? È quella che deve sparire.
3. **Chi fa il suo lavoro:** cerca prima in ciò che è già lì: il corpo, il peso, il calore, la pioggia, il pavimento. L'idea migliore è spesso quella in cui **il nemico diventa il materiale**.
4. **Tre versioni con tre principi diversi.** Scarta le prime che ti vengono: sono quelle che verrebbero a tutti. Ognuna deve essere abbastanza buona da poterla difendere davanti a Francesco. Per le due perdenti scrivi che cosa avevano di *meglio* della vincente: se non trovi nulla, erano riempitivo, rifalle.

La vincente rispetta tutto questo:
- **Un pezzo familiare resta** e fa riconoscere l'oggetto in un secondo.
- **Una sola cosa impossibile**, che si vede lavorare e si dice in meno di 12 parole.
- **Causa visibile:** si vede che cosa lo fa. "È smart", "l'AI capisce", "un materiale speciale" non spiegano nulla.
- **Meno pezzi di oggi.** Conta le parti di oggi e del 2150.
- **Stessa famiglia del letto**, con una forma tutta sua: avorio perlato con la luce dentro, grafite scura dove l'oggetto porta peso, oro dove una parte lavora, un elemento semplice che si ripete e si adatta, il meccanismo che si intravede, colore che informa (azzurro fresco o acqua, ambra caldo o energia). Si vede che è tecnologia: niente foglie, legno, sassi o cose che sembrano di oggi come aspetto finale. La natura può dare il *principio*, non il *look*. L'elemento che si ripete è diverso da quelli già usati: controlla "Forma" in tutti gli `episodes/*/story.md` (colonnine, perle, anelli, lamelle…).
- **Appoggiato a qualcosa.** L'oggetto sta a terra, in mano, addosso. Sospeso solo se un passo della catena lo rende necessario e lo spiega.
- **Ogni forma ha un perché.** Vedi `Why it looks like this` al passo 5.
- **Prova dello scambio:** se la stessa trovata funziona identica su un altro oggetto, è generica.

### 5. Catena: 4-6 migliorie
Formato, in inglese: `1. [present] defect -> upgrade -> new limit`. Prima le `[present]`, poi almeno due `[future]`.

**`[present]`** vuol dire: qualcuno l'ha già costruito o provato su questo oggetto, o su uno che fa lo stesso lavoro (il piede di un robot vale per una suola). **`[future]`** è tutto il resto, compresa l'unione di due cose vere che nessuno ha ancora messo insieme: in "Prova" scrivi `immaginato, unisce F4 e F5`. Basta anche una sola `[present]`, se è forte.

Sotto ogni miglioria tre righe, in inglese: `- Why:` perché serve, `- Technology:` quale tecnologia e come funziona, `- Better:` che cosa migliora per chi lo usa. Guida con esempi: `.claude/skills/otto-director/references/perche-e-tecnologia.md`. Parti da una tecnologia vera e portala avanti di 120 anni; se "come funziona" non si disegna con tre pezzi e una freccia, non è pronta. Meglio 4-5 migliorie capite che 6 elencate.

- **Un passo, un pezzo.** Ogni miglioria aggiunge, cambia o toglie *una* parte. Confronta le righe vicine di `Step by step`: se tra una e l'altra cambiano due parti, la seconda ha bisogno del suo passo, oppure va via insieme a un pezzo di cui faceva parte. Un'assenza "di conseguenza" conta come un cambiamento. L'oggetto finale si costruisce davanti a noi, non compare al terzo anello.
- **La colpa è della soluzione.** Il nuovo limite esiste *solo perché* è arrivata la miglioria. Prova: "se torno indietro di un passo, il limite sparisce?" Se rimane, era un difetto già presente: trovane un altro.
- **Il limite dopo è diverso da quello prima:** non due volte il peso o due volte l'acqua. E diventa più personale o più strano man mano.
- **La svolta è una sottrazione.** Almeno una miglioria toglie un pezzo invece di aggiungerlo, meglio l'ultima.
- **L'ultimo anello chiude:** il suo "new limit" non è un difetto nuovo ma la conseguenza che sorprende: ciò che non serve più.
- **Prova del taglio:** togli una miglioria. Se la catena regge, non serviva.

Poi compila `## Step by step`, una riga per stato, dal passo 0 (oggi) all'ultimo: che cosa è cambiato, com'è **tutto** l'oggetto in quel momento, che cosa lo dimostra. Chi legge solo la colonna "Che cosa si vede" deve poterlo disegnare. I pezzi non spariscono da soli: se una parte c'era al passo 2 e manca al 3, il passo 3 è quello che la toglie.

Infine compila `## Why it looks like this`: una riga per ogni cosa che si vede nell'oggetto finale (sagoma, elemento che si ripete, materiale, luce, colore, filo d'oro, che cosa lo regge), con il passo che l'ha creata e il motivo in una frase: *è così perché…*. Un tratto senza passo è decorazione: toglilo, o aggiungi il motivo alla catena. La riga `Appoggio` è obbligatoria: dice che cosa regge l'oggetto e, se è sospeso, perché non poteva fare altrimenti.

### 6. Curiosità
La catena spiega, la curiosità trattiene. Compila `## Curiosity`:
- **Belief:** ciò che tutti credono dell'oggetto e che la storia ribalta.
- **Question:** la domanda che nasce guardando l'oggetto finale per un secondo. Una sola e concreta. Solo l'ultimo o penultimo passo può rispondere: se lo spettatore ci arriva prima, cambiala.
- **Clue:** un dettaglio visibile fin dall'inizio, che si capisce solo alla fine.
- **Answer:** la risposta in una frase.
- **Turn:** come il finale cambia significato al primo difetto. Il fastidio dell'inizio, visto dalla fine, vuol dire un'altra cosa. È un fatto dell'oggetto, non una morale.

- **Objection:** il primo commento scettico sotto il video ("e se c'è vento?", "e se piove?") e la risposta che **si vede nell'oggetto**. Pensa alla condizione in cui quell'oggetto si usa di più o soffre di più. Se l'oggetto non sa rispondere, cambia l'oggetto o la catena: nascondere l'obiezione non basta.

Sono indicazioni per lo script-writer, non frasi del copione.

### 7. Rilettura
Rileggi come se l'avesse scritta un altro. Trova **l'anello più debole e riscrivilo** prima di consegnare: ce n'è sempre uno.
- [ ] L'idea si racconta in una frase di massimo 30 parole e fa dire "aspetta, come?"
- [ ] Il primo gesto di rimedio l'ho fatto anch'io.
- [ ] Senza voce, guardando solo gli stati in fila, si capisce tutto.
- [ ] Accanto al letto, nello stesso museo, sembra fatto dalla stessa civiltà.
- [ ] Copro la storia e guardo solo l'oggetto: ogni parte ha un perché che so indicare.
- [ ] Di ogni novità so dire perché serve, che tecnologia usa, come funziona e che cosa migliora.
- [ ] Ogni passo cambia un pezzo solo, e ogni limite nasce dal passo.
- [ ] L'obiezione più ovvia ha una risposta che si vede.
- [ ] Alla fine di ogni passo c'è un motivo per vedere il prossimo.
- [ ] Ciò che esiste e ciò che è immaginato non si confondono.
- [ ] Un ingegnere non riderebbe dei passi `[present]`; un bambino resterebbe a bocca aperta all'ultimo.
- [ ] `Strongest image` è una sola immagine, non due, senza indicazioni di camera.

## Errori frequenti

| Sintomo | Soluzione |
|---|---|
| L'oggetto finale compare tutto insieme | Ogni pezzo che sparisce vuole il suo passo. Riscrivi `Step by step` prima della catena |
| La miglioria è "un sensore che…" | Mostra la causa: che cosa si muove, si scalda, si piega? |
| Il limite nuovo sembra appiccicato | Fai la prova del passo indietro |
| L'oggetto finale è sospeso perché "fa futuro" | Appoggialo. Se cade la magia, la trovata era debole |
| Il finale parla d'altro (la città, la gente, il pianeta) | Torna all'oggetto e a chi lo usa |
| Il prototipo fa meno di ciò che racconti | Nel passo `[present]` scrivi solo ciò che è stato provato. Il resto diventa `[future]` |
| `story_check`: anello spezzato | Riprendi nel nuovo difetto una parola del limite precedente, se il legame c'è davvero. Se non c'è, cambia l'anello |
