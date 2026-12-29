# Specifica: sei skill professionali per i video di Otto

Istruzioni per Claude Code. Avvio: `Leggi prompt_skill_otto.md ed eseguilo per intero.`

---

# PARTE A. Come lavorare

## A1. Obiettivo

Creare in `.claude/skills/` sei skill che trasformano un argomento in un video finito:

`otto-director` → `otto-voice` → `otto-art` → `otto-hook` → `otto-animate`, coordinate da `otto-produce`.

**Il lavoro è finito** quando `/otto-produce bed` e `/otto-produce door` arrivano all'MP4 in modalità draft, in una sessione nuova e senza interventi manuali.

## A2. Prima di scrivere

1. Leggi `prompt_claude_code_otto.md`, `brand/stile_otto.md` e guarda `brand/otto-reference.png`. Se ne manca uno, dimmelo e fermati.
2. In caso di conflitto: per l'aspetto vale `stile_otto.md`; per skill, script e formato di `scenes.json` vale questo file, che sostituisce l'esempio in `prompt_claude_code_otto.md`.
3. Leggi per intero le skill installate su cui ti appoggi: `hyperframes` (con `references/format.md`, `motion.md`, `captions.md`, `sound.md`), `hyperframes-cli`, `media-use` (con `references/audio.md`), `text-to-speech`, `skill-creator`. Se mancano, installale con la Fase 0 di `prompt_claude_code_otto.md`.
4. Esegui `npx hyperframes doctor` e risolvi gli errori obbligatori.
5. Controlla le skill `otto-*` già presenti. Conserva ciò che supera le prove.
6. Mostrami un piano di massimo 15 righe e procedi senza aspettare.

I comandi citati qui sono stati controllati su HyperFrames 0.10.80. Se la tua versione è diversa, verifica con `--help`.

## A3. Standard di qualità per ogni skill

```
.claude/skills/<nome>/
  SKILL.md        meno di 250 righe
  scripts/        codice per ogni passaggio ripetibile
  references/     approfondimenti, letti solo quando servono
  assets/         modelli e file di partenza
  evals/          casi di prova, nel formato indicato da skill-creator
```

`SKILL.md` contiene, in quest'ordine: scopo in due frasi, quando usarla e quando no, file in ingresso, procedura numerata, file in uscita, controlli prima di consegnare, errori frequenti con soluzione.

- **Frontmatter:** `name` uguale alla cartella. `description` in terza persona, con cosa fa, quando usarla e le parole che la attivano.
- **Spiega il perché** delle regole importanti. Niente frasi generiche come "crea un video di qualità": ogni requisito deve essere verificabile.
- **Codice al posto delle istruzioni** quando il passaggio è sempre uguale: validazione, tempi, montaggio, controlli.
- Script con `--help`, messaggi di errore che dicono cosa fare, codice di uscita diverso da zero se falliscono.
- Ogni script si può rieseguire senza creare danni o duplicati.
- Nessun percorso assoluto, nessuna chiave nel codice, nessun dato di Otto copiato fuori da `brand/`.
- Nessuna dipendenza inutile. Quelle necessarie, con versione fissata.
- Istruzioni in italiano. Testi destinati al video in inglese.

## A4. Limiti

- Modalità `draft`: gratuita, predefinita. Modalità `final`: può spendere e richiede il mio sì a un preventivo complessivo.
- Per ora solo `draft`. Non usare Kling, ElevenLabs o altri servizi a pagamento.
- Prima di ogni spesa futura lo script controlla `ledger/credits.csv` e i limiti in `config.json`.
- Non ripetere in automatico una generazione a pagamento fallita.
- Non pubblicare. Non cancellare: sposta in `_archivio/`.
- Se HyperFrames chiede di inviare note d'uso, la risposta è no.
- L'aspetto di Otto non è definitivo. Usa una sagoma provvisoria in `brand/otto/`, con gli stessi nomi di livello che avrà quella finale.

