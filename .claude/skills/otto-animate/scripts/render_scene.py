#!/usr/bin/env python3
"""Rifà una sola scena, senza rifare tutto il video.

  render_scene.py bed s04             crea composition/renders/s04.mp4 (con la scena prima, per vedere l'aggancio)
  render_scene.py bed s04 --splice    la inserisce anche nel video completo
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
import compose as c
from compose import o


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    ap.add_argument("scene", help="s01, s02… oppure closing")
    ap.add_argument("--splice", action="store_true")
    a = ap.parse_args()
    cards, groups, _ = b.build(a.episode)
    ids = [x["id"] for x in cards]
    if a.scene not in ids:
        raise o.OttoError(f"La scena '{a.scene}' non esiste. Scene: {', '.join(ids)}. Per l'apertura usa build_hook.py e render.py.")
    i, comp, t0 = ids.index(a.scene), o.episode_dir(a.episode) / "composition", time.time()
    prev = cards[i - 1] if i else {"id": "hook", "start": 0, "total": o.load_scenes(a.episode)["hook"]["end"]}
    cur, near = cards[i], cards[max(0, i - 1): i + 2]
    begin, total = prev["start"], round(cur["start"] + cur["total"] - prev["start"], 4)
    units = {x["id"]: (x["id"], x["start"], x["total"], (comp / "compositions" / f"{x['id']}.html").read_text("utf8")) for x in [prev, *near]}
    part = c.excerpt(a.episode, comp / "_scene", sorted(units.values(), key=lambda u: u[1]), begin, total, groups)
    clip = comp / "renders" / f"{a.scene}.mp4"
    clip.parent.mkdir(exist_ok=True)
    o.hf(["render", "--quality", o.config()["video"].get("quality", "looks"), "-o", clip], cwd=part, timeout=1800)
    print(f"OK {o.rel(clip)} in {time.time() - t0:.0f}s")
    if a.splice:
        full = comp / "renders/video.mp4"
        if not full.is_file():
            raise o.OttoError(f"Non c'è ancora il video completo: esegui render.py {a.episode}")
        F = o.config()["video"]["fps"]
        fr = lambda t: round(t * F)
        s, e, off = fr(cur["start"]), fr(cur["start"] + cur["total"]), fr(cur["start"] - begin)
        last = round(float(o.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", full]).stdout) )
        parts, names = [], []
        for n, (src, x, y) in enumerate([(0, 0, s), (1, off, off + e - s), (0, e, last)]):
            if y > x:
                parts.append(f"[{src}:v]trim=start_frame={x}:end_frame={y},setpts=PTS-STARTPTS[p{n}]"); names.append(f"[p{n}]")
        tmp = full.with_name("splice.partial.mp4")
        o.run(["ffmpeg", "-y", "-v", "error", "-i", full, "-i", clip, "-i", comp / "assets/mix.wav", "-filter_complex",
               ";".join(parts) + ";" + "".join(names) + f"concat=n={len(names)}:v=1,format=yuv420p[v]", "-map", "[v]", "-map", "2:a",
               "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-r", F, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp], timeout=1200)
        tmp.replace(full)
        print(f"OK scena inserita in {o.rel(full)}: fotogrammi {s}-{e}")


if __name__ == "__main__":
    o.main(run)
