#!/usr/bin/env python3
"""Controlla story.md: difetti, evoluzione, oggetto finale. Serve prima che qualcuno scriva il copione."""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ottolib as o
from validate import parse_facts

LINE = re.compile(r"^\s*\d+\.\s*\[(present|future)\]\s*(.+?)\s*(?:->|→)\s*(.+?)\s*(?:->|→)\s*(.+?)\s*$")
PARTS = ["Idea", "Curiosity", "Defects", "2150 object", "Evolution", "Step by step", "Why it looks like this", "Strongest image"]
CURIOSITY = ["Belief", "Question", "Clue", "Answer", "Turn", "Objection"]
# Parole che nominano una magia invece di mostrare che cosa succede.
EMPTY = re.compile(r"\b(smart|intelligent|ai|a\.i\.|algorithms?|nano\w*|quantum|high-tech|futuristic|advanced)\b", re.I)
STOP = set("the a an of to in on is are and your you it its that with no not by for from at too still again one".split())


def keys(t):
    return {re.sub(r"(ing|ed|es|s|e)$", "", w) for w in re.findall(r"[a-z]+", t.lower()) if w not in STOP}


def steps(table):
    """Righe di '## Step by step': numero del passo e le altre tre celle."""
    rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in table.splitlines() if r.strip().startswith("|")]
    return [r for r in rows if re.fullmatch(r"\d+", r[0])]


def check_steps(ep, table, links):
    rows, bad = steps(table), []
    if [int(r[0]) for r in rows] != list(range(len(links) + 1)):
        return [f"'## Step by step' deve avere una riga per stato, da 0 (oggi) a {len(links)}, come le migliorie in '## Evolution'"]
    p = o.episode_dir(ep) / "facts.md"
    facts = parse_facts(p) if p.is_file() else {}
    for r, kind in zip(rows, ["present", *(x[0] for x in links)]):
        if len(r) != 4 or not all(r):
            bad.append(f"passo {r[0]}: servono quattro celle piene (passo, che cosa cambia, che cosa si vede, prova)")
            continue
        refs = re.findall(r"\bF\d+\b", r[3])
        if kind == "present" and not refs:
            bad.append(f"passo {r[0]}: è [present], quindi in 'Prova' serve il codice di un fatto, es. F2")
        if kind == "future" and not re.search("immaginat", r[3], re.I):
            bad.append(f"passo {r[0]}: è [future], quindi in 'Prova' scrivi 'immaginato'")
        bad += [f"passo {r[0]}: il fatto {f} non è in facts.md" for f in refs if f not in facts]
    bad += [f"facts.md, {f}: servono due fonti da siti diversi, trovate {len(h)}" for f, h in facts.items() if len(h) < 2]
    return bad


def check_why(table, n):
    """Ogni tratto dell'oggetto finale deve nascere da un passo: ciò che non ha un perché è decorazione."""
    rows, bad = [], []
    for r in table.splitlines():
        c = [x.strip() for x in r.strip().strip("|").split("|")]
        if r.strip().startswith("|") and not set(r.strip()) <= set("|-: ") and not c[0].lower().startswith("che cosa si vede"):
            rows.append(c)
    if len(rows) < 4:
        bad.append(f"'## Why it looks like this': {len(rows)} tratti, servono almeno 4")
    for c in rows:
        if len(c) != 3 or not all(c):
            bad.append(f"tratto '{c[0]}': servono tre celle piene (che cosa si vede, passo, perché)")
        elif not (nums := [int(x) for x in re.findall(r"\d+", c[1])]) or max(nums) > n:
            bad.append(f"tratto '{c[0]}': indica il numero del passo che lo ha creato, da 0 a {n}")
    if not any(c[0].lower().startswith("appoggio") for c in rows):
        bad.append("in '## Why it looks like this' manca la riga 'Appoggio': che cosa regge l'oggetto")
    return bad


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
    if len(sec.get("Idea", "").split()) > 30:
        bad.append(f"'## Idea' ha {len(sec['Idea'].split())} parole: massimo 30, altrimenti non è ancora un'idea sola")
    cur = sec.get("Curiosity", "")
    bad += [f"in '## Curiosity' manca '{x}'" for x in CURIOSITY if cur and not re.search(rf"(?m)^- \*\*{x}:\*\* *\S", cur)]
    defects = [x for x in sec.get("Defects", "").splitlines() if re.match(r"\s*-\s+\S", x)]
    bad += [f"difetto senza gesto di rimedio: '{x.strip()[:60]}'. Formato: - difetto → gesto" for x in defects if not re.search("->|→", x)]
    if sum("SCELTO" in x for x in defects) < 2:
        bad.append("segna con SCELTO almeno 2 difetti, quelli usati nella catena")
    links = []
    for line in sec.get("Evolution", "").splitlines():
        if re.match(r"^\s*\d+\.", line):
            g = LINE.match(line)
            links.append(g.groups()) if g else bad.append(f"riga non leggibile: '{line.strip()}'. Formato: 1. [present] difetto -> miglioria -> nuovo limite")
    for i, block in enumerate(re.split(r"(?m)^\s*\d+\.\s*(?=\[)", sec.get("Evolution", ""))[1:], 1):
        for name, ask in (("Why", "perché serve"), ("Technology", "quale tecnologia usa e come funziona"), ("Better", "che cosa migliora per chi lo usa")):
            m = re.search(rf"(?m)^\s*-\s*{name}:\s*(.+)$", block)
            if not m or len(m[1].split()) < (8 if name == "Technology" else 4):
                bad.append(f"miglioria {i}: manca o è troppo breve la riga '- {name}: …' ({ask})")
            elif w := EMPTY.search(m[1]):
                bad.append(f"miglioria {i}, {name}: '{w[0]}' non spiega nulla. Scrivi come funziona")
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
    for i, x in enumerate(links, 1):
        w = EMPTY.search(x[2])
        if w:
            bad.append(f"miglioria {i}: '{w[0]}' non spiega nulla. Scrivi che cosa si muove, si piega, si scalda o sparisce")
    if sec.get("Step by step") and links:
        bad += check_steps(ep, sec["Step by step"], links)
    if sec.get("Why it looks like this") and links:
        bad += check_why(sec["Why it looks like this"], len(links))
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
