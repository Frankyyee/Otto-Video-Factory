# Otto Video Factory

Una squadra di agenti che produce video brevi per i social. Ogni video prende un oggetto di oggi, ne mostra i difetti e lo migliora pezzo per pezzo, fino alla versione del 2150. Il custode della serie è **Otto**, un polpo cyborg.

<img src="brand/otto-reference.png" width="260" alt="Otto nel museo"> <img src="brand/objects/letto-2150.jpg" width="220" alt="Il letto del 2150">

**A che punto siamo:** [docs/STATO.md](docs/STATO.md)

## La squadra

```
Francesco
└─ capo                parla con te, tiene stato, budget e approvazioni
   ├─ director         giudica storia, copione e video
   │  ├─ story-writer  difetti di oggi, migliorie, oggetto del 2150
   │  ├─ script-writer copione in inglese e scene
   │  └─ editor        voce, disegni, animazione, montaggio
   └─ social-manager   prepara e pubblica, dopo il tuo sì
```

Gli **agenti** (`.claude/agents/`) sono chi lavora. Le **skill** (`.claude/skills/`) sono i loro manuali.

## Come si usa dal sito

1. Vai su [claude.ai/code](https://claude.ai/code) e apri una nuova sessione.
2. Scegli il repository `Otto-Video-Factory` e il ramo `main`.
3. Incolla uno dei messaggi qui sotto.
4. Alla fine Claude apre una **pull request**, cioè una proposta di modifica. Premi **Merge** per accettarla: da quel momento la vedono anche le altre chat.

**Per migliorare un agente** (una chat per agente):

```
Leggi docs/brief_agenti.md: la Parte 1 e la sezione STORY-WRITER. Lavora solo su quell'agente, un passo alla volta.
```

**Per produrre un video di prova, gratis:**

```
Produci l'episodio bed-2150 in modalità gratuita.
```

**Per sapere a che punto siamo:**

```
A che punto siamo?
```

Per vedere gli agenti al lavoro apri `ledger/board.html` se lavori sul tuo computer. Dal sito chiedi "A che punto siamo?".

## Una volta sola: preparare l'ambiente cloud

Serve per voce e montaggio, non per migliorare storia e copione. Nelle impostazioni dell'ambiente su claude.ai/code, alla voce **Network access**, aggiungi ai domini permessi:

```
huggingface.co
us.aws.cdn.hf.co
```

Poi Claude installa il resto con `bash scripts/setup.sh`. Lo stesso comando prepara anche un computer.

## Cartelle

| Cartella | Contenuto |
|---|---|
| `docs/` | stato, brief degli agenti, vecchie istruzioni |
| `brand/` | Otto, stile, colori, oggetti approvati, storia del mondo |
| `episodes/` | un episodio per cartella |
| `library/` | luoghi, persone, effetti sonori riutilizzabili |
| `ledger/` | registro delle spese e lavagna |
| `scripts/` | installazione e controllo |
| `_archivio/` | materiale vecchio: qui non si cancella nulla |

## Comandi utili

```bash
python3 .claude/skills/otto-produce/scripts/produce.py status        # stato degli episodi
python3 .claude/skills/otto-produce/scripts/produce.py resume <id>   # riprende un episodio
python3 scripts/check.py                                             # controllo prima di salvare
```

## Regole sulle spese

La modalità normale è gratuita. ElevenLabs, Higgsfield e Kling si usano solo dopo un preventivo e il tuo sì. Le chiavi vanno in `.env` (modello: `.env.example`) o nelle impostazioni dell'ambiente, **mai in chat né su GitHub**.

## Sostituire l'Otto provvisorio

Nei video c'è ancora una sagoma. Per quella definitiva segui `brand/otto/LAYERS.md`.
