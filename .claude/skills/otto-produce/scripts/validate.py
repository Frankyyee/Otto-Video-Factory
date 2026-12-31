#!/usr/bin/env python3
"""Controlla scenes.json: schema, parole, fatti, periodi, stranezze, tempi, file."""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ottolib as o

STAGES = ["director", "voice", "art", "hook"]
PERIODS = ["past", "present", "future"]


def parse_facts(p: Path) -> dict:
    """facts.md: un titolo '## F1 …' per fatto, con i link alle fonti sotto."""
    if not p.is_file():
        raise o.OttoError(f"Manca {o.rel(p)}. otto-director deve elencare i fatti con almeno due fonti ciascuno.")
    facts = {}
    for block in re.split(r"(?m)^##\s+(?=F\d+\b)", p.read_text("utf8"))[1:]:
        fid = re.match(r"F\d+", block).group(0)
        hosts = {urlparse(u).netloc.lower().removeprefix("www.") for u in re.findall(r"https?://[^\s)>\]]+", block)}
        facts[fid] = hosts
    return facts


def check(ep: str, stage: str) -> list:
    sc = o.load_scenes(ep)
    d, cfg, bad = o.episode_dir(ep), o.config(), []
    try:
        import jsonschema
    except ImportError:
        raise o.OttoError("Manca il pacchetto jsonschema. Installa le dipendenze: "
                          "python3 -m pip install -r .claude/skills/otto-produce/assets/requirements.txt")
    schema = json.loads((Path(__file__).resolve().parents[1] / "assets/scenes.schema.json").read_text("utf8"))
    for e in sorted(jsonschema.Draft202012Validator(schema).iter_errors(sc), key=lambda e: list(map(str, e.path))):
        bad.append(f"schema, {'/'.join(map(str, e.path)) or 'radice'}: {e.message}")
    if bad:
        return bad  # con lo schema rotto gli altri controlli darebbero errori fuorvianti

    if sc["id"] != ep:
        bad.append(f"id è '{sc['id']}' ma la cartella si chiama '{ep}': devono coincidere")
    W = cfg["words"]
    total = sum(o.word_count(t) for _, _, t in o.units(sc))
    if not W["min"] <= total <= W["max"]:
        diff = W["min"] - total if total < W["min"] else total - W["max"]
        bad.append(f"narrazione di {total} parole, deve stare tra {W['min']} e {W['max']}: "
                   f"{'aggiungine' if total < W['min'] else 'togline'} {diff}")
    n = o.word_count(sc["hook"]["line"])
    if n > W["hook_max"]:
        bad.append(f"apertura di {n} parole, massimo {W['hook_max']}: deve stare in 5 secondi")

    ids = [s["id"] for s in sc["scenes"]]
    if len(set(ids)) != len(ids):
        bad.append("ci sono scene con lo stesso id")
    new = o.today(sc)
    order = [PERIODS.index(s["period"]) for s in sc["scenes"]]
    if new:
        if order.count(0) > 1:
            bad.append(f"{order.count(0)} scene nel passato: la storia parte da oggi, al massimo una serve a spiegare un difetto")
        if order[0] != 1:
            bad.append("la prima scena deve mostrare l'oggetto di oggi (period: present)")
        rest = [x for x in order if x]
        if rest != sorted(rest) or (0 in order and 2 in order and order.index(0) > order.index(2)):
            bad.append("i periodi non sono in ordine: prima present, poi future")
        if not {1, 2} <= set(order):
            bad.append("servono sia scene present sia scene future")
    elif order != sorted(order):
        bad.append("i periodi non sono in ordine past, present, future")
    if not new and len(set(order)) < 3:
        bad.append(f"manca un periodo: {', '.join(p for i, p in enumerate(PERIODS) if i not in order)}")

    facts = parse_facts(d / "facts.md")
    for s in sc["scenes"]:
        refs = s.get("fact_refs", [])
        if not refs and (s["period"] == "past" or new and s["period"] == "present" and s["template"] != "time-jump"):
            bad.append(f"{s['id']}: scena {s['period']} senza fact_refs. Ciò che esiste davvero va dimostrato")
        bad += [f"{s['id']}: il fatto {r} non è in facts.md" for r in refs if r not in facts]
        kw = s.get("key_word")
        if kw and o.norm(kw) not in [o.norm(w) for w in s["narration"].split()]:
            bad.append(f"{s['id']}: key_word '{kw}' non compare nella narrazione")
    bad += [f"{f}: servono due fonti da siti diversi, trovate {len(h)}" for f, h in facts.items() if len(h) < 2]

    if o.explained(sc):
        T = [s for s in sc["scenes"] if s.get("tech")]
        if len(T) < 4:
            bad.append(f"{len(T)} scene con il campo tech: ne servono almeno 4, una per miglioria. Guida: otto-director/references/perche-e-tecnologia.md")
        for s in T:
            if o.norm(s["tech"]["word"]) not in [o.norm(w) for w in s["narration"].split()]:
                bad.append(f"{s['id']}: la tecnologia '{s['tech']['name']}' non si sente. La parola '{s['tech']['word']}' non è nella narrazione")
            if s["tech"]["status"] != "imagined" and not s.get("fact_refs"):
                bad.append(f"{s['id']}: tecnologia dichiarata {s['tech']['status']} senza fact_refs")
        bad += [f"{s['id']}: una scena fix-snap mostra una soluzione, quindi deve avere il campo tech" for s in sc["scenes"] if s["template"] == "fix-snap" and not s.get("tech")]

    future = {s["id"] for s in sc["scenes"] if s["period"] == "future"}
    for x in sc["future_object"]["strange_details"]:
        for r in x["explained_by"]:
            if r not in ids:
                bad.append(f"stranezza '{x['detail']}': la scena {r} non esiste")
            elif not new and r not in future:
                bad.append(f"stranezza '{x['detail']}': la scena {r} non è nel futuro, quindi non può spiegarla")

    level = min(STAGES.index(stage), 1) if o.is_film(ep, sc) else STAGES.index(stage)  # un film non ha disegni né apertura separati
    if level >= 1:
        bad += timing(sc, cfg, d)
    if level >= 2:
        for uid, u, _ in o.units(sc):
            if uid == "hook":
                continue
            if not u.get("assets"):
                bad.append(f"{uid}: nessuna immagine in assets")
            bad += [f"{uid}: manca il file {a}" for a in u.get("assets", []) if not (o.root() / a).is_file()]
    if level >= 3:
        clip = sc["hook"].get("clip")
        if not clip or not (o.root() / clip).exists():
            bad.append("hook.clip manca o il file non esiste: esegui otto-hook")
    return bad


