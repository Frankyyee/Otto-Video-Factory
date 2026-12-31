#!/usr/bin/env python3
"""Collegamento a ElevenLabs: voce finale con i tempi delle parole.

  elevenlabs.py check                 prova chiave, voce e crediti rimasti. Non spende nulla
Lo usa build_audio.py quando l'episodio è in modalità final. Ogni riga passa da spend.py prima e dopo.
La chiave non va mai in chat: sta in .env (computer) o nei Network secrets dell'ambiente (cloud, header xi-api-key).
"""
import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from voicelib import o
import spend

API = "https://api.elevenlabs.io/v1"
HELP = "Istruzioni: .claude/skills/otto-voice/references/voce-final.md"


def key():
    if os.environ.get("ELEVENLABS_API_KEY"):
        return os.environ["ELEVENLABS_API_KEY"].strip()
    p = o.root() / ".env"
    for line in p.read_text("utf8").splitlines() if p.is_file() else []:
        if line.strip().startswith("ELEVENLABS_API_KEY="):
            return line.split("=", 1)[1].strip().strip("\"'")
    return ""


class Unknown(o.OttoError):
    """Non si sa se la richiesta è arrivata: potrebbe essere stata pagata."""


def call(path, body=None, timeout=120):
    head = {"Content-Type": "application/json", "Accept": "application/json"}
    if key():
        head["xi-api-key"] = key()  # senza chiave si prova lo stesso: nel cloud può aggiungerla l'ambiente
    req = urllib.request.Request(API + path, headers=head, data=json.dumps(body).encode() if body else None)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        text = e.read().decode("utf8", "replace")[:400]
        if e.code in (401, 403):
            raise o.OttoError(f"ElevenLabs ha rifiutato l'accesso ({e.code}): chiave mancante, sbagliata o senza permessi, oppure sito bloccato dalla rete. {HELP}\n{text}")
        if e.code >= 500:
            raise Unknown(f"ElevenLabs ha un problema ({e.code}): {text}")
        raise o.OttoError(f"ElevenLabs ha rifiutato la richiesta ({e.code}): {text}")
    except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
        if "403" in str(e) or "resolve" in str(e) or "not known" in str(e):
            raise o.OttoError(f"La rete non lascia raggiungere api.elevenlabs.io: aggiungilo ai siti permessi dell'ambiente. {HELP}")
        raise Unknown(f"Nessuna risposta da ElevenLabs: {e}")


def to_words(al):
    """Dai tempi di ogni lettera ai tempi di ogni parola."""
    out, cur = [], None
    for ch, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            cur = None
        elif cur is None:
            cur = {"text": ch, "start": a, "end": b}
            out.append(cur)
        else:
            cur["text"] += ch
            cur["end"] = b
    return out


def speak(ep, text, voice, wav, before=None, after=None):
    """Una riga di voce: scrive il wav e ritorna le parole con i tempi. Spende un credito per carattere circa."""
    cost = len(text)
    spend.guard(ep, "elevenlabs", voice["model"], cost)
    body = {"text": text, "model_id": voice["model"], "voice_settings": voice.get("settings") or {"stability": 0.55, "similarity_boost": 0.8}}
    if before:
        body["previous_text"] = before
    if after:
        body["next_text"] = after
    try:
        r = call(f"/text-to-speech/{voice['voice']}/with-timestamps?output_format=mp3_44100_128", body)
    except Unknown as e:
        spend.record(ep, "elevenlabs", voice["model"], cost, "failed")
        raise o.OttoError(f"{e}\nNon la ripeto da solo: potrebbe essere già stata pagata. Controlla la cronologia su elevenlabs.io. "
                          "Se non risulta, cambia 'failed' in 'not_charged' nell'ultima riga di ledger/credits.csv.")
    spend.record(ep, "elevenlabs", voice["model"], cost, "ok")
    al = r.get("alignment") or r.get("normalized_alignment")
    if not al or not al.get("characters"):
        raise o.OttoError("ElevenLabs ha creato l'audio senza i tempi delle parole: scegli in config.json un modello che li restituisce, per esempio eleven_multilingual_v2.")
    wav.parent.mkdir(parents=True, exist_ok=True)
    mp3 = wav.with_suffix(".mp3")
    mp3.write_bytes(base64.b64decode(r["audio_base64"]))
    o.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-ac", "1", "-ar", "44100", wav])
    mp3.unlink()
    return to_words(al)


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check"])
    ap.parse_args()
    v = o.config()["voice"]["final"]
    if not v["voice"]:
        print("Manca ancora la voce: scegli voice.final.voice in config.json.")
    else:
        d = call(f"/voices/{v['voice']}")
        print(f"OK voce: {d.get('name')} ({v['voice']}), modello {v['model']}")
    s = call("/user/subscription")
    print(f"OK collegamento a ElevenLabs: {s['character_limit'] - s['character_count']:,} crediti rimasti su {s['character_limit']:,}")


if __name__ == "__main__":
    o.main(run)
