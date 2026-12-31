"""I sì di Francesco: episodes/<id>/approvals.json. Li scrive solo il capo, con capo.py. Qui si leggono e si controllano.

{"decisions": [{"id", "question", "options", "advice", "opened", "words", "date"}],
 "video":   {"words", "date", "hash"},
 "spend":   [{"service", "credits", "for", "words", "date"}],
 "publish": {"platforms", "words", "date", "hash"}}

Un sì vale per ciò che Francesco ha visto: se il video o i testi cambiano, l'impronta cambia e il sì decade.
"""
import csv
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
    return o.file_hash([video(ep)]) if video(ep).is_file() else None


def publish_hash(ep):
    social = o.episode_dir(ep) / "final/social.md"
    return o.file_hash([video(ep), social]) if video(ep).is_file() and social.is_file() else None


def video_ok(ep):
    h = video_hash(ep)
    return bool(h) and load(ep).get("video", {}).get("hash") == h


def published(ep):
    p = o.episode_dir(ep) / "final/published.json"
    if not p.is_file():
        return []
    try:
        return json.loads(p.read_text("utf8"))
    except json.JSONDecodeError:
        raise o.OttoError(f"{o.rel(p)} è illeggibile: non si pubblica finché non si sa che cosa è già uscito.")


def check_publish(ep, platform):
    """Si ferma se manca il sì per quella piattaforma, se qualcosa è cambiato dopo o se è già uscito."""
    A = load(ep)
    if not video_ok(ep):
        raise o.OttoError(f"Pubblicazione bloccata: Francesco non ha approvato questo video di '{ep}'.")
    P = A.get("publish", {})
    if platform.lower() not in P.get("platforms", []):
        raise o.OttoError(f"Pubblicazione bloccata: manca il sì di Francesco per {platform}.")
    if P.get("hash") != publish_hash(ep):
        raise o.OttoError("Pubblicazione bloccata: video o testi sono cambiati dopo il sì. Va chiesto di nuovo.")
    if any(x["platform"].lower() == platform.lower() for x in published(ep)):
        raise o.OttoError(f"'{ep}' risulta già pubblicato su {platform}: niente doppioni.")


def spend_left(ep, service):
    """Crediti ancora coperti dal sì per questo episodio e servizio."""
    yes = sum(float(x["credits"]) for x in load(ep).get("spend", []) if x["service"].lower() == service.lower())
    p = o.root() / "ledger/credits.csv"
    with p.open(newline="") as f:
        used = sum(float(r["credits"] or 0) for r in csv.DictReader(f) if r["episode"] == ep and r["service"].lower() == service.lower())
    return yes, yes - used
