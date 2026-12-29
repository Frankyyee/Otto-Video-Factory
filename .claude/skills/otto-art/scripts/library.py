#!/usr/bin/env python3
"""Archivio degli elementi riutilizzabili e collegamento delle immagini alle scene.

  library.py search bed night          cerca per parole in nome, etichette e descrizione
  library.py add <file.svg> --id places/cave --tags cave,past --description "…"
  library.py assign <episodio>         scrive in scenes.json le immagini presenti in assets/
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svgkit import o


def index():
    return json.loads((o.root() / "library/index.json").read_text("utf8"))


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("words", nargs="*")
    d = sub.add_parser("add"); d.add_argument("file"); d.add_argument("--id", required=True); d.add_argument("--tags", required=True)
    d.add_argument("--description", required=True); d.add_argument("--license", default="disegno originale del progetto")
    g = sub.add_parser("assign"); g.add_argument("episode")
    a = ap.parse_args()
    if a.cmd == "search":
        items = index()["items"]
        words = [w.lower() for w in a.words]
        score = lambda i: sum(w in " ".join([i["id"], i["description"], *i["tags"]]).lower() for w in words)
        hits = sorted((i for i in items if not words or score(i)), key=lambda i: (-score(i), i["id"]))
        for i in hits:
            print(f"{i['id']:28} {i['file']:44} {i['description']}")
        if not hits:
            print("Nessun elemento. Disegnalo e registralo con: library.py add")
    elif a.cmd == "add":
        src, dst = Path(a.file).resolve(), o.root() / "library" / f"{a.id}{Path(a.file).suffix}"
        if not src.is_file():
            raise o.OttoError(f"{a.file} non esiste.")
        if src != dst:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, dst)
        idx = index()
        idx["items"] = [i for i in idx["items"] if i["id"] != a.id] + [{
            "id": a.id, "type": a.id.split("/")[0], "file": o.rel(dst), "tags": a.tags.split(","),
            "description": a.description, "license": a.license, "source": "otto-art"}]
        idx["items"].sort(key=lambda i: i["id"])
        o.write_json(o.root() / "library/index.json", idx)
        print(f"OK {a.id} in library/index.json")
    else:
        sc, d = o.load_scenes(a.episode), o.episode_dir(a.episode) / "assets"
        missing = []
        for uid, u in [(s["id"], s) for s in sc["scenes"]] + [("closing", sc["closing"])]:
            f = d / ("object-2050.svg" if uid == "closing" else f"{uid}.svg")
            if f.is_file():
                u["assets"] = [o.rel(f)]
            else:
                missing.append(o.rel(f))
        if missing:
            raise o.OttoError("Mancano questi disegni: " + ", ".join(missing))
        o.save_scenes(a.episode, sc, "art")
        print(f"OK immagini collegate: {len(sc['scenes']) + 1}")


if __name__ == "__main__":
    o.main(run)
