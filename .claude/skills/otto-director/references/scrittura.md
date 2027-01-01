# Scrivere per la voce di Otto

Le regole con un numero sono controllate da `script_check.py`. Le fonti sono in `ritenzione.md`: non serve leggerle per scrivere.

## Prima regola: ogni frase ha un compito
Direttiva di Francesco del 1° gennaio 2027: chiaro, incalzante, **nessuna frase messa a caso**. Ogni frase fa avanzare la spiegazione. In `script.md`, sezione `## Line jobs`, ogni scena dichiara a quale invenzione serve e che cosa fa:

| Compito | Che cosa dice | Esempio |
|---|---|---|
| `problem` | che cosa ti succede, e perché | You wake up hot. Foam traps the heat your back gives off. |
| `invention` | che cosa è stato inventato per quel motivo, con il suo nome | So the bed got a heat pump. |
| `how` | i pezzi che si muovono, in ordine | A thin tube takes the heat from your back and pushes it to your feet. |
| `result` | il problema sparito, nello stesso punto | Cool back. Warm feet. |

Formato: `- s04: 2 problem`, oppure `- s05: 2 invention + how` se una scena ne fa due. Ogni invenzione ha tutti e quattro i compiti, in quest'ordine, poi si passa alla successiva. `hook` e `closing` non si elencano.

Per incalzare, una scena può chiudere un'invenzione e aprire la successiva: `- s03: 1 result + 2 problem`, *You are cool, but crooked. The flat bed lets your waist hang.* In `## Chain` la stessa scena può stare in due anelli.

- **Prova del taglio:** leggi tutto senza quella frase. Se si capisce lo stesso, toglila, anche se è bella.
- **Prova dello sconosciuto:** chi sente una volta sola sa dire che problema c'era, che cosa è stato inventato e come funziona.
- **Niente frasi ponte**, confidenze o enigmi. Il passaggio al futuro lo dice la scritta `IMAGINED`: la voce è già sul problema dopo.
- Le parole di `how` vengono dalla riga `How` di `story.md`: stessi pezzi, stesso ordine.

## La voce
Otto è un vecchio saggio, profondo e sicuro, che spiega un'invenzione come se l'avesse smontata lui. Parla **svelto e senza esitare**: la saggezza sta nella precisione, non nelle pause. Parla a una persona sola.

| Otto fa | Esempio | Otto non fa |
|---|---|---|
| dice il meccanismo in parole che si vedono | *The ring squeezes. The gel rises.* | "Amazingly, it senses your body heat" |
| nomina la cosa e tace | *One ribbon. No legs.* | "leaving a minimal, elegant design" |
| lascia capire di esserci stato | *I was there when the legs came off.* | "Scientists have developed" |
| sa qualcosa di te | *You felt it this morning.* | "Many people experience" |

- **Dice "I" da una a quattro volte**, sempre dentro una frase che spiega: *I took the motors out.*
- Al massimo una domanda in tutto il copione, e mai nel finale: lì suona come una richiesta di commenti. Mai esclamazioni.
- Gli esempi di questa guida mostrano il meccanismo. Non riusarne le parole.
- Niente parole misteriose: "ancient secret", "whisper", "destiny".

## Le battute
**Facoltative, al massimo due.** Una battuta passa solo se è *anche* la frase che spiega il problema o il risultato. *Your blanket retires* dice che la coperta non serve più: resta. *Offices should try it* non dice nulla del letto: via. Elencale in `## Wit` con la scena; se non ce ne sono, scrivi `none`.

- La battuta **fa avanzare la storia**: dice il difetto o la soluzione. Se si può togliere senza perdere un passaggio, è un inciso: riscrivila.
- Breve: preparazione, colpo, avanti. Mai spiegarla, mai due di fila.
- Prende in giro le abitudini, mai il corpo, il dolore o le persone. Chi guarda deve sentirsi complice.
- Niente giochi di parole deboli, riferimenti di moda, "folks", "spoiler".
- Un fatto sui polpi deve essere vero, come il resto: scrivilo in `## Facts to check`.

