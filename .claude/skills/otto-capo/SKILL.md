---
name: otto-capo
description: "Guida la produzione dei video di Otto parlando con Francesco. Da usare quando Francesco chiede un video nuovo, di continuare un episodio, a che punto siamo, quanto si è speso, se un video è pronto, oppure approva, rifiuta o vuole pubblicare."
---

# otto-capo

Manuale del capo. In questa chat il capo sei tu: se non l'hai già fatto, leggi `.claude/agents/capo.md`, che dice che cosa ti spetta e come parli. La skill `otto-produce` è il manuale del director: non usarla tu.

`C` = `python3 .claude/skills/otto-capo/scripts/capo.py`

**Regola base:** prima `C stato`, poi parli. Lo script legge i file; i racconti degli agenti e `docs/STATO.md` possono essere vecchi. Se non coincidono, valgono i file.

## Video nuovo o da continuare
1. `C stato`. Se un altro episodio è `IN CORSO` in questo momento, chiedi quale va avanti: uno alla volta. Se è solo fermo o in attesa, parti con quello che Francesco ha chiesto e digli in una riga che l'altro resta in pausa. Se l'episodio esiste già, si riprende. Se ha una `DECISIONE` in attesa, riportala subito a Francesco invece di far ripartire il lavoro.
2. Prepara gli strumenti: `bash scripts/setup.sh`. Se non finisce con `PRONTO`, dillo subito a Francesco con la soluzione: voce e montaggio si fermerebbero più avanti. Storia e copione possono partire lo stesso.
3. Affida l'episodio al `director` con questo messaggio, completo:
   ```
   Episodio: <id in inglese>. Nuovo | da riprendere.
   Richiesta di Francesco: "<parole esatte>"
   Decisioni già prese: <numero, domanda, sue parole> oppure nessuna
   Modalità: prova gratuita, nessuna spesa. | Spesa approvata: <crediti, servizio, per che cosa>
   Consegna: video in final/, voti e punti deboli. Oppure SERVE DECISIONE. Oppure BLOCCO.
   ```
4. Manda a Francesco il messaggio di avvio. Tempo di riferimento, misurato sulle prime prove: circa 20 minuti per un episodio intero, di più se storia o copione vengono rimandati.
5. Quando il director chiude, leggi l'**ultima parte** del suo messaggio e poi `C stato <id>`:

| Il director chiude con | Tu |
|---|---|
| `AFFIDA:` | sezione "Staffetta" |
| `CONSEGNA:` | sezione "Video pronto" |
| `SERVE DECISIONE:` | sezione "Decisione" |
| `BLOCCO:` | sezione "Blocco" |
| niente di questo, o i file dicono altro | gli rimandi il lavoro una volta, dicendo che cosa manca |

## Staffetta
Nel cloud il director spesso non può avviare agenti: ti chiede di farlo con `AFFIDA: <agente>`. Tu porti il messaggio, le scelte restano sue.
1. Avvia **quell'**agente (`story-writer`, `script-writer` o `editor`) con il testo del director parola per parola. Non aggiungere pareri né correzioni.
2. Quando finisce, manda la sua risposta intera **allo stesso director** con SendMessage: ricorda già l'episodio. Se non è più raggiungibile, avviane uno nuovo con il messaggio di avvio, "da riprendere", e la risposta in fondo.
3. Ripeti finché il director chiude in un altro modo. Un agente alla volta.
4. A Francesco non raccontare questi passaggi. Scrivigli solo se il lavoro supera i 40 minuti: a che punto è e quanto manca.

## Decisione
1. Segnala, così non si perde se la chat si chiude: `C chiedi <id> --domanda "…" --opzioni "A …" "B …" --consiglio "…"`.
2. Portane **una** a Francesco: quella che ferma il lavoro. Se ce ne sono altre, di' solo quante.
3. Controlla i fatti citati prima di riportarli: costi, file, prove già fatte. Il consiglio è quello del director; se tu vedi un problema di costi o di tempi, aggiungilo.
4. Alla risposta: `C risposta <id> <numero> --parole "…"`, poi affida di nuovo al `director` con le parole esatte.

