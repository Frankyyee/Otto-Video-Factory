---
name: otto-produce
description: "Produce un episodio completo di Otto, dall'argomento all'MP4, coordinando le altre skill e controllando la qualità. Da usare per creare un video, un lotto di video o riprendere una produzione interrotta."
---

# otto-produce

Porta un argomento fino al video consegnato: storia, copione, voce, disegni, apertura, montaggio, controllo, consegna. Ricorda che cosa è già fatto e riparte da lì.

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
   - `PROSSIMO: <agente>: …` il compito è dell'agente nominato (`.claude/agents/`). Se sei il director, affidaglielo. Se lavori senza agenti, fallo tu. Leggi lo `SKILL.md` della skill nominata, fai il lavoro, esegui i suoi controlli, poi `P next <episodio>`.
   - `FERMO: …` leggi la causa, correggila nella skill o nella scena responsabile, poi `P next`. Dopo due tentativi si blocca: spiega all'utente che cosa non va.
   - `FATTO: …` vai al punto 6.
   **Lancia sempre `P` in primo piano e aspetta l'ultima riga** (tempo massimo del comando: 10 minuti; il montaggio ne richiede 2-4). In sottofondo il turno finisce prima del video e la produzione si interrompe a metà. Il lavoro è finito solo quando leggi `FATTO`: "il montaggio sta girando" non è una consegna.
3. **Non fermarti a chiedere conferme** in modalità draft: è gratuita e tutto si può rifare. Fermati solo se serve una decisione che cambia il risultato o se il blocco resta dopo due tentativi.
4. **Approvazioni:** storia e copione vanno avanti solo dopo `P approve <episodio> story|script --note "…"`. `P reject` li rimanda. Se il testo cambia dopo il sì, serve un nuovo giudizio. La lavagna `ledger/board.html` mostra tutto dal vivo. L'approvazione del copione richiede anche `production.md` (skill `otto-clips`).
5. **Giudizio visivo:** quando richiesto, segui `references/controllo-visivo.md`. Guarda davvero le tavole e vota. Sotto 4 correggi solo la parte responsabile. Massimo due giri: se resta debole decide Francesco, non si consegna da solo.
6. **Consegna:** mostra `final/video.mp4`, `final/cover.png`, `final/post.md`, i voti e i punti deboli. Non pubblicare: lo fa l'utente.

### Lotti
`P batch <n>` prepara gli episodi. Portali avanti uno alla volta. Se uno resta `FERMO` dopo due tentativi, passa al successivo e raccontalo alla fine: un errore non blocca gli altri.

### Come decide che cosa rifare
Per ogni passaggio salva in `status.json` l'impronta dei file in ingresso. Se non cambiano, il passaggio non si ripete. Se cambi una scena, si rifanno solo i passaggi che la usano. `P status <episodio>` mostra stato, durata e numero di esecuzioni.

## Modalità final
Spenta. Si parte sempre dalla prova gratuita approvata.
1. `P quote <episodio>`: preventivo di voce (ElevenLabs) e clip (Higgsfield). Non spende.
2. Il sì di Francesco va in `approvals.json`, con i crediti di ogni servizio e la sua frase.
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
