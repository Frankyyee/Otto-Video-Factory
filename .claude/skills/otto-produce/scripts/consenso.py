"""I sì di Francesco: episodes/<id>/approvals.json. Li registra solo il capo, con capo.py e, per pubblicare, social.py approve. Qui si leggono e si controllano.

{"decisions": [{"id", "question", "options", "advice", "opened", "words", "date"}],
 "video":   {"words", "date", "hash"},
 "spend":   [{"service", "credits", "for", "words", "date"}],
 "weak":    {"words", "date", "hash"},              voti bassi accettati da Francesco
 "publish": {"platforms", "words", "date", "code"}}  lo scrive social.py approve, con il codice dell'anteprima

Un sì vale per ciò che Francesco ha visto: se il video o i testi cambiano, l'impronta cambia e il sì decade.
"""
import csv
import hashlib
import json

import ottolib as o


def path(ep):
    return o.episode_dir(ep) / "approvals.json"


def load(ep):
    p = path(ep)
    if not p.is_file():
        return {}
    try:
        return json.loads(p.read_text("utf8"))
    except json.JSONDecodeError as e:
        raise o.OttoError(f"{o.rel(p)} è illeggibile (riga {e.lineno}): nessun sì è valido finché il capo non lo sistema.")


def save(ep, A):
    o.write_json(path(ep), A)


def video(ep):
    return o.episode_dir(ep) / "final/video.mp4"


def video_hash(ep):
    """Stessa impronta che usa social.py: i due controlli parlano dello stesso file."""
    return hashlib.sha256(video(ep).read_bytes()).hexdigest()[:16] if video(ep).is_file() else None


def review_hash(ep):
    p = o.episode_dir(ep) / "review.json"
    return o.file_hash([p]) if p.is_file() else None


def weak_ok(ep):
    """Vero se Francesco ha accettato proprio questi voti: un nuovo giudizio richiede un nuovo sì."""
    w = load(ep).get("weak", {})
    return bool(str(w.get("words") or "").strip()) and w.get("hash") == review_hash(ep)


def video_ok(ep):
    h = video_hash(ep)
    return bool(h) and load(ep).get("video", {}).get("hash") == h


def published(ep):
    """Registro degli invii di social.py: {piattaforma: {"state", "at", …}}."""
    p = o.episode_dir(ep) / "final/published.json"
    if not p.is_file():
        return {}
    try:
        return json.loads(p.read_text("utf8"))
    except json.JSONDecodeError:
        raise o.OttoError(f"{o.rel(p)} è illeggibile: non si pubblica finché non si sa che cosa è già uscito.")


def spend_left(ep, service):
    """Crediti approvati e crediti ancora coperti dal sì, per questo episodio e servizio. Senza le parole di Francesco non vale."""
    yes = sum(float(x["credits"]) for x in load(ep).get("spend", [])
              if x["service"].lower() == service.lower() and str(x.get("words") or "").strip() and x.get("date"))
    p = o.root() / "ledger/credits.csv"
    if not p.is_file():
        raise o.OttoError("Manca ledger/credits.csv: senza registro non si spende.")
    with p.open(newline="") as f:
        used = sum(float(r["credits"] or 0) for r in csv.DictReader(f)
                   if r["episode"] == ep and r["service"].lower() == service.lower() and r["outcome"] != "not_charged")
    return yes, yes - used
