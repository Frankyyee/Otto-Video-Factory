# Lo strumento per pubblicare

**Stato: consigliato Metricool, non ancora scelto né collegato.** Finché Francesco non sceglie, si preparano solo le anteprime.

## Confronto (29 dicembre 2026, prezzi letti negli estratti delle pagine ufficiali)

Il nostro caso: 4 profili, uno per piattaforma, circa 4-8 video al mese.

| | Costo per noi | Con Claude | Etichetta AI | Risultati |
|---|---|---|---|---|
| **Metricool** | **0 €** fino a 20 post al mese. Poi da 16 €/mese con pagamento annuale, circa 20 € mese per mese | Sì, anche gratis | Nel pannello: Instagram, TikTok, YouTube. Da Claude: **da verificare** | I più completi: metriche per video, miglior orario. Gratis: ultimi 30 giorni |
| **Buffer** | Gratis fino a 3 profili. Con 4: 4 × 6 $ = 24 $/mese (circa 20 $ se annuale) | Sì, anche gratis | Sì anche da Claude: Instagram, TikTok, YouTube | Più semplici, soprattutto totali |
| **Blotato** | 29 $/mese. La prova gratuita non comprende Claude | Sì | TikTok e YouTube sì; Instagram dubbio | 25 metriche per post, 30 giorni |
| **Postiz** | 29 $/mese, o 23 $ annuale; gratis se installato su un proprio server, ma serve un tecnico | Sì | TikTok sì; Instagram risultava richiesto e non confermato | Presenti, dettaglio non verificato |

**Perché Metricool:** è l'unico che copre tutte e quattro le piattaforme gratis e ha i dati migliori per imparare. **Quando cambiare:** se da Claude non si riesce ad attivare l'etichetta AI e farlo a mano ogni volta pesa, si passa a Buffer.

**Da verificare al primo collegamento**
1. Se un video su 4 piattaforme conta 1 post o 4. Se conta 4, il piano gratuito basta per 5 video al mese.
2. Se `createScheduledPost` ha un campo per l'etichetta AI.
3. Se tra le metriche c'è la curva di chi smette di guardare. Se no, la legge Francesco nelle app.

## Collegarlo (lo fa Francesco)
1. Crea un account gratuito su metricool.com.
2. Dentro Metricool collega i quattro profili.
3. Su claude.ai: Impostazioni → Connettori → cerca **Metricool** → Connetti.
4. Apri una nuova chat.

Le password non passano mai da Claude.

## Usarlo
Leggi sempre i campi veri dello strumento: quelli qui sotto vengono dalla documentazione e possono cambiare.

| Serve | Strumento | Attenzione |
|---|---|---|
| Profili e fuso orario | `getBrandSettings` | Comincia da qui |
| Che cosa è già in programma | `getScheduledPosts` | Mostra solo i post non ancora usciti |
| Creare | `createScheduledPost` | **Due chiamate creano due post.** Una chiamata per piattaforma |
| Correggere | `updateScheduledPost` | Rimanda tutto il contenuto: ciò che ometti si cancella |
| Miglior orario | `getBestTimeToPostByNetwork` | Vale quando c'è uno storico |
| Numeri | `getAnalyticsAvailableMetrics`, poi `getAnalyticsDataByMetrics` | Vedi `otto-results` |

- **Primo post di ogni piattaforma:** come bozza (`draft: true`). Francesco lo apre nel pannello, controlla l'etichetta AI e conferma.
- **YouTube:** tipo `short`, titolo e "non destinato ai bambini" obbligatori. Non inviare una copertina: la richiesta viene rifiutata.
- **TikTok:** visibilità pubblica e titolo.
- **Instagram e Facebook:** tipo `REEL`.
- **Il video deve avere un indirizzo web pubblico**, e il nostro GitHub è privato. Metricool accetta anche Google Drive o Dropbox collegati. Mettere il video a un indirizzo pubblico equivale a pubblicarlo: serve il sì.
- **Commenti e messaggi** non si gestiscono da Claude: si usa la posta di Metricool o l'app.

## TikTok da Higgsfield
Higgsfield è già collegato e sa pubblicare su TikTok, ma solo lì, tramite un modulo che Francesco compila. È una riserva, non la strada principale.

## Fonti
- Metricool: https://metricool.com/pricing/ · https://help.metricool.com/mcp-limits-and-plan-requirements-h72jg · https://help.metricool.com/how-to-label-ai-generated-content-for-eu-ai-act-compliance-8a1j8 · https://github.com/vicampuzano/metricool-mcp · prova pratica di terzi, 19 agosto 2026: https://github.com/inematds/pubmetricool
- Buffer: https://buffer.com/pricing.md · https://developers.buffer.com/guides/integrations/mcp.html · https://developers.buffer.com/changelog.html · https://support.buffer.com/en-us/articles/flagging-posts-as-ai-generated-in-buffer-V7jAnzYJ5n
- Blotato: https://www.blotato.com/pricing.md · https://help.blotato.com/api/publish-post
- Postiz: https://postiz.com/pricing · https://github.com/gitroomhq/postiz-app/issues/1749
