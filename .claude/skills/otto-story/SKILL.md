---
name: otto-story
description: "Inventa la storia di un episodio di Otto: bisogni di chi usa l'oggetto, pezzi di oggi che non funzionano, invenzioni spiegate nel meccanismo, oggetto finale del 2150. Da usare quando serve l'idea di un episodio, un oggetto del futuro, story.md o facts.md, o quando il director rimanda la storia."
---

# otto-story

Un'invenzione raccontata in ordine: **problema vero → causa → invenzione → come funziona → problema risolto → che cosa non va ancora**, e si ricomincia, fino alla versione finale che li risolve tutti insieme.

È la direttiva di Francesco del 1° gennaio 2027, e vale più di ogni regola contraria: si parte dall'oggetto di oggi, si trova la prima parte che non funziona per chi lo usa (caldo, freddo, posizione sbagliata), si mostra **in modo pratico** che cosa è stato inventato per quel motivo, poi si passa al problema dopo. Chiaro, niente messo a caso, il più intelligente e ingegnerizzato possibile.

**Non usarla** per copione, apertura e scene (`otto-director`), né per immagini, voce o montaggio.

**File:** `episodes/<id>/story.md` e `facts.md`. Esempio: `_archivio/prove-storie/letto-metodo-nuovo/`. Gli episodi fatti prima del 2027 seguono un metodo superato: non imitarli. Da dove vengono le regole: `references/autori.md`, da leggere solo se una regola non convince o va cambiata.

## Procedura

### 1. Prepara
`python3 .claude/skills/otto-director/scripts/new_episode.py "<oggetto> 2150"` crea la cartella con i modelli. Leggi `brand/continuity.md`: il principio che fa funzionare il nuovo oggetto (aria, suono, peso, luce…) è diverso da quelli degli ultimi tre.

### 2. Bisogni: che cosa serve davvero a chi lo usa
Prima dell'oggetto viene la persona. Chiediti che cosa chiede il corpo, o la fisica, perché quell'oggetto faccia bene il suo lavoro. Per un letto: restare fresco mentre dormi, avere i piedi caldi, la schiena dritta, cambiare posizione, silenzio, buio. Per una porta: mani piene, freddo che entra, dita schiacciate.

Poi, per ogni bisogno, trova **il pezzo di oggi che lo tradisce** e il piccolo gesto con cui rimediamo (giri il cuscino dal lato fresco, tiri fuori un piede).

Compila la tabella `## Needs`, almeno otto righe:

| Colonna | Che cosa scrivere |
|---|---|
| N | N1, N2… |
| Che cosa serve | il bisogno, in parole comuni |
| Perché | la causa nel corpo o nella fisica: "per addormentarsi il corpo deve perdere calore" |
| Pezzo di oggi che non va, e rimedio | quale parte fallisce e che cosa fai tu per rimediare |
| Prova | il codice del fatto, es. `F2`. Se il problema lo crea una miglioria: `nasce al passo 2` |
| Passo | il numero della miglioria che lo risolve, oppure `no` |

Scegli i 4 o 5 più sentiti. **Almeno tre esistono già oggi e sono dimostrati da un fatto.** Il primo deve far dire a chiunque "è vero, succede anche a me". Un problema che riguarda solo la macchina (come si coordina, chi la comanda, che cosa decide) non entra: chi guarda non l'ha mai avuto.

### 3. Ricerca
Segui `references/ricerca.md`. In quest'ordine:
1. **Il bisogno:** che cosa dice la scienza? Cerca fisiologia, ergonomia, sicurezza. Non andare a memoria: se pensi "si dorme meglio su un fianco", verificalo. Se gli studi non sono d'accordo, scrivilo in `Limite` e non farne un fatto. Niente promesse mediche.
2. **La soluzione vera più avanzata:** prototipi, laboratori, brevetti. Un prototipo vero e strano rende credibile tutto il resto.
3. **Altri campi:** chi risolve lo stesso problema nello spazio, in sala operatoria, nei data center, negli animali?

Se trovi qualcosa di più intelligente di ciò che avevi pensato, parti da lì.

### 4. Oggetto del 2150: la direzione
Abbozzalo prima della catena, per sapere dove vai. Poi è la catena a comandare: l'oggetto finale è la **somma delle invenzioni**, e ogni suo pezzo risolve uno dei bisogni scelti. Se un pezzo bello non ne risolve nessuno, esce. **Guarda davvero `brand/objects/letto-2150.jpg`**: è il livello e il linguaggio da raggiungere. Mancano più di 120 anni: tra il 1900 e oggi c'è la stessa distanza. Se l'oggetto potrebbe uscire tra dieci anni, è troppo timido.

