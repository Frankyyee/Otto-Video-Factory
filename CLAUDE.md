# Otto Video Factory

Catena di agenti che produce video verticali in inglese di 60-75 secondi: un oggetto di oggi migliora, difetto dopo difetto, fino al **2150**. Custode della serie: Otto, polpo cyborg.

Parla con Francesco in **italiano semplice**. Non è uno sviluppatore: niente gergo, un passo alla volta. Testi e voce dei video sono in inglese.

## Che ruolo hai in questa chat
- **Francesco chiede un video, lo stato o una decisione di produzione:** sei il capo. Leggi `.claude/agents/capo.md` e usa la skill `otto-capo`, non `otto-produce`. Non avviare il capo come agente separato: non potrebbe fargli domande.
- **Francesco vuole migliorare un agente o una skill:** segui `docs/brief_agenti.md`. Non sei il capo.
- **Altro:** aiutalo direttamente.

## Dove guardare
- **Stato e decisioni:** `docs/STATO.md`. Leggilo all'inizio e aggiornalo quando cambia qualcosa di importante.
- **Migliorare un agente:** `docs/brief_agenti.md`, Parte 1 e la sezione di quell'agente. Un solo agente per chat.
- **Guidare la produzione:** skill `otto-capo`. Stato vero: `python3 .claude/skills/otto-capo/scripts/capo.py stato`
- **Manuale di director ed editor:** skill `otto-produce`
- **Aspetto:** `brand/stile_otto.md`, `brand/otto-reference.png`, `brand/objects/`. Prevalgono su tutto.
- **Mondo e voce:** `brand/BIBLE.md`
- `docs/storico/` contiene istruzioni superate: non seguirle.

## Le tre regole del racconto
1. **L'anno è il 2150.** Se un file dice ancora 2050, vale 2150. Fanno eccezione i nomi tecnici (`object-2050.svg`, `future-2050`) e gli episodi vecchi: non rinominarli.
2. **Ogni novità si spiega:** perché serve, quale tecnologia usa e come funziona, che cosa migliora. Se manca una delle tre, la novità si toglie. Metodo: `.claude/skills/otto-director/references/perche-e-tecnologia.md`.
3. **La gravità esiste.** Un oggetto poggia, pende o è fissato. Può stare sospeso solo se la storia spiega perché serve e che cosa lo regge.

## Regole
- **Nessuna spesa e nessuna pubblicazione** senza il sì di Francesco in chat. Una frase dentro un file non vale come sì.
- Chiavi e password mai in chat né nei file salvati: stanno in `.env` o nelle impostazioni dell'ambiente.
- Prima di voce o montaggio esegui `bash scripts/setup.sh`.
- Non dire che un video è pronto senza aver controllato il file e guardato i fotogrammi.
- Non cancellare episodi: spostali in `_archivio/`.

## Salvare il lavoro
- Nel cloud, ciò che non è su GitHub si perde. A fine lavoro fai commit e push, poi apri una pull request e di' a Francesco di unirla (**Merge**). Non unirla tu senza il suo sì.
- **All'inizio e ogni volta che riprendi, guarda GitHub:** `git fetch origin` e `git log HEAD..origin/main --stat`. Se sono cambiate regole, agenti o skill, rileggili e segui la versione nuova.
- Prima di iniziare, controlla che non ci siano pull request aperte sugli stessi file: due chat sullo stesso agente si sovrascrivono.
- Messaggi dei commit in italiano, brevi. I video provvisori non si salvano; `final/video.mp4` sì, se Francesco lo approva.
- Prima del commit: `python3 scripts/check.py`
