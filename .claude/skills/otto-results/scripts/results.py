#!/usr/bin/env python3
"""Risultati dei video: registra solo numeri letti davvero, li confronta con i nostri e indica la scena del calo.

  results.py add <ep> <piattaforma> --hours 24 --source "dove l'ho letto" --views N [--avg-watch S] [--viewed-pct P]
             [--full-pct P] [--shares N] [--saves N] [--comments N] [--likes N] [--followers N] [--drop S]
             [--read-at 2027-01-12T19:00]   quando sono stati letti, se non adesso
  results.py scene <ep> <secondo>       quale scena c'è in quel momento e chi la può migliorare
  results.py report                     confronto tra i nostri video, con quanto ci si può fidare
"""
import argparse
import csv
import datetime as dt
import json
import statistics as st
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

R = Path(__file__).resolve().parents[4]
CSV = R / "ledger/results.csv"
NUM = ["views", "avg_watch", "viewed_pct", "full_pct", "shares", "saves", "comments", "likes", "followers", "drop"]
COLS = ["read_at", "episode", "platform", "hours", *NUM, "source"]
AGES = (24, 72, 168)


class Stop(Exception):
    pass


def rows():
    if not CSV.is_file():
        return []
    with CSV.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def scenes(ep):
    p = R / "episodes" / ep / "scenes.json"
    if not p.is_file():
        raise Stop(f"l'episodio '{ep}' non esiste")
    return json.loads(p.read_text("utf8"))


def length(ep):
    return (scenes(ep).get("closing") or {}).get("end")


def add(a):
    pub = R / "episodes" / a.ep / "final/published.json"
    x = json.loads(pub.read_text("utf8")).get(a.platform) if pub.is_file() else None
    if not x or x["state"] not in ("pubblicato", "programmato"):
        raise Stop(f"'{a.ep}' non risulta uscito su {a.platform}: controlla a quale post appartengono questi numeri")
    if a.hours not in AGES:
        raise Stop("--hours: 24, 72 o 168. I video si confrontano solo alla stessa età")
    t = dt.datetime.fromisoformat(x["at"])
    now = dt.datetime.now(dt.timezone.utc)
    try:
        read = dt.datetime.fromisoformat(a.read_at) if a.read_at else now
    except ValueError:
        raise Stop("--read-at: scrivi quando sono stati letti i numeri così: 2027-01-12T19:00+01:00")
    read = read if read.tzinfo else read.replace(tzinfo=ZoneInfo("Europe/Rome"))
    gone = (read - (t if t.tzinfo else t.replace(tzinfo=ZoneInfo("Europe/Rome")))).total_seconds() / 3600
    if read > now or not a.hours * 0.9 <= gone <= a.hours * 1.25:
        raise Stop(f"alla lettura sono passate {gone:.0f} ore dall'uscita, non {a.hours}. Se i numeri sono di un altro momento, indica --read-at; "
                   "se l'età non torna, questa lettura manca")
    if not a.source or a.views is None:
        raise Stop("servono --views e --source (per esempio: 'Metricool, TikTok posts' o 'schermata di Francesco')")
    end = length(a.ep)
    for n in ("avg_watch", "drop"):
        v = getattr(a, n)
        if v is not None and end and v > end * (1.5 if n == "avg_watch" else 1):
            raise Stop(f"{n}={v} non è possibile: il video dura {end} secondi")
    if any((getattr(a, n) or 0) < 0 for n in NUM) or any((getattr(a, n) or 0) > 100 for n in ("viewed_pct", "full_pct")):
        raise Stop("un numero è fuori scala")
    if any((r["episode"], r["platform"], r["hours"]) == (a.ep, a.platform, str(a.hours)) for r in rows()):
        raise Stop("questa lettura c'è già in ledger/results.csv")
    fresh = not CSV.is_file()
    CSV.parent.mkdir(exist_ok=True)
    with CSV.open("a", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, COLS)
        if fresh:
            w.writeheader()
        w.writerow({"read_at": read.isoformat(timespec="minutes"), "episode": a.ep, "platform": a.platform,
                    "hours": a.hours, "source": a.source, **{n: "" if getattr(a, n) is None else getattr(a, n) for n in NUM}})
    empty = [n for n in NUM if getattr(a, n) is None]
    return "registrato" + (f". Dati mancanti, da dichiarare e non stimare: {', '.join(empty)}" if empty else "")