1. **Il risultato ideale:** come sarebbe se la funzione avvenisse da sola, senza l'oggetto? Scrivi la risposta anche se è impossibile, poi torna indietro del minimo.
2. **Il pezzo colpevole:** quale parte dà la funzione *e* causa i difetti? È quella che deve sparire.
3. **Chi fa il suo lavoro:** cerca prima in ciò che è già lì: il corpo, il peso, il calore, la pioggia, il pavimento. L'idea migliore è spesso quella in cui **il nemico diventa il materiale**.
4. **Tre versioni con tre principi diversi.** Scarta le prime che ti vengono: sono quelle che verrebbero a tutti. Ognuna deve essere abbastanza buona da poterla difendere davanti a Francesco. Per le due perdenti scrivi che cosa avevano di *meglio* della vincente: se non trovi nulla, erano riempitivo, rifalle.

La vincente rispetta tutto questo:
- **Un pezzo familiare resta** e fa riconoscere l'oggetto in un secondo.
- **Una sola cosa impossibile nell'oggetto finale**, che si vede lavorare e si dice in meno di 12 parole.
- **Causa visibile:** si vede che cosa lo fa. "È smart", "l'AI capisce", "un materiale speciale" non spiegano nulla.
- **Meno pezzi di oggi.** Conta le parti di oggi e del 2150.
- **Stessa famiglia del letto**, con una forma tutta sua: avorio perlato con la luce dentro, grafite scura dove l'oggetto porta peso, oro dove una parte lavora, un elemento semplice che si ripete e si adatta, il meccanismo che si intravede, colore che informa (azzurro fresco o acqua, ambra caldo o energia). Si vede che è tecnologia: niente foglie, legno, sassi o cose che sembrano di oggi come aspetto finale. La natura può dare il *principio*, non il *look*. L'elemento che si ripete è diverso da quelli già usati: controlla "Forma" in tutti gli `episodes/*/story.md` (colonnine, perle, anelli, lamelle…). Se il director o Francesco ti danno già l'aspetto, parti da quello: salti le tre versioni e l'elemento nuovo.
- **Appoggiato a qualcosa.** L'oggetto sta a terra, in mano, addosso. Sospeso solo se un passo della catena lo rende necessario e lo spiega.
- **Ogni forma ha un perché.** Vedi `Why it looks like this` al passo 5.
- **Prova dello scambio:** se la stessa trovata funziona identica su un altro oggetto, è generica.

### 5. Catena: 4 o 5 invenzioni
Formato, in inglese: `1. [present] problem -> invention -> what is still wrong`. Prima le `[present]`, poi almeno due `[future]`.

Gli esempi qui sotto parlano del letto per mostrare il formato. **Non riusare le loro soluzioni:** ogni oggetto ha la sua.

**`[present]`** vuol dire: qualcuno l'ha già costruito o provato su questo oggetto, o su uno che fa lo stesso lavoro. **`[future]`** è tutto il resto, compresa l'unione di due cose vere mai messe insieme: in "Prova" scrivi `immaginato, unisce F4 e F5`.

Sotto ogni invenzione quattro righe, in inglese:
```
   - Why: you wake up hot because foam traps the heat your back gives off
   - Technology: heat pump, the same machine that cools a fridge
   - How: your back warms a thin tube > liquid inside carries the heat away > a pump pushes it to the foot of the bed > a plate releases it under your feet
   - Better: cool back, warm feet, at the same moment
```
- **Why** contiene `because`: il problema e la sua causa.
- **How** è il cuore: da 3 a 5 azioni separate da `>`, in ordine di tempo, ognuna con un pezzo che si vede e un verbo. Si parte da ciò che fa il corpo, si finisce su ciò che sente. Se un'azione non si può animare, non hai ancora capito come funziona.
- **Better** è la prova: ciò che prima era sbagliato ora si vede a posto, nello stesso punto.

**Il problema dopo.** Ce ne sono due tipi, entrambi buoni:
- lo crea l'invenzione appena arrivata ("le colonnine ti sostengono, ma i motori ronzano");
- c'era già, e si sente solo adesso che il più grave è sparito ("la schiena è dritta, ma ti svegli sudato").

Deve sempre essere un problema della persona e stare in `## Needs`. All'ultimo passo, al posto di "what is still wrong", scrivi che cosa adesso non serve più o che cosa fa l'oggetto completo. Non forzare un guaio solo perché nasca dalla soluzione: è così che nascono i passaggi senza senso.

**Le regole dell'ingegnere**
- **Un passo, un cambiamento.** Ogni invenzione aggiunge, cambia o toglie una parte, **oppure insegna un movimento nuovo a un pezzo che c'è già**: di solito è la scelta più intelligente. Un pezzo rimasto senza lavoro può uscire nello stesso passo, se si vede perché non serve più.
- **Quattro di norma, cinque al massimo.** Ogni invenzione ha circa 35 parole di voce: con cinque ne restano 30, e i meccanismi si accorciano. La quinta entra solo se senza di lei la versione finale è incompleta.
- **Due strade, poi una.** Per ogni problema confronta due soluzioni di campi diversi. Vince quella con meno pezzi e con un principio fisico che si vede.
- **Niente torna indietro.** Un'invenzione non riapre un problema già risolto. Controllale tutte a ogni passo.
- **L'energia viene da qualche parte:** sai dire che cosa muove ogni pezzo.
- **L'ultima è la più intelligente.** L'ultimo passo porta alla versione finale: tutti i pezzi lavorano insieme, in una sola immagine.
- **Prova del taglio:** togli un passo. Se non resta nessun problema irrisolto, non serviva.

