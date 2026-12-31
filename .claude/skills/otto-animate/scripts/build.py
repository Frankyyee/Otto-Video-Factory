#!/usr/bin/env python3
"""Genera la composizione HyperFrames dell'episodio da scenes.json. Si può rieseguire: riscrive solo composition/."""
import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compose as c
from compose import o

def build(ep):
    sc, cfg, d = o.load_scenes(ep), o.config(), o.episode_dir(ep)
    clip = sc["hook"].get("clip")
    if not clip or not (o.root() / clip).is_file():
        raise o.OttoError(f"Manca l'apertura: esegui python3 .claude/skills/otto-hook/scripts/build_hook.py {ep}")
    if not (d / "audio/mix.wav").is_file():
        raise o.OttoError(f"Manca audio/mix.wav: esegui python3 .claude/skills/otto-voice/scripts/mix_audio.py {ep}")
    dst, total = d / "composition", sc["closing"]["end"]
    cards, variant = c.plan(ep, sc), json.loads((d / "hook/hook.json").read_text())["variant"]
    c.shared_files(dst)
    shutil.copy(d / "audio/mix.wav", dst / "assets/mix.wav")
    for s in sc["scenes"]:
        if c.clip_file(ep, s["id"]):
            (dst / "assets/clips").mkdir(exist_ok=True)
            shutil.copy(c.clip_file(ep, s["id"]), dst / f"assets/clips/{s['id']}.mp4")
    c.write_if_changed(dst / "compositions/hook.html", (o.root() / clip).read_text("utf8"))
    for card in cards:
        c.write_if_changed(dst / "compositions" / f"{card['id']}.html", c.scene_html(ep, card, c.variants()[variant]))
    groups = c.captions(sc, cfg)
    c.write_if_changed(dst / "compositions/captions.html", c.captions_html(groups, total))
    keep = {"hook.html", "captions.html", *(f"{x['id']}.html" for x in cards)}
    for p in (dst / "compositions").glob("*.html"):
        if p.name not in keep:  # scena tolta dallo script: il file vecchio va in archivio, non si cancella
            arc = o.root() / "_archivio" / ep
            arc.mkdir(parents=True, exist_ok=True)
            shutil.move(str(p), arc / p.name)
    units = [{"id": "hook", "start": 0, "total": sc["hook"]["end"]}, *cards, {"id": "captions", "start": 0, "total": total}]
    c.write_if_changed(dst / "index.html", c.index_html(ep, units, total, "assets/mix.wav"))
    o.write_json(dst / "captions.json", groups)
    o.write_json(dst / "timeline.json", [{k: u.get(k) for k in ("id", "template", "start", "len", "total", "key", "in", "cam")} for u in cards])
    return cards, groups, total


def run():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("episode")
    a = ap.parse_args()
    cards, groups, total = build(a.episode)
    print(f"OK composizione: {len(cards) + 1} parti, {len(groups)} sottotitoli, {total:.2f}s in {o.rel(o.episode_dir(a.episode) / 'composition')}")


if __name__ == "__main__":
    o.main(run)
