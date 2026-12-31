#!/usr/bin/env python3
"""Affianca immagini o fotogrammi ai riferimenti approvati e segnala i difetti tipici della serie: pallore e vuoto.

  confronta.py a.png b.png                    una riga per immagine: riferimenti, a colori, in grigio, a 200 pixel
  confronta.py --video v.mp4 --t 1 12.5 40    prende i fotogrammi dal video
  confronta.py a.png --out tavola.png         predefinito: confronto.png nella cartella temporanea

I numeri sono indizi. Decide chi guarda la tavola.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
REFS = [ROOT / "brand/otto-reference.png", ROOT / "brand/objects/letto-2150.jpg"]
# Soglie a metà strada tra le immagini approvate (pallido fino a 0,07, vuoto fino a 0,05)
# e i fotogrammi di bed e door bocciati da Francesco (vuoto da 0,36 a 0,70).
PALE, FLAT = 0.40, 0.25


def measure(im):
    a = np.asarray(im.convert("RGB").resize((360, round(360 * im.height / im.width)))).astype(float) / 255
    hi, lo = a.max(2), a.min(2)
    lum = a @ [0.2126, 0.7152, 0.0722]
    h, w = lum.shape
    tiles = [lum[y:y + 16, x:x + 16].std() < 0.006 for y in range(0, h - 15, 16) for x in range(0, w - 15, 16)]
    return {"pallido": float(((hi > 0.82) & (hi - lo < 0.13)).mean()), "vuoto": float(np.mean(tiles)),
            "scuro": float(np.percentile(lum, 5)), "chiaro": float(np.percentile(lum, 95))}


def alarms(m):
    out = []
    if m["pallido"] > PALE:
        out.append("quasi bianco")
    if m["vuoto"] > FLAT:
        out.append("vuoto e piatto")
    if m["chiaro"] - m["scuro"] < 0.35:
        out.append("poco contrasto")
    return out


def fit(im, h):
    return im.convert("RGB").resize((round(im.width * h / im.height), h), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="*")
    ap.add_argument("--video")
    ap.add_argument("--t", nargs="+", type=float, default=[], help="secondi da prendere dal video")
    ap.add_argument("--out")
    a = ap.parse_args()
    tmp = Path(tempfile.mkdtemp(prefix="otto-occhio-"))
    items = [(Path(x).name, Path(x)) for x in a.images]
    if bool(a.video) != bool(a.t):
        sys.exit("ERRORE: --video e --t vanno usati insieme, per esempio --video v.mp4 --t 1 12.5")
    for t in a.t:
        p = tmp / f"{t:07.2f}.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", a.video, "-frames:v", "1", str(p)])
        items.append((f"{t:g} s", p))
    if not items:
        sys.exit("ERRORE: indica almeno un'immagine, oppure --video e --t")
    miss = [n for n, p in items if not p.is_file()]
    if miss:
        sys.exit(f"ERRORE: non trovo {', '.join(miss)} (se è un video, il secondo richiesto è oltre la fine?)")
    H, rows = 620, []
    refs = [fit(Image.open(p), H) for p in REFS]
    for name, p in items:
        im = Image.open(p)
        m = measure(im)
        al = alarms(m)
        print(f"{name}: pallido {m['pallido']:.0%}, vuoto {m['vuoto']:.0%}, luce da {m['scuro']:.2f} a {m['chiaro']:.2f}. {'ALLARME: ' + ', '.join(al) if al else 'nessun allarme'}")
        rows.append((name, [*refs, fit(im, H), fit(im.convert("L"), H), fit(im, 200)]))
    W = max(sum(c.width + 12 for c in r) for _, r in rows) + 12
    out = Image.new("RGB", (W, (H + 34) * len(rows)), "#808080")
    d = ImageDraw.Draw(out)
    for i, (name, cells) in enumerate(rows):
        x, y = 12, i * (H + 34)
        d.text((x, y + 8), f"riferimento Otto | riferimento oggetto | {name} | in grigio | 200 px".encode("latin-1", "replace").decode("latin-1"), fill="white")
        for c in cells:
            out.paste(c, (x, y + 28))
            x += c.width + 12
    dst = Path(a.out) if a.out else tmp / "confronto.png"
    out.save(dst)
    print(f"Tavola da aprire: {dst}")


if __name__ == "__main__":
    main()
