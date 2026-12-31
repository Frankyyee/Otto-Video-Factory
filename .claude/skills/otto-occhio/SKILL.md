---
name: otto-occhio
description: "Giudica con occhio da regista storie, copioni, immagini, fotogrammi, clip e video della serie di Otto: confronto con i riferimenti approvati, voti severi, note di correzione precise. Da usare ogni volta che bisogna dire se un lavoro di Otto è bello, coerente, approvabile o da rifare, anche se si chiede solo 'come ti sembra?'."
---

# otto-occhio

Serve a dare un giudizio che regge anche davanti a Francesco. I primi due episodi si erano dati 4 e 5 su 5, e Francesco li ha trovati semplici, bianchi e comuni. La causa: ogni episodio era confrontato con sé stesso e con l'elenco delle regole, mai con le immagini approvate.

**Non usarla** per correggere il lavoro (lo fa chi l'ha creato) né per i controlli tecnici di durata, volume e formato (`qc.py`).

## Prima di guardare
Leggi `brand/gusto_francesco.md`. Apri `brand/otto-reference.png`, il metro approvato, e `brand/objects/letto-2150.jpg`, esempio di oggetto ancora da confermare. Se devi giudicare proprio il letto, il metro è solo Otto. Guardali **prima** del lavoro da giudicare e non leggere ancora voti, note o spiegazioni di chi l'ha fatto: ti direbbero che cosa vedere.

## Giudicare immagini e fotogrammi
1. **Affianca:** `python3 .claude/skills/otto-occhio/scripts/confronta.py <immagini>`. Per un video: `--video <file> --t 1 12.5 40`. Apri la tavola che crea.
2. **Primo sguardo, un secondo per immagine.** Scrivi che cosa hai guardato per primo e che cosa hai capito. Se non è il soggetto della frase, è già un difetto.
3. **Quattro letture**, tutte sulla tavola:
   - *a 200 pixel*: riconosci soggetto e azione?
   - *in grigio*: il soggetto si stacca dal fondo, o vive solo di contorno?
   - *accanto al riferimento*: potrebbe essere la stessa serie?
   - *a grandezza piena*: mani, tentacoli, bordi, luce, ombre, pezzi tagliati o fusi.
4. **Allarmi dello script.** Pallore e vuoto sono indizi, non sentenze: un allarme va spiegato guardando l'immagine, e l'assenza di allarmi non dimostra che sia bella.
5. **Vota** con la scala qui sotto e scrivi le note.

Per un video, prima scorri le tavole di `qc.py` senza leggere i sottotitoli e racconta la storia che vedi. Se il tuo racconto non coincide con il copione, la chiarezza non supera 3. Poi apri a grandezza piena **almeno cinque** fotogrammi: apertura, difetto più forte, miglioria più forte, oggetto del 2150, chiusura.

## La scala
Il voto misura la distanza dal riferimento, non il miglioramento rispetto a prima.

| Voto | Significa |
|---|---|
| 5 | Regge accanto alle immagini approvate. Francesco lo metterebbe come copertina |
| 4 | Stessa serie, con un difetto che si nota solo cercandolo |
| 3 | Corretto ma dimenticabile: si capisce, non si ricorda |
| 2 | Sembra un'icona, un'infografica o un'altra serie |
| 1 | Sbagliato o illeggibile |

**Tetti.** Valgono anche se il resto è ottimo:
- Accanto al riferimento sembra un'altra serie: bellezza e coerenza massimo 2.
- Fondo vuoto o quasi bianco che occupa più di metà immagine: bellezza massimo 2.
- Oggetto del 2150 che potrebbe stare in un negozio di oggi: bellezza massimo 3, e va detto al capo.
- Oggetto sospeso senza che si capisca che cosa lo regge, o con un pezzo di cui non sai dire il perché: bellezza massimo 3 e nota a chi ha scritto la storia.
- Otto diverso dal riferimento, tentacoli non otto o fusi: coerenza massimo 2.
- Frecce, simboli o fumetti al posto dell'azione: chiarezza massimo 3. L'azione si mostra, non si indica.

La coerenza **interna** non basta: un episodio può essere uguale a sé stesso dall'inizio alla fine e sbagliato rispetto al marchio.

**Prova contro la cortesia.** Prima di dare 4 o 5, scrivi la critica più dura che Francesco potrebbe fare. Se è vera, abbassa. Se una frase del tuo "perché" vale per qualunque video ("pulito", "ordinato", "composizione stabile"), non è una prova: cita che cosa si vede e dove.

**Separa il disegno dal file.** Un'immagine bella ma ritagliata, piccola o in formato sbagliato si approva come immagine, e si chiede la versione giusta. Non si boccia il disegno.

Vale anche al contrario: non inventare difetti per sembrare severo. Se un lavoro è buono dillo, indica che cosa **non** va toccato e approva.

## Giudicare storia e copione
Leggi `references/storia-e-copione.md`.

## Scrivere una nota
Ogni nota ha quattro parti. Massimo cinque note per giro, dalla più grave: con venti note chi corregge non sa da dove cominciare.

> **Dove:** s14, da 48 a 53 s. **Che cosa non va:** il letto del 2150 è una vaschetta bianca su fondo bianco, a 200 pixel sparisce. **Perché conta:** è il momento in cui lo spettatore deve dire "com'è possibile?". **Risultato da ottenere:** fondo almeno a mezzo tono, corpo sostenuto da qualcosa che si vede lavorare. Una strada: le colonnine di `letto-2150.jpg`.

- Descrivi il **risultato**, la strada è un esempio: chi fa il lavoro può trovarne una migliore.
- Vietato "più bello", "più dinamico", "più curato" senza dire che cosa cambia nell'immagine.
- Se il difetto nasce prima (disegno debole perché il copione chiede una cosa astratta), manda la nota a chi l'ha causato.
- Al secondo giro controlla per prima cosa le note del primo. Una nota nuova su qualcosa che avevi già approvato è un tuo errore: ammettilo.

Le regole di mestiere dietro a questo metodo, con le fonti: `references/regia.md`. Leggile quando sai che qualcosa non funziona ma non sai dire perché.

## Imparare
Quando il capo riporta un commento di Francesco, aggiorna `brand/gusto_francesco.md` seguendo la sua sezione "Come si aggiorna".

## Controlli prima di consegnare
- Hai aperto davvero ogni immagine citata.
- Ogni voto cita almeno una scena o un punto dell'immagine.
- Ogni voto sotto 4 ha una nota completa.
- Hai dichiarato che cosa non hai potuto giudicare, per esempio il suono o un movimento visto solo da fermo.
