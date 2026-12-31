#!/usr/bin/env python3
"""Trasforma un'immagine approvata in pezzi da animare: ritaglio, sfondo ricostruito, ingrandimento, contorni.

  cutout.py cut brand/otto-reference.png --on 380,400 590,450 --off 870,800 -o episodes/x/film/assets/otto.webp
  cutout.py empty scena.png --mask ritaglio-maschera.png -o sfondo.webp     cancella un soggetto e ridipinge dietro
  cutout.py profile dormiente.webp                                           curve sopra/sotto, per farlo poggiare davvero

--on: punti dentro il soggetto. --off: punti fuori. Accanto al ritaglio salva -maschera.png e -prova.jpg da guardare.
Tutto gira qui, gratis. La prima volta scarica i modelli in ~/.cache/otto/models (circa 250 MB).
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / "otto-produce/scripts"))
import ottolib as o
import numpy as np

HUB = "https://huggingface.co/{}/resolve/main/{}"
MODELS = {  # file locale: (repository, file). Licenze: Apache-2.0, Apache-2.0, BSD-3
    "sam_enc.onnx": ("Xenova/slimsam-77-uniform", "onnx/vision_encoder.onnx"),
    "sam_dec.onnx": ("Xenova/slimsam-77-uniform", "onnx/prompt_encoder_mask_decoder.onnx"),
    "lama.onnx": ("Carve/LaMa-ONNX", "lama_fp32.onnx"),
    "esr/model.onnx": ("TheGuy444/Real-ESRGAN-ONNX", "onnx/model.onnx"),
    "esr/model.data": ("TheGuy444/Real-ESRGAN-ONNX", "onnx/model.data"),
}


def libs():
    try:
        import cv2
        import onnxruntime
    except ImportError:
        raise o.OttoError("Mancano OpenCV o onnxruntime: esegui bash scripts/setup.sh")
    return cv2, onnxruntime


def model(name):
    d = Path.home() / ".cache/otto/models"
    for n in (name, "esr/model.data") if name.startswith("esr") else (name,):
        p = d / n
        if not p.is_file():
            p.parent.mkdir(parents=True, exist_ok=True)
            print(f"Scarico {n}…", flush=True)
            t = p.with_name(p.name + ".partial")
            o.run(["curl", "-fsSL", "--retry", "3", "-o", t, HUB.format(*MODELS[n])], timeout=900)
            t.replace(p)
    return libs()[1].InferenceSession(str(d / name), providers=["CPUExecutionProvider"])


def disk(n):
    return libs()[0].getStructuringElement(2, (n, n))


def segment(im, on, off):
    """Prima stima della sagoma dai punti indicati (SlimSAM)."""
    cv2, _ = libs()
    enc, dec = model("sam_enc.onnx"), model("sam_dec.onnx")
    h, w = im.shape[:2]
    s = 1024 / max(h, w)
    r = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32)
    x = (r - [123.675, 116.28, 103.53]) / [58.395, 57.12, 57.375]
    p = np.zeros((1024, 1024, 3), np.float32)
    p[: x.shape[0], : x.shape[1]] = x
    e = enc.run(None, {enc.get_inputs()[0].name: p.transpose(2, 0, 1)[None]})
    P, L = np.array(on + off, np.float32) * s, np.array([1] * len(on) + [0] * len(off), np.int64)
    q = dec.run(None, {"input_points": P[None, None], "input_labels": L[None, None], "image_embeddings": e[0], "image_positional_embeddings": e[1]})
    m = cv2.resize(q[1][0, 0, q[0][0, 0].argmax()], (1024, 1024))[: x.shape[0], : x.shape[1]]
    return (cv2.resize(m, (w, h), interpolation=cv2.INTER_CUBIC) > 0).astype(np.uint8) * 255


def refine(im, m, on, off):
    """Bordo preciso sul contorno d'inchiostro (GrabCut), senza isole né buchi."""
    cv2, _ = libs()
    t = np.full(m.shape, cv2.GC_BGD, np.uint8)
    t[cv2.dilate(m, disk(23)) > 0] = cv2.GC_PR_BGD
    t[m > 0] = cv2.GC_PR_FGD
    t[cv2.erode(m, disk(13)) > 0] = cv2.GC_FGD
    for pts, v in ((off, cv2.GC_BGD), (on, cv2.GC_FGD)):
        for x, y in pts:
            cv2.circle(t, (int(x), int(y)), 5, v, -1)
    cv2.grabCut(im, t, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    a = ((t == 1) | (t == 3)).astype(np.uint8) * 255
    area = a.size
    for inv in (False, True):
        b = 255 - a if inv else a
        n, l, s, _ = cv2.connectedComponentsWithStats(b)
        a[np.isin(l, [i for i in range(1, n) if s[i, 4] < area * 0.0006])] = 255 if inv else 0
    return cv2.medianBlur(a, 5)  # toglie i dentini del bordo


def lift(im, a):
    """RGBA con i colori del bordo presi dall'interno: nessun alone del vecchio sfondo."""
    cv2, _ = libs()
    core = cv2.erode(a, disk(5))
    hole = ((a > 0) & (core == 0) | (a == 0) & (cv2.dilate(a, disk(9)) > 0)).astype(np.uint8)
    return np.dstack([cv2.inpaint(im, hole, 3, cv2.INPAINT_TELEA), cv2.GaussianBlur(cv2.erode(a, disk(3)), (0, 0), 1.0)])


def upscale(im):
    """4 volte più grande con contorni puliti (Real-ESRGAN), a riquadri."""
    cv2, _ = libs()
    E = model("esr/model.onnx")
    H, W = im.shape[:2]
    T, p, out = 128, 8, None
    st = T - 2 * p
    P = cv2.copyMakeBorder(im, p, T, p, T, cv2.BORDER_REFLECT)
    for y in range(0, H, st):
        for x in range(0, W, st):
            q = P[y: y + T, x: x + T][..., ::-1].astype(np.float32) / 255
            r = E.run(None, {E.get_inputs()[0].name: np.ascontiguousarray(q.transpose(2, 0, 1)[None])})[0][0].transpose(1, 2, 0)
            f = r.shape[0] // T
            if out is None:
                out = np.zeros(((H + T) * f, (W + T) * f, 3), np.float32)
            c = r[p * f: -p * f, p * f: -p * f]
            out[y * f: y * f + c.shape[0], x * f: x * f + c.shape[1]] = c
    return np.ascontiguousarray((np.clip(out[: H * f, : W * f], 0, 1) * 255).astype(np.uint8)[..., ::-1]), f


def inpaint(im, m):
    """Ridipinge la zona della maschera continuando ciò che la circonda (LaMa)."""
    cv2, _ = libs()
    L = model("lama.onnx")
    h, w = im.shape[:2]
    x = cv2.resize(im, (512, 512), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255
    q = (cv2.resize(m, (512, 512)) > 10).astype(np.float32)
    y = L.run(None, {"image": x.transpose(2, 0, 1)[None], "mask": q[None, None]})[0][0].transpose(1, 2, 0)[..., ::-1]
    y = cv2.resize(np.ascontiguousarray(np.clip(y, 0, 255)).astype(np.uint8), (w, h), interpolation=cv2.INTER_CUBIC)
    a = cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), 4)[..., None]
    return (im * (1 - a) + y * a).astype(np.uint8)


