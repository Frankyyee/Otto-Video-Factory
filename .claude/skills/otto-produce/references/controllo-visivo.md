# Controllo visivo

Si fa guardando i fotogrammi del video finito, non i file sorgente. I controlli automatici dicono se il video è corretto, non se è bello.

## Che cosa guardare
1. `composition/review/ogni-2-secondi.png`: segui la storia senza leggere i sottotitoli. Si capisce?
2. `composition/review/tagli.png`: a coppie, prima e dopo ogni taglio. Cerca salti, pezzi che spariscono, oggetti che cambiano posto.
3. `hook/preview/sheet.png`: l'apertura.
4. Apri a grandezza piena almeno tre fotogrammi: apertura, il problema più forte, chiusura.
   `ffmpeg -ss 12.5 -i composition/renders/video.mp4 -frames:v 1 f.png`

## Voti da 1 a 5

| Aspetto | 5 | 3 | 1 |
|---|---|---|---|
| apertura | il dettaglio strano si vede in un secondo e incuriosisce | si capisce l'oggetto, non che cosa ha di strano | confusa o vuota |
| chiarezza della catena | senza audio si capisce ogni problema e ogni soluzione | due o tre passaggi richiedono la voce | le immagini non spiegano |
| tensione | ogni "but" si vede colpire, sempre più forte | colpi tutti uguali | niente accade |
| bellezza | ogni fotogramma si potrebbe appendere | pulito ma vuoto o squilibrato | disordinato |
| coerenza di stile | sembra una sola serie, palette e tratto costanti | un paio di elementi stonano | stili diversi |
| sincronizzazione | l'azione cade sulla parola | in ritardo in due scene | casuale |

Non alzare i voti per chiudere prima: un 3 onesto con la causa vale più di un 4 di cortesia. Il suono non lo puoi ascoltare: valuta la sincronizzazione su tempi e fotogrammi, e scrivilo.

## review.json
```json
{
  "giro": 1,
  "voti": {
    "apertura": {"voto": 4, "perche": "…"},
    "chiarezza della catena": {"voto": 4, "perche": "…"},
    "tensione": {"voto": 4, "perche": "…"},
    "bellezza": {"voto": 4, "perche": "…"},
    "coerenza di stile": {"voto": 5, "perche": "…"},
    "sincronizzazione": {"voto": 4, "perche": "…"}
  },
  "da_correggere": ["s08: la seconda freccia arriva quando la frase è finita"]
}
```
Sotto 4: correggi, rifai il video con `produce.py next`, riguarda e riscrivi il file con `"giro": 2`. Dopo il secondo giro si consegna comunque, con i punti deboli in `da_correggere`.
