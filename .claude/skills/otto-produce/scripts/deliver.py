#!/usr/bin/env python3
"""Prepara final/: video.mp4, cover.png e post.md. Aggiorna continuity.md e topics.md. Non pubblica nulla."""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2] / "otto-animate/scripts")]
import compose as c
from compose import o


def section(text, name):
    m = re.search(rf"(?ms)^## {name}\s*\n(.*?)(?=^## |\Z)", text)
    return m[1].strip() if m else ""


def post(sc, script):
    P = section(script, "Post")
    desc = re.search(r"(?m)^Description:\s*(.+)$", P)
    tags = re.findall(r"#\w+", (re.search(r"(?m)^Hashtags:\s*(.+)$", P) or [""])[0])
    if not desc or not tags:
        raise o.OttoError("In script.md manca la sezione '## Post' con le righe 'Description:' e 'Hashtags:'. La scrive otto-director.")
    if len(tags) > 5:
        raise o.OttoError(f"{len(tags)} hashtag in script.md, massimo 5.")
    return f"""# {sc['title']}

{desc[1]}

The future shown here is imagined.

{' '.join(tags)}

---

**Promemoria prima di pubblicare** (non fa parte del testo)
- Il futuro mostrato è immaginato: la nota sopra deve restare nella descrizione.
- Attiva l'etichetta "contenuto generato con AI" della piattaforma: voce e immagini sono sintetiche.
- Apri i link di `facts.md` segnati come da verificare.
"""


def continuity(ep, sc, script):
    p = o.root() / "brand/continuity.md"
    chosen = re.search(r"(?m)^\d+\.\s*([^:]+):.*SCELTA", section(script, "Openings"))
    last = re.split(r"(?<=[.!?])\s+", sc["closing"]["line"].strip())[-1]
    jump = next((s for s in sc["scenes"] if s["template"] == "time-jump"), None) if o.today(sc) else None
    turn = (jump or next((s for s in sc["scenes"] if s["period"] != "past"), sc["scenes"][-1]))["narration"]
    cell = lambda x: x.replace("|", "/").strip()
    shot = "film" if o.is_film(ep, sc) else "inquadratura " + json.loads((o.episode_dir(ep) / "hook/hook.json").read_text())["variant"]
    row = f"| {ep} | {cell(sc['future_object']['name'])} | {cell(chosen[1]) if chosen else '-'} | {cell(re.split(r'(?<=[.!?])\s+', turn)[-1])} | {shot} | {cell(last)} |"
    L = p.read_text("utf8").rstrip().split("\n")
    i = next((k for k, x in enumerate(L) if x.startswith(f"| {ep} |")), None)
    if i is not None:
        L[i] = row
    else:
        t = max((k for k, x in enumerate(L) if x.startswith("|")), default=len(L) - 1)
        L.insert(t + 1, row)
    p.write_text("\n".join(L) + "\n", "utf8")


def run():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("episode")
    a = ap.parse_args()
    ep, sc, d = a.episode, o.load_scenes(a.episode), o.episode_dir(a.episode)
    video = d / "composition/renders/video.mp4"
    if not video.is_file() or not (d / "qc.md").is_file():
        raise o.OttoError("Mancano il video o qc.md: completa prima montaggio e controllo.")
    if "DA SISTEMARE" in (d / "qc.md").read_text("utf8"):
        raise o.OttoError("qc.md segnala controlli non superati: correggili prima della consegna.")
    script, F = (d / "script.md").read_text("utf8"), d / "final"
    text = post(sc, script)  # prima i controlli, poi le copie
    F.mkdir(exist_ok=True)
    tmp = F / "video.partial.mp4"
    shutil.copy(video, tmp); tmp.replace(F / "video.mp4")
    # Copertina: Otto e l'oggetto, senza sottotitoli.
    if o.is_film(ep, sc):
        import film
        comp, _, _ = film.build(ep)
        t = sc["hook"]["words"][-1]["start"]  # l'apertura è completa e la camera non è ancora partita
        shutil.copy(film.frames(comp, [t], comp / "frames/cover", 1, clean=True)[0], F / "cover.png")
    else:
        E = json.loads((d / "hook/hook.json").read_text())["enter"]
        comp = c.excerpt(ep, d / "hook/cover", [("hook", 0, sc["hook"]["end"], (d / "hook/hook.html").read_text("utf8"))], 0, sc["hook"]["end"])
        shutil.copy(c.shots(comp, [E["go"] - 0.12], d / "hook/cover/frames")[0], F / "cover.png")
    (F / "post.md").write_text(text, "utf8")
    continuity(ep, sc, script)
    t = o.root() / "topics.md"
    t.write_text(re.sub(rf"(?m)^- \[ \] ({re.escape(ep.replace('-', ' '))})(?=\s*(?:$|[:(]))", r"- [x] \1", t.read_text("utf8")), "utf8")
    print(f"OK consegna: {o.rel(F)}/video.mp4, cover.png, post.md")


if __name__ == "__main__":
    o.main(run)
