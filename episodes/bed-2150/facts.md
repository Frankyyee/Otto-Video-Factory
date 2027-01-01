# Facts: bed 2150

**Stato delle fonti:** tutte lette solo come estratti del motore di ricerca, il 29 e il 31 dicembre 2026. Nessuna aperta: i siti provati (arxiv.org, pmc.ncbi.nlm.nih.gov, samueli.ucla.edu, oist.jp) sono bloccati in questo ambiente. Prima di pubblicare, apri tutti i link.

I codici F2, F5 e F6 (schiuma a memoria, calore, pompa di calore) sono usciti con la catena precedente e non si riusano.

**Esiste:** letto di prova con oltre mille attuatori (F3), muscoli artificiali silenziosi che si misurano da soli (F4, F9), muscoli che si passano un segnale senza elettronica (F11), percorsi elettrici che ricordano (F13).
**Immaginato:** tutto insieme, in un letto che gira una persona, impara la sua strada e la ripete da vuoto.

## F1 An ordinary mattress does not support every part of the body evenly
- [estratto] https://arxiv.org/pdf/1308.2196 : i materassi comuni concentrano la pressione su spalle, fianchi e talloni
- [estratto] https://link.springer.com/10.1186/s41606-022-00073-x : fianchi e spalle richiedono blocchi più morbidi, zona lombare e testa più rigidi
- Limite: esistono materassi a zone. Lo script parla del caso comune
- Usato in: passi 0 e 1

## F3 A real prototype bed has more than a thousand actuators
- [estratto] https://samueli.ucla.edu/?p=83914 : oltre 1.200 attuatori lineari
- [estratto] https://www.notebookcheck.net/New-tech-could-save-the-U-S-population-11-billion-in-medical-costs-yearly-and-prevent-60-000-fatalities.1039765.0.html : letto di prova con 1.260 attuatori controllati uno per uno
- [estratto] https://sage.cnpereading.com/doi/10.1177/17298806261502141 : letto robotico con segmenti motorizzati e sensori di pressione, che abbassa i segmenti dove il corpo preme troppo
- Limite: "si ferma quando tocca il corpo" riassume due letti diversi, uno con oltre mille attuatori e uno che si regola sulla pressione. Che i comandi arrivino da un solo computer è una deduzione nostra dal fatto che ogni attuatore è controllato uno per uno. Il primo serve a prevenire le piaghe da decubito, non al sonno. Che il rumore dei motori svegli è un'ipotesi della storia, non un dato di quel letto
- Aggiornamento: https://www.eurekalert.org/news-releases/1093727 conferma 1.260 attuatori indipendenti. È una piattaforma di prova, non un prodotto. Nessuna fonte dice che ogni attuatore abbia un suo sensore
- Usato in: passo 1

## F4 Artificial muscles exist: voltage makes electrodes squeeze a soft material, silently
- [estratto] https://technav.ieee.org/topic/dielectric-elastomer-actuators/ : la tensione fa attrarre gli elettrodi, che comprimono il film e lo fanno espandere; funzionamento silenzioso
- [estratto] https://seas.harvard.edu/news/2016/07/artificial-muscle-soft-robotics-low-voltage-high-hopes : muscolo artificiale morbido senza parti rigide
- Limite: oggi sono piccoli e richiedono tensioni alte. Colonnine grandi come quelle del letto sono immaginate. L'elettrodo reale è un film; l'anello d'oro è una semplificazione visiva
- Usato in: passo 2

## F7 Sleepers change position again and again through the night
- [estratto] https://pubmed.ncbi.nlm.nih.gov/29138608/ : 664 adulti con un sensore di movimento, in media 1,6 cambi di posizione all'ora
- [estratto] https://www.sciencefocus.com/the-human-body/sleep-position-better-rest-fewer-wrinkles-acid-reflux-comfort : quasi tutti gli adulti cambiano posizione più volte per notte
- Limite: il numero dipende molto dal metodo e dall'età. Nessun numero nello script. Che ognuno abbia un suo modo riconoscibile di girarsi (spalla, fianco, braccio) è un'ipotesi della storia
- Usato in: passo 4

## F8 Lying on an arm can make it go numb, and moving brings it back
- [estratto] https://www.healthline.com/health/arms-falling-asleep-at-night : la pressione prolungata su un nervo fa addormentare il braccio
- [estratto] https://thesleepdoctor.com/sleep-faqs/why-are-my-arms-falling-asleep-at-night/ : succede più facilmente con il braccio sotto la testa o sotto il corpo
- [estratto] https://www.hopkinsmedicine.org/health/conditions-and-diseases/bedsores : la pressione prolungata riduce anche il sangue nella pelle
- Usato in: passi 2 e 3
- Limite: la causa principale sono i nervi compressi, non "il sangue che si ferma". Un braccio che si addormenta spesso va fatto vedere da un medico: il letto non cura nulla

## F9 An artificial muscle can feel its own stretch
- [estratto] https://par.nsf.gov/servlets/purl/10223294 : un muscolo tubolare misura il proprio spostamento con lo stesso segnale elettrico che lo muove, senza un sensore a parte
- [estratto] https://arxiv.org/pdf/2604.17199 : rassegna sui muscoli morbidi che si misurano da soli
- Limite: oggi funziona su spostamenti molto piccoli. Un letto che registra e ripete i movimenti di una notte è immaginato
- Usato in: passi 2 e 3

