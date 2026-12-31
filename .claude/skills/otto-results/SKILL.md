---
name: otto-results
description: "Legge i risultati dei video di Otto sui social, trova la scena in cui le persone smettono di guardare e propone agli autori una sola modifica. Da usare quando si chiede come va un video, perché ha funzionato o no, che cosa migliorare nei prossimi, o per il riepilogo settimanale."
---

# otto-results

Trasforma i numeri in una sola modifica utile. Con pochi video si osserva; le regole arrivano dopo.

`N` = `python3 .claude/skills/otto-results/scripts/results.py`

**Non usarla** per scrivere o inviare post: è `otto-social`.

## Procedura
1. **Leggi** i numeri dopo 24 ore, 72 ore e 7 giorni, sempre a queste età. Dallo strumento collegato (`otto-social/references/strumento.md`) o da schermate di Francesco. Vanno bene anche i numeri che Francesco legge nell'app: scrivi in `--source` chi li ha letti e dove, e in `--read-at` quando.
2. **Registra** con `N add <ep> <piattaforma> --hours 24 --source "…" --views …`. Metti solo ciò che hai letto. Se lo script rifiuta i numeri, **fermati qui**: non scrivere `results.md` e non dare consigli. Di' al capo che cosa non torna e che cosa ti serve. Le medie di piattaforme diverse non si confrontano: ognuna conta le visualizzazioni a modo suo.
3. **Trova la scena** del calo: `N scene <ep> <secondo>`. Poi riguarda i fotogrammi di quel punto.
4. **Confronta:** `N report`.
5. **Scrivi** `ledger/results.md` nella forma qui sotto e consegnalo al capo.

## Leggere i segnali
Sono piste, non prove. Confronta sempre con i nostri altri video, mai con "medie del settore".

| Che cosa si vede | Prima ipotesi | A chi |
|---|---|---|
| Pochi restano dopo l'inizio, il resto tiene | L'apertura non crea una domanda | script-writer |
| Calo secco in un punto | Quella scena: frase, immagine o passaggio | vedi `N scene` |
| Discesa lenta e continua | Ritmo uguale, passaggi prevedibili | story-writer |
| Visto a lungo, poco condiviso | Finale chiaro ma non sorprendente | story-writer |
| Molto condiviso, poche visualizzazioni | Il video regge: cambia orario o testo | social-manager |
| Va bene su una piattaforma sola | Testo, orario o copertina, non il video | social-manager |

Una media di visione più bassa del punto di calo vuol dire che molti sono usciti prima: guarda prima l'inizio.

## Quanto fidarsi
Il livello lo scrive `N report`; riportalo com'è.

| Livello | Che cosa puoi consigliare |
|---|---|
| **SOLO OSSERVAZIONE** (meno di 3 video) | Una cosa **da guardare** nel prossimo video. Nessuna regola e nessuna richiesta di cambiare la struttura |
| **INDIZIO** (3-7) | Una **prova** su un solo video, cambiando una cosa sola |
| **TENDENZA** (almeno 8) | Una regola per tutti, se la differenza si ripete in almeno 3 video |

Queste soglie sono una nostra scelta prudente, non una regola statistica.

## `ledger/results.md`
Le settimane nuove vanno in alto. Cinque parti, in quest'ordine:

1. **In una frase:** che cosa è successo.
2. **Tabelle** di `N report`, con fonte e data di lettura.
3. **Che cosa manca:** i dati non letti.
4. **Una sola modifica** (o cosa da guardare): che cosa, in quale scena, a chi è rivolta, livello di fiducia, un'altra spiegazione possibile.
5. **Come sapremo se funziona:** quale numero, in quale video, rispetto a quale valore.

Se il consiglio della volta scorsa è stato provato, scrivi prima com'è andata, anche se è andata male.
