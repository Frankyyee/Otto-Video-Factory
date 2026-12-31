#!/usr/bin/env python3
"""Controllo di qualità sul video finito.

  qc.py bed             controlli automatici + tavole di fotogrammi da guardare; scrive qc.md
  qc.py bed --no-frames solo i controlli automatici

Il giudizio visivo (voti da 1 a 5) va scritto in episodes/<id>/review.json: vedi references/controllo-visivo.md.
"""
import argparse
import difflib
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2] / "otto-animate/scripts"), str(HERE.parents[2] / "otto-voice/scripts"), str(HERE.parents[2] / "otto-hook/scripts")]
import compose as c
from compose import o
import numpy as np

AREAS = ["apertura", "chiarezza della catena", "tensione", "bellezza", "coerenza di stile", "sincronizzazione"]


def probe(video):
    j = json.loads(o.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video]).stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    return v, next((s for s in j["streams"] if s["codec_type"] == "audio"), None), float(j["format"]["duration"])


def pixels(video, w=135, h=240):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
    if r.returncode:
        raise o.OttoError(f"Non riesco a leggere {o.rel(video)}: {r.stderr.decode()[-300:]}")
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w)


def runs(mask, fps, minimum):
    out, i = [], 0
    while i < len(mask):
        if mask[i]:
            j = i
            while j < len(mask) and mask[j]:
                j += 1
            if (j - i) / fps > minimum:
                out.append((i / fps, j / fps))
            i = j
        else:
            i += 1
    return out


def picture(video, sc, fps):
    X, bad = pixels(video), []
    mean, spread = X.mean((1, 2)), X.std((1, 2))
    for a, b in runs((mean < 20) | ((mean < 40) & (spread < 4)), fps, 0.7):
        bad.append(f"tratto nero da {a:.1f}s a {b:.1f}s")
    for a, b in runs((mean > 246) & (spread < 4), fps, 0.7):
        bad.append(f"tratto bianco da {a:.1f}s a {b:.1f}s")
    n = int(0.7 * fps)
    still = np.array([np.abs(X[i + n].astype(np.int16) - X[i]).mean() < 0.12 for i in range(len(X) - n)])
    holds = [(s["start"], s["end"]) for s in sc["scenes"] if s["hold"]]
    for a, b in runs(still, fps, 0.0):
        if not any(h0 <= a and b <= h1 + 0.1 for h0, h1 in holds):
            bad.append(f"immagine ferma oltre 0,7 s da {a:.1f}s a {b + 0.7:.1f}s: aggiungi un movimento o segna hold=true nella scena")
    return bad, {"fotogrammi": len(X)}


def caption_check(comp, sc, cfg):
    G, bad, A, V, size = json.loads((comp / "captions.json").read_text()), [], cfg["safe_area"], cfg["video"], cfg["captions"]["size_px"]
    left, right = V["width"] * 0.05, V["width"] * (1 - A["right"])
    for g in G:
        text = " ".join(w["text"] for w in g["words"])
        if 540 - g["width"] / 2 < left or 540 + g["width"] / 2 > right:
            bad.append(f"sottotitolo '{text}' fuori dall'area libera in orizzontale")
        if g["size"] < 64:
            bad.append(f"sottotitolo '{text}' a {g['size']} px, minimo 64")
        if len(g["words"]) > cfg["captions"]["max_words"]:
            bad.append(f"sottotitolo '{text}': più di {cfg['captions']['max_words']} parole")
    if c.CAPTION_TOP < V["height"] * A["top"] or c.CAPTION_TOP + 110 > V["height"] * (1 - A["bottom"]):
        bad.append("sottotitoli fuori dall'area libera in verticale")
    said = [w for _, u, _ in o.units(sc) for w in u["words"]]
    shown = [w for g in G for w in g["words"]]
    if [w["text"] for w in said] != [w["text"] for w in shown]:
        bad.append("le parole dei sottotitoli non coincidono con lo script: riesegui build.py")
    else:
        worst = max(abs(a["start"] - b["start"]) for a, b in zip(said, shown))
        if worst > 0.15:
            bad.append(f"sottotitoli sfasati di {worst:.2f}s, massimo 0,15")
    return bad, {"gruppi": len(G)}