## Il perché di ogni forma
Chi guarda deve poter dire "certo, è così perché…". Ogni miglioria dice **perché serve, quale tecnologia usa, che cosa migliora**: regole e campo `tech` in `perche-e-tecnologia.md`.

- Circa 35 parole per invenzione, nei quattro compiti. Mai una battuta al posto del meccanismo.
- Il meccanismo si dice con un verbo che si vede: *Current tightens a gold ring, and soft gel rises.*
- "Smart", "AI", "nano" e "quantum" non sono spiegazioni.
- Ogni stranezza dell'oggetto finale sta in `strange_details` con la scena che la spiega. Se non ha un perché, toglila dall'immagine.
- **Niente sospeso per bellezza.** L'oggetto poggia, pende o è fissato. Se galleggia, `strange_details` lo dice e una scena spiega perché e che cosa lo tiene su.
- L'anno è il **2150**. La voce non lo dice: compare in `on_screen_text` come `2150 AD`, nella scena in cui si vede l'oggetto finito.

## Primi 3 secondi
1. **La prima frase ha al massimo 7 parole** e si capisce da sola. Tutta l'apertura, al massimo 12.
2. Contiene **una cosa concreta e una impossibile**. Solo concreta è ovvia, solo misteriosa è vaga: in entrambi i casi si scorre via.
3. Mostra **la versione finale al lavoro** e fa chiedere "come fa?". La risposta è tutto il video, e si chiude quando l'oggetto è completo.
4. Dice ciò che l'immagine da sola non dice. L'immagine mostra una sedia senza gambe; la voce dice *Someone just stood up.*
5. Niente presentazioni: né "This is", né "Meet", né il nome del museo.

Scrivi cinque aperture con almeno quattro meccanismi diversi. La tabella non è chiusa: puoi inventarne altri. Scegli quella che fa nascere la domanda più forte, non la frase più bella. Il meccanismo non è quello degli ultimi due episodi in `brand/continuity.md`.

| Meccanismo | Come funziona | Esempio |
|---|---|---|
| Assenza | manca ciò che sembra indispensabile | This bed has no legs. No mattress. Nothing is holding you. |
| Contraddizione | due frasi vere che si negano | This door is always open. You will never get in. |
| Minaccia | una cosa familiare ti fa qualcosa | Every chair you own is slowly bending you. |
| Domanda | una sola, concreta | What is holding you up when you sleep? |
| Promessa | ciò che fra un minuto vedrai diversamente | In one minute, you will not trust your own key. |
| Voce contro immagine | la voce dice una cosa, il quadro mostra il contrario | Someone is sitting in this chair. *(la sedia è vuota)* |

## Tensione
La tensione viene da **ciò che sta per succedere a te**, non da parole forti.

**I problemi sono veri.** Ognuno è qualcosa che succede al corpo o alla vita di chi guarda, già scelto nella storia. Non renderlo più cupo o più strano di com'è: la tensione viene da quanto è riconoscibile e da quanto in fretta arriva la soluzione.

**Chiaro al primo ascolto.** Chi ascolta sente ogni frase una volta sola: per ogni problema, il difetto in parole comuni e la sua causa.

**Dai un nome alle cose.** La prima volta che compare una parte nuova, dilla con un nome comune e di' che cosa fa: *One ribbon of steel holds you.* Dopo puoi dire solo *the ribbon*. Nelle scene `how` ripeti il nome del pezzo: *a plate turns the air upward*, non *turns it up*. *It* e *they* solo se la cosa è stata nominata nella stessa scena o in quella prima: chi ascolta non può tornare indietro.

**Incalza.** Appena un problema è risolto arriva il successivo, senza respiro. Problema e soluzione stanno nella stessa scena o in due scene vicine.

