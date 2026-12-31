---
name: otto-hook
description: "Progetta l'apertura di 5 secondi di un episodio di Otto: l'oggetto del 2150 nel museo, Otto che si accende ed entra, l'arrivo nel mondo di oggi. Da usare per creare, rifare o giudicare l'inizio di un video."
---

# otto-hook

I primi 5 secondi decidono se chi guarda resta. L'apertura non è un pezzo separato: è la prima inquadratura del film (`film/film.js`), e il passaggio alla prima scena è un movimento vero.

## Quando usarla
- Serve l'apertura di un episodio, oppure quella che c'è non trattiene.

**Non usarla** per cambiare la frase (`otto-director`) o le altre scene (`otto-animate`).

## Procedura
1. **Guarda le ultime tre aperture** e scegli un'inquadratura diversa.
2. **Costruiscila nel film** con `library/sets/museum.js`: Otto approvato, con tentacoli, chiave e sguardo che si muovono; l'oggetto del 2150 è quello vero del film, non un disegno a parte.
3. **Guardala:** `python3 .claude/skills/otto-animate/scripts/film.py frames <id> --strip hook --n 15`
4. **Prova il primo fotogramma da solo**, piccolo come sul telefono e senza audio: si capisce che cosa c'è di impossibile?

## Sequenza

| Secondi | Che cosa succede |
|---|---|
| 0-0,3 | L'oggetto impossibile sta già funzionando. Niente titoli, niente nero |
| 0,3-3 | Si vede che cosa fa di strano; la camera si avvicina |
| sulla parola scelta | La chiave di Otto si accende, lo sguardo va all'oggetto |
| 3,7-4,6 | Otto si allunga ed entra |
| fino a 5 | Da quel punto si apre il mondo di oggi, già in movimento |

## Controlli
- L'oggetto del 2150 è il più grande o il più luminoso dell'inquadratura, e Otto non copre il dettaglio strano.
- Otto è quello di `brand/otto-reference.png`: otto tentacoli, nessuno fuso, sguardo severo.
- Movimento entro 0,3 s (lo misura `check_film.py`), frase completa prima di 4,5 s.
- L'ultima inquadratura del video può tornare qui: il video ricomincia senza salto.

## Con una clip generata
Solo se decisa dal director e approvata da Francesco: skill `otto-clips`. L'apertura fatta in casa resta sempre pronta.

## Episodi vecchi
`bed` e `door` usano `build_hook.py`, `check_hook.py` e le inquadrature in `assets/variants/`.
