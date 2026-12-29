# Prompt per Claude Code: la fabbrica dei video di Otto

Come usarlo:
1. Crea una cartella vuota, per esempio `otto-museum`.
2. Dentro crea `brand/` e salvaci l'immagine di Otto "Otto e la chiave del museo", con il nome `otto-reference.png`.
3. Copia in `brand/` anche `stile_otto.md`, la guida allo stile. In caso di dubbio sull'aspetto vale quella.
4. Copia nella cartella principale questo file e `prompt_skill_otto.md`, poi apri Claude Code qui dentro.
5. Scrivi: `Leggi prompt_skill_otto.md ed eseguilo per intero.`

**Come si dividono i compiti:** questo file contiene installazione, mondo di Otto, direzione creativa e fasi. `prompt_skill_otto.md` definisce skill, script, formato di `scenes.json` e prove, e **prevale in caso di conflitto**. Per l'aspetto prevale `brand/stile_otto.md`.

---

## Il tuo compito

Costruisci in questa cartella un sistema di skill che trasforma un argomento ("bed", "door", "shoe") nella storia di quell'oggetto, dalla prima versione a quella del 2050, in un video verticale finito di 60-75 secondi, in inglese, con protagonista Otto.

Ogni video deve essere fluido, solenne e ipnotico. Tiene incollati per tensione e curiosità, non per simpatia. Il sistema deve costare poco e reggere 4 video al giorno.

Parla con me in italiano. Script, voce e testi nei video sono in inglese.

**Il principio che decide tutto:** le skill si costruiscono una volta sola. Per ogni video l'agente riempie un file `scenes.json` e riusa modelli grafici già pronti. Riscrivere l'animazione da zero ogni volta costerebbe troppo e darebbe risultati incoerenti.

## Regole di lavoro

- Procedi per fasi. Fermati solo dove trovi **STOP**.
- Non spendere crediti (Kling, ElevenLabs, API immagini) senza il mio sì al costo totale mostrato prima. Una volta approvato un lotto, non richiederlo per ogni singolo file di quel lotto.
- Non ripetere mai in automatico una generazione a pagamento fallita: controlla prima se è già partita.
- Non pubblicare nulla sui social.
- Le chiavi API stanno solo in `.env`, che va in `.gitignore`. Non chiedermele in chat: dimmi quale variabile compilare.
- Prima di usare una skill scaricata, leggi il suo `SKILL.md` e i suoi script. Se fa qualcosa di inatteso, non usarla e dimmelo.
- I nomi dei modelli e i prezzi cambiano: verificali sulla documentazione o dall'account, non andare a memoria.
- Se HyperFrames propone di inviare note d'uso, la risposta è no.

---

## Fase 0: controllo e installazione

Controlla Node 22.19 o superiore, FFmpeg, Python 3 e Git. Se manca qualcosa, dimmi il comando per il mio sistema.

Installa nel progetto:

```bash
git init
npx -y skills add heygen-com/hyperframes -a claude-code -s hyperframes hyperframes-cli hyperframes-registry media-use -y
npx -y skills add elevenlabs/skills -a claude-code -s text-to-speech music sound-effects setup-api-key -y
npx -y skills add anthropics/skills -a claude-code -s skill-creator -y
npx -y hyperframes doctor
```

Ignora `prompt_blender_museo.md`, se presente: era pensato per lo stile 3D, ora abbandonato.

Installa il plugin ufficiale di Kling:

```bash
claude plugin marketplace add klingai-tech/claude-plugin
claude plugin install kling-ai@klingai
```

Il collegamento a Kling (`/mcp`, poi `Authenticate`) lo faccio io quando attivo l'abbonamento. **Fino ad allora tutto deve funzionare anche senza Kling.**

Solo da leggere come riferimento, senza installarle: le skill `kurzgesagt` e `stick-figure` di `github.com/artemnovitckii/claude-animation-skills` (licenza MIT). Studia come gestiscono ritmo e tempi, non copiarne lo stile.

Non installare altre skill video: istruzioni in conflitto peggiorano il risultato.

Crea questa struttura:

```
brand/        riferimenti di Otto, palette, font, oggetti ricorrenti
library/      clip, sfondi, effetti e musiche riutilizzabili, con index.json
episodes/     una cartella per video: script, scenes.json, status.json, audio, render
ledger/       credits.csv
.claude/skills/
```

Riavvia la sessione se le nuove skill non compaiono. Alla fine mostrami una tabella: strumento, versione, stato.

---

## Fase 1: la bibbia del personaggio

Scrivi `brand/BIBLE.md` con questi contenuti.

