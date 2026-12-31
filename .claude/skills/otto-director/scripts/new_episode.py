#!/usr/bin/env python3
"""Crea la cartella di un episodio con i file di partenza. Se esiste già, non tocca nulla."""
import argparse
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / "otto-produce/scripts"))
import ottolib as o


def run():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("topic", help="argomento in inglese, es. bed oppure 'traffic light'")
    ap.add_argument("--mode", choices=["draft", "final"], default="draft")
    a = ap.parse_args()
    ep = re.sub(r"[^a-z0-9]+", "-", a.topic.lower()).strip("-")
    d = o.episode_dir(ep, must_exist=False)
    for sub in ("audio", "assets", "hook", "composition", "final"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    made = []
    for name in ("story.md", "facts.md", "script.md"):
        if not (d / name).exists():
            owner = "otto-director" if name == "script.md" else "otto-story"
            text = (HERE.parents[2] / owner / "assets" / name).read_text("utf8").replace("{{TOPIC}}", a.topic)
            (d / name).write_text(text, "utf8")
            made.append(name)
    print(f"Episodio pronto: {o.rel(d)}" + (f" (creati {', '.join(made)})" if made else " (già presente, nulla cambiato)"))
    if not (d / "scenes.json").exists():
        shutil.copy(HERE.parents[1] / "assets/scenes.example.json", d / "scenes.example.json")
        print(f"Modello da seguire: {o.rel(d / 'scenes.example.json')}. Scrivi il tuo in scenes.json con id '{ep}' e mode '{a.mode}'.")


if __name__ == "__main__":
    o.main(run)
