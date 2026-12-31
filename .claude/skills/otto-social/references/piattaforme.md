# Piattaforme: regole e pratiche

Controllate il 29 dicembre 2026. **Ricontrollale se sono passati più di 60 giorni** o se una piattaforma rifiuta un post, poi aggiorna questa data.

Le pagine sono state lette negli estratti della ricerca web, non aperte per intero.
**[U]** fonte ufficiale · **[S]** fonte secondaria · **[N]** scelta nostra, non una regola

## Etichetta AI

| | Obbligo | Per Otto |
|---|---|---|
| TikTok | Per scene, persone o audio realistici [U1]. I cartoni sarebbero esclusi [S1] | Attiva |
| Instagram, Facebook | Per immagini, video e audio che sembrano veri. I cartoni sono esclusi. Senza etichetta dovuta, il post può sparire dai consigliati [U2] | Attiva |
| YouTube | Per contenuti realistici. L'animazione chiaramente irreale è esclusa [U3] | Attiva |

**Perché sempre attiva [N]:** le immagini sono un cartone, ma la voce è sintetica e sembra vera, e su Meta e TikTok l'audio realistico conta. TikTok dichiara che l'etichetta non riduce la distribuzione [U1]. Per YouTube lo riferiscono fonti secondarie [S2].

- Instagram: l'etichetta va messa **alla creazione** del post; dopo, tramite API, non si aggiunge [S3].
- Il profilo di Otto **non** è un "AI-generated profile": quell'etichetta è per profili con una persona generata [U2].
- Legge europea: gli obblighi di trasparenza dell'articolo 50 valgono dal 2 agosto 2026 [S4]. Un cartone probabilmente non è un "deep fake", ma non abbiamo trovato una fonte che lo dica: altro motivo per dichiararlo.

## Che cosa penalizza

- **YouTube, contenuto "inauthentic":** modelli narrativi molto simili tra un video e l'altro possono far perdere i guadagni. Una serie con gli stessi personaggi va bene se ogni episodio ha la sua storia [U4]. È il rischio più serio per noi: tutti gli episodi seguono la stessa catena. Se due di fila si somigliano, segnalalo al capo.
- **TikTok:** contenuto non originale o con filigrane di altri non entra nei "Per te" [U5].
- **Instagram:** meno spinta a ripubblicazioni e filigrane; ai non follower consiglia video fino a 3 minuti [U6].
- **Facebook:** meno distribuzione a contenuto non originale, filigrane di altre app, inviti vuoti a interagire [U7].

Carica quindi sempre `final/video.mp4`, mai un video scaricato da un'altra piattaforma.

## Limiti

| | TikTok | Instagram | YouTube Shorts | Facebook |
|---|---|---|---|---|
| Testo | 2.200 caratteri dagli strumenti [S5] | 2.200 [U8] | 5.000 [N, da confermare] | 2.200 [N] |
| Titolo | alcuni strumenti lo chiedono | no | 100 [N, da confermare] | no |
| Hashtag | massimo 5 [S5] | massimo 5 [S6] | fino a 3 mostrati vicino al titolo [U9]; noi 3 | noi 3 [N] |
| Link nel testo | non usarli | non usarli | non cliccabili [U10] | non usarli [N] |
| Durata | — | fino a 3 min per i consigliati [U6] | fino a 3 min [U11] | — |

## Copertina

| | Che cosa si può fare |
|---|---|
| TikTok | Un fotogramma del video. Immagine a parte dagli strumenti solo con profilo Business [S7] |
| Instagram | Fotogramma oppure immagine JPEG [U8] |
| YouTube Shorts | Solo un fotogramma, scelto dall'app del telefono durante il caricamento [U11]. Se si pubblica da uno strumento, la sceglie YouTube: dillo nella consegna |
| Facebook | Fotogramma o immagine, se lo strumento lo permette [S7] |

Scelta del fotogramma [N]: Otto e l'oggetto interi, un solo soggetto chiaro, niente sottotitolo a metà parola, leggibile nel ritaglio 3:4. Copertine diverse tra piattaforme solo se servono a due pubblici diversi.

## Orari di partenza

Il pubblico ipotizzato parla inglese e vive soprattutto negli Stati Uniti: ora di New York [N]. Gli studi si contraddicono, quindi sono **ipotesi da provare**, non regole.

| | Primo orario | Da dove viene |
|---|---|---|
| TikTok | 18:00-20:00, ogni giorno | Buffer (18-23) e Metricool (18-20) concordano [S8] |
| Instagram | giorni feriali, 18:00 | Buffer: 9 e 18. Metricool: 20 [S8] |
| YouTube Shorts | venerdì, 16:00 | Buffer; altre pagine Buffer dicono mercoledì [S8] |
| Facebook | giovedì, 9:00 | Buffer [S8] |

- Lo stesso orario per i primi 4 video di una piattaforma: cambiando tutto insieme non si capisce che cosa ha funzionato [N].
- Dopo 8 video, o quando lo strumento ha dati nostri, usa il suo "miglior orario" e scrivilo in `when_why`.
- Un video alla volta per piattaforma nello stesso giorno. Evita festività americane e grandi eventi.

## Guadagni, da sapere
TikTok Creator Rewards: video originali di almeno 1 minuto, 10.000 follower, 100.000 visualizzazioni in 30 giorni, profilo personale e non Business [U12]. L'Italia **non** compare nell'elenco dei Paesi trovato [U12]: verificare nell'app.

## Fonti

**Ufficiali**
- U1 https://www.tiktok.com/creator-academy/en/article/ai-generated-content-label · https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content
- U2 https://transparency.meta.com/enforcement/taking-action/transparency-for-ai-generated-media/ · https://creators.instagram.com/blog/ai-generated-profile-label
- U3 https://support.google.com/youtube/answer/14328491
- U4 https://support.google.com/youtube/answer/1311392
- U5 https://www.tiktok.com/community-guidelines/en/integrity-authenticity
- U6 https://creators.instagram.com/faq · https://creators.instagram.com/original-content-guidelines
- U7 https://about.fb.com/news/2026/03/rewarding-original-creators-on-facebook/ · https://creators.facebook.com/create/best-practices
- U8 https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media
- U9 https://support.google.com/youtube/answer/6390658
- U10 https://support.google.com/youtube/answer/13748639
- U11 https://support.google.com/youtube/answer/10343433 · https://support.google.com/youtube/answer/72431
- U12 https://support.tiktok.com/en/business-and-creator/creator-rewards-program/creator-rewards-program · https://www.tiktok.com/creator-academy/article/eligibility

**Secondarie**
- S1 https://www.sirency.com/blog/tiktok-ai-generated-content-label
- S2 https://air.io/en/youtube-glossary/what-is-youtubes-ai-content-disclosure-policy
- S3 https://www.inro.social/glossary/ai-content-disclosure · https://github.com/gitroomhq/postiz-app/issues/1749
- S4 https://article50.io/eu-ai-act-article-50-delay
- S5 https://www.socialmediatoday.com/news/tiktok-implements-five-hashtag-limit-per-post/757857/ · https://recurpost.com/tiktok-scheduler/tiktok-character-limits-and-hashtags/
- S6 https://www.socialmediatoday.com/news/instagrams-implementing-new-limits-on-hashtag-use/808309/
- S7 https://github.com/inematds/pubmetricool/blob/main/docs/publicar-video.md
- S8 https://buffer.com/resources/best-time-to-post-social-media/ · https://buffer.com/resources/best-time-to-post-on-youtube/ · https://metricool.com/best-time-to-post-social-networks/