**Fai sentire il nesso senza dirlo.** "But" e "So" sono il motore, ma sentiti dieci volte diventano un metronomo. Al massimo **tre scene iniziano con "But" e tre con "So"**. Negli altri casi:

| Invece di | Prova |
|---|---|
| But the ribbon bends too late. | You lean back. The ribbon bends too late. |
| So the legs disappear. | The legs go, one by one, until you stop counting. |
| But now nobody holds you. | Reach behind you. Nobody is there. |

**Il passaggio al futuro** non ha una frase sua. La prima scena `invention` immaginata porta la scritta `IMAGINED`, e la voce continua. Il problema che la precede resta `present`.

**La parte vera non è una lezione.** Le migliorie che esistono già sono il punto dove si scorre via. Dille con ciò che fanno al corpo, in una o due scene ciascuna, senza "some", "in one test" e altri termini da verificatore.

## Frasi da ascoltare
- **Ritmo incalzante:** 180-195 parole e mai più di 14 per scena. Il video resta tra 60 e 75 secondi perché la voce va più veloce, non perché si dice meno.
- Una frase, un'idea. **4-12 parole**, mai oltre 14. Mescola: almeno una di 1-3 parole e **almeno quattro di 8 o più**, di cui una lunga e lenta, da 11 a 14. Mai più di quattro frasi di fila sotto le 6 parole: a raffica, sembrano slogan.
- **La parola che colpisce sta in fondo.** *Under you there is only air*, non *There is only air under you*.
- Verbi che fanno qualcosa: pull, fold, sink, lean. Un aggettivo resta solo se si può disegnare.
- Parole che un bambino di dieci anni conosce.
- Niente cifre. In lettere vanno bene solo i numeri che si vedono in un colpo (*two*, *a thousand*). Le date stanno in `on_screen_text`.
- Non dire ciò che si vede già. Se `visual` mostra le gambe che si spezzano, la voce dice che cosa significa per te.
- Un'antitesi ("not X, but Y") al massimo una volta.
- Evita suoni che inciampano: *its ceaseless motion's cost*. Se non riesci a dirla in un respiro, spezzala.

## Finale
Il finale mostra **la versione finale intera**, con tutte le invenzioni che lavorano insieme, e chiude la domanda dell'apertura. Una frase semplice e saggia, sull'oggetto o su chi guarda.

1. L'apertura, riascoltata dopo il finale, ora si capisce. In `## Turn` scrivi `Heard first:`, `Heard last:` e `Doubt left:`; se non resta nessun dubbio, scrivi `none`.
2. **Al massimo 18 parole.** L'ultima frase ne ha **al massimo 8** ed è la più semplice del copione.
3. Riprende almeno una parola dell'apertura, così l'orecchio la riconosce.
4. Non nomina l'anno: "In 2150…" chiude già tutti i primi episodi ed è diventato una formula.
5. **Prova del taglio:** togli l'ultima frase. Se il colpo è già arrivato, era una spiegazione: lasciala fuori.
6. Il video finisce sull'ultima parola: niente dopo.

## Struttura

| Secondi circa | Contenuto | Parole circa |
|---|---|---|
| 0-4 | Apertura: la versione finale al lavoro | 7-12 |
| 4-15 | Oggetto di oggi, primo problema e prima invenzione | 35 |
| 15-55 | Le altre invenzioni, una dopo l'altra: problema, invenzione, come funziona, risultato | 35 ciascuna (30 se sono cinque) |
| ultimi 5 | Versione finale completa | 10-18 |

La prima scena parte da un gesto, non da una presentazione: *You press it again, knowing it does nothing*, non *This is your elevator*.

## Se una frase non funziona
Chiediti, nell'ordine: la posso togliere? Posso dirla con ciò che fa il corpo? La parola forte è in fondo? Dice qualcosa che si vede già?