def variety(ep, sc):
    """Un episodio troppo simile ai precedenti stanca: si confrontano apertura e sequenza dei modelli."""
    bad, seq = [], [s["template"] for s in sc["scenes"]]
    first = lambda s, n=3: [o.norm(w) for w in s["hook"]["line"].split()[:n]]
    for name, old in o.history(ep):
        if o.norm(old["hook"]["line"]) == o.norm(sc["hook"]["line"]):
            bad.append(f"stessa frase di apertura di '{name}'")
        elif difflib.SequenceMatcher(None, [o.norm(w) for w in old["hook"]["line"].split()], [o.norm(w) for w in sc["hook"]["line"].split()]).ratio() > 0.6:
            bad.append(f"apertura troppo simile a '{name}': \"{old['hook']['line']}\"")
        if o.norm(old["closing"]["line"]) == o.norm(sc["closing"]["line"]):
            bad.append(f"stessa chiusura di '{name}'")
        r = difflib.SequenceMatcher(None, [s["template"] for s in old["scenes"]], seq).ratio()
        if r > 0.9:
            bad.append(f"sequenza dei modelli quasi identica a '{name}' ({r:.0%}): cambia l'ordine o il tipo di due scene")
    return bad, {"episodi_confrontati": len(o.history(ep))}


def frames(ep, video, sc, d):
    """Un fotogramma ogni 2 secondi, più quello prima e dopo ogni taglio."""
    F, total = 30, sc["closing"]["end"]
    out = d / "composition/review"
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.png"):
        f.unlink()
    grid = [t for t in np.arange(0, total - 0.05, 2.0)]
    cuts = [x for s in [*sc["scenes"], sc["closing"]] for x in (s["start"] - 1 / F, s["start"] + 1 / F)]
    jobs = [(t, "g") for t in grid] + [(t, "c") for t in cuts]

    def grab(i):
        t, k = jobs[i]
        p = out / f"_{k}{i:03}.png"
        o.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, t):.4f}", "-i", video, "-frames:v", "1", "-vf", "scale=360:-1", p])
        return p
    with ThreadPoolExecutor(4) as ex:
        P = list(ex.map(grab, range(len(jobs))))
    c.sheet(P[:len(grid)], [f"{t:.0f}s" for t in grid], out / "ogni-2-secondi.png", width=216, cols=9)
    c.sheet(P[len(grid):], [f"{t:.2f}s" for t in cuts], out / "tagli.png", width=216, cols=8)
    for p in P:
        p.unlink()
    return out