## F10 An octopus arm grows longer when its muscles squeeze it thinner
- [estratto] https://www.frontiersin.org/articles/10.3389/fcell.2016.00010/full : il volume del braccio resta costante, quindi stringerlo lo allunga
- [estratto] https://pmc.ncbi.nlm.nih.gov/articles/PMC7704652 : lavoro sul braccio del polpo, trovato nella stessa ricerca; da aprire per confermare
- Limite: è un paragone con il muscolo artificiale. Lo stesso principio, stringere per allungare, non lo stesso materiale

## F11 Artificial muscles can pass a signal from one to the next, with no electronics
È il principio reale del pezzo che decide.
- [estratto] https://arxiv.org/abs/1603.05599 : "A Soft Electronics-Free Robot" (Henke, Schlatter, Anderson). Un robot morbido striscia da solo: il segnale passa da un muscolo all'altro, dalla testa alla coda. Muscoli e interruttori sono di gomma. È lo stesso tipo di muscolo del passo 2
- [estratto] https://astronomicaltelescopes.spiedigitallibrary.org/conference-proceedings-of-spie/7642/764220/Biomimetic-control-for-DEA-arrays/10.1117/12.847834.full : una fila di questi muscoli fa rotolare una pallina, nei due sensi. Ogni muscolo si accende e si spegne in base a ciò che sente
- [estratto] https://link.springer.com/article/10.1007/s11340-022-00892-0 : descrive muscoli vicini che si scambiano informazioni locali per fare un lavoro comune, di solito senza un comando centrale
- [estratto] https://era.ed.ac.uk/bitstreams/679d1183-c3b5-46fd-9d75-31d257bfd71b/download : i Linbots, piccoli attuatori che sentono il tatto e comunicano con i vicini; una griglia 5x5 sposta e smista oggetti con un'onda
- Usato in: passo 3
- Esiste: muscoli che si passano un segnale, muscoli che fanno rotolare una pallina, griglie di attuatori che parlano con i vicini
- Immaginato: mille muscoli che fanno rotolare una persona addormentata, e la regola "alla vicina che porta meno"
- Limite: nella prova della pallina, sopra i muscoli c'era anche un controllo generale. La maggior parte di queste schiere ha ancora un comando centrale. Un computer potrebbe fare lo stesso lavoro: toglierlo è una scelta della storia, con un motivo vero (chi sente decide), non una necessità. Che giri una persona senza svegliarla non è dimostrato

## F12 A wave can cross a crowd with nobody in charge
È il principio reale dell'onda e della "tazza che trabocca".
- [estratto] https://www.nature.com/articles/419131a : Farkas, Helbing e Vicsek, 2002. L'onda dello stadio si descrive come un tessuto eccitabile, per esempio quello del cuore: ogni persona si alza se abbastanza vicini sono in piedi, poi riposa
- [estratto] https://arxiv.org/abs/cond-mat/0210073 : stesso gruppo, stesso modello
- [estratto] https://pmc.ncbi.nlm.nih.gov/articles/PMC9022003 : neurone artificiale: accumula carica e, superata una soglia, la scarica in un colpo. È la tazza
- Usato in: passi 3 e 4
- Limite: la prima e la seconda sono dello stesso gruppo; la terza è indipendente ma riguarda la soglia, non la folla. Un altro studioso descrive l'onda dello stadio in modo diverso (https://www.europhysicsnews.org/articles/epn/pdf/2006/05/epn06503.pdf). "Nessuno la comanda" vale per come si propaga: all'inizio serve qualcuno che parta. L'ambra è un segno visivo della carica

## F13 Some electric paths get easier the more they are used, and stay that way
È il principio reale della memoria.
- [estratto] https://pmc.ncbi.nlm.nih.gov/articles/PMC9143014 : memristori: gli stimoli ripetuti fanno crescere un filamento conduttore, che conduce meglio e dura di più
- [estratto] https://arxiv.org/pdf/1804.10117 : in una rete di nanofili emerge un solo percorso conduttore che attraversa tutto; la memoria sta in percorsi precisi
- Usato in: passo 4
- Esiste: contatti microscopici che ricordano, reti in cui vince una strada
- Immaginato: fili visibili tra mille muscoli, che imparano i giri di una persona e li rifanno senza peso
- Limite: il filamento reale è microscopico e cresce dentro il contatto. Il filo d'oro che si ingrossa è un ingrandimento visivo

## F14 A mattress that follows your shape can make it harder to turn
- [estratto] https://www.sleepfoundation.org/research-methodology/ease-of-movement : misura quanto un materasso rende facile o difficile cambiare posizione
- [estratto] https://www.tomsguide.com/wellness/mattresses/5-things-to-expect-when-sleeping-on-a-memory-foam-mattress-for-the-first-time : la schiuma torna lentamente in forma e avvolge il corpo
- Usato in: passo 2, limite
- Limite: riguarda la schiuma, non le colonnine: il passaggio è una deduzione nostra. Fonti di recensioni, non studi

## F15 Most of an octopus's nerve cells are outside its brain, many of them in its arms
Per Otto: anche le sue braccia decidono in parte da sole.
- [estratto] https://oist.jp/node/35601 : braccia controllate in parte in autonomia
- [estratto] https://www.pbs.org/wgbh/nova/article/octopus-suckers-thinking : una ventosa che trova qualcosa attiva quella accanto, e così via
- [estratto] https://biologicalsciences.uchicago.edu/news/octopus-arms-segmented-nervous-system : il nervo del braccio è diviso in segmenti
- Usato in: passo 3, come paragone
- Limite: le braccia non sono indipendenti dal cervello. Il passaggio tra ventose viene da risultati preliminari. "Two-thirds" è la stima più citata: da controllare prima di dirla
