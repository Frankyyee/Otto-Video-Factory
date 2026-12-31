# Modelli e costi

Letti dall'account Higgsfield il 29 dicembre 2026. **Cambiano spesso:** prima di chiedere un sì rileggi con `models_explore` e `estimate_video_cost`. Sono letture gratuite, ma il sistema chiede conferma a Francesco a ogni chiamata: falle una volta sola, tutte insieme, quando il piano è pronto.

**Kling si usa anche da dentro Higgsfield.** Per provare entrambi può quindi bastare un solo abbonamento. Resta da confrontare il prezzo con l'abbonamento diretto a Kling.

## Per clip che partono da un'immagine, in 9:16

| Modello (`id`) | Durata | Immagine finale | Risoluzione | Audio | Nota |
|---|---|---|---|---|---|
| Kling 3.0 (`kling3_0`) | 3-15 s | sì | `std`, `pro`, `4k` | si spegne con `sound: off` | scelta di partenza: controlla inizio e fine |
| Kling 3.0 Turbo (`kling3_0_turbo`) | 3-15 s | no | 720p, 1080p | non indicato | bozze |
| Kling 3.0 Omni Frames (`kling_o3_flf`) | 3-15 s | sì | `std`, `pro`, `4k` | si spegne | alternativa a Kling 3.0 |
| Kling 4.0 (`kling4_0`) | 3-30 s | sì, più fotogrammi intermedi ordinati | 720p, 1080p, 4k | non indicato | trasformazioni in più tappe |
| Kling 4.5 Preview (`kling_4_5_preview`) | 3-45 s | sì | 480p di bozza, poi 1080p | non indicato | bozza che si completa; per Higgsfield è pensato per anime da solo testo |
| Anime Studio (`animation_studio_video`) | 3-45 s | sì | 480p, 1080p | si spegne | **attenzione:** può ridisegnare l'immagine nel suo stile |
| Predefinito Higgsfield (`auto`, oggi Happy Wan) | 2-45 s | sì | 480p, 720p, 1080p | si spegne | da confrontare con Kling |

Nessuno di questi mostra un campo separato per le esclusioni: vanno in fondo al prompt, poche.

## Costi letti

| Modello | Richiesta | Crediti | Data |
|---|---|---|---|
| Kling 3.0 `std` | 5 s, 9:16, senza audio | 7,5 | 29/12/2026 |

Gli altri costi non sono ancora stati letti: scrivi `da leggere`, non stimarli.

## Prova tra modelli, una volta sola
Stessa immagine, stesso prompt, stessa durata, su due modelli. Due scene: Otto (tentacoli, viso) e l'oggetto (onda di colonnine). Vince chi rispetta linee e colori della prima immagine, non chi muove di più. Scrivi il risultato qui.

## Da dove vengono le regole sui prompt
Estratti di ricerca del 29-30 dicembre 2026, pagine non aperte per intero:
- la guida di Kling dice di non ripetere nel prompt ciò che l'immagine mostra già: kling.ai/quickstart/image-to-video-guide, kling.ai/topics/image-to-video-prompts
- un movimento di camera e un'azione per clip: magichour.ai/blog/how-to-use-kling-30, pixverse.ai/en/blog/kling-ai-4-0-prompt-guide
- il primo fotogramma decide lo stile più del testo; `cinematic lighting` e `4k` spingono fuori dal 2D (detto per Seedance): atlascloud.ai/blog/guides/seedance-2.5-anime-prompts-style-control

Nessuna di queste regole è ancora stata provata con Otto: dopo la prima clip vera, correggi questo file con ciò che è successo.