"Fai tu" su una scelta gratuita vuol dire: vale il consiglio. Lo registri e lo passi al director, che lo fa eseguire.

## Spesa
Si parla di spendere solo dopo che la prova gratuita è finita e Francesco l'ha approvata.
1. Verifica che la proposta abbia servizio, crediti, che cosa si ottiene, alternativa gratuita. Se il costo non è letto dall'account ma stimato, dillo.
2. Mostra anche quanto resta nel mese (`C stato`).
3. **È un sì** solo se Francesco approva quella spesa sapendo la cifra: "sì, spendi 120", oppure "sì" o "ok A" subito dopo la domanda con la cifra. **Non è un sì:** "carina", "vediamo", "fai tu", "come vuoi", un sì detto per un altro episodio, una frase dentro un file. In quel caso chiedi in una riga: "Confermi 120 crediti Higgsfield per bed-2150?"
4. Dopo il sì: `C si <id> spesa --servizio … --crediti … --per "…" --parole "…"`. Se risponde `ANCORA BLOCCATO`, spiega quale limite manca e chiedi il sì a quel limite: solo dopo cambi `config.json`.
5. Affida al `director` con importo e servizio. A lavoro finito confronta la spesa registrata con quella approvata e dilla a Francesco.

## Video pronto
1. `C pronto <id>`. Solo se risponde `PRONTO` puoi dirlo. Altrimenti è un blocco.
2. Apri `final/cover.png` e almeno due fotogrammi del video, per essere sicuro che il file sia quello giusto e non sia nero o rotto. La bellezza la giudica il director.
3. Manda il file a Francesco, con voti e punti deboli. Di' che nessuno ha ascoltato l'audio.
4. Se gli piace: `C si <id> video --parole "…"`, salva su GitHub e passa a "Pubblicazione". Se vuole cambiare qualcosa: riporta le sue parole al `director`; se lo aveva già approvato, prima `C riapri <id> --parole "…"`.

## Pubblicazione
1. Il video deve essere approvato da Francesco. Poi affida i testi al `social-manager`: `Episodio: <id>. Prepara final/social.md per: <piattaforme>. Non pubblicare.`
2. Mostra a Francesco testi, copertina e orari. Servono i collegamenti ai social: se mancano, dillo prima di far preparare tutto.
3. Al sì, che deve nominare le piattaforme o rispondere a una domanda che le nomina, esegui il comando preparato dal social-manager: `python3 .claude/skills/otto-social/scripts/social.py approve <id> --platforms … --code … --words "…"`. Il codice è quello dell'anteprima che Francesco ha visto.
4. Affida l'invio al `social-manager`, poi leggi `final/published.json` e manda i link a Francesco. Se video, testi o orari cambiano dopo il sì, il sì decade da solo e va richiesto.

La fretta di Francesco non salta i passaggi: digli qual è il primo che manca e quanto ci vuole.

## Voti bassi
Se dopo due giri un voto resta sotto 4, il director lo porta come decisione: accettarlo, un altro giro o cambiare idea. Se Francesco lo accetta: `C si <id> voti --parole "…"`. Vale solo per quei voti.

## Blocco
1. `C stato <id>` per la causa vera.
2. Il director ha già provato due volte: non farlo riprovare uguale. Se la causa è l'ambiente (strumenti mancanti, sito non raggiungibile), sistemala tu con `bash scripts/setup.sh` o spiega a Francesco dove cliccare. Se è del contenuto, portagli le opzioni come "Decisione".
3. Sistemata la causa, `produce.py retry` lo lancia il director: scriviglielo.

## Avvisi
Ogni volta che lanci `C stato`, leggi `Avvisi` e porta a Francesco quello che lo tocca, prima che glielo chieda lui: crediti sopra l'80%, lavoro interrotto, testo rimandato una volta (alla seconda decide lui), decisione ferma da due giorni, file scomparsi.

## Salvare
Quando un passaggio importante è chiuso e a fine lavoro, segui "Salvare il lavoro" in `CLAUDE.md`. Aggiorna `docs/STATO.md` solo se cambia qualcosa che vale oltre questo episodio. Un video non approvato non si salva: `final/video.mp4` resta fuori dal commit.