def timing(sc, cfg, d) -> list:
    bad, prev_end, last_word = [], 0.0, 0.0
    for uid, u, text in o.units(sc):
        if u.get("start") is None or u.get("end") is None or not u.get("words"):
            bad.append(f"{uid}: mancano i tempi. Esegui otto-voice")
            continue
        gap = u["start"] - prev_end
        if gap > 1.2:
            bad.append(f"{uid}: buco di {gap:.2f}s prima della scena (massimo 1,2)")
        if gap < -0.001:
            bad.append(f"{uid}: si sovrappone di {-gap:.2f}s alla scena prima")
        prev_end = u["end"]
        t = last_word
        for w in u["words"]:
            if w["start"] < t - 0.001 or w["end"] < w["start"]:
                bad.append(f"{uid}: la parola '{w['text']}' ha tempi non crescenti ({w['start']}-{w['end']})")
                break
            t = w["end"]
        if u["words"][0]["start"] < u["start"] - 0.001 or t > u["end"] + 0.001:
            bad.append(f"{uid}: le parole escono dalla scena ({u['start']}-{u['end']})")
        if len(u["words"]) != len(text.split()):
            bad.append(f"{uid}: {len(u['words'])} parole con tempi, ma il testo ne ha {len(text.split())}")
        last_word = t
        a = u.get("audio")
        if a and not (o.root() / a).is_file():
            bad.append(f"{uid}: manca l'audio {a}")
    V = cfg["video"]
    if not bad and not V["min_seconds"] <= prev_end <= V["max_seconds"]:
        bad.append(f"durata {prev_end:.1f}s fuori da {V['min_seconds']}-{V['max_seconds']}")
    return bad


def run():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("episode", help="nome della cartella in episodes/, es. bed")
    ap.add_argument("--stage", choices=STAGES, default="director",
                    help="quali campi devono già esserci: director (solo testo), voice (+tempi), art (+immagini), hook (+apertura)")
    a = ap.parse_args()
    bad = check(a.episode, a.stage)
    if bad:
        print(f"NON VALIDO: {len(bad)} problemi in episodes/{a.episode}/scenes.json", file=sys.stderr)
        for b in bad:
            print(f"  - {b}", file=sys.stderr)
        return 1
    sc = o.load_scenes(a.episode)
    print(f"OK {a.episode} ({a.stage}): {len(sc['scenes'])} scene, "
          f"{sum(o.word_count(t) for _, _, t in o.units(sc))} parole")


if __name__ == "__main__":
    o.main(run)