def write_md(ep, d, sections, sc):
    ok = not any(b for _, b, _ in sections)
    L = [f"# Controllo qualità: {ep}", "", f"**Controlli automatici: {'superati' if ok else 'DA SISTEMARE'}**", "", "| Controllo | Esito | Misure |", "|---|---|---|"]
    for name, bad, m in sections:
        L.append(f"| {name} | {'ok' if not bad else '; '.join(bad)} | {', '.join(f'{k} {v}' for k, v in m.items())} |")
    rv, visual = d / "review.json", False
    L += ["", "## Giudizio visivo", ""]
    if rv.is_file():
        try:
            R = json.loads(rv.read_text("utf8"))
        except json.JSONDecodeError as e:
            raise o.OttoError(f"{o.rel(rv)} non è JSON valido, riga {e.lineno}: {e.msg}")
        miss = [a for a in AREAS if not isinstance(R.get("voti", {}).get(a, {}).get("voto"), int) or not R["voti"][a].get("perche")]
        if miss:
            raise o.OttoError(f"In {o.rel(rv)} mancano voto o motivazione per: {', '.join(miss)}.")
        L += ["| Aspetto | Voto | Perché |", "|---|---|---|"] + [f"| {a} | {R['voti'][a]['voto']}/5 | {R['voti'][a]['perche']} |" for a in AREAS]
        low = [a for a in AREAS if R["voti"][a]["voto"] < 4]
        visual = not low or R.get("giro", 1) >= 2
        if R.get("fase") == "prova":
            L += ["", "**Prova gratuita: non pubblicare.** Serve a controllare storia e ritmo, le immagini non sono definitive."]
        L += ["", f"Giro {R.get('giro', 1)} di 2. " + (f"Restano deboli: {', '.join(low)}." if low else "Nessun aspetto sotto 4.")]
        if R.get("da_correggere"):
            L += ["", "**Cosa resta debole**", ""] + [f"- {x}" for x in R["da_correggere"]]
    else:
        L.append("Non ancora dato: guarda le tavole in composition/review/ e compila review.json.")
    (d / "qc.md").write_text("\n".join(L) + "\n", "utf8")
    return ok, visual


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    ap.add_argument("--video", help="predefinito: composition/renders/video.mp4")
    ap.add_argument("--no-frames", action="store_true")
    a = ap.parse_args()
    from check_audio import check as audio_check
    from check_hook import check as hook_check
    from check_film import check as film_check
    cfg, sc, d = o.config(), o.load_scenes(a.episode), o.episode_dir(a.episode)
    video = Path(a.video) if a.video else d / "composition/renders/video.mp4"
    if not video.is_file():
        raise o.OttoError(f"Manca {o.rel(video)}: esegui render.py {a.episode}")
    V = cfg["video"]
    v, au, dur = probe(video)
    bad = []
    if not v or (v["width"], v["height"]) != (V["width"], V["height"]):
        bad.append(f"misure {v and v['width']}×{v and v['height']}, attese {V['width']}×{V['height']}")
    if v and v["r_frame_rate"] != f"{V['fps']}/1":
        bad.append(f"{v['r_frame_rate']} fotogrammi al secondo, attesi {V['fps']}")
    if v and v["codec_name"] != "h264":
        bad.append(f"codec {v['codec_name']}, atteso h264")
    if not au or au["codec_name"] != "aac":
        bad.append("audio AAC assente")
    if not V["min_seconds"] <= dur <= V["max_seconds"]:
        bad.append(f"durata {dur:.1f}s, attesa {V['min_seconds']}-{V['max_seconds']}s")
    if abs(dur - sc["closing"]["end"]) > 0.2:
        bad.append("il video non corrisponde ai tempi attuali di scenes.json: rifai il render")
    file = ("File video", bad, {"durata_s": round(dur, 2), "formato": f"{v['width']}×{v['height']}@{V['fps']}" if v else "-"})
    with ThreadPoolExecutor(3) as ex:
        J = {"Immagine": ex.submit(picture, video, sc, V["fps"]), "Audio": ex.submit(audio_check, a.episode, video, cfg, sc) if au else None, ("Film" if o.is_film(a.episode) else "Apertura"): ex.submit(film_check, a.episode, video) if o.is_film(a.episode) else ex.submit(hook_check, a.episode, False)}
        rest = [(k, *j.result()) for k, j in J.items() if j]
    S = [file, *rest, ("Sottotitoli", *caption_check(d / "composition", sc, cfg)), ("Varietà", *variety(a.episode, sc))]
    if not a.no_frames:
        print(f"Tavole da guardare: {o.rel(frames(a.episode, video, sc, d))}")
    ok, visual = write_md(a.episode, d, S, sc)
    for name, b, m in S:
        print(f"{'OK ' if not b else 'NO '} {name}: {'; '.join(b) or ', '.join(f'{k} {x}' for k, x in m.items())}", file=sys.stderr if b else sys.stdout)
    print(f"{'OK' if ok else 'DA SISTEMARE'}: {o.rel(d / 'qc.md')}")
    return 0 if ok else 1


if __name__ == "__main__":
    o.main(run)
