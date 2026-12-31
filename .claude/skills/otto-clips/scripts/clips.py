#!/usr/bin/env python3
"""Clip generate con Higgsfield: piano, permesso di spesa, importazione nel video.

  clips.py plan  <episodio>                     controlla clips/clips.json e mostra che cosa manca
  clips.py allow <episodio> <scena>             posso generarla? controlla il sì e i crediti
  clips.py add   <episodio> <scena> <file|url>  importa la clip, la adatta alla scena e la prepara al montaggio
  clips.py drop  <episodio> <scena>             torna al disegno: la clip va in _archivio, non si cancella

La generazione avviene con il collegamento Higgsfield di Claude (vedi SKILL.md): questo script non spende nulla.
"""
import argparse
import json
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parents[2] / "otto-produce/scripts")]
import ottolib as o
import spend

NEED = ("scene", "why", "image", "prompt", "model", "seconds")


def load(ep):
    p = o.episode_dir(ep) / "clips/clips.json"
    if not p.is_file():
        raise o.OttoError(f"Manca {o.rel(p)}. Formato nella skill otto-clips.")
    return p, json.loads(p.read_text("utf8"))


def problems(ep, data):
    sc, bad, seen = o.load_scenes(ep), [], set()
    ids = [s["id"] for s in sc["scenes"]]
    for c in data["clips"]:
        n = c.get("scene", "?")
        bad += [f"{n}: manca '{k}'" for k in NEED if not c.get(k)]
        if n not in ids:
            bad.append(f"{n}: la scena non esiste")
        if n == ids[0]:
            bad.append(f"{n}: la prima scena deve restare disegnata, perché l'apertura si aggancia al suo primo fotogramma")
        if n in seen:
            bad.append(f"{n}: indicata due volte")
        seen.add(n)
        if c.get("image") and not (o.root() / c["image"]).is_file():
            bad.append(f"{n}: manca l'immagine di partenza {c['image']}")
    if len(data["clips"]) > 3:
        bad.append(f"{len(data['clips'])} clip: massimo 3 per episodio, salvo un sì esplicito di Francesco")
    return bad


def find(ep, scene):
    p, data = load(ep)
    c = next((c for c in data["clips"] if c["scene"] == scene), None)
    if not c:
        raise o.OttoError(f"{scene} non è in {o.rel(p)}")
    return p, data, c


def probe(f):
    r = o.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", f])
    j = json.loads(r.stdout)
    if not j.get("streams"):
        raise o.OttoError(f"{f} non contiene un video")
    return j["streams"][0]["width"], j["streams"][0]["height"], float(j["format"]["duration"])


def add(ep, scene, src):
    p, data, c = find(ep, scene)
    d = p.parent
    raw = d / f"{scene}.originale.mp4"
    if src.startswith("https://"):
        try:
            with urllib.request.urlopen(urllib.request.Request(src, headers={"User-Agent": "otto"}), timeout=180) as r, raw.open("wb") as f:
                shutil.copyfileobj(r, f)
        except OSError as e:
            raise o.OttoError(f"Non riesco a scaricare la clip ({e}). Se la rete è limitata, aggiungi questo sito all'ambiente: {src.split('/')[2]}. "
                              "Oppure scaricala e caricala in chat.")
    elif Path(src).resolve() != raw.resolve():
        if not Path(src).is_file():
            raise o.OttoError(f"Non trovo {src}")
        shutil.copy(src, raw)
    w, h, sec = probe(raw)
    s = next(s for s in o.load_scenes(ep)["scenes"] if s["id"] == scene)
    if s.get("end") is None:
        raise o.OttoError("Prima serve la voce: la clip si adatta alla durata della scena. Esegui otto-voice, poi riprova.")
    if min(w / 9, h / 16) < 60:
        raise o.OttoError(f"Clip troppo piccola ({w}x{h}): rigenerala almeno a 720x1280 in verticale")
    need = s["end"] - s["start"] + 0.5  # margine per la dissolvenza verso la scena dopo
    # Se la clip è un po' più corta rallenta fino al 25%; il resto si copre tenendo l'ultimo fotogramma.
    slow = min(1.25, max(1.0, need / sec))
    hold = max(0.0, need - sec * slow)
    out = d / f"{scene}.mp4"
    tmp = d / f"{scene}.partial.mp4"
    o.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-an", "-vf",
           f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setpts={slow:.4f}*PTS,fps={o.config()['video']['fps']},"
           f"tpad=stop_mode=clone:stop_duration={hold:.3f},setsar=1,format=yuv420p",
           "-t", f"{need:.3f}", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-g", "15", "-movflags", "+faststart", tmp])
    tmp.replace(out)
    c.update(state="importata", file=o.rel(out))
    o.write_json(p, data)
    print(f"OK {scene}: {w}x{h}, {sec:.1f}s, adattata a {need:.1f}s" + (f". Attenzione: ultimo fotogramma fermo per {hold:.1f}s, meglio una clip più lunga" if hold > 0.6 else ""))
    print(f"Guarda i fotogrammi prima di montare: ffmpeg -i {o.rel(out)} -vf fps=2,scale=270:-1,tile=6x2 -frames:v 1 {o.rel(d)}/{scene}.preview.png")


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["plan", "allow", "add", "drop"])
    ap.add_argument("episode"); ap.add_argument("scene", nargs="?"); ap.add_argument("source", nargs="?")
    a = ap.parse_args()
    p, data = load(a.episode)
    bad = problems(a.episode, data)
    if bad:
        raise o.OttoError("clips.json da sistemare:\n" + "\n".join(f"  - {b}" for b in bad))
    if a.cmd == "plan":
        for c in data["clips"]:
            print(f"{c['scene']}  {c['model']}, {c['seconds']} s, {c.get('credits') or 'costo da leggere'} crediti, {c.get('state', 'da generare')}: {c['why']}")
        return
    if not a.scene:
        ap.error("indica la scena")
    _, _, c = find(a.episode, a.scene)
    if a.cmd == "allow":
        if not c.get("credits"):
            raise o.OttoError(f"Scrivi in clips.json il costo di {a.scene}, letto con estimate_video_cost")
        spend.guard(a.episode, "higgsfield", f"{c['model']}:{a.scene}", float(c["credits"]))
        print(f"OK: genera {a.scene} una volta sola. Poi: spend.py record {a.episode} higgsfield {c['model']}:{a.scene} {c['credits']} ok")
    elif a.cmd == "add":
        if not a.source:
            ap.error("indica il file o l'indirizzo della clip")
        add(a.episode, a.scene, a.source)
    else:
        arc = o.root() / "_archivio" / a.episode
        arc.mkdir(parents=True, exist_ok=True)
        f = p.parent / f"{a.scene}.mp4"
        if f.is_file():
            shutil.move(str(f), arc / f"{a.scene}-clip.mp4")
        c.update(state="scartata"); c.pop("file", None)
        o.write_json(p, data)
        print(f"{a.scene}: si torna al disegno")


if __name__ == "__main__":
    o.main(run)
