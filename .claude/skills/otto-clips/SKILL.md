---
name: otto-clips
description: "Genera con Higgsfield le poche scene di un episodio di Otto che servono come clip video e le inserisce nel montaggio. Da usare quando il piano di produzione prevede clip generate, per il loro preventivo, per importarle o per tornare al disegno."
---

# otto-clips

Sostituisce il disegno di 2-3 scene con una clip generata. Tutto il resto del video resta com'è. Se una clip non riesce, si torna al disegno senza perdere nulla.

## Collegamento
Higgsfield si usa con il **collegamento (connettore) di Claude**, senza chiavi: spende i crediti del piano di Francesco. Se gli strumenti `Higgsfield` non ci sono, chiedigli di aprire Claude, **Customize → Connectors**, aggiungere un connettore personalizzato con `https://mcp.higgsfield.ai/mcp`, accedere e attivarlo in questa chat.

I nomi degli strumenti hanno un prefisso che cambia: cerca `generate_video`, `estimate_video_cost`, `media_upload`, `media_confirm`, `jobs_wait`, `balance`.

## Quali scene
Solo movimento difficile da animare in casa: Otto che si muove, la miglioria più forte, l'oggetto finale. Mai la prima scena. Mai le spiegazioni tecniche con pezzi precisi: lì il disegno è più chiaro e la clip sbaglia i dettagli.

## Procedura
`C` = `python3 .claude/skills/otto-clips/scripts/clips.py`

1. **Piano.** Scrivi `episodes/<id>/clips/clips.json`, poi `C plan <id>`:
```json
{"clips": [{"scene": "s08", "why": "il gel che cresce è il cuore del video", "image": "episodes/bed-2150/clips/s08.start.png",
  "prompt": "…", "model": "kling3_0", "seconds": 5, "credits": null}]}
```
2. **Immagine di partenza.** È un'immagine approvata nello stile di `brand/stile_otto.md`, verticale. È lei a garantire che clip e disegni sembrino lo stesso cartone.
3. **Prompt.** In inglese: un solo movimento, camera quasi ferma, poi `keep the exact same 2D cartoon style, outlines and colours, no new objects, no text`. Per Otto aggiungi che i tentacoli restano otto e separati.
4. **Costo.** `estimate_video_cost` non spende. Scrivi il numero in `credits`, poi `produce.py quote <id>` e porta il totale a Francesco.
5. **Permesso.** Dopo il suo sì in `approvals.json`: `C allow <id> <scena>`. Se dice no, fermati.
6. **Genera una volta.** Carica l'immagine (`media_upload`, invio del file, `media_confirm`). Poi `generate_video` con `model`, `aspect_ratio: "9:16"`, `duration`, `count: 1`, immagine con ruolo `start_image` e, se il modello lo prevede, `sound: "off"`. Poi `jobs_wait`.
7. **Segna subito la spesa:** `python3 .claude/skills/otto-produce/scripts/spend.py record <id> higgsfield <modello>:<scena> <crediti> ok` oppure `failed`.
8. **Importa:** `C add <id> <scena> <indirizzo o file>`. La clip viene ritagliata, portata a 1080x1920 e adattata alla durata della scena. Serve prima la voce.
9. **Guarda i fotogrammi.** Scarta (`C drop`) se i tentacoli non sono otto, se due si fondono, se i contorni tremano, se cambia il viso o la forma dell'oggetto.
10. `produce.py next <id>` rimonta il video.

## Regole
- Mai ripetere da solo una generazione fallita o brutta: è un'altra spesa. Chiedi a Francesco.
- Il disegno della scena resta obbligatorio: è l'alternativa gratuita.
- Una clip buona e riutilizzabile va copiata in `library/clips/` con una riga di descrizione.

## Errori frequenti

| Sintomo | Soluzione |
|---|---|
| La clip non si scarica | La rete dell'ambiente blocca il sito: aggiungi quello indicato nel messaggio, oppure Francesco carica il file in chat |
| "ultimo fotogramma fermo" | La clip è più corta della scena: la prossima volta chiedila più lunga |
| "Spesa bloccata" | Manca il sì, l'importo è superiore a quello approvato o la versione finale è spenta |
