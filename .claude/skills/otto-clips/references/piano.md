# Il piano di produzione

Lo scrive il director, prima di approvare il copione. L'editor lo esegue con la procedura di `SKILL.md`.

Trasforma il copione approvato in `episodes/<id>/production.md`: che cosa si fa in casa, che cosa si genera, con quali istruzioni esatte e quanto costa. Non genera nulla e non spende.

## 1. Scegliere il metodo
Quattro metodi, dal più economico:

| Metodo | Che cos'è | Quando |
|---|---|---|
| `casa` | disegno e animazione con HyperFrames | spiegazioni, spaccati, trasformazioni precise, testi, numeri di pezzi da rispettare |
| `libreria` | clip o immagine già approvata, in `library/` o in `brand/`, mossa in casa. Costa 0 e non serve una scheda | sempre da cercare prima di generare |
| `immagine+casa` | un'immagine generata e approvata, mossa in casa: camera lenta, luce, livelli separati | serve bellezza e profondità, ma il movimento è poco |
| `clip` | video generato da un'immagine approvata | serve movimento morbido che in casa verrebbe rigido: tentacoli, corpo che si comprime, tessuto, onda continua |

`immagine+casa` è il metodo più trascurato e spesso il migliore: dà quasi tutta la bellezza al costo di una sola immagine e resta sotto controllo.

**Una scena merita una `clip` solo con tre sì:**
1. **Conta?** È la miglioria più forte o l'oggetto del 2150. Cioè: se fosse brutta, il video fallirebbe.
2. **Il movimento è organico?** Se si descrive come "il pezzo A va nel punto B", si fa in casa.
3. **Tollera l'imprecisione?** Il modello cambierà qualche dettaglio. Se la scena richiede un conteggio, un testo, un incastro o lo stesso punto della scena dopo, no.

**Apertura e chiusura** di solito si fanno in casa. Una clip va bene solo per un gesto organico di Otto, con primo e ultimo fotogramma presi dal nostro film: così il passaggio con le scene vicine e il ritorno all'inizio restano intatti. Nei vecchi episodi a disegni (`bed`, `door`) non è possibile.

**La tecnologia si spiega in casa.** Ogni novità ha un meccanismo (`tech` in `scenes.json`) che si vede lavorare in uno spaccato, con pezzi precisi: un modello li sbaglierebbe. Alla clip resta il gesto organico, non la spiegazione.

**Quante:** proposta di partenza 2-3 clip per video, non ancora confermata da Francesco, e mai più di 3. Mettile in ordine di importanza e scrivi quale cadrebbe per prima se il budget si dimezzasse. Preferisci le clip riusabili, per esempio Otto che entra: serve in ogni episodio.

**Due azioni nella stessa scena:** genera quella organica e fai l'altra in casa, sopra la clip. Se non si possono separare, è la scena a essere troppo piena: rimanda il copione.

**Un solo museo per video.** È quello caldo di `brand/otto-reference.png`, deciso da Francesco. Un'immagine dell'oggetto con un altro ambiente, come `letto-2150.jpg`, non può essere una partenza: va rifatta nel museo di Otto, usandola come riferimento per l'oggetto. Durante il racconto la luce può abbassarsi, ma il luogo resta lo stesso.

## 2. Preparare l'immagine di partenza
Decide lo stile più del prompt: il modello copia ciò che vede. Un'immagine debole dà una clip debole, pagata.
- Nel piano può essere `DA CREARE`, con il prompt dell'immagine (base in `brand/stile_otto.md`, sezione 10) e il suo costo. Quando si anima deve esistere e avere almeno 4 con `otto-occhio`.
- 9:16, almeno 720×1280, senza testi, sottotitoli o etichette. Attenzione: `brand/objects/` contiene copie a 576×1024, gli originali vanno chiesti a Francesco tramite il capo. `otto-reference.png` è 2:3: serve come riferimento per creare, non come partenza diretta.
- Mostra già tutto ciò che servirà: un pezzo che entra dopo viene inventato dal modello.
- Contiene l'istante **prima** dell'azione, con spazio libero dove andrà il movimento.
- Se la scena dopo è fatta in casa e deve agganciarsi, usa anche l'immagine finale, e scegli un modello che la accetta. Il prompt da solo non fissa un punto d'arrivo.
- Se la clip copre un tratto del film, la partenza è un nostro fotogramma: scrivi `DAL FILM`. L'editor lo ricava con `clips.py frames`, senza costi.