**Il concetto, regola principale.** Il museo espone **oggetti di uso comune del 2050**, non oggetti del passato. Ogni video mostra un oggetto del futuro e spiega come ci si è arrivati, partendo dalla sua prima versione. Gli oggetti antichi e di oggi si vedono solo **durante il racconto**, mai nelle teche.

**Il mondo.** *The Museum of Ordinary Things*, anno 2050. Un museo immenso, ultramoderno, luminoso e tranquillo: architettura bianca e curva, grandi archi, un enorme lucernario circolare da cui entra la luce del mattino, pavimento chiaro e lucido, poche teche di vetro sospese, qualche albero in vaso bianco. Pulito e silenzioso, mai cupo né affollato. Nel 2050 tutti usano questi oggetti e nessuno ricorda più perché sono fatti così. Ogni oggetto conserva la memoria di tutte le sue versioni precedenti, e solo il custode può entrarci.

**Otto.** Una presenza mistica e severa in un luogo sereno: il contrasto crea la tensione. Mai buffo, mai tenero.
- **Il suo aspetto è descritto solo in `brand/stile_otto.md`**, sezione 4. Non ricopiarlo altrove: così, se cambia, si aggiorna in un punto solo.
- In breve: polpo cyborg alto 2,5 metri, otto tentacoli, chiave luminosa del museo sul petto, un occhio vivo e uno meccanico.
- Gesti solenni e misurati: un tentacolo si alza piano, indica, accoglie. Mai gesticolare.
- La voce sembra arrivare dal museo stesso.
- Si muove poco e lentamente. L'immobilità fa più effetto del movimento.

**La sua storia.** La sua specie viveva pochi anni. Lui è l'unico che ha smesso di morire: ogni volta che una parte cedeva, il museo l'ha sostituita. Nessuno sa quanta parte di lui sia ancora viva. Ogni tentacolo custodisce ricordi diversi, e uno si rifiuta di raccontare i suoi.

**Voce.** Profonda, lenta, precisa. Frasi brevi e pause vere. Non spiega come un insegnante: rivela, come chi ha visto tutto. L'ironia è rara, secca e fredda.

**Misteri di lunga durata.** Una vetrina vuota con la targhetta "2051". Un piccolo dettaglio di Otto che cambia dopo ogni visita. Tieni il registro di questi dettagli in `brand/continuity.md`, così non ci contraddiciamo.

**Palette.** Ricavala da `brand/otto-reference.png` e salvala in `brand/tokens.css`, con contrasti leggibili su telefono.

---

## Fase 2: crea sei skill

Creale seguendo `prompt_skill_otto.md`. Le sezioni qui sotto sono la **direzione creativa** da portare dentro ogni skill: file, script, soglie e formato dei dati stanno nella specifica.

### 1. `otto-director`: idea, ricerca e script

Input: un argomento. Output: `script.md`, `facts.md`, `scenes.json`.

Struttura del video:

| Tempo | Contenuto |
|---|---|
| 0-3 s | L'oggetto del 2050, riconoscibile ma strano. Una frase sul dettaglio che non torna |
| 3-5 s | La chiave di Otto si accende, lui si comprime ed entra. La camera torna indietro nel tempo con lui |
| 5-40 s | Solo voce. Dalla prima versione dell'oggetto fino a oggi, con la catena "you… but… so…": 4-5 problemi reali in ordine storico |
| 40-43 s | Il punto di oggi: lo spettatore riconosce l'oggetto che ha in casa |
| 43-60 s | Da oggi al 2050: 2-3 passaggi inventati ma plausibili, con la stessa catena |
| ultimi 5-8 s | Torna l'oggetto dell'inizio. Ora ogni stranezza ha un motivo. Frase finale che lascia un dubbio |

**Come inventare l'oggetto del 2050**
- Si riconosce la funzione in un secondo, ma manca o cambia una cosa che oggi sembra indispensabile: un letto senza materasso, una porta senza porta.
- Ogni stranezza deve essere spiegata da un passaggio del racconto. Se non serve alla storia, toglila.
- Parti da ricerche o prototipi veri, e citali in `facts.md`.
- Niente magia: deve sembrare il passo successivo di ciò che esiste.
- Disegna prima l'oggetto finale, poi scrivi la storia che ci arriva.

Regole:
- Seconda persona, presente. Una sola idea per frase. Tra 140 e 175 parole.
- Ogni "but" nasce davvero dalla soluzione precedente. Se si può togliere un passaggio senza rompere la catena, toglilo.
- Tono serio e solenne. Al massimo un momento di ironia secca, mai una battuta da cartone.
- La tensione cresce a ogni "but": ogni problema deve sembrare inevitabile.
- I fatti storici vanno in `facts.md` con due fonti ciascuno. Un fatto incerto si toglie o si riscrive.
- Il passaggio tra storia vera e futuro inventato deve essere chiaro: cambio di luce e una frase che lo dichiara, diversa a ogni episodio.
- Nella descrizione del video scrivi che la parte dopo il presente è immaginata.
- L'apertura ha al massimo 12 parole: deve stare in 5 secondi con una voce lenta.
- Scrivi 5 aperture diverse, valutale e tieni la migliore, spiegando in una riga perché.
- Rileggi lo script a voce alta, cioè simulando pause e respiri, e accorcia ciò che inciampa.
- Non ripetere apertura, chiusura o struttura degli ultimi 10 episodi.

