# Produzione: bed 2150, seconda versione

**Idea visiva in una frase:** un solo viaggio dentro il letto, seguendo la luce d'ambra che passa da un anello all'altro, fino a scoprire che la strada è la tua.
**Budget proposto:** 0 crediti. **Se si dimezza, cade per prima:** nessuna clip prevista, prova gratuita chiesta da Francesco
**Inquadrature diverse:** dall'alto ravvicinata (hook, closing), a piombo (s09, s13), di lato vicina (s01), dentro la base (s02, s08), stanza intera (s03), spaccato (s04, s10, s11), dal basso (s05, s14), tra le colonnine (s06), museo largo (s07, s16), primo piano di Otto (s12), corsa lungo il filo (s15)

## Che cosa ha chiesto Francesco
"non è abbastanza fluoido e intrattenente, non ti spiega nel dettaglio l'iper ingegnearizzazione dietro l'oggetto e come davvero funziona in modo smart, l'idea è bella". Ogni scelta qui sotto si misura con questa frase.

## Verdetto sull'oggetto del 2150
Si parte dal letto già costruito in `library/sets/bed2150.js`: impronta, base e finestra vanno bene.
- **Si toglie:** piastra ai piedi, aria azzurra, circuito del calore. Le colonnine arrivano fino in fondo.
- **Si aggiunge:** ultima fila di colonnine più alta tutto intorno; anelli cavi in cui l'ambra sale come acqua in una tazza; fili d'oro tra anelli vicini, sottili come capelli, e una sola strada che diventa cordone.
- **Da migliorare:** l'avorio era color sabbia come il pavimento. Il letto deve staccarsi dal fondo e prendersi il primo sguardo, prima di Otto.
- **Riferimento:** `brand/objects/letto-2150.jpg` solo per l'oggetto. Il museo è `library/sets/museum.js`.

## Scene

Metodo: `casa`, `libreria`, `immagine+casa`, `clip`.

| Scena | Metodo | Perché | Luce | Importanza | Costo |
|---|---|---|---|---|---|
| hook | casa | stessa impronta di s16 e closing: serve precisione | dorata, mattino nel museo | alta | 0 |
| s01 | casa | camera e dormiente già pronte | notte blu, lampada calda | bassa | 0 |
| s02 | casa | colonnine che si fermano al contatto, cavi verso la scatola | blu freddo, lucine in corsa | media | 0 |
| s03 | casa | tremito che si allarga, occhio di Otto nella porta | blu, un punto d'oro | bassa | 0 |
| s04 | casa | motori che cadono e trascinano via la stanza | dal blu all'ambra scura | media | 0 |
| s05 | casa | anello stringe, gel sale: esattezza | grafite scura, ambra accesa | media | 0 |
| s06 | casa | colonnine che chiudono il braccio | museo di notte, braccio grigio | bassa | 0 |
| s07 | casa | la scatola esce, tutto si spegne, poi si muove | buio, un solo anello d'ambra | media | 0 |
| s08 | casa | due anelli che si riempiono a velocità diversa | buio, ambra che sale | alta | 0 |
| s09 | casa | scelta della vicina più vuota | città notturna vista dall'alto | alta | 0 |
| s10 | casa | peso che rotola nella valle | ambra che si spegne e si riaccende | bassa | 0 |
| s11 | casa | onda che attraversa il letto | ambra in corsa | media | 0 |
| s12 | casa | braccio vivo di Otto in primo piano | calda, archi sfocati | bassa | 0 |
| s13 | casa | tre spinte sotto la coperta | notte, lampi d'ambra | media | 0 |
| s14 | casa | strada di fili che si ingrossa | rete scura, oro crescente | media | 0 |
| s15 | casa | corsa lungo il cordone | dall'oro alla luce del mattino | media | 0 |
| s16 | casa | coperta che cade su un letto vuoto | mattino dorato pieno | alta | 0 |
| closing | casa | combacia con il primo secondo | dorata, mattino nel museo | media | 0 |

## Punti che decidono la qualità, in ordine
1. **s08-s11, come ragiona il letto.** Senza voce si deve capire: peso, tazza che si riempie, trabocca verso la più vuota, colonnina che scende, corpo che rotola, tocca alla vicina. Piena e vuota si distinguono a 200 pixel.
2. **Fluidità.** I passaggi sono scritti nel `motion` di ogni scena: la camera continua il movimento di prima. Niente dissolvenze per coprire un salto. Mai la stessa vista per più di due scene.
3. **Ritmo.** Lo strumento della voce mette la stessa pausa di 0,38 s quasi ovunque: il ritmo lo danno immagini e suoni. Serrati in s10 e s11, un attimo davvero fermo dopo "Everything stopped" in s07, silenzio breve prima di "You got up hours ago".
4. **Una sola fisica.** L'ambra è la carica. Finché l'anello si riempie, il peso tiene giù la colonnina; quando si svuota, il gel si affloscia e la colonnina cede; dietro il corpo si rialza.
5. **La strada è sempre la stessa:** spalla, fianco, braccio in hook, s13, s14, s15, s16. L'onda di s07 e s11 parte invece dal fianco.
6. **Niente di sospeso.** In s04 i tubi di gel reggono già le colonnine prima che i motori cadano.
7. **s16.** La coperta scivola già alla fine di s15: sotto non c'è nessuno, e si deve vedere entro mezzo secondo.
8. **Letto vuoto in s15:** un anello mezzo pieno trabocca già. È la risposta visiva a "chi fa partire l'onda".

## Totale

Clip e immagini 0 + ripetizioni (metà) 0 = 0 crediti
