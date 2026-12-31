#!/usr/bin/env python3
"""Verifica la catena causale scritta in script.md: ogni soluzione deve creare il problema dopo.

Legge la sezione '## Chain', una riga per anello:
  1. [past] cold ground -> raise it on legs -> hard wood (s01-s04)
Il problema che apre un anello deve riprendere almeno una parola del problema che chiude il precedente:
se non succede, l'anello si può togliere senza rompere la storia, quindi va tolto o riscritto.
Controlla anche che l'oggetto del futuro non usi lo stesso principio degli ultimi tre episodi consegnati.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "otto-produce/scripts"))
import ottolib as o

LINK = re.compile(r"^\s*\d+\.\s*\[(past|present|future)\]\s*(.+?)\s*(?:->|→)\s*(.+?)\s*(?:->|→)\s*(.+?)\s*\((s\d\d(?:\s*-\s*s\d\d)?)\)\s*$")
STOP = set("the a an of to in on is are and your you it its that with no not by for from at too still again".split())

GENERIC = {"object", "future", "living", "smart", "new", "last", "without", "has", "wa", "2050", "2150"}


def keys(t):
    return {re.sub(r"(ing|ed|es|s|e)$", "", w) for w in re.findall(r"[a-z]+", t.lower()) if w not in STOP}


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    a = ap.parse_args()
    sc = o.load_scenes(a.episode)
    p = o.episode_dir(a.episode) / "script.md"
    if not p.is_file():
        raise o.OttoError(f"Manca {o.rel(p)}: scrivi la catena prima delle frasi.")
    m = re.search(r"(?ms)^## Chain\s*$(.*?)(?=^## |\Z)", p.read_text("utf8"))
    if not m:
        raise o.OttoError(f"In {o.rel(p)} manca la sezione '## Chain'.")
    links, bad = [], []
    for line in m.group(1).splitlines():
        if re.match(r"^\s*\d+\.", line):
            g = LINK.match(line)
            if g:
                links.append(g.groups())
            else:
                bad.append(f"riga non leggibile: '{line.strip()}'. Formato: 1. [past] problema -> soluzione -> nuovo problema (s01-s03)")
    ids = [s["id"] for s in sc["scenes"]]
    period = {s["id"]: s["period"] for s in sc["scenes"]}
    for prev, cur in zip(links, links[1:]):
        if not keys(prev[3]) & keys(cur[1]):
            bad.append(f"anello spezzato: '{prev[3]}' non porta a '{cur[1]}'. Riprendi la stessa parola o togli l'anello.")
    covered = set()
    for per, prob, sol, new, span in links:
        ends = re.findall(r"s\d\d", span)
        if any(e not in ids for e in ends):
            bad.append(f"'{prob}': le scene {span} non esistono")
            continue
        chunk = ids[ids.index(ends[0]): ids.index(ends[-1]) + 1]
        covered |= set(chunk)
        if per not in {period[c] for c in chunk}:
            bad.append(f"'{prob}': dichiarato {per}, ma le scene {span} sono {', '.join(sorted({period[c] for c in chunk}))}")
    past = [x for x in links if x[0] == "past"]
    fut = [x for x in links if x[0] == "future"]
    if o.today(sc):
        now = [x for x in links if x[0] == "present"]
        if not links or links[0][0] == "future":
            bad.append("il primo anello deve partire dall'oggetto di oggi: [present]")
        if not 4 <= len(links) <= 6:
            bad.append(f"{len(links)} migliorie: ne servono da 4 a 6")
        if len(now) < 1 or len(fut) < 2:
            bad.append(f"{len(now)} migliorie reali e {len(fut)} immaginate: servono almeno 1 [present] e 2 [future]")
    elif not 3 <= len(past) <= 6:
        bad.append(f"{len(past)} anelli nel passato: ne servono da 3 a 6 (obiettivo 4-5)")
    if not o.today(sc) and not 2 <= len(fut) <= 3:
        bad.append(f"{len(fut)} anelli nel futuro: ne servono 2 o 3")
    loose = [i for i in ids if i not in covered and period[i] != "present"]
    if loose:
        bad.append(f"scene fuori dalla catena: {', '.join(loose)}. Collegale a un anello o toglile.")
    openings = re.search(r"(?ms)^## Openings\s*$(.*?)(?=^## |\Z)", p.read_text("utf8"))
    n_open = len(re.findall(r"(?m)^\s*\d+\.", openings.group(1))) if openings else 0
    if n_open < 5:
        bad.append(f"{n_open} aperture in '## Openings': ne servono 5 con meccanismi diversi")
    # Due oggetti di fila con lo stesso principio (letto d'aria, porta d'aria) sembrano la stessa idea.
    mine = keys(sc["future_object"]["name"] or "") - keys(a.episode.replace("-", " ")) - GENERIC
    for name, old in o.history(a.episode)[:3]:
        same = mine & (keys(old["future_object"]["name"] or "") - GENERIC)
        if same:
            bad.append(f"oggetto del futuro simile a '{name}': \"{old['future_object']['name']}\" e \"{sc['future_object']['name']}\" hanno in comune '{', '.join(sorted(same))}'. Cambia il principio, non solo il nome")
    if bad:
        print(f"CATENA DA SISTEMARE: {len(bad)} problemi", file=sys.stderr)
        for b in bad:
            print(f"  - {b}", file=sys.stderr)
        return 1
    print(f"OK catena: {len(links)} anelli, di cui {len(fut)} nel futuro, {n_open} aperture")


if __name__ == "__main__":
    o.main(run)