### 2. `otto-art`: immagini coerenti

- Usa sempre `brand/otto-reference.png` come immagine di riferimento.
- In `draft` usa la sagoma provvisoria in `brand/otto/`. Le regole sul kit valgono solo in `final`, dopo il mio sì al costo.
- Il kit di base si crea una volta sola: Otto di fronte, di lato, di tre quarti, 4 stati degli occhi, 4 pose, 6 ambienti del museo ampi e luminosi.
- **Stile: cartone animato 2D ben fatto**, come descritto in `brand/stile_otto.md`. Leggilo prima di creare qualsiasi immagine e usa i prompt pronti che contiene. Dentro l'oggetto resta lo stesso cartone, ma più semplice e grafico.
- Niente fotorealismo, render 3D, tratteggi a inchiostro o grana di carta.
- Le immagini di riferimento sono sempre nitide, senza motion blur.
- **Le immagini di Otto e del museo si generano una volta sola** e poi si riusano. Quelle dentro l'oggetto si disegnano in SVG con codice, senza generatori a pagamento.
- Per ogni episodio cerca prima in `library/`, poi genera solo quello che manca.
- Oggetti e personaggi su sfondo trasparente, a strati separati, così si possono animare.
- Mai testo dentro le immagini: lo aggiunge HyperFrames.
- Per il kit di Otto usa ElevenLabs con `gpt-image-2.5-sunburst`, sempre con il riferimento collegato. Mostrami il costo prima di partire.
- Se il fornitore ha una modalità differita a prezzo ridotto, usala per i lotti.

### 3. `otto-voice`: la voce detta il ritmo

- In `draft` usa la voce locale gratuita, in `final` ElevenLabs. Ottieni i tempi parola per parola, dalla sintesi stessa o trascrivendo l'audio.
- Scrivi i tempi reali in `scenes.json`. Le scene si adattano alla voce, mai il contrario.
- Una sola voce fissa per Otto, scelta una volta e salvata in `config.json`.
- Musica calma e minimale sotto la voce: note lunghe, un basso profondo, silenzi prima delle rivelazioni.
- Molto riverbero nelle scene del museo, meno dentro l'oggetto.
- Effetti sonori sui movimenti visibili. Riusa quelli in `library/`.
- Livello finale intorno a -14 LUFS, con picco non oltre -1 dBTP.

### 4. `otto-hook`: i primi 5 secondi

- La scelta predefinita è HyperFrames. Kling si usa solo in `final`, dopo il mio sì. Serve per far muovere Otto in modo credibile, ma un cartone 2D si presta all'animazione a strati, quindi usalo solo dove questa non basta.
- Punta su clip riutilizzabili: l'occhio che si apre, i tentacoli che si muovono, Otto che si comprime. Combinate con inquadrature e oggetti diversi, bastano per molti video.
- Parti sempre da un'immagine già approvata, come primo fotogramma.
- Leggi dall'account modelli, durate e costi reali prima di proporre qualcosa. Se è disponibile, usa la bozza a 480p e porta in alta qualità solo quella buona.
- Una sola azione semplice per clip, audio del modello spento. Se nella clip i tentacoli si fondono, spariscono o aumentano, scartala.
- Prima di generare controlla `ledger/credits.csv`. Fermati se la spesa supera la quota giornaliera in `config.json`.
- Budget mensile iniziale: 2.400 crediti per aperture nuove, 300 per clip riutilizzabili, 300 per rifacimenti.
- Salva ogni clip buona in `library/` con etichette.
- **Se Kling non è collegato,** crea una versione provvisoria con HyperFrames partendo dall'immagine: camera lenta in avanti, profondità simulata a strati, luce che cambia, occhio che si accende.

### 5. `otto-animate`: il montaggio con HyperFrames

I modelli di scena sono guidati solo da `scenes.json`:

1. `object-build`: l'oggetto cresce pezzo dopo pezzo
2. `problem-hit`: arriva il problema, con reazione fisica
3. `fix-snap`: la soluzione si incastra al suo posto
4. `cutaway`: spaccato interno con frecce ed etichette
5. `time-jump`: salto d'epoca con cambio di luce
6. `future-2050`: da oggi al 2050, stessi colori ma luce più chiara e forme più semplici
7. `end-loop`: chiusura che si collega al primo fotogramma