## 3. Scrivere il prompt
In inglese, da 30 a 90 parole, in quest'ordine:

1. **Blocco dello stile:** `Keep the characters, colours, outlines and lighting exactly as in the first frame.`
2. **Un'azione sola**, dall'inizio alla fine: chi, quale parte, in che direzione, quanto veloce, come finisce. Ciò che si muove **di conseguenza** (il corpo che segue l'onda) fa parte della stessa azione.
3. **Al massimo un movimento secondario** leggero: vapore, luce, una punta che si arriccia.
4. **Una camera sola:** `Locked camera` oppure un movimento lento.
5. **Il finale:** come si ferma. Serve per tagliare pulito.
6. **Poche esclusioni**, solo sui guasti probabili: `No extra tentacles, no morphing, no mouth movement, no text.`

Perché così: nell'immagine ci sono già soggetto, ambiente e stile. Ridescriverli spreca il prompt e può contraddirla. Due azioni nella stessa clip si mescolano.

Per le clip questa guida vale più dell'esempio "Clip animata" in `stile_otto.md`, che contiene più azioni insieme. Per le immagini ferme vale `stile_otto.md`.

**Parole da non usare nelle clip:** `photorealistic`, `realistic`, `4k`, `8k`, `3D render`, `cinematic lighting`, `epic`, `dynamic`, `hyper-detailed`. Spingono verso il realismo o non dicono che cosa si muove. `epic movement` non è un'istruzione, `the raised tentacle lowers slowly to the floor` sì.

| Debole | Forte |
|---|---|
| Otto the cyborg octopus in a beautiful museum moves epically and enters the bed, camera flies around, 4k | Keep the characters, colours, outlines and lighting exactly as in the first frame. The key on Otto's chest brightens. Then his raised tentacle lowers slowly toward the bed, the movement starting at the base and reaching the tip last. A thin wisp of vapour leaves the siphon. Locked camera. He ends still, the tip almost touching the light. No extra tentacles, no morphing, no mouth movement. |

Prompt per l'oggetto del 2150: descrivi **la funzione che lavora**, non la bellezza. `The columns rise one after another from head to feet, a single slow wave, each settling before the next.`

## 4. Modello, durata, costo
Leggi `modelli.md`. Durata: il primo secondo intero sopra la scena. Se il margine per tagliare è sotto 0,3 secondi, aggiungi un secondo. Il costo cambia con la durata. Audio sempre spento: voce e suoni si fanno a parte.

Il costo si legge dall'account il giorno in cui si chiede il sì, mai a memoria. Conta anche le immagini di partenza e aggiungi **metà del totale per le ripetizioni**: le prime prove non riescono sempre, e un preventivo che lo nasconde costringe a tornare da Francesco.

## 5. Scrivere il piano
Copia `.claude/skills/otto-clips/assets/production.md` in `episodes/<id>/production.md` e compilalo. La colonna **Luce** è la scaletta dei colori: leggila dall'alto in basso, deve raccontare l'emozione anche da sola. Se è uguale per tutte le scene, il video sarà monotono.

```
python3 .claude/skills/otto-clips/scripts/plan_check.py <id>
```
Controlla scene mancanti, campi vuoti, prompt, durata e somma dei costi. Non controlla il gusto: quello è tuo.

## 6. Ordine della spesa
1. Prova gratuita dell'episodio approvata.
2. Costi riletti dall'account e aggiornati nel piano.
3. Il capo porta la cifra totale a Francesco. Il capo lo registra in `approvals.json`. Va anche acceso `spend.final_enabled` in `config.json`, altrimenti nulla parte.
   Poi l'editor riporta le clip approvate in `film/clips.json`, con gli stessi valori.
4. Immagini di partenza, giudicate prima di animarle.
5. **Una** clip di prova alla qualità più bassa, la più rischiosa. Se funziona, le altre.
6. Clip scartata: si cambia una cosa sola nel prompt o nell'immagine. Dopo due tentativi falliti si passa all'alternativa gratuita.

## Quando scartare una clip
Tentacoli non otto o fusi, contorni che tremano, viso o chiave che cambiano, stile che scivola verso il 3D, azione che non si completa, primo o ultimo fotogramma che salta rispetto alla scena vicina. "Peccato, quasi" è uno scarto: in montaggio si vedrà di più.
