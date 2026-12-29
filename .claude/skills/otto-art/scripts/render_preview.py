#!/usr/bin/env python3
"""Trasforma i disegni in PNG dentro il loro modello: a grandezza piena e a 200 pixel, nei momenti che contano.

  render_preview.py bed              tutte le scene
  render_preview.py bed s03 s04      solo alcune
Crea assets/preview/: un PNG intero per scena (momento chiave), sheet.png (inizio, azione, fine) e small.png (200 px).
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / "otto-animate/scripts"))
import compose as c
from compose import o


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    ap.add_argument("scenes", nargs="*")
    a = ap.parse_args()
    sc, d = o.load_scenes(a.episode), o.episode_dir(a.episode)
    cards = c.plan(a.episode, sc)
    pick = [x for x in cards if not a.scenes or x["id"] in a.scenes]
    if a.scenes and len(pick) != len(set(a.scenes)):
        raise o.OttoError(f"Scene disponibili: {', '.join(x['id'] for x in cards)}")
    V, t0 = c.variants(), cards[0]["start"]
    comp = c.excerpt(a.episode, d / "assets/preview/project", [(x["id"], x["start"], x["total"], c.scene_html(a.episode, x, V["altar"])) for x in cards],
                     t0, round(sc["closing"]["end"] - t0, 4))
    times, labels, keys = [], [], []
    for x in pick:
        n, k = x["len"], x["key"]
        for t, lab in ((min(0.38, k * 0.7), "inizio"), (min(k + 0.3, n - 0.05), "azione"), (n - 0.05, "fine")):
            times.append(x["start"] - t0 + t); labels.append(f"{x['id']} {lab}")
        keys.append(len(times) - 2)
    files = c.shots(comp, times, d / "assets/preview/frames")
    from PIL import Image
    small = []
    for x, k in zip(pick, keys):
        dst = d / "assets/preview" / f"{x['id']}.png"
        Image.open(files[k]).save(dst)
        small.append(dst)
    c.sheet(files, labels, d / "assets/preview/sheet.png", width=216, cols=9)
    c.sheet(small, [x["id"] for x in pick], d / "assets/preview/small.png", width=112, cols=8)  # 200 px di altezza
    print(f"OK anteprime: {len(pick)} scene. Guarda {o.rel(d / 'assets/preview/sheet.png')} e {o.rel(d / 'assets/preview/small.png')}")


if __name__ == "__main__":
    o.main(run)
