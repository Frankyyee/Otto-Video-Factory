---
name: otto-produce
description: "Manuale di produzione del director e dell'editor: comandi, passaggi, approvazioni e controlli che portano un episodio di Otto dall'argomento all'MP4. Non usarla per rispondere a Francesco che chiede un video o lo stato: per quello c'è otto-capo."
---

# otto-produce

Porta un argomento fino al video consegnato: storia, copione, voce, film, controllo, consegna. Ricorda che cosa è già fatto e riparte da lì.

## Chi la usa
Il `director`, che guida, e l'`editor`, che esegue. Se stai parlando con Francesco sei il capo: usa `otto-capo` e affida l'episodio al `director`.

## Quando usarla
- `/otto-produce door`: un video completo.
- `/otto-produce batch 4`: i prossimi argomenti di `topics.md`.
- `/otto-produce resume door`: riprende dopo un'interruzione o un errore.
- `/otto-produce door --final`: mostra il preventivo e si ferma.

**Non usarla** per un solo passaggio (solo lo script, solo la voce, una scena): chiama direttamente quella skill.

## File in ingresso
Un argomento, oppure un episodio esistente. `config.json`, `topics.md`, `brand/`, `library/`.

## Procedura
Dalla cartella principale. `P` indica `python3 .claude/skills/otto-produce/scripts/produce.py`.

1. **Avvia:** `P start <argomento>`; per riprendere, `P resume <episodio>`.
2. **Leggi l'ultima riga** e agisci:
   - `PROSSIMO: <agente>: …` il compito è dell'agente nominato (`.claude/agents/`). Il director glielo affida (da sé, oppure con `AFFIDA:` tramite il capo), aspetta la consegna, poi lancia `P next <episodio>`. Chi riceve il compito legge lo `SKILL.md` della skill nominata, fa il lavoro ed esegue i suoi controlli.
   - `FERMO: …` leggi la causa, correggila nella skill o nella scena responsabile, poi `P next`. Dopo due tentativi si blocca: chiudi con `BLOCCO:`. Corretta la causa, `P retry <episodio>`.
   - `ERRORE: …` il comando non è valido o manca un file: il messaggio dice che cosa fare.
   - `FATTO: …` vai al punto 6.
   **Aspetta sempre l'ultima riga di `P`.** Il montaggio di un film può superare i 10 minuti, il limite di un comando in primo piano: in quel caso lancialo in sottofondo e resta in attesa della fine, senza chiudere il turno come se fosse pronto. Il lavoro è finito solo quando leggi `FATTO`: "il montaggio sta girando" non è una consegna.
3. **Non fermarti a chiedere conferme** in modalità draft: è gratuita e tutto si può rifare. Fermati solo se serve una decisione di Francesco o se il blocco resta dopo due tentativi.
4. **Approvazioni:** storia e copione vanno avanti solo dopo `P approve <episodio> story|script --note "…"`. Per il copione serve prima `production.md` (skill `otto-clips`). `P reject` li rimanda. Se il testo cambia dopo il sì, serve un nuovo giudizio. La lavagna `ledger/board.html` mostra tutto dal vivo.
5. **Giudizio visivo:** quando richiesto, segui `references/controllo-visivo.md`. Guarda davvero le tavole e vota. Sotto 4 correggi solo la parte responsabile. Massimo due giri: se resta debole decide Francesco, non si consegna da solo.
6. **Consegna:** il director riferisce al capo `final/video.mp4`, `final/cover.png`, `final/post.md`, i voti e i punti deboli. Il capo verifica e li porta a Francesco. Un video già approvato da Francesco non viene rifatto.

### Lotti
`P batch <n>` prepara gli episodi. Portali avanti uno alla volta. Se uno resta `FERMO` dopo due tentativi, passa al successivo e raccontalo alla fine: un errore non blocca gli altri.

### Come decide che cosa rifare
Per ogni passaggio salva in `status.json` l'impronta dei file in ingresso. Se non cambiano, il passaggio non si ripete. Se cambi una scena, si rifanno solo i passaggi che la usano. `P status <episodio>` mostra stato, durata e numero di esecuzioni.

### Film ed episodi vecchi
Un episodio con `film/film.js` è un film unico: i passaggi `art` e `animate` usano `otto-art` e `otto-animate`, `hook` non fa nulla perché l'apertura è dentro il film. `bed` e `door` usano ancora i disegni SVG.

## Modalità final
Spenta. Si parte sempre dalla prova gratuita approvata.
1. `P quote <episodio>`: preventivo di voce (ElevenLabs) e clip (Higgsfield). Non spende.
2. Il sì di Francesco alla cifra lo registra il capo: `capo.py si <episodio> spesa …`, una volta per servizio.
3. `spend.final_enabled: true` in `config.json`, poi `P final <episodio>`: rifà la voce e rimonta.
4. Le clip si generano con la skill `otto-clips`.

Ogni spesa passa da `spend.py`: controlla il sì, il tetto mensile, `ledger/credits.csv`, e non ripete una generazione fallita. Mai chiedere chiavi in chat.

## File in uscita
`status.json`, `qc.md`, `review.json`, e in `final/`: `video.mp4`, `cover.png`, `post.md`. Aggiorna `brand/continuity.md` e `topics.md`.

## Controlli prima di consegnare
- `qc.py <episodio>` superato: formato, durata, tratti neri, bianchi o fermi, volume, sottotitoli, apertura, varietà.
- `qc.md` contiene sei voti motivati.
- `post.md` contiene la nota sul futuro immaginato e il promemoria per l'etichetta AI.
- Non cancellare episodi o file vecchi: spostali in `_archivio/`.

## Errori frequenti

| Sintomo | Soluzione |
|---|---|
| Durata fuori da 60-75 s | Il messaggio dice quante parole. `otto-director` corregge il testo, poi `P next` |
| Un passaggio si rifà ogni volta | Qualcosa ne cambia gli ingressi: `P status` indica quale |
| "immagine ferma oltre 0,7 s" | Aggiungi un movimento continuo alla scena (`otto-art`) o `hold: true` se è voluto |
| "sequenza dei modelli quasi identica" | Cambia modello a due scene in `scenes.json`, poi aggiorna i disegni |
| Voce o trascrizione assenti | `npx hyperframes doctor`, poi `bash scripts/setup.sh` |