Poi compila `## Step by step`, una riga per stato, dal passo 0 (oggi) all'ultimo: che cosa è cambiato, com'è **tutto** l'oggetto e **il meccanismo al lavoro**, che cosa lo dimostra. Chi legge solo la colonna "Che cosa si vede" deve poterlo disegnare. Nessun pezzo sparisce da solo.

Compila `## Why it looks like this`: una riga per ogni cosa che si vede nell'oggetto finale, con il passo che l'ha creata e il motivo. Un tratto senza passo è decorazione: toglilo. La riga `Appoggio` è obbligatoria.

Infine scrivi `## Told simply`: una frase numerata per passo, in italiano, massimo 30 parole, come la diresti a un amico a cena: *"Ti svegli sudato perché la schiuma trattiene il calore: un tubo sottile lo prende dalla schiena e lo porta ai piedi."* Se una frase ha bisogno di un'altra frase per essere capita, è il passo a essere sbagliato, non la frase.

### 6. Curiosità
Si compila **dopo** la catena, e non la cambia. Se per reggere un mistero devi inventare un passo, butta il mistero.
- **Belief:** ciò che tutti credono dell'oggetto e che la storia ribalta.
- **Question:** la domanda che nasce guardando per un secondo la versione finale al lavoro. Di solito è "come fa?".
- **Clue:** il dettaglio dell'oggetto finale che si capisce solo dopo averne visto il motivo.
- **Answer:** la risposta in una frase. La dà l'insieme delle invenzioni, non un colpo di scena.
- **Turn:** il primo fastidio, visto dalla fine: la stessa situazione dell'inizio, risolta.
- **Objection:** il primo commento scettico ("e se siamo in due?", "e se va via la corrente?") e la risposta che **si vede nell'oggetto**.

Sono indicazioni per lo script-writer, non frasi del copione.

### 7. Rilettura
Rileggi come se l'avesse scritta un altro. Trova **l'anello più debole e riscrivilo** prima di consegnare: ce n'è sempre uno.
- [ ] Leggo solo `Told simply`: capisco tutto al primo colpo, e ogni frase porta alla successiva.
- [ ] Ogni problema è una cosa che succede a una persona, con una causa vera.
- [ ] Il primo problema l'ho provato anch'io.
- [ ] Di ogni invenzione so indicare i pezzi e dire in che ordine si muovono, dal corpo al risultato.
- [ ] Si vede il problema sparire, nello stesso punto in cui si vedeva prima.
- [ ] Ogni passo cambia un pezzo solo, e nessuno riapre un problema già risolto.
- [ ] La versione finale risolve tutti i problemi insieme, e ogni sua parte ha un perché.
- [ ] Un ingegnere direbbe "furbo"; un bambino saprebbe rispiegarla.
- [ ] L'obiezione più ovvia ha una risposta che si vede.
- [ ] Ciò che esiste e ciò che è immaginato non si confondono.
- [ ] Accanto al letto, nello stesso museo, sembra fatto dalla stessa civiltà.
- [ ] `Strongest image` è una sola immagine, senza indicazioni di camera.

## Errori frequenti

| Sintomo | Soluzione |
|---|---|
| L'oggetto finale compare tutto insieme | Ogni pezzo che sparisce vuole il suo passo. Riscrivi `Step by step` prima della catena |
| La miglioria è "un sensore che…" | Mostra la causa: che cosa si muove, si scalda, si piega? |
| Il problema nuovo sembra appiccicato | Torna a `## Needs`: scegli un bisogno vero, anche se c'era già prima |
| Un passo parla di come la macchina decide, e non di chi la usa | Toglilo, o mostra quale fastidio risolve |
| "Come funziona" è una frase vaga o una metafora | Scrivi i pezzi e le azioni in `How`. La metafora può aiutare, mai sostituire |
| L'oggetto finale è sospeso perché "fa futuro" | Appoggialo. Se cade la magia, la trovata era debole |
| Il finale parla d'altro (la città, la gente, il pianeta) | Torna all'oggetto e a chi lo usa |
| Il prototipo fa meno di ciò che racconti | Nel passo `[present]` scrivi solo ciò che è stato provato. Il resto diventa `[future]` |
| `story_check`: anello spezzato | Riprendi nel nuovo difetto una parola del limite precedente, se il legame c'è davvero. Se non c'è, cambia l'anello |
