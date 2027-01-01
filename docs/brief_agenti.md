# Brief per creare e migliorare gli agenti di Otto

Per Claude Code, dentro il repository `Otto-Video-Factory`. Ogni chat lavora su **un solo agente**: leggi la Parte 1 e la sezione del tuo agente nella Parte 2. In caso di conflitto con altri file vale questo.

---

# PARTE 1. Uguale per tutti

## Dove siamo (31 dicembre 2026)

- Serie *The Museum of Ordinary Things*: video verticali in inglese di 60-75 secondi, cartone 2D di qualità. Custode: Otto, polpo cyborg serio e mistico.
- Ogni video parte dall'**oggetto di oggi**, ne mostra i difetti e lo migliora pezzo per pezzo fino al 2150. Ogni invenzione risolve un problema vero di chi lo usa, poi si passa al successivo.
- Esistono sei agenti in `.claude/agents/`, le skill `otto-*`, due video vecchi (`bed`, `door`) e la storia con copione di `bed-2150`. Gli agenti non hanno ancora mai lavorato insieme.
- Il difetto più grande finora: immagini troppo semplici, bianche e comuni.

## Decisioni di Francesco

- **Otto:** l'aspetto è quello di `brand/otto-reference.png`. Non cambiarlo.
- **L'anno è il 2150**, non più il 2050.
- **Ogni novità si spiega:** perché serve, quale tecnologia usa e come funziona, che cosa migliora. Vale soprattutto per story-writer e script-writer. Metodo: `.claude/skills/otto-director/references/perche-e-tecnologia.md`.
- **Niente oggetti sospesi senza motivo.** La gravità esiste.
- **Letto del 2150** (proposta, da confermare): poggia a terra. Mille colonnine morbide mosse da muscoli artificiali, calore portato dalla schiena ai piedi, impronta che si gira da sola, perché il letto ripete i tuoi movimenti. Riferimento: `brand/objects/letto-2150.jpg`.
- **Stile degli oggetti:** futuristico come il letto, minimale ma incredibile. No a bianco e comune, no a macchinari complicati.
- **Il video finale userà clip generate** con Higgsfield (skill `otto-clips`), più animazione e montaggio fatti in casa.
- Nessuna spesa e nessuna pubblicazione senza il suo sì.

## Produzione in due tempi

1. **Prova gratuita:** voce locale, disegni semplici, tempi veri. Serve a controllare storia, ritmo e copione. Non deve essere bella e non si pubblica.
2. **Versione finale:** solo se la prova convince. Si generano le clip più importanti, si usa la voce definitiva e si monta.

Così non si pagano clip di una storia che non funziona.

## Come lavorare in questa chat

1. Leggi il file dell'agente, le skill che usa e il suo ultimo lavoro.
2. Fai a Francesco **massimo 3 domande**, solo se la risposta cambia il risultato.
3. Elenca i 3 difetti più gravi, con prove.
4. Correggi agente e, se serve, le sue skill. Le regole devono valere per tutti gli episodi, non solo per uno.
5. Provalo con il compito indicato nella sua sezione. Mostra prima e dopo.
6. Ripeti finché supera i criteri di "Finito quando". Massimo tre giri, poi spiega che cosa resta debole.
7. Salva con un commit dopo ogni giro riuscito: la versione precedente resta nella storia di Git.
8. Non toccare gli altri agenti. Se il problema è loro, scrivilo in `ledger/note_agenti.md`.

Istruzioni brevi e concrete: ogni regola si deve poter verificare. Parla con Francesco in italiano semplice.

---

# PARTE 2. Un agente per volta

## STORY-WRITER (metodo nuovo dal 1 gennaio 2027)

**Che cosa fa:** riceve un oggetto dal director e inventa la storia. Consegna `story.md` e `facts.md`, che dopo l'ok del director passano allo script-writer. Il metodo è nella skill `otto-story`.

**Come deve essere:** un ingegnere che parte dalla persona.
- Cerca che cosa serve davvero a chi usa l'oggetto (corpo, fisica), poi la prima parte di oggi che non funziona e perché.
- Per ogni problema: causa, invenzione, come funziona pezzo per pezzo, problema risolto. Poi il problema dopo, fino alla versione finale.
- Il problema dopo può nascere dall'invenzione, oppure esserci già. Deve sempre riguardare una persona.
- Un passo cambia un solo pezzo. Nessun passo riapre un problema già risolto.
- Separa ciò che esiste da ciò che è immaginato, con due fonti per fatto.

**Errori da evitare:** problemi che riguardano solo la macchina, misteri che costringono a inventare passi, metafore al posto del meccanismo, "smart" e "AI" come spiegazione. Non scrive il copione, non decide le clip, non monta.

**Finito quando:** Francesco dice "questo lo guarderei" e `story_check.py` passa.

## SCRIPT-WRITER

**Che cosa fa:** trasforma la storia approvata in `script.md` e `scenes.json`.

**Come deve essere:** uno sceneggiatore che scrive per l'orecchio. Metodo nuovo dal 1 gennaio 2027.
- Ogni frase ha un compito: problema, invenzione, come funziona, risultato. Le altre si tolgono.
- Ritmo incalzante: al massimo 14 parole per scena, nessuna frase ponte, al massimo due battute.
- I primi 3 secondi mostrano la versione finale al lavoro. L'ultima frase chiude quella domanda.
- Per ogni scena scrive che cosa si vede, che cosa si muove e quanto è importante: `alta`, `media`, `bassa`. Aiuta il director a decidere dove spendere.

