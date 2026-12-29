#!/usr/bin/env python3
"""Controlla gli SVG: colori solo da palette, gruppi richiesti dal modello, peso, niente testo né immagini.

Uso: lint_svg.py <episodio>   oppure   lint_svg.py percorso/file.svg [altri file]
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svgkit import SVG, ET, expand, names, o

# Cosa deve contenere ogni scena perché il modello possa animarla.
ROLES = {
    "object-build": [("almeno 3 gruppi part-1, part-2, part-3…", lambda n: len([x for x in n if re.fullmatch(r"part-\d+", x)]) >= 3)],
    "problem-hit": [("obj (l'oggetto colpito)", lambda n: "obj" in n), ("threat (la causa, in blu)", lambda n: "threat" in n)],
    "fix-snap": [("obj", lambda n: "obj" in n), ("fix (la soluzione)", lambda n: "fix" in n)],
    "cutaway": [("inside (l'interno)", lambda n: "inside" in n),
                ("1 o 2 gruppi callout-1, callout-2", lambda n: 1 <= len([x for x in n if re.fullmatch(r"callout-\d+", x)]) <= 2)],
    "time-jump": [(k, lambda n, k=k: k in n) for k in ("obj", "world-a", "world-b")],
    "future-2050": [("obj", lambda n: "obj" in n)],
    "end-loop": [("obj (l'oggetto del 2050)", lambda n: "obj" in n)],
}
VERBS = "drop rise slide pop grow growx fade wipe draw move rot scale dim out morph bend bob drift breathe sway jitter spin turn pulse flow".split()
ACT = re.compile(r"^([a-z]+)(?:\(([^)]*)\))?(?:@(key|start|end|word:[a-z0-9']+|[\d.]+%|[\d.]+)\s*(?:[+-]\s*[\d.]+)?)?(?:~[\d.]+)?$", re.I)


def tokens():
    return set(re.findall(r"^\s*(--[\w-]+):", (o.root() / "brand/tokens.css").read_text(), re.M))


def lint(path: Path, template=None, unit=None):
    bad, warn = [], []
    root, _ = expand(path)
    allowed = tokens()
    template = template or root.get("data-template")  # per controllare un disegno fuori da un episodio
    if root.get("viewBox") != "0 0 1080 1920" and template:
        bad.append('viewBox deve essere "0 0 1080 1920": le scene condividono la stessa inquadratura')
    seen = set()
    for e in root.iter():
        tag = e.tag.split("}")[-1]
        if tag in ("text", "tspan", "image", "foreignObject", "script", "style", "animate", "animateTransform"):
            bad.append(f"<{tag}> non ammesso: testo e movimento li aggiunge il montaggio, le immagini non si incorporano")
        i = e.get("id")
        if i:
            if i in seen:
                bad.append(f"id ripetuto: {i}")
            seen.add(i)
        for k, v in e.attrib.items():
            if k in ("fill", "stroke", "stop-color", "flood-color", "style"):
                if re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(", re.sub(r"url\([^)]*\)", "", v)):
                    bad.append(f"colore scritto a mano ({v}): usa una variabile di brand/tokens.css")
                for name in re.findall(r"var\((--[\w-]+)", v):
                    if name not in allowed:
                        bad.append(f"{name} non esiste in brand/tokens.css")
                if k in ("fill", "stroke", "stop-color") and not re.match(r"^(none|var\(|url\()", v):
                    bad.append(f"{k}=\"{v}\": usa var(--…), none o url(#…)")
        if tag == "path":
            for a in ("d", "data-to"):
                cmds = set(re.findall(r"[A-Za-z]", re.sub(r"[eE]-?\d+", "", e.get(a, "")))) - set("MLHVCQZ")
                if cmds:
                    bad.append(f"path con comandi {''.join(sorted(cmds))}: usa solo M L H V C Q Z maiuscoli, altrimenti pieghe e fusioni non funzionano")
        for act in filter(None, (x.strip() for x in e.get("data-act", "").split(";"))):
            m = ACT.match(act)
            if not m or m[1] not in VERBS:
                bad.append(f"data-act non valido: '{act}'. Verbi: {', '.join(VERBS)}")
            elif unit and m[3] and m[3].lower().startswith("word:"):
                text = unit.get("narration") or unit.get("line") or ""
                if o.norm(m[3][5:]) not in [o.norm(w) for w in text.split()]:
                    bad.append(f"'{act}': la parola non è nella narrazione \"{text}\"")
    size = len(ET.tostring(root))
    if size > 300_000:
        bad.append(f"pesa {size // 1000} KB con i pezzi inclusi, massimo 300: semplifica i tracciati")
    if template:
        n = names(root)
        bad += [f"modello {template}: manca {what}" for what, ok in ROLES[template] if not ok(n)]
    return sorted(set(bad)), warn


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", nargs="+", help="episodio oppure file .svg")
    a = ap.parse_args()
    jobs = []
    for t in a.target:
        if t.endswith(".svg"):
            jobs.append((Path(t), None, None))
            continue
        sc = o.load_scenes(t)
        for u in [*sc["scenes"], {**sc["closing"], "id": "closing"}]:
            if not u["assets"]:
                raise o.OttoError(f"{u['id']} non ha immagini in scenes.json: registrale con library.py assign {t}")
            jobs.append((o.root() / u["assets"][0], u["template"], u))
            jobs += [(o.root() / p, None, None) for p in u["assets"][1:]]
    fail = 0
    for path, tpl, unit in jobs:
        bad, _ = lint(path, tpl, unit)
        fail += bool(bad)
        for b in bad:
            print(f"  - {o.rel(path)}: {b}", file=sys.stderr)
    print(f"{'DA CORREGGERE' if fail else 'OK'} svg: {len(jobs) - fail}/{len(jobs)} a posto", file=sys.stderr if fail else sys.stdout)
    return 1 if fail else 0


if __name__ == "__main__":
    o.main(run)
