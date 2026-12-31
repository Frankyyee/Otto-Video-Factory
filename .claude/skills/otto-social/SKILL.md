---
name: otto-social
description: "Prepara i post di un video di Otto per TikTok, Instagram, YouTube Shorts e Facebook: titolo, testo, hashtag, copertina, orario, etichetta AI. Poi li programma o pubblica senza doppioni. Da usare per scrivere o correggere un post, scegliere quando pubblicare, inviare un video, controllare un invio incerto, sistemare un profilo o preparare risposte ai commenti."
---

# otto-social

Porta un video approvato fino ai post pubblicati. Lo script controlla e ricorda; non invia nulla da solo.

`S` = `python3 .claude/skills/otto-social/scripts/social.py`

**Non usarla** per leggere i risultati (`otto-results`) né per cambiare il video (director).

## 1. Preparare
1. Leggi `docs/STATO.md` (decisioni di Francesco), `episodes/<ep>/scenes.json`, `facts.md`, `qc.md` e gli ultimi due `episodes/*/final/social.md`, se esistono: non ripetere le loro aperture. Se il video contraddice una decisione, o un altro episodio parla dello stesso oggetto, dillo nella consegna. Se c'è `final/video.mp4`, estrai qualche fotogramma e guardalo.
2. Leggi `references/piattaforme.md`: limiti, regole AI, copertine, orari.
3. `S new <ep>`, poi compila `final/social.json`.
4. `S check <ep>` finché i testi sono a posto. `BLOCCA L'INVIO` riguarda il video: riferiscilo, non aggirarlo. Gli `AVVISO` non bloccano, ma entrano nella domanda a Francesco: decide lui. I link delle fonti li apre lo story-writer.
5. `S covers <ep>`, apri `final/covers/tavola.jpg` e guardala. Nel ritaglio 3:4 a destra contano, in quest'ordine: gli occhi di Otto, l'oggetto intero, nessun sottotitolo. La cima della testa può uscire. L'oggetto del futuro si può vedere: è ciò che incuriosisce. Se non si riconoscono, cambia `cover_second`.
6. `S preview <ep>`: crea `final/social.md` con il codice da mostrare a Francesco.

**Date:** la prima uscita almeno 3 giorni dopo l'anteprima, per lasciare il tempo di guardarla.

**Senza video** si possono preparare solo i testi. Stima `cover_second` con i tempi dell'apertura in `otto-hook`, prima che Otto entri nell'oggetto. Metti date ad almeno due settimane. Scrivi "da confermare sul video" in `cover_why` e "data provvisoria" in `when_why`. Salta il punto 5. Al posto del comando `approve` consegna una domanda sui soli testi: `approve` non accetta un sì a pubblicare finché il video non è pronto.

### Come scrivere
La voce è quella del museo: calma, precisa, poche parole. Niente emoji, maiuscole gridate, "amazing", "mind-blowing".

Ogni post ha un lavoro diverso, quindi parte da un'idea diversa del video, non dalla stessa frase girata in quattro modi. Cambia anche la forma della domanda da un video all'altro: "A, B o C?" tutte le volte diventa una formula:

| Piattaforma | Lavoro del testo | Forma |
|---|---|---|
| TikTok | Aprire una discussione | 1-2 righe: un fastidio che tutti conoscono, poi una domanda a cui si risponde in cinque parole |
| Instagram | Farsi mandare a un amico | 2-4 righe brevi: un'osservazione in cui uno riconosce sé stesso o chi conosce |
| YouTube Shorts | Farsi trovare e capire | Titolo sotto 60 caratteri: l'oggetto nelle prime parole più la tensione del video ("Your bed is flat. Your body is not."), mai un'etichetta come "Bed history:". Testo: due frasi con le parole che uno cercherebbe |
| Facebook | Raccontare anche senza audio | 3-5 frasi con parole tue, non quelle della narrazione: la catena dei difetti, senza spiegare le soluzioni future, poi una domanda su un ricordo |

- La prima riga regge da sola: dopo, spesso, il testo viene tagliato.
- Prometti ciò che il video mostra, ma non svelare come funziona l'oggetto del futuro. L'anno è quello che dice il video.
- Scrivi solo fatti presenti in `facts.md`, con la stessa prudenza ("a prototype", non "beds now").
- Una frase dice che il futuro è immaginato, con la parola *imagined*. Sta su una riga sua, dopo la domanda. Cambiala da una piattaforma all'altra.
- Hashtag: l'oggetto, il tema, il pubblico. Uno solo generico. Parole che la gente usa davvero, non inventate per il post.
- `why`, `when_why` e `cover_why` dicono la ragione vera in una frase. Se è un'ipotesi, scrivi "ipotesi".

**Esempio** (oggetto inventato, ombrello), TikTok: "Your umbrella keeps your head dry and gives the rain to your shoes. Which one have you lost more of: umbrellas or socks?"

## 2. Il sì di Francesco
Il capo mostra `social.md` e la tavola delle copertine, poi registra il sì:

`S approve <ep> --platforms tiktok,instagram --code <codice> --words "<frase esatta>"`

Tu prepari il comando, il capo lo esegue. Un altro sì sulla stessa anteprima si aggiunge al primo. Un sì vecchio non si trasforma in uno nuovo cambiando il codice.

## 3. Pubblicare
Strumento, collegamento e campi sono in `references/strumento.md`. Una piattaforma alla volta:

1. Aggiorna la cartella da GitHub, così vedi anche gli invii fatti da altre chat. Poi guarda nello strumento se quel post è già in programma.
2. `S begin <ep> <piattaforma>`. Se dice `FERMO`, non inviare. Se dice `OK`, salva `published.json` su GitHub.
3. Invia **un** post con testo, copertina e orario identici a `social.json`. L'etichetta AI si attiva prima dell'uscita: su Instagram non si può aggiungere dopo tramite gli strumenti. Se lo strumento non la offre, salva come bozza e chiedi al capo di farla attivare a mano.
4. `S record <ep> <piattaforma> --state programmato --id …`, poi salva di nuovo su GitHub.
5. All'ora di uscita apri il post: audio, copertina, testo, etichetta. Poi `S record … --state pubblicato --url …`.

**Esito incerto** (errore, attesa scaduta, chat interrotta): non rinviare. Se l'invio è partito senza `begin`, registralo subito con `S doubt <ep> <piattaforma> --checked "…"`: così nessun'altra chat lo rimanda.
1. Guarda nello strumento: programmati, falliti, bozze.
2. Guarda sul profilo: pubblici, privati, in elaborazione. Se non puoi, chiedi al capo di far guardare Francesco.
3. Se c'è, `S record`. Se non c'è in nessuno dei due, ricontrolla dopo 30 minuti, poi `S failed … --checked "…"` e riparti da `begin`.
4. Se non riesci a verificare, resta fermo e dillo. Le altre piattaforme possono proseguire.

## 4. Profili e commenti
`references/profili.md`: impostazione dei quattro profili, controllo mensile, commenti. Prepari le bozze; le modifiche e le risposte partono dopo il sì.

## Errori frequenti

| Sintomo | Soluzione |
|---|---|
| "quasi lo stesso testo" | Non cambiare sinonimi: riparti da un'altra scena del video |
| "il numero … non c'è" | Toglilo. Se serve, prima va in `facts.md` con due fonti, e lo fa lo story-writer |
| Codice diverso da quello approvato | È cambiato qualcosa: nuova anteprima e nuovo sì |
| "rimontato dopo il controllo" | Serve un nuovo giudizio del director, non una scusa |
