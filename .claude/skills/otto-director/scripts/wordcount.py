#!/usr/bin/env python3
"""Conta le parole di un episodio e stima la durata, scena per scena."""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "otto-produce/scripts"))
import ottolib as o

# Misurati sulla voce draft (am_onyx a velocità 0.86): secondi per parola e per pausa di fine frase.
SEC_PER_WORD, SEC_PER_STOP, LINE_GAP = 0.30, 0.34, 0.30
BANNED = ["did you know", "let's explore", "imagine", "in conclusion"]


def estimate(text: str) -> float:
    return o.word_count(text) * SEC_PER_WORD + len(re.findall(r"[.!?]", text)) * SEC_PER_STOP


def run():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("episode")
    a = ap.parse_args()
    sc, cfg, bad, total, words = o.load_scenes(a.episode), o.config(), [], 0.0, 0
    for uid, _, text in o.units(sc):
        n, t = o.word_count(text), estimate(text)
        dur = cfg["video"]["hook_seconds"] if uid == "hook" else t + LINE_GAP
        total += dur
        words += n
        note = ""
        if uid != "hook" and dur < 1.6:
            note = "  < corta: uniscila a una vicina, sotto 1,6 s l'immagine non si legge"
        if dur > 8:
            note = "  < lunga: dividila, oltre 8 s serve un secondo cambio visivo"
        print(f"{uid:8} {n:3} parole  ~{dur:4.1f}s{note}")
        for s in re.split(r"(?<=[.!?])\s+", text):
            if o.word_count(s) > 14:
                bad.append(f"{uid}: frase di {o.word_count(s)} parole, massimo 14 (obiettivo 4-12): '{s}'")
        bad += [f"{uid}: espressione vietata '{b}'" for b in BANNED if re.search(rf"\b{re.escape(b)}\b", text.lower())]
    total += cfg["video"]["end_tail_seconds"] + 1.0  # coda finale e due pause lunghe
    W, V = cfg["words"], cfg["video"]
    print(f"TOTALE   {words:3} parole  ~{total:4.1f}s  (obiettivo {W['min']}-{W['max']} parole, {V['min_seconds']}-{V['max_seconds']}s)")
    if not W["min"] <= words <= W["max"]:
        bad.append(f"{words} parole: devono stare tra {W['min']} e {W['max']}")
    if not V["min_seconds"] - 2 <= total <= V["max_seconds"] + 2:
        bad.append(f"durata stimata {total:.0f}s fuori obiettivo")
    for b in bad:
        print(f"  - {b}", file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    o.main(run)