def scene(ep, sec):
    s = scenes(ep)
    if not length(ep):
        raise Stop("l'episodio non ha ancora i tempi")
    units = [("apertura", s["hook"], s["hook"].get("line")), *[(x["id"], x, x["narration"]) for x in s["scenes"]], ("chiusura", s["closing"], s["closing"]["line"])]
    for i, (n, x, t) in enumerate(units):
        if x["start"] <= sec < x["end"] or (n == "chiusura" and sec == x["end"]):
            print(f"  {n}  {x['start']}-{x['end']} s  \"{t}\"")
            if i:
                print(f"  prima: {units[i-1][0]}  \"{units[i-1][2]}\"")
            print("  Chi: frase o ritmo → script-writer; passaggio debole o prevedibile → story-writer; immagine ferma o poco chiara → editor")
            return f"secondo {sec} di {length(ep)}"
    raise Stop(f"il secondo {sec} è fuori dal video")


def val(r, n):
    return float(r[n]) if r.get(n) else None


def pct_watched(r):
    a, e = val(r, "avg_watch"), length(r["episode"])
    return round(100 * a / e, 1) if a is not None and e else None


def per_1000(r, n):
    a, v = val(r, n), val(r, "views")
    return round(1000 * a / v, 1) if a is not None and v else None


def report():
    data = rows()
    if not data:
        raise Stop("ledger/results.csv è vuoto: nessun dato, nessun consiglio")
    M = [("Visualizzazioni", lambda r: val(r, "views")), ("Restano dopo l'inizio %", lambda r: val(r, "viewed_pct")), ("Video visto in media %", pct_watched),
         ("Condivisioni ogni 1000", lambda r: per_1000(r, "shares")), ("Salvataggi ogni 1000", lambda r: per_1000(r, "saves")), ("Calo al secondo", lambda r: val(r, "drop"))]
    for k in sorted({r["platform"] for r in data}):
        for h in AGES:
            g = [r for r in data if r["platform"] == k and r["hours"] == str(h)]
            if not g:
                continue
            n = len(g)
            trust = "SOLO OSSERVAZIONE: meno di 3 video" if n < 3 else "INDIZIO: da 3 a 7 video" if n < 8 else "TENDENZA: almeno 8 video"
            print(f"\n### {k}, dopo {h} ore. {trust}\n\n| Video | " + " | ".join(m for m, _ in M) + " |\n|" + "---|" * (len(M) + 1))
            for r in g:
                print(f"| {r['episode']} | " + " | ".join("manca" if f(r) is None else f"{f(r):g}" for _, f in M) + " |")
            if n >= 3:
                mid = [[f(r) for r in g if f(r) is not None] for _, f in M]
                print("| *Valore centrale* | " + " | ".join(f"{st.median(v):g}" if len(v) >= 3 else "-" for v in mid) + " |")
    print()
    return "copia le tabelle in ledger/results.md e aggiungi una sola modifica consigliata (sotto i 3 video: solo una cosa da guardare), con il livello di fiducia scritto sopra"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["add", "scene", "report"])
    ap.add_argument("ep", nargs="?")
    ap.add_argument("platform", nargs="?", help="per scene: il secondo")
    ap.add_argument("--hours", type=int)
    ap.add_argument("--source")
    ap.add_argument("--read-at")
    for n in NUM:
        ap.add_argument("--" + n.replace("_", "-"), type=float)
    a = ap.parse_args()
    try:
        msg = report() if a.cmd == "report" else add(a) if a.cmd == "add" else scene(a.ep, float(a.platform))
    except (Stop, ValueError, TypeError) as e:
        print(f"FERMO: {e}")
        return 1
    print(f"OK: {msg}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
