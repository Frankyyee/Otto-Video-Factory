#!/usr/bin/env python3
"""Strumenti del capo: stato vero, verifica del video, registro dei sì di Francesco. Non produce, non spende, non pubblica.

  capo.py stato [episodio]                 che cosa dicono davvero i file, le spese e gli avvisi
  capo.py pronto <episodio>                il video c'è, è quello giudicato e ha superato i controlli?
  capo.py chiedi <episodio> --domanda "…" --opzioni "A …" "B …" --consiglio "…"   segna una decisione in attesa
  capo.py risposta <episodio> <numero> --parole "…"                                chiude la decisione
  capo.py si <episodio> video --parole "…"
  capo.py si <episodio> spesa --servizio higgsfield --crediti 120 --per "…" --parole "…"
  capo.py si <episodio> pubblica --piattaforme tiktok instagram --parole "…"
  capo.py riapri <episodio> --parole "…"   Francesco vuole cambiare un video già approvato
  capo.py pubblicabile <episodio> <piattaforma>   lo usa il social-manager subito prima di ogni invio

In --parole va la frase esatta di Francesco, copiata dalla chat.
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / "otto-produce/scripts"))
import consenso as c
import ottolib as o
import produce as p
import spend

NAMES = {k: n.lower() for k, n, _ in p.board.COLS}
STUCK_MIN = 30


def today():
    return dt.date.today().isoformat()


def age_min(iso):
    try:
        return (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(iso)).total_seconds() / 60
    except (TypeError, ValueError):
        return 0


def alive(ep):
    """Vero se produce.py sta lavorando adesso su questo episodio, in questo computer."""
    lock = o.episode_dir(ep) / ".in-corso"
    pid = lock.read_text().strip() if lock.is_file() else ""
    return pid.isdigit() and p.running(int(pid))


def pending(ep):
    return [x for x in c.load(ep).get("decisions", []) if not x.get("words")]


def video_check(ep):
    """Elenco dei motivi per cui il video NON si può dire pronto. Vuoto = pronto."""
    d, bad = o.episode_dir(ep), []
    v = c.video(ep)
    if not v.is_file():
        return ["il file final/video.mp4 non c'è"], None
    try:
        import qc
        V, (vs, _, dur) = o.config()["video"], qc.probe(v)
        if not vs or (vs["width"], vs["height"]) != (V["width"], V["height"]):
            bad.append("il formato non è quello verticale previsto")
        if not V["min_seconds"] <= dur <= V["max_seconds"]:
            bad.append(f"dura {dur:.0f} secondi invece di {V['min_seconds']}-{V['max_seconds']}")
    except Exception as e:  # file rotto o ffprobe assente: in entrambi i casi non è verificato
        bad.append(f"il file non si riesce ad aprire ({str(e).strip()[:120]})")
        dur = None
    q, r = d / "qc.md", d / "review.json"
    if not q.is_file() or "Controlli automatici: superati" not in q.read_text("utf8"):
        bad.append("i controlli automatici non risultano superati (qc.md)")
    if not r.is_file():
        bad.append("il director non ha ancora dato i voti (review.json)")
    render = d / "composition/renders/video.mp4"
    if render.is_file() and o.file_hash([render]) != c.video_hash(ep):
        bad.append("esiste un montaggio più nuovo di quello consegnato")
    return bad, dur


def votes(ep):
    r = o.episode_dir(ep) / "review.json"
    if not r.is_file():
        return "", []
    R = json.loads(r.read_text("utf8"))
    return ", ".join(f"{k} {v['voto']}/5" for k, v in R["voti"].items()), R.get("da_correggere", [])


def facts(ep):
    """Una riga di stato e gli avvisi di un episodio, ricavati dai file e non dai racconti."""
    st, warn = p.load(ep), []
    S = st["steps"]
    good = [NAMES[k] for k in p.STEPS if S.get(k, {}).get("state") == "fatto" and not p.lost(ep, k)]
    gone = [NAMES[k] for k in p.STEPS if S.get(k, {}).get("state") == "fatto" and p.lost(ep, k)]
    now = next(((k, S[k]) for k in p.STEPS if S.get(k, {}).get("state") != "fatto" and not (k == "story" and p.legacy(ep))), None)
    if c.published(ep):
        line = "PUBBLICATO su " + ", ".join(x["platform"] for x in c.published(ep))
    elif now is None:
        bad, _ = video_check(ep)
        line = "VIDEO APPROVATO da Francesco" if not bad and c.video_ok(ep) else "VIDEO PRONTO, aspetta il giudizio di Francesco" if not bad else "VIDEO NON DISPONIBILE: " + "; ".join(bad)
    else:
        k, x = now
        if x["state"] == "in corso":
            m = age_min(x.get("started"))
            line = f"IN CORSO: {NAMES[k]}, da {m:.0f} minuti"
            if m > STUCK_MIN or not alive(ep):
                line = f"INTERROTTO: {NAMES[k]}, iniziato {m:.0f} minuti fa e mai finito"
                warn.append(f"{ep}: il lavoro si è interrotto a metà. Si riprende affidandolo di nuovo al director")
        elif x["state"] == "fallito":
            line = f"BLOCCATO: {NAMES[k]}, tentativo {x['tries']} di {p.MAX_TRIES}. {x.get('error', '')[:300]}"
        elif x.get("waiting"):
            line = f"TOCCA A {x['waiting'][:300]}"
        else:
            line = f"DA FARE: {NAMES[k]}"
    if gone:
        warn.append(f"{ep}: segnati come fatti ma i file non ci sono: {', '.join(gone)}. Vanno rifatti")
    for name, label in (("story", "storia"), ("script", "copione")):
        g = p.direction(ep).get(name, {})
        if g.get("rounds", 0) >= 1 and g.get("verdict") == "da rifare":
            warn.append(f"{ep}: {label} rimandato {g['rounds']} volte. Alla seconda decide Francesco")
    for x in pending(ep):
        d = (dt.date.today() - dt.date.fromisoformat(x["opened"])).days
        if d >= 2:
            warn.append(f"{ep}: la decisione {x['id']} aspetta Francesco da {d} giorni")
    return line, good, warn


def credits():
    S = o.config()["spend"]
    _, month = spend.used()
    cap = sum(S["monthly_credits"].values())
    warn = []
    if cap and month >= cap:
        warn.append(f"crediti del mese finiti: {month:.0f} su {cap}")
    elif cap and month >= 0.8 * cap:
        warn.append(f"crediti del mese quasi finiti: {month:.0f} su {cap}, ne restano {cap - month:.0f}")
    return f"{month:.0f} crediti registrati questo mese su {cap}. Spese {'accese' if S['final_enabled'] else 'spente'}, limite di oggi {S['daily_credit_limit']}", warn


def status(ep=None):
    eps = [ep] if ep else sorted(x.name for x in (o.root() / "episodes").glob("*/"))
    warn = []
    for e in eps:
        o.episode_dir(e)
        try:
            line, good, w = facts(e)
        except (o.OttoError, KeyError, ValueError) as err:
            line, good, w = f"ILLEGGIBILE: {err}", [], [f"{e}: file di stato da sistemare"]
        old = " (struttura vecchia, prova)" if p.legacy(e) else ""
        print(f"{e}{old}\n  {line}\n  Fatto davvero: {', '.join(good) or 'ancora nulla'}")
        for x in pending(e):
            print(f"  DECISIONE {x['id']} in attesa: {x['question']} | {' / '.join(x['options'])} | consiglio: {x['advice']}")
        warn += w
    text, w = credits()
    print(f"Spesa\n  {text}")
    if not ep:
        m = re.search(r"(?ms)^## Da decidere\n(.*?)(?=^## |\Z)", (o.root() / "docs/STATO.md").read_text("utf8"))
        print("Decisioni generali aperte (docs/STATO.md)\n  " + ((m[1].strip().replace("\n", "\n  ")) if m else "nessuna"))
    print("Avvisi\n" + ("\n".join(f"  - {x}" for x in w + warn) or "  nessuno"))


def words(a):
    if not a.parole or not a.parole.strip():
        raise o.OttoError("Manca --parole: serve la frase esatta di Francesco. Senza le sue parole non c'è un sì.")
    return a.parole.strip()


def yes(a):
    ep, A, w = a.episode, c.load(a.episode), words(a)
    base = {"words": w, "date": today()}
    if a.what == "video":
        bad, _ = video_check(ep)
        if bad:
            raise o.OttoError("Il video non si può approvare: " + "; ".join(bad))
        A["video"] = {**base, "hash": c.video_hash(ep)}
    elif a.what == "spesa":
        if not a.servizio or not a.crediti or a.crediti <= 0 or not a.per:
            raise o.OttoError("Per una spesa servono --servizio, --crediti (maggiore di 0) e --per: un sì senza importo non vale.")
        A.setdefault("spend", []).append({"service": a.servizio.lower(), "credits": a.crediti, "for": a.per, **base})
    elif a.what == "pubblica":
        if not a.piattaforme:
            raise o.OttoError("Per pubblicare serve --piattaforme: il sì vale solo per quelle che Francesco ha nominato.")
        if not c.video_ok(ep):
            raise o.OttoError("Prima Francesco deve vedere e approvare il video: capo.py si <episodio> video.")
        if not c.publish_hash(ep):
            raise o.OttoError("Manca final/social.md: Francesco deve vedere i testi prima di dire sì. Li prepara il social-manager.")
        A["publish"] = {"platforms": [x.lower() for x in a.piattaforme], **base, "hash": c.publish_hash(ep)}
    c.save(ep, A)
    print(f"OK registrato: {a.what} per '{ep}'")
    if a.what == "spesa":
        S = o.config()["spend"]
        day, month = spend.used()
        miss = [] if S["final_enabled"] else ["le spese sono spente (spend.final_enabled in config.json)"]
        if day + a.crediti > S["daily_credit_limit"]:
            miss.append(f"il limite di oggi è {S['daily_credit_limit']} crediti")
        if month + a.crediti > sum(S["monthly_credits"].values()):
            miss.append(f"si supera il limite del mese, {sum(S['monthly_credits'].values())}")
        if miss:
            print("ANCORA BLOCCATO: " + "; ".join(miss) + ". Per cambiare un limite serve un sì di Francesco che lo nomini.")


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("stato").add_argument("episode", nargs="?")
    sub.add_parser("pronto").add_argument("episode")
    q = sub.add_parser("chiedi"); q.add_argument("episode")
    q.add_argument("--domanda", required=True); q.add_argument("--opzioni", nargs="+", required=True); q.add_argument("--consiglio", required=True)
    q = sub.add_parser("risposta"); q.add_argument("episode"); q.add_argument("id", type=int); q.add_argument("--parole")
    q = sub.add_parser("si"); q.add_argument("episode"); q.add_argument("what", choices=["video", "spesa", "pubblica"])
    q.add_argument("--parole"); q.add_argument("--servizio"); q.add_argument("--crediti", type=float); q.add_argument("--per"); q.add_argument("--piattaforme", nargs="+")
    q = sub.add_parser("riapri"); q.add_argument("episode"); q.add_argument("--parole")
    q = sub.add_parser("pubblicabile"); q.add_argument("episode"); q.add_argument("platform")
    a = ap.parse_args()
    if a.cmd == "stato":
        return status(a.episode)
    if a.cmd == "pronto":
        bad, dur = video_check(a.episode)
        if bad:
            print("NON PRONTO: " + "; ".join(bad))
            return 1
        v, weak = votes(a.episode)
        print(f"PRONTO: {o.rel(c.video(a.episode))}, {dur:.0f} secondi\nVoti: {v}\nPunti deboli: {'; '.join(weak) or 'nessuno segnalato'}")
        return 0
    if a.cmd == "chiedi":
        A = c.load(a.episode)
        D = A.setdefault("decisions", [])
        same = next((x for x in D if x["question"] == a.domanda and not x.get("words")), None)
        if not same:
            D.append(same := {"id": len(D) + 1, "question": a.domanda, "options": a.opzioni, "advice": a.consiglio, "opened": today()})
            c.save(a.episode, A)
        print(f"OK decisione {same['id']} in attesa di Francesco")
    elif a.cmd == "risposta":
        A = c.load(a.episode)
        x = next((x for x in A.get("decisions", []) if x["id"] == a.id), None)
        if not x:
            raise o.OttoError(f"La decisione {a.id} di '{a.episode}' non esiste.")
        x.update(words=words(a), date=today())
        c.save(a.episode, A)
        print(f"OK decisione {a.id} chiusa")
    elif a.cmd == "si":
        yes(a)
    elif a.cmd == "riapri":
        A, w = c.load(a.episode), words(a)
        old = {k: A.pop(k) for k in ("video", "publish") if k in A}
        A.setdefault("reopened", []).append({"words": w, "date": today(), "before": old})
        c.save(a.episode, A)
        print("OK riaperto: i sì a video e pubblicazione non valgono più")
    elif a.cmd == "pubblicabile":
        c.check_publish(a.episode, a.platform)
        print(f"OK: '{a.episode}' si può pubblicare su {a.platform}")


if __name__ == "__main__":
    o.main(run)
