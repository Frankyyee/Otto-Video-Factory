# Apertura con Kling (solo final, solo dopo il sì)

Il plugin non è installato e nessuno script lo chiama. L'apertura gratuita resta quella predefinita.

1. Preventivo complessivo con `spend.py quote <id>`. Modelli e costi si leggono dall'account, mai a memoria.
2. Parti da un fotogramma approvato dall'utente: `episodes/<id>/final/cover.png`.
3. Prima la bozza alla risoluzione più bassa. Una sola azione. Audio spento. Il testo della richiesta è in `brand/stile_otto.md`, sezione 10, "Clip animata".
4. `spend.guard()` prima, `spend.record()` dopo.
5. Scarta la clip se i tentacoli non sono otto, se due si fondono, se i contorni tremano o il viso cambia.
6. Se fallisce, fermati e controlla sull'account se è partita. Non ripetere da solo.
7. La clip sostituisce solo 0-4,2 s: l'iride e l'aggancio restano quelli di `hook.html`.
