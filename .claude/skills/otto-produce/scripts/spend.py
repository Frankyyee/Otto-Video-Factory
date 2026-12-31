#!/usr/bin/env python3
"""Guardia delle spese. Ogni servizio a pagamento passa da guard() PRIMA e da record() DOPO.

  spend.py status                              crediti usati nel mese per servizio, e limiti
  spend.py quote <episodio>                    preventivo della versione finale (non spende nulla)
  spend.py guard <episodio> <servizio> <modello> <crediti>            posso spendere?
  spend.py record <episodio> <servizio> <modello> <crediti> ok|failed  segna la spesa

Si spende solo se valgono insieme tre cose: final_enabled in config.json, il sì di Francesco in
episodes/<id>/approvals.json con l'importo per quel servizio, e il tetto mensile non superato.
"""
import argparse
import csv
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ottolib as o

HEAD = ["date", "episode", "service", "model", "credits", "outcome"]
SERVICES = ("elevenlabs", "higgsfield")
FREE = ("not_charged",)


def rows():
    p = o.root() / "ledger/credits.csv"
    if not p.is_file():
        raise o.OttoError("Manca ledger/credits.csv: senza registro non si spende. Ricrealo con la riga: " + ",".join(HEAD))
    with p.open(newline="") as f:
        return list(csv.DictReader(f))


def used(service, episode=None, month=None):
    return sum(float(r["credits"] or 0) for r in rows() if r["service"] == service and r["outcome"] not in FREE
               and (episode is None or r["episode"] == episode) and (month is None or r["date"].startswith(month)))


def approved(episode, service):
    """Crediti a cui Francesco ha detto sì per questo episodio. Senza la sua frase, il sì non vale."""
    p = o.episode_dir(episode) / "approvals.json"
    s = json.loads(p.read_text("utf8")).get("spend", {}) if p.is_file() else {}
    return float(s.get(service) or 0) if str(s.get("words") or "").strip() and s.get("date") else 0.0


def guard(episode, service, model, credits):
    """Si ferma se la spesa non è autorizzata, supera i limiti o ripete una generazione fallita."""
    S = o.config()["spend"]
    if service not in SERVICES:
        raise o.OttoError(f"Servizio sconosciuto: {service}. Ammessi: {', '.join(SERVICES)}")
    if credits <= 0:
        raise o.OttoError("Indica il costo in crediti letto sull'account, maggiore di zero.")
    if not S["final_enabled"]:
        raise o.OttoError("Spesa bloccata: spend.final_enabled è false in config.json. Si accende solo dopo il sì di Francesco.")
    yes, done = approved(episode, service), used(service, episode)
    if done + credits > yes:
        raise o.OttoError(f"Spesa bloccata: '{episode}' userebbe {done + credits:.0f} crediti {service}, Francesco ne ha approvati {yes:.0f}.")
    cap, month = S["monthly_credits"][service], used(service, month=dt.date.today().isoformat()[:7])
    if month + credits > cap:
        raise o.OttoError(f"Spesa bloccata: {month + credits:.0f} crediti {service} questo mese, tetto {cap}.")
    if any((r["episode"], r["service"], r["model"], r["outcome"]) == (episode, service, model, "failed") for r in rows()):
        raise o.OttoError(f"{service}/{model} è già fallito per '{episode}': non lo ripeto in automatico. Controlla sull'account se la generazione è partita. "
                          "Se non è stata pagata, cambia 'failed' in 'not_charged' in ledger/credits.csv.")


def record(episode, service, model, credits, outcome):
    with (o.root() / "ledger/credits.csv").open("a", newline="") as f:
        csv.writer(f).writerow([dt.date.today().isoformat(), episode, service, model, credits, outcome])


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("quote").add_argument("episode")
    for name in ("guard", "record"):
        p = sub.add_parser(name)
        p.add_argument("episode"); p.add_argument("service"); p.add_argument("model"); p.add_argument("credits", type=float)
        if name == "record":
            p.add_argument("outcome", choices=["ok", "failed", "not_charged"])
    a = ap.parse_args()
    S = o.config()["spend"]
    if a.cmd == "status":
        m = dt.date.today().isoformat()[:7]
        print(f"Versione finale {'attiva' if S['final_enabled'] else 'spenta'}")
        for s in SERVICES:
            print(f"  {s:11} {used(s, month=m):.0f} crediti questo mese, tetto {S['monthly_credits'][s]}")
        return
    if a.cmd == "guard":
        guard(a.episode, a.service, a.model, a.credits)
        print(f"OK: puoi spendere {a.credits:g} crediti {a.service} per '{a.episode}'")
        return
    if a.cmd == "record":
        o.episode_dir(a.episode)
        record(a.episode, a.service, a.model, a.credits, a.outcome)
        print("Segnato in ledger/credits.csv")
        return
    sc = o.load_scenes(a.episode)
    # Margine del 10%: numeri e anni scritti in lettere allungano il testo. Meglio un sì un po' più largo che un blocco a metà.
    n = -(-int(sum(len(t) for _, _, t in o.units(sc)) * 1.1) // 50) * 50
    v = o.config()["voice"]["final"]
    p = o.episode_dir(a.episode) / "clips/clips.json"
    C = json.loads(p.read_text("utf8"))["clips"] if p.is_file() else []
    print(f"Preventivo della versione finale di '{a.episode}' (nulla è stato speso)")
    print(f"  Voce ElevenLabs   fino a {n} crediti (stima: 1 per carattere, più 10%), voce {v['voice'] or 'DA SCEGLIERE'}, modello {v['model']}")
    if C:
        for c in C:
            print(f"  Clip Higgsfield   {c['scene']}: {c['model']}, {c['seconds']} s, {c.get('credits') or 'COSTO DA LEGGERE con estimate_video_cost'} crediti")
        if all(c.get("credits") for c in C):
            print(f"  Totale Higgsfield {sum(c['credits'] for c in C):g} crediti")
    else:
        print("  Clip Higgsfield   nessuna prevista. Per aggiungerle: skill otto-clips")
    print("  Resto             0: disegni, montaggio, musica ed effetti sono locali")
    print("Per procedere: il sì di Francesco in approvals.json con i crediti di ogni servizio, poi final_enabled=true in config.json.")


if __name__ == "__main__":
    o.main(run)