---

# PARTE B. Il contratto tra le skill

## B1. Struttura del progetto

```
config.json                    impostazioni e limiti di spesa
brand/                         stile, palette, BIBLE.md, continuity.md, otto/
library/index.json             elementi riutilizzabili, con etichette e licenze
ledger/credits.csv             data, episodio, servizio, modello, crediti, esito
episodes/<id>/
  scenes.json                  unica fonte di verità dell'episodio
  script.md  facts.md  status.json  qc.md
  audio/  assets/  hook/  composition/  final/
```

Ogni skill legge e scrive solo i campi che le spettano:

| Campo di `scenes.json` | Scritto da |
|---|---|
| `future_object`, `hook`, `scenes[].narration`, `visual`, `template`, `period`, `fact_refs`, `closing.line`, `closing.visual` | `otto-director` |
| `start`, `end`, `words`, `audio` di apertura, scene e chiusura | `otto-voice` |
| `assets` di scene e chiusura | `otto-art` |
| `hook.clip` | `otto-hook` |

## B2. Schema

Salvalo in `.claude/skills/otto-produce/assets/scenes.schema.json`. Crea `validate.py`, che tutte le skill eseguono all'inizio e alla fine.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Episodio di Otto",
  "type": "object",
  "required": [
    "id",
    "title",
    "mode",
    "future_object",
    "hook",
    "scenes",
    "closing"
  ],
  "additionalProperties": false,
  "properties": {
    "id": {
      "type": "string",
      "pattern": "^[a-z0-9-]+$"
    },
    "title": {
      "type": "string",
      "maxLength": 70
    },
    "mode": {
      "enum": [
        "draft",
        "final"
      ]
    },
    "future_object": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "name",
        "description",
        "strange_details"
      ],
      "properties": {
        "name": {
          "type": "string"
        },
        "description": {
          "type": "string"
        },
        "strange_details": {
          "type": "array",
          "minItems": 1,
          "maxItems": 3,
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": [
              "detail",
              "explained_by"
            ],
            "properties": {
              "detail": {
                "type": "string"
              },
              "explained_by": {
                "type": "array",
                "minItems": 1,
                "items": {
                  "$ref": "#/$defs/sceneId"
                }
              }
            }
          }
        }
      }
    },
    "hook": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "line",
        "visual",
        "variant"
      ],
      "properties": {
        "line": {
          "type": "string"
        },
        "visual": {
          "type": "string"
        },
        "variant": {
          "type": "string"
        },
        "clip": {
          "type": [
            "string",
            "null"
          ]
        },
        "start": {
          "type": [
            "number",
            "null"
          ]
        },
        "end": {
          "type": [
            "number",
            "null"
          ]
        },
        "words": {
          "$ref": "#/$defs/words"
        },
        "audio": {
          "type": [
            "string",
            "null"
          ]
        }
      }
    },
    "scenes": {
      "type": "array",
      "minItems": 6,
      "maxItems": 16,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "id",
          "template",
          "period",
          "narration",
          "visual"
        ],
        "properties": {
          "id": {
            "$ref": "#/$defs/sceneId"
          },
          "template": {
            "enum": [
              "object-build",
              "problem-hit",
              "fix-snap",
              "cutaway",
              "time-jump",
              "future-2050"
            ]
          },
          "period": {
            "enum": [
              "past",
              "present",
              "future"
            ]
          },
          "narration": {
            "type": "string"
          },
          "key_word": {
            "type": "string"
          },
          "visual": {
            "type": "string"
          },
          "on_screen_text": {
            "type": [
              "string",
              "null"
            ],
            "maxLength": 18
          },
          "fact_refs": {
            "type": "array",
            "items": {
              "type": "string",
              "pattern": "^F[0-9]+$"
            }
          },
          "assets": {
            "type": "array",
            "items": {
              "type": "string"
            }
          },
          "sfx": {
            "type": [
              "string",
              "null"
            ]
          },
          "hold": {
            "type": "boolean"
          },
          "audio": {
            "type": [
              "string",
              "null"
            ]
          },
          "start": {
            "type": [
              "number",
              "null"
            ],
            "minimum": 0
          },
          "end": {
            "type": [
              "number",
              "null"
            ],
            "minimum": 0
          },
          "words": {
            "$ref": "#/$defs/words"
          }
        }
      }
    },
    "closing": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "line",
        "visual"
      ],
      "properties": {
        "line": {
          "type": "string"
        },
        "visual": {
          "type": "string"
        },
        "template": {
          "const": "end-loop"
        },
        "assets": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "audio": {
          "type": [
            "string",
            "null"
          ]
        },
        "start": {
          "type": [
            "number",
            "null"
          ],
          "minimum": 0
        },
        "end": {
          "type": [
            "number",
            "null"
          ],
          "minimum": 0
        },
        "words": {
          "$ref": "#/$defs/words"
        }
      }
    }
  },
  "$defs": {
    "sceneId": {
      "type": "string",
      "pattern": "^s[0-9]{2}$"
    },
    "words": {
      "type": "array",
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "text",
          "start",
          "end"
        ],
        "properties": {
          "text": {
            "type": "string"
          },
          "start": {
            "type": "number"
          },
          "end": {
            "type": "number"
          }
        }
      }
    }
  }
}
```

Oltre allo schema, `validate.py` controlla che:
- la narrazione totale (apertura, scene, chiusura) sia tra 140 e 175 parole
- l'apertura abbia al massimo 12 parole, perché deve stare in 5 secondi
- i periodi siano in ordine: `past`, `present`, `future`, e compaiano tutti e tre
- ogni scena `past` abbia almeno un fatto, e ogni fatto in `facts.md` almeno due fonti
- ogni stranezza dell'oggetto rimandi a scene esistenti con periodo `future`
- dopo `otto-voice`, i tempi siano continui, senza buchi oltre 1,2 s né sovrapposizioni

## B3. Episodio di riferimento

Usalo come esempio nelle skill e come termine di paragone per tono e ritmo. I fatti storici vanno comunque verificati.

> This bed has no legs. No mattress. Nothing is holding you.
>
> You sleep on the ground. But the cold climbs into your bones.
>
> So you raise it on legs. But wood is hard.
>
> So you stretch ropes, and lay straw on top. But ropes sag, and by morning you wake in a pit.
>
> So you coil steel into springs. But springs push back, always in the same places.
>
> So you pour foam that takes your shape.
>
> That is your bed. This is where your story ends, and mine begins.
>
> The foam knows your body, but not your night. So the bed learns to listen. Your breath. Your pulse. The dream you never mention.
>
> But listening changes nothing. So it moves with you, until nothing touches you at all. Only air.
>
> For thousands of years, the bed climbed away from the ground. In 2050, it finally let go. It never let go of you.

---

# PARTE C. Le sei skill

## C1. `otto-director`

**Scopo:** inventare l'oggetto del 2050 e scrivere la storia che ci arriva.

**Description:** "Progetta e scrive un episodio della serie di Otto: oggetto del 2050, ricerca storica verificata, script in inglese e scenes.json. Da usare quando si chiede un nuovo episodio, uno script, un'idea di oggetto o la revisione di un testo della serie."

**Procedura**
1. Leggi `brand/BIBLE.md`, `continuity.md` e gli ultimi 10 episodi, per non ripeterti.
2. Ricerca: prima versione dell'oggetto, svolte principali, oggi, e almeno un prototipo o una ricerca reale che indichi il futuro.
3. Inventa tre versioni del 2050 e scegli la migliore con questa griglia, da 1 a 5: si riconosce subito, incuriosisce, è plausibile, si spiega in 2-3 passaggi, si disegna con forme semplici.
4. Scrivi la catena causale prima delle frasi, una riga per passaggio: `problema → soluzione → nuovo problema`. Se togli un anello e la catena regge, quell'anello non serve.
5. Scrivi cinque aperture diverse per meccanismo, per esempio: assenza, contraddizione, minaccia, domanda, promessa. Scegline una e motiva in una riga.
6. Scrivi lo script e poi revisionalo con la lista qui sotto. Massimo due revisioni.
7. Dividi in scene, scegli il modello visivo e compila `scenes.json`.

**Regole di scrittura**
- Seconda persona, presente. Frasi di 4-12 parole. Una sola idea per frase.
- Parole concrete: cose che si vedono, si toccano, pesano.
- Otto rivela, non insegna. Mai "did you know", "let's explore", "imagine", "in conclusion".
- Massimo un momento di ironia secca.
- Il passaggio al futuro è sempre dichiarato, con parole diverse da episodio a episodio.
- La chiusura riporta all'oggetto iniziale e ne cambia il significato.

**Controlli:** la prima frase funziona senza immagini; nessun fatto senza due fonti; nessuna frase resta uguale se cambi oggetto.

**Script:** `new_episode.py` (crea la cartella), `chain_check.py` (verifica la catena), `wordcount.py` (parole e durata stimata).

## C2. `otto-voice`

**Scopo:** creare l'audio e fissare i tempi di tutto il video.

**Description:** "Genera voce, musica ed effetti di un episodio di Otto e scrive i tempi parola per parola in scenes.json. Da usare dopo lo script, per rifare la voce, cambiare ritmo o correggere la sincronizzazione."

**Procedura**
1. Costruisci `audio_request.json` da `scenes.json` e usa il motore audio di `media-use`: restituisce i file e i tempi delle parole in `audio_meta.json`.
2. Draft: voce locale Kokoro, sempre la stessa, impostata in `config.json`. Final: ElevenLabs, con voce e modello in `config.json`. Verifica sulla documentazione come ottenere i tempi delle parole; se non arrivano, usa `npx hyperframes transcribe`.
3. Indica sempre il fornitore in modo esplicito, così il motore non ne sceglie uno a pagamento.
4. Scrivi in `scenes.json` inizio, fine e parole di ogni scena.
5. Se la durata è fuori da 60-75 secondi, regola la velocità al massimo del 6%. Oltre, rimanda il testo a `otto-director` con il numero di parole da togliere o aggiungere.
6. Aggiungi pause: 0,4-0,7 s prima del passaggio al futuro e prima della chiusura.
7. Musica bassa e continua, abbassata sotto la voce. Effetti solo su movimenti visibili, massimo uno per scena.

**Controlli:** parole trascritte uguali allo script almeno al 97%; livello finale -14 LUFS ±1, picco sotto -1 dBTP; ogni file audio con licenza annotata in `library/index.json`.

**Script:** `build_audio.py`, `apply_timing.py`, `check_audio.py`.

## C3. `otto-art`

**Scopo:** produrre le immagini a strati dell'episodio.

**Description:** "Disegna in SVG gli oggetti, i personaggi e gli ambienti di un episodio di Otto, nello stile ufficiale e già divisi in livelli animabili. Da usare per creare, correggere o riusare elementi visivi della serie."

**Procedura**
1. Per ogni scena elenca gli elementi necessari. Cerca prima in `library/index.json`.
2. Disegna l'oggetto in tre versioni: prima, oggi, 2050. Stessa inquadratura, stesso ingombro e stessi punti di riferimento, così una può trasformarsi nell'altra.
3. SVG con gruppi nominati per ogni parte che si muove, punto di rotazione indicato, nessun testo, nessuna immagine incorporata.
4. Colori solo tramite variabili di `brand/tokens.css`. Contorni e ombre come in `stile_otto.md`.
5. Rendi ogni SVG in PNG a grandezza piena e a 200 pixel, e guardalo davvero. Correggi finché si riconosce anche in piccolo.
6. Registra in `library/` ciò che può servire ancora.

**Controlli:** nessun colore fuori palette; tutti i gruppi richiesti dal modello di scena sono presenti; meno di 300 KB per file; l'oggetto del 2050 si riconosce senza spiegazioni.

**Script:** `lint_svg.py`, `render_preview.py`, `library.py` (cerca e aggiunge).

## C4. `otto-hook`

**Scopo:** creare i primi 5 secondi.

**Description:** "Crea l'apertura di 5 secondi di un episodio di Otto: oggetto del 2050, chiave che si accende, ingresso nell'oggetto e ritorno indietro nel tempo. Da usare per generare o rifare l'inizio di un video."

**Sequenza**
- **0-3 s:** l'oggetto del 2050 è già in movimento al primo fotogramma. Il dettaglio strano è al centro.
- **3-4 s:** la chiave si accende e Otto si volge verso l'oggetto.
- **4-5 s:** Otto si comprime ed entra, la camera lo segue. Ultimo fotogramma uguale al primo della scena successiva.

**Procedura**
1. Draft e scelta predefinita: HyperFrames con i livelli in `brand/otto/`.
2. Scegli una delle varianti di inquadratura in `assets/`, almeno quattro, evitando quella degli ultimi tre episodi.
3. Kling solo in `final`, dopo il mio sì: parte da un fotogramma approvato, prima la bozza a bassa risoluzione, una sola azione, audio spento. Leggi modelli e costi reali dall'account.
4. Scarta le clip con tentacoli fusi, aggiunti o mancanti, contorni che tremano o viso deformato.

**Controlli:** 5,0 s ±0,1; frase di apertura completa; movimento visibile entro 0,3 s; aggancio senza salti con la scena seguente.

**Script:** `build_hook.py`, `check_hook.py`.

## C5. `otto-animate`

**Scopo:** montare il video da `scenes.json`, senza riscrivere animazioni.

**Description:** "Anima e monta un episodio di Otto con HyperFrames partendo da scenes.json, audio e immagini, con sottotitoli e transizioni. Da usare per montare, rifare una scena o correggere ritmo, sottotitoli e movimenti."

**Architettura**
- Ogni modello è una composizione HyperFrames separata, configurata con variabili.
- La durata della composizione principale non può dipendere da una variabile: `build.py` genera `index.html` a partire da `scenes.json`.
- Font, GSAP e immagini in locale. Nessuna richiesta di rete durante il render.

**I sette modelli**

| Modello | Uso | Deve mostrare |
|---|---|---|
| `object-build` | nasce una versione | pezzi che si montano in ordine logico |
| `problem-hit` | arriva il "but" | causa ed effetto fisico sull'oggetto |
| `fix-snap` | arriva il "so" | la soluzione che elimina quel problema |
| `cutaway` | spiegare l'interno | spaccato con massimo due indicazioni |
| `time-jump` | cambio d'epoca | oggetto fermo, mondo che cambia intorno |
| `future-2050` | parte immaginata | luce più chiara e forme più semplici |
| `end-loop` | chiusura | oggetto iniziale e aggancio al primo fotogramma |

**Movimento**
- 1080×1920, 30 fps. Un cambio visivo ogni 2-4 s.
- Gesti: anticipo 80-150 ms, azione 300-600 ms, assestamento 150-300 ms. Curve morbide, lineare solo per panoramiche lente.
- L'azione principale cade sulla parola chiave, con tolleranza di 100 ms.
- Direzione di uscita e di entrata coerenti tra scene.
- Motion blur solo sui movimenti veloci.

**Sottotitoli**
- 1-3 parole per volta, dai tempi di `otto-voice`. Parola attiva evidenziata.
- Carattere spesso con licenza libera, minimo 64 px, contrasto almeno 4,5:1.
- Area libera: 15% in alto, 20% in basso, 12% a destra.

**Controlli:** `npx hyperframes check --json` senza errori; `npx hyperframes snapshot --review` guardato per intero; poi render di prova con `--quality draft`.

**Script:** `build.py`, `render.py`, `render_scene.py` (rifà una sola scena).

## C6. `otto-produce`

**Scopo:** eseguire tutta la catena, riprendere dopo un errore e controllare la qualità.

**Description:** "Produce un episodio completo di Otto, dall'argomento all'MP4, coordinando le altre skill e controllando la qualità. Da usare per creare un video, un lotto di video o riprendere una produzione interrotta."

**Comandi**
- `/otto-produce <argomento>`
- `/otto-produce batch <n>`: prende gli argomenti da `topics.md`
- `/otto-produce resume <episodio>`
- Opzione `--final`: mostra il preventivo e aspetta il mio sì

**Procedura**
1. Crea o riapri `status.json`. Ogni passaggio ha uno stato: da fare, in corso, fatto, fallito.
2. Per ogni passaggio salva l'impronta dei file in ingresso. Se non sono cambiati, non rifarlo.
3. Ordine: director, voice, art, hook, animate, controllo, consegna.
4. Se un passaggio fallisce, riprova una volta dopo aver corretto la causa. Poi fermati e spiega.
5. Nei lotti, l'errore di un episodio non blocca gli altri.

**Controllo automatico, `qc.py`**
- 1080×1920, 30 fps, 60-75 s, H.264, audio AAC presente
- nessun tratto nero, bianco o fermo oltre 0,7 s, tranne le pause indicate in `scenes.json`
- volume nei limiti, nessun silenzio imprevisto oltre 1,2 s
- sottotitoli dentro l'area libera e allineati entro 0,15 s
- differenza rispetto agli ultimi 10 episodi per apertura e sequenza dei modelli

**Controllo visivo, da fare guardando i fotogrammi**
Uno ogni 2 secondi, più quello prima e dopo ogni taglio. Voto da 1 a 5, con motivazione, per: apertura, chiarezza della catena, tensione, bellezza, coerenza di stile, sincronizzazione. Sotto 4, correggi solo la skill o la scena responsabile. Massimo due giri, poi consegna indicando cosa resta debole. Non alzare i voti per chiudere prima.

**Consegna in `final/`:** `video.mp4`, `cover.png`, `post.md` con titolo, descrizione, massimo 5 hashtag, nota "il futuro mostrato è immaginato" e promemoria per l'etichetta AI.

---

# PARTE D. Prove

Crea e prova una skill alla volta, nell'ordine C1-C6. Passa alla successiva solo quando la precedente supera i suoi controlli.

1. **Prova singola** con `bed`.
2. **Errori voluti:** file mancante, `scenes.json` non valido, durata troppo lunga. La skill deve fermarsi con un messaggio utile.
3. **Attivazione:** 5 richieste che devono attivare la skill e 5 simili che non devono.
4. **Catena completa** in draft con `bed`.
5. **Interruzione:** ferma la catena dopo `otto-art`, poi usa `resume`. Non deve rifare i passaggi completati.
6. **Generalizzazione** con `door`. È vietato modificare i modelli solo per questo episodio: se non bastano, migliorali per tutti.
7. **Confronto** tra i due video: apertura, ritmo e chiusura devono essere diversi.
8. **Sessione nuova:** ripeti `bed` da zero in un nuovo processo.

Quando una prova fallisce, correggi la causa nella skill. Se non puoi eseguire una prova, dichiaralo: non segnarla come superata.

# PARTE E. Cosa consegnarmi

1. Tabella: skill, file creati, prove superate, limiti rimasti.
2. I due video, 6 fotogrammi ciascuno, i due script e i due `qc.md`.
3. Tempo di produzione per video e parti più lente.
4. Tre miglioramenti in ordine di importanza.
5. `README.md` in italiano: uso, ripresa dopo un errore, sostituzione di Otto, passaggio a `final`.

Poi fermati e aspetta il mio ok.