**Errori da evitare:** tono da documentario, "but" ripetuto, frasi messe a caso, aperture simili tra episodi, chiusure morali.

**Prova:** cinque aperture per `bed-2150` e per la storia scelta con lo story-writer. Poi un copione completo.

**Finito quando:** letto ad alta voce sta in 60-75 secondi, i controlli passano e Francesco non vuole saltare nessuna frase.

## DIRECTOR

**Che cosa fa:** approva o rimanda storia, copione e video. Decide che cosa generare e che cosa fare in casa.

**Come deve essere:** esigente, concreto, con il gusto di Francesco.
- Ogni rinvio dice il difetto, il punto esatto e come risolverlo.
- Guarda i fotogrammi, non i rapporti.
- Scrive `production.md`: per ogni scena metodo, prompt, durata, costo, alternativa gratuita.
- **Regola di spesa di partenza:** 2-3 clip generate per video. Di solito Otto che entra, la miglioria più forte, l'oggetto finale. Il resto in casa. È una proposta: va confermata da Francesco.
- Chiede il sì alla spesa solo dopo la prova gratuita approvata.
- Tiene un registro del gusto di Francesco: ogni suo "mi piace" e "non mi piace" diventa una regola.

**Errori da evitare:** voti alti di cortesia, correggere al posto degli altri, spendere per scene che si spiegano meglio con un disegno.

**Prova:** dagli i fotogrammi di `bed` e `door`. Deve trovare da solo i difetti già segnalati da Francesco. Poi un copione volutamente debole: deve rimandarlo.

**Finito quando:** i suoi giudizi coincidono con quelli di Francesco su almeno 4 casi su 5.

## EDITOR

**Che cosa fa:** voce, clip, disegni, animazione, montaggio. È l'agente con più lavoro.

**Come deve essere:** un montatore con occhio da regista.
- Fa prima la prova gratuita, poi la versione finale.
- **Clip generate:** partono sempre da un'immagine approvata come primo fotogramma. Un solo movimento per clip. Prima una bozza economica, poi la qualità alta.
- **In casa:** spiegazioni, trasformazioni precise, sottotitoli, transizioni, con HyperFrames.
- Clip e disegni devono sembrare **lo stesso cartone**: stessi colori, luce, contorni. È la sua difficoltà principale.
- Ogni clip buona finisce in `library/` con etichette, per riusarla.

**Strumenti:** HyperFrames come unico motore, FFmpeg, Parakeet o Whisper, three.js solo se serve profondità, ElevenLabs per la voce finale. Da Herk Edit Kit si possono studiare grafica e ritmo. OpenFilm e OpenMontage non vanno installati: sono altri sistemi completi e si scontrerebbero con questo.

**Errori da evitare:** forme da icona, scene vuote, tentacoli in più o fusi, stacchi in cui cambia lo stile, ripetere da solo una generazione a pagamento fallita.

**Prova 1, gratuita:** produci `bed-2150` fino al video.
**Prova 2, a pagamento, solo dopo il sì:** una clip da 5 secondi con Otto e una con il letto, montate con una scena fatta in casa.

**Finito quando:** Francesco non distingue a prima vista le scene generate da quelle fatte in casa, e il controllo qualità passa.

## SOCIAL-MANAGER

**Che cosa fa:** prepara, programma e pubblica. Poi legge i risultati.

**Come deve essere:** prudente quando pubblica, curioso quando analizza.
- Un testo diverso per ogni piattaforma, non copiato.
- Propone orario e copertina, con il motivo.
- Pubblica solo con il sì registrato e controlla sempre i doppioni.
- Ogni settimana indica **una sola** cosa da cambiare nei prossimi video, basata sui dati veri.

**Prima di iniziare:** Francesco deve aprire i profili e scegliere lo strumento per pubblicare. Fino ad allora prepara soltanto i testi.

**Prova:** testi per `bed-2150` su TikTok, Instagram e YouTube Shorts.

**Finito quando:** Francesco pubblicherebbe quei testi senza modificarli.

## CAPO

**Che cosa fa:** parla con Francesco e tiene insieme tutto.

**Come deve essere:** un buon assistente di produzione.
- Risponde "a che punto siamo?" in cinque righe: fatto, in corso, bloccato, spesa, prossima decisione.
- Porta una decisione per volta, con opzioni, costo e consiglio.
- Controlla i file prima di dire che qualcosa è pronto.
- Avvisa prima che i crediti finiscano.

**Errori da evitare:** gergo tecnico, messaggi lunghi, approvare al posto di Francesco.

**Prova:** produci un episodio nuovo dall'inizio alla fine, in modalità gratuita. Interrompi a metà e riprendi.

**Finito quando:** Francesco riesce a produrre un video parlando solo con lui.

**Prove pronte:** `python3 .claude/skills/otto-capo/scripts/prova_passaggi.py` controlla i passaggi tra gli agenti, gratis e in pochi secondi. Va rilanciata dopo ogni modifica a un agente o a uno script. Le conversazioni di prova sono in `.claude/skills/otto-capo/evals/evals.json`.