Regole di movimento:
- 1080×1920, 30 fps.
- Un cambio visivo ogni 2-4 secondi. Nessun tratto del tutto fermo oltre 0,7 secondi, salvo le pause previste.
- Le scene con Otto sono lente e quasi immobili. Quelle dentro l'oggetto hanno più ritmo: il contrasto crea tensione.
- **Motion blur** naturale, come un otturatore a 180°: leggero sui gesti di Otto, più forte quando si comprime nell'oggetto e nei passaggi veloci tra scene. Mai su occhi, testi, sottotitoli o momenti fermi.
- Nelle clip Kling chiedi il motion blur nel prompt. In HyperFrames usalo solo sugli elementi veloci e controlla che il render resti fluido. Non applicarlo due volte sulla stessa clip.
- Movimenti con anticipo, accelerazione e assestamento. Mai lineari, salvo le panoramiche lente.
- Il movimento con cui si esce da una scena continua in quella dopo.
- Passaggio invisibile tra clip Kling e animazione: stesso ultimo fotogramma, stessa luce, stessa palette.
- Sottotitoli grandi, 1-3 parole alla volta, dentro l'area sicura. Tieni libero il 15% in alto, il 20% in basso e il 12% a destra, dove le app mettono i pulsanti.

### 6. `otto-produce`: regista di produzione e controllo qualità

Comandi:
- `/otto-produce bed` crea un episodio
- `/otto-produce batch 4` crea i prossimi quattro argomenti in lista
- `/otto-produce resume <episodio>` riparte dal passaggio fallito, senza rigenerare ciò che è già stato pagato

Ordine: director, voice, art, hook, animate, controllo, consegna. Salva lo stato dopo ogni passaggio in `episodes/<id>/status.json`.

Controllo qualità, con esito scritto in `qc.md`:
- durata tra 60 e 75 secondi, 1080×1920, 30 fps, audio presente
- voce e sottotitoli allineati entro 0,15 secondi
- nessun testo tagliato, sovrapposto o fuori dall'area sicura
- nessun fotogramma nero, bianco o bloccato per più di 0,7 secondi
- Otto uguale al riferimento: otto tentacoli, nessuno in più o fuso con un altro
- guarda davvero un fotogramma ogni 2 secondi, più quelli intorno a ogni taglio
- voto da 1 a 5 su apertura, chiarezza, tensione, presenza di Otto, bellezza. Sotto 4 in una voce, correggi solo quella parte. Massimo due giri, poi consegna spiegando cosa resta debole

Consegna in `episodes/<nome>/final/`: MP4, copertina, titolo, descrizione, hashtag e la nota **obbligatoria** di attivare l'etichetta "contenuto AI" quando si pubblica.

---

## Il formato di `scenes.json`

Vale solo lo schema nella Parte B di `prompt_skill_otto.md`.

---

## Fase 3: prova gratuita

Esegui le prove della Parte D di `prompt_skill_otto.md`, con gli episodi `bed` e `door` in `draft`, senza spendere nulla. Correggi le skill, non solo i video.

**STOP 1.** Consegnami quanto chiesto nella Parte E della specifica e aspetta il mio ok.

## Fase 4: primo episodio vero

Prepara un preventivo unico con immagini, voce, musica ed eventuale clip Kling.

**STOP 2.** Aspetta il mio sì al costo.

Poi genera il kit di base di Otto, la voce definitiva e l'episodio `bed` completo.

**STOP 3.** Mostrami il risultato. Dopo le mie correzioni, aggiorna le skill in modo che valgano anche per i prossimi video.

## Fase 5: lotto di prova

Scrivi gli script di altri tre episodi scelti fra: shoe, money, toilet, glasses, elevator, traffic light, fork, umbrella, window.

Produci il lotto con `/otto-produce batch 3` e confronta i quattro video. Se due si assomigliano troppo per apertura, ritmo o chiusura, riscrivi il più debole.

Chiudi con un rapporto: costo reale per video, tempo per video, crediti rimasti, cosa migliorare.

L'automazione giornaliera con n8n viene dopo, solo quando i video mi convincono.

---

## Quando il lavoro è finito

- Le sei skill esistono e funzionano anche in una sessione nuova.
- `/otto-produce <argomento>` arriva all'MP4 senza interventi manuali, a parte le approvazioni di spesa.
- Quattro episodi hanno superato il controllo qualità.
- Ogni fatto storico ha due fonti.
- `README.md` spiega in italiano come usare, modificare e riprendere il sistema.

Parti da `prompt_skill_otto.md`, che richiama le Fasi 0 e 1 quando servono.
