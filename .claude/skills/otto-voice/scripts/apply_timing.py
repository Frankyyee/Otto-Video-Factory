#!/usr/bin/env python3
"""Scrive in scenes.json inizio, fine, parole e file audio di ogni scena, presi dalla voce vera."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from voicelib import align, o, plan


def run():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("episode")
    a = ap.parse_args()
    cfg, sc = o.config(), o.load_scenes(a.episode)
    d = o.episode_dir(a.episode) / "audio"
    if not (d / "audio_meta.json").is_file():
        raise o.OttoError("Manca audio_meta.json: esegui prima build_audio.py.")
    meta = json.loads((d / "audio_meta.json").read_text())
    ids = [u for u, _, _ in o.units(sc)]
    if list(meta["voices"]) != ids or "gap" not in meta:
        raise o.OttoError("L'audio non corrisponde alle scene attuali: riesegui build_audio.py.")
    rows, total = plan(sc, {u: v["voiced"] for u, v in meta["voices"].items()}, cfg, meta["gap"])
    F = cfg["video"]["fps"]
    snap = lambda t: round(round(t * F) / F, 4)  # tagli esattamente su un fotogramma
    heard = n = 0
    for row, (uid, u, text) in zip(rows, o.units(sc)):
        v = meta["voices"][uid]
        words, good = align(text, v["words"])
        heard, n = heard + good, n + len(words)
        shift, lo, hi = row["voice"] - v["voiced"][0], v["voiced"][0], v["voiced"][1]
        words[0]["start"] = max(lo, min(words[0]["start"], lo + 0.12)) if words[0]["start"] > lo + 0.12 else max(lo, words[0]["start"])
        u["start"], u["end"] = snap(row["start"]), snap(row["end"])
        out, prev = [], u["start"]
        for w in words:
            s = min(max(w["start"] + shift, prev), u["end"] - 0.02)
            e = min(max(min(w["end"], hi) + shift, s + 0.02), u["end"])
            out.append({"text": w["text"], "start": round(s, 3), "end": round(e, 3)})
            prev = e
        u["words"], u["audio"] = out, o.rel(d / v["path"])
        v["offset"] = round(shift, 4)
    o.write_json(d / "audio_meta.json", meta)
    o.save_scenes(a.episode, sc, "voice")
    print(f"OK tempi: durata {sc['closing']['end']:.2f}s, parole riconosciute {heard}/{n} ({heard / n:.1%})")


if __name__ == "__main__":
    o.main(run)
