#!/usr/bin/env python3
"""Controlla che il film sia vivo, legato alla voce e ripetibile. Misura, non giudica la bellezza.

  check_film.py bed-2050             tutto, sul video finito (circa un minuto)
  check_film.py bed-2050 --source    solo prima del render: appigli alle parole e ripetibilità
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film as f
from compose import o
import numpy as np


def anchors(ep, sc):
    """Ogni scena deve avere azioni agganciate alle sue parole, non a secondi scritti a mano."""
    src = (o.episode_dir(ep) / "film/film.js").read_text("utf8")
    bad = []
    for uid, u, _ in o.units(sc):
        n = len(set(re.findall(rf'at\("{uid}", "([^"]+)"', src)))
        if n < 2:
            bad.append(f"{uid}: {n} azioni legate alle parole, ne servono almeno 2")
    return bad


def repeatable(ep):
    """Lo stesso istante, raggiunto da due strade diverse, deve dare la stessa immagine."""
    from PIL import Image
    comp, sc, total = f.build(ep)
    T = [round(total * k, 3) for k in (0.03, 0.2, 0.42, 0.61, 0.8, 0.97)]
    out = comp / "frames/ripeti"
    A = [np.asarray(Image.open(p).convert("RGB"), np.int16) for p in f.frames(comp, T, out, 0.25)]
    B = [np.asarray(Image.open(p).convert("RGB"), np.int16) for p in f.frames(comp, T[::-1], out, 0.25)][::-1]
    return [f"a {t:.1f}s l'immagine cambia secondo l'ordine: nel film c'è uno stato che si accumula" for t, a, b in zip(T, A, B) if np.abs(a - b).mean() > 0.4]


def alive(video, sc, fps=30):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", "scale=108:192", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    if r.returncode:
        raise o.OttoError(f"Non riesco a leggere {o.rel(video)}")
    X = np.frombuffer(r.stdout, np.uint8).reshape(-1, 192, 108, 3)
    E = np.array([np.abs(X[i + 1].astype(np.int16) - X[i])[:128].mean() for i in range(len(X) - 1)])  # sopra i sottotitoli: le scritte non contano
    bad = []
    k = int(1.5 * fps)
    calm = np.convolve(E, np.ones(k) / k, "valid")
    still = [(s["start"], s["end"]) for s in sc["scenes"] if s.get("hold")]  # pause volute dal copione: "hold": true
    meant = lambda i: any(min(b, i / fps + 1.5) - max(a, i / fps) > 0.5 for a, b in still)
    slow = [i for i in range(0, len(calm), fps // 2) if calm[i] < 0.12 and not meant(i)]
    if slow:
        bad.append("quasi fermo per 1,5 s vicino a " + ", ".join(f"{i / fps:.1f}s" for i in slow[:6]))
    if E[: int(0.3 * fps)].mean() < 0.1:
        bad.append("i primi 0,3 secondi sono fermi")
    corner = np.stack([X[:, :4, :4], X[:, :4, -4:], X[:, -4:, :4], X[:, -4:, -4:]], 1).mean((2, 3, 4))
    dark = np.where((corner < 4).any(1))[0]
    if len(dark):
        bad.append(f"angolo nero vicino a {dark[0] / fps:.1f}s: la camera esce dal fondale")
    weak, table = [], {}
    for s in sc["scenes"]:
        t = next((w["start"] for w in s["words"] if o.norm(w["text"]) == o.norm(s.get("key_word") or "")), None)
        if t is None:
            continue
        i, a, b = int(t * fps), int(s["start"] * fps), int(s["end"] * fps)
        q = E[max(0, i - 12): i + 14].max() / (np.median(E[a:b]) + 0.05)
        table[s["id"]] = round(float(q), 1)
        if q < 1.1 and not s.get("hold"):
            weak.append(s["id"])
    if weak:
        bad.append(f"sulla parola chiave non succede nulla di visibile in: {', '.join(weak)}")
    moving = float((E > 0.25).mean())
    if moving < 0.5:
        bad.append(f"solo il {moving:.0%} del video è in movimento evidente: sembra una presentazione")
    return bad, {"in_movimento": f"{moving:.0%}", "accento_sulla_parola": table}


def check(ep, video, source=False):
    sc = o.load_scenes(ep)
    bad = anchors(ep, sc) + repeatable(ep)
    m = {"scene_legate_alla_voce": len(list(o.units(sc)))}
    if not source:
        b, x = alive(video, sc)
        bad += b
        m.update(x)
    return bad, m


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    ap.add_argument("--source", action="store_true")
    ap.add_argument("--video")
    a = ap.parse_args()
    video = Path(a.video) if a.video else o.episode_dir(a.episode) / "composition/renders/video.mp4"
    if not a.source and not video.is_file():
        raise o.OttoError(f"Manca {o.rel(video)}: esegui film.py render {a.episode}")
    bad, m = check(a.episode, video, a.source)
    print(json.dumps(m, ensure_ascii=False))
    for b in bad:
        print(f"  - {b}", file=sys.stderr)
    print("OK film" if not bad else "DA SISTEMARE")
    return bool(bad)


if __name__ == "__main__":
    o.main(run)
