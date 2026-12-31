#!/usr/bin/env python3
"""Controlla story.md: difetti, evoluzione, oggetto finale. Serve prima che qualcuno scriva il copione."""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ottolib as o

LINE = re.compile(r"^\s*\d+\.\s*\[(present|future)\]\s*(.+?)\s*(?:->|→)\s*(.+?)\s*(?:->|→)\s*(.+?)\s*$")
PARTS = ["Idea", "Defects", "2150 object", "Evolution", "Strongest image"]
STOP = set("the a an of to in on is are and your you it its that with no not by for from at too still again one".split())


def keys(t):
    return {re.sub(r"(ing|ed|es|s|e)$", "", w) for w in re.findall(r"[a-z]+", t.lower()) if w not in STOP}


def check(ep):
    p = o.episode_dir(ep) / "story.md"
    if not p.is_file():
        raise o.OttoError(f"Manca {o.rel(p)}: lo scrive l'agente story-writer.")
    t, bad = re.sub(r"(?m)^## (?:2050 object|Future object)\s*$", "## 2150 object", p.read_text("utf8")), []
    sec = {m[1].strip(): m[2].strip() for m in re.finditer(r"(?ms)^## ([^\n]+)\n(.*?)(?=^## |\Z)", t)}
    bad += [f"manca la sezione '## {x}'" for x in PARTS if not sec.get(x)]
    n = len(re.findall(r"(?m)^\s*(?:-|\d+\.)\s+\S", sec.get("Defects", "")))
    if n < 8:
        bad.append(f"{n} difetti in '## Defects': elencane almeno 8, poi scegli i migliori")
    links = []
    for line in sec.get("Evolution", "").splitlines():
        if re.match(r"^\s*\d+\.", line):
            g = LINE.match(line)
            links.append(g.groups()) if g else bad.append(f"riga non leggibile: '{line.strip()}'. Formato: 1. [present] difetto -> miglioria -> nuovo limite")
    steps = re.split(r"(?m)^\s*\d+\.\s*(?=\[)", sec.get("Evolution", ""))[1:]
    for i, block in enumerate(steps, 1):
        for name, ask in (("Why", "perché serve"), ("Technology", "quale tecnologia usa e come funziona"), ("Better", "che cosa migliora per chi lo usa")):
            m = re.search(rf"(?m)^\s*-\s*{name}:\s*(.+)$", block)
            if not m or len(m[1].split()) < (8 if name == "Technology" else 4):
                bad.append(f"miglioria {i}: manca o è troppo breve la riga '- {name}: …' ({ask})")
    if not 4 <= len(links) <= 6:
        bad.append(f"{len(links)} migliorie in '## Evolution': ne servono da 4 a 6")
    if links and links[0][0] != "present":
        bad.append("la prima miglioria deve partire da oggi: [present]")
    if [x[0] for x in links] != sorted((x[0] for x in links), reverse=True):
        bad.append("prima le migliorie [present], che esistono o sono state provate, poi le [future], immaginate")
    if sum(x[0] == "future" for x in links) < 2:
        bad.append("servono almeno 2 migliorie [future]")
    for a, b in zip(links, links[1:]):
        if not keys(a[3]) & keys(b[1]):
            bad.append(f"anello spezzato: '{a[3]}' non porta a '{b[1]}'. Il nuovo limite deve essere il difetto che apre l'anello dopo")
    if bad:
        raise o.OttoError("story.md da sistemare:\n" + "\n".join(f"  - {b}" for b in bad))
    return len(links)


def run():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("episode")
    a = ap.parse_args()
    print(f"OK storia: {check(a.episode)} migliorie collegate")


if __name__ == "__main__":
    o.main(run)