def read(p, flag=1):
    im = libs()[0].imread(str(p), flag)
    if im is None:
        raise o.OttoError(f"Non riesco ad aprire {p}")
    return im


def write(p, im):
    cv2, _ = libs()
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(p), im, [cv2.IMWRITE_WEBP_QUALITY, 92] if p.suffix == ".webp" else [])
    print(f"OK {o.rel(p)} {im.shape[1]}×{im.shape[0]}")


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    pt = lambda s: tuple(float(v) for v in s.split(","))
    c = sub.add_parser("cut"); c.add_argument("image"); c.add_argument("--on", nargs="+", type=pt, required=True); c.add_argument("--off", nargs="*", type=pt, default=[])
    c.add_argument("--width", type=int, help="larghezza finale del ritaglio in pixel: se serve, ingrandisce"); c.add_argument("-o", "--out", required=True)
    e = sub.add_parser("empty"); e.add_argument("image"); e.add_argument("--mask", nargs="+", required=True); e.add_argument("--grow", type=int, default=31); e.add_argument("-o", "--out", required=True)
    f = sub.add_parser("profile"); f.add_argument("image")
    a = ap.parse_args()
    cv2, _ = libs()
    if a.cmd == "profile":
        im = read(a.image, -1)
        if im.shape[2] < 4:
            raise o.OttoError("Serve un ritaglio con trasparenza, fatto con cut.")
        g = im[..., 3] > 127
        xs = np.where(g.any(0))[0][::20]
        H = g.shape[0]
        out = Path(a.image).with_suffix(".json")
        o.write_json(out, {"w": im.shape[1], "h": H, "x": xs.tolist(), "top": [int(np.argmax(g[:, x])) for x in xs], "bottom": [int(H - 1 - np.argmax(g[::-1, x])) for x in xs]})
        print(f"OK {o.rel(out)}")
        return
    im = read(a.image)
    if a.cmd == "empty":
        m = np.zeros(im.shape[:2], np.uint8)
        for p in a.mask:
            m |= read(p, 0)
        write(a.out, inpaint(im, cv2.dilate(m, disk(a.grow))))
        return
    m = refine(im, segment(im, a.on, a.off), a.on, a.off)
    if not 0.002 < (m > 0).mean() < 0.95:
        raise o.OttoError("La sagoma trovata è vuota o prende tutta l'immagine: sposta i punti --on e aggiungi --off sullo sfondo.")
    out = Path(a.out)
    rgba = lift(im, m)
    ys, xs = np.where(rgba[..., 3] > 0)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    rgba = rgba[box[1]: box[3], box[0]: box[2]]
    if a.width and a.width > rgba.shape[1]:
        big, f = upscale(np.ascontiguousarray(rgba[..., :3]))
        al = cv2.resize(rgba[..., 3], big.shape[1::-1], interpolation=cv2.INTER_CUBIC)
        rgba = np.dstack([big, np.clip((cv2.GaussianBlur(al, (0, 0), f * 0.6).astype(np.float32) - 70) * 1.6, 0, 255).astype(np.uint8)])
    if a.width:
        rgba = cv2.resize(rgba, (a.width, round(rgba.shape[0] * a.width / rgba.shape[1])), interpolation=cv2.INTER_AREA)
    write(out, rgba)
    write(out.with_name(out.stem + "-maschera.png"), m)
    k = rgba[..., 3:] / 255.0
    write(out.with_name(out.stem + "-prova.jpg"), (np.full(rgba.shape[:2] + (3,), (90, 160, 60)) * (1 - k) + rgba[..., :3] * k).astype(np.uint8))
    print(f"Ritagliato dal riquadro x {box[0]}-{box[2]}, y {box[1]}-{box[3]}. Guarda la prova: riccioli, dita e spazi fra i pezzi.")


if __name__ == "__main__":
    o.main(run)
