# Controllo visivo del video montato

I controlli automatici dicono se il video è corretto, non se è bello. **Il metodo, la scala dei voti e i tetti sono nella skill `otto-occhio`:** caricala prima. Qui c'è solo ciò che riguarda il video montato.

## Che cosa guardare
1. `composition/review/ogni-2-secondi.png`: racconta la storia senza leggere i sottotitoli, poi confrontala con il copione.
2. `composition/review/tagli.png`: a coppie, prima e dopo ogni taglio. Cerca salti, pezzi che spariscono, cambi di stile.
3. `hook/preview/sheet.png`: l'apertura.
4. Almeno cinque fotogrammi interi, accanto ai riferimenti:
   `python3 .claude/skills/otto-occhio/scripts/confronta.py --video composition/renders/video.mp4 --t 1 12.5 30 50 60`

## Voti da 1 a 5

| Aspetto | 5 | 3 | 1 |
|---|---|---|---|
| apertura | il dettaglio impossibile si vede in un secondo e incuriosisce | si capisce l'oggetto, non che cosa ha di strano | confusa o vuota |
| chiarezza della catena | senza audio si capisce ogni problema e ogni soluzione | due o tre passaggi richiedono la voce, frecce o simboli | le immagini non spiegano |
| tensione | ogni "but" si vede colpire, in modo diverso e sempre più forte | colpi tutti uguali | niente accade |
| bellezza | regge accanto alle immagini approvate | pulito ma vuoto, pallido o da icona | disordinato |
| coerenza di stile | sembra la serie delle immagini approvate, dall'inizio alla fine | uguale a sé stesso ma lontano dai riferimenti in alcuni punti | stili diversi |
| sincronizzazione | l'azione cade sulla parola | in ritardo in due scene | casuale |

Il suono non lo puoi ascoltare: valuta la sincronizzazione su tempi e fotogrammi, e scrivilo.

## Le due fasi
- **prova** (gratuita): controlla storia, ritmo, chiarezza. Bellezza e coerenza si votano con la stessa severità, ma non bloccano: dicono che cosa rifare per la versione finale. Una prova non si pubblica.
- **finale:** tutti gli aspetti devono arrivare almeno a 4.

## review.json
```json
{
  "giro": 1,
  "fase": "prova",
  "racconto_muto": "Che cosa ho capito guardando solo le immagini, in due o tre frasi",
  "fotogrammi": ["1 s: …", "12.5 s: …", "30 s: …", "50 s: …", "60 s: …"],
  "voti": {
    "apertura": {"voto": 4, "perche": "…"},
    "chiarezza della catena": {"voto": 4, "perche": "…"},
    "tensione": {"voto": 3, "perche": "…"},
    "bellezza": {"voto": 2, "perche": "…"},
    "coerenza di stile": {"voto": 2, "perche": "…"},
    "sincronizzazione": {"voto": 4, "perche": "…"}
  },
  "non_toccare": ["s05: le colonnine che salgono una alla volta"],
  "da_correggere": ["s08, 24-28 s: che cosa non va, perché conta, risultato da ottenere"]
}
```
Sotto 4: l'editor corregge, il video si rifà con `produce.py next`, il director riguarda e riscrive il file con `"giro": 2`. Se dopo il secondo giro resta debole decide Francesco: non si consegna da solo.
