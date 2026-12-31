#!/usr/bin/env python3
"""Controlla l'apertura su fotogrammi veri: durata, frase completa, movimento entro 0,3 s, aggancio con la prima scena."""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / "otto-animate/scripts"))
import compose as c
from compose import o
import numpy as np
from PIL import Image


def diff(a, b):
    x, y = (np.asarray(Image.open(f).convert("RGB").resize((270, 480)), np.float32) for f in (a, b))
    return float(np.abs(x - y).mean())


def check(ep, sheet=True):
    sc, d = o.load_scenes(ep), o.episode_dir(ep)
    if not (d / "hook/hook.html").is_file():
        raise o.OttoError(f"Manca l'apertura: esegui build_hook.py {ep}")
    info, first, F = json.loads((d / "hook/hook.json").read_text()), c.plan(ep, sc)[0], o.config()["video"]["fps"]
    H, bad = sc["hook"]["end"], []
    if abs(H - 5.0) > 0.1:
        bad.append(f"dura {H:.2f}s, deve durare 5,0 ±0,1: riesegui otto-voice")
    said = " ".join(w["text"] for w in sc["hook"]["words"])
    if said != " ".join(sc["hook"]["line"].split()) or sc["hook"]["words"][-1]["end"] > H:
        bad.append("la frase di apertura non è completa entro i 5 secondi: accorciala con otto-director e rifai la voce")
    comp = c.excerpt(ep, d / "hook/preview", [("hook", 0, H, (d / "hook/hook.html").read_text("utf8")), (first["id"], H, first["total"], c.scene_html(ep, first))], 0, H + first["total"])
    E = info["enter"]
    times = [0, 0.3, 1.5, 2.9, E["key"] + 0.5, E["go"] + 0.35, E["go"] + 0.6, E["iris"] + 0.35, H - 1 / F, H]
    files = c.shots(comp, times, d / "hook/preview/frames")
    move, seam, key = diff(files[0], files[1]), diff(files[-2], files[-1]), diff(files[3], files[4])
    if move < 0.25:
        bad.append(f"movimento quasi invisibile nei primi 0,3 s ({move:.2f}, minimo 0,25): controlla data-act nell'oggetto del 2150 e la camera della variante")
    if seam > 1.0:
        bad.append(f"salto nell'aggancio con {first['id']} ({seam:.2f}, massimo 1,0): riesegui build_hook.py dopo aver modificato la scena")
    if key < 0.3:
        bad.append(f"la chiave non si accende in modo visibile ({key:.2f}, minimo 0,3)")
    if sheet:
        c.sheet(files, [f"{t:.2f}s" for t in times], d / "hook/preview/sheet.png", cols=5, width=380)
    return bad, {"variante": info["variant"], "durata_s": H, "movimento_0_3s": round(move, 2), "aggancio": round(seam, 2), "chiave": round(key, 2)}


def run():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("episode")
    a = ap.parse_args()
    bad, m = check(a.episode)
    print(json.dumps(m, ensure_ascii=False))
    for b in bad:
        print(f"  - {b}", file=sys.stderr)
    print(f"{'APERTURA DA SISTEMARE' if bad else 'OK apertura'}: guarda {o.rel(o.episode_dir(a.episode) / 'hook/preview/sheet.png')}", file=sys.stderr if bad else sys.stdout)
    return 1 if bad else 0


if __name__ == "__main__":
    o.main(run)
