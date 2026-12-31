#!/usr/bin/env python3
"""Guardia delle spese. Ogni script che userà un servizio a pagamento passa da guard() PRIMA e da record() DOPO.

  spend.py status           crediti usati oggi e nel mese, e limiti
  spend.py quote <episodio> preventivo complessivo della modalità final (non spende nulla)
  spend.py guard <episodio> <servizio> <modello> <crediti>             PRIMA di ogni generazione a pagamento
  spend.py record <episodio> <servizio> <modello> <crediti> ok|failed  SUBITO DOPO, anche se è fallita
"""
import argparse
import csv
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consenso
import ottolib as o

HEAD = ["date", "episode", "service", "model", "credits", "outcome"]


def rows():
    p = o.root() / "ledger/credits.csv"
    if not p.is_file():
        raise o.OttoError("Manca ledger/credits.csv: senza registro non si spende. Ricrealo con la riga: " + ",".join(HEAD))
    with p.open(newline="") as f:
        return list(csv.DictReader(f))


def used():
    today = dt.date.today().isoformat()
    R = rows()
    total = lambda pre: sum(float(r["credits"] or 0) for r in R if r["date"].startswith(pre))
    return total(today), total(today[:7])


def guard(episode, service, model, credits):
    """Si ferma se la spesa non è autorizzata, supera i limiti o ripete una generazione fallita."""
    S = o.config()["spend"]
    if credits <= 0:
        raise o.OttoError("Spesa bloccata: scrivi il costo vero in crediti, letto sull'account.")
    yes, left = consenso.spend_left(episode, service)
    if credits > left:
        raise o.OttoError(f"Spesa bloccata: Francesco ha approvato {yes:.0f} crediti {service} per '{episode}', ne restano {left:.0f} e ne servono {credits:.0f}. Termina con SERVE DECISIONE.")
    if not S["final_enabled"]:
        raise o.OttoError("Spesa bloccata: spend.final_enabled è false in config.json. Serve il sì dell'utente a un preventivo complessivo.")
    day, month = used()
    if day + credits > S["daily_credit_limit"]:
        raise o.OttoError(f"Spesa bloccata: {day + credits:.0f} crediti oggi, limite {S['daily_credit_limit']}.")
    cap = sum(S["monthly_credits"].values())
    if month + credits > cap:
        raise o.OttoError(f"Spesa bloccata: {month + credits:.0f} crediti questo mese, limite {cap}.")
    if any(r["episode"] == episode and r["service"] == service and r["model"] == model and r["outcome"] == "failed" for r in rows()):
        raise o.OttoError(f"{service}/{model} è già fallito per '{episode}': non lo ripeto in automatico. Controlla sull'account se la generazione è partita.")


def record(episode, service, model, credits, outcome):
    with (o.root() / "ledger/credits.csv").open("a", newline="") as f:
        csv.writer(f).writerow([dt.date.today().isoformat(), episode, service, model, credits, outcome])


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    q = sub.add_parser("quote"); q.add_argument("episode")
    for name in ("guard", "record"):
        q = sub.add_parser(name)
        for x in ("episode", "service", "model"):
            q.add_argument(x)
        q.add_argument("credits", type=float)
    q.add_argument("outcome", choices=["ok", "failed"])
    a = ap.parse_args()
    if a.cmd == "guard":
        o.episode_dir(a.episode)
        guard(a.episode, a.service, a.model, a.credits)
        print(f"OK: {a.credits:.0f} crediti {a.service} coperti dal sì di Francesco")
        return
    if a.cmd == "record":
        o.episode_dir(a.episode)
        record(a.episode, a.service, a.model, a.credits, a.outcome)
        print("OK spesa registrata")
        return
    S = o.config()["spend"]
    if a.cmd == "status":
        d, m = used()
        print(f"Oggi {d:.0f}/{S['daily_credit_limit']} crediti, mese {m:.0f}/{sum(S['monthly_credits'].values())}, modalità final {'attiva' if S['final_enabled'] else 'spenta'}")
        return
    sc = o.load_scenes(a.episode)
    n = sum(len(t) for _, _, t in o.units(sc))
    v = o.config()["voice"]["final"]
    print(f"""Preventivo final per '{a.episode}' (nulla è stato speso)
  Voce ElevenLabs   {n} caratteri, voce {v['voice'] or 'DA SCEGLIERE'}, modello {v['model'] or 'DA SCEGLIERE'}
  Apertura Kling    1 clip di 5 s, facoltativa: costo da leggere sull'account prima di procedere
  Resto             0: immagini, montaggio, musica ed effetti sono locali
Prima di chiedere il sì: leggi sull'account il costo in crediti dei modelli scelti e scrivilo qui accanto.
Poi servono: il sì dell'utente alla cifra totale, final_enabled=true e daily_credit_limit in config.json.""")


if __name__ == "__main__":
    o.main(run)
