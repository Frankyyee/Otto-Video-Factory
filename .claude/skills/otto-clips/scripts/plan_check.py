#!/usr/bin/env python3
"""Controlla production.md: ogni scena ha un metodo, ogni clip è completa, il prompt è usabile, i costi tornano.

  plan_check.py <episodio>            controllo per approvare il copione (i costi possono essere 'da leggere')
  plan_check.py <episodio> --spesa    prima di chiedere il sì: tutti i costi letti negli ultimi 7 giorni
"""
import argparse
import datetime as dt
import math
import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "otto-produce/scripts"))
import ottolib as o

METHODS = ("casa", "libreria", "immagine+casa", "clip")
CLIP = ("Modello", "Durata", "Immagine di partenza", "Prompt", "Scarta se", "Costo", "Alternativa gratuita")
IMAGE = ("Prompt", "Movimento in casa", "Costo", "Alternativa gratuita")
BANNED = ("photorealistic", "realistic", "4k", "8k", "3d render", "cinematic lighting", "epic", "dynamic", "hyper-detailed")
CAMERA = re.compile(r"\b(camera|push[- ]in|pull[- ]back|dolly|pan|tilt)\b", re.I)
LOCK = re.compile(r"(as in|match\w*|from) the (first|start\w*|reference) (frame|image)", re.I)


def number(t):
    m = re.search(r"\d+(?:[.,]\d+)?", t or "")
    return float(m[0].replace(",", ".")) if m else None


def fields(body):
    return {m[1].strip(): m[2].strip() for m in re.finditer(r"(?ms)^- \*\*(.+?):\*\*[ \t]*(.*?)(?=^- \*\*|\Z)", body)}


def prompt_problems(p):
    n, low, bad = len(p.split()), p.lower(), []
    if not 30 <= n <= 90:
        bad.append(f"prompt di {n} parole: servono da 30 a 90")
    hit = [w for w in BANNED if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", low)]
    if hit:
        bad.append(f"parole da togliere dal prompt: {', '.join(hit)}")
    if not CAMERA.search(p):
        bad.append("il prompt non dice che cosa fa la camera")
    if not LOCK.search(p):
        bad.append("il prompt non blocca lo stile: aggiungi 'exactly as in the first frame'")
    return bad


def check(ep, spend=False):
    p = o.episode_dir(ep) / "production.md"
    if not p.is_file():
        raise o.OttoError(f"Manca {o.rel(p)}: il director lo scrive con la skill otto-clips prima di approvare il copione.")
    t, bad, warn = p.read_text("utf8"), [], []
    if "TODO" in t:
        bad.append("ci sono ancora TODO")
    sc = o.load_scenes(ep)
    ids = [i for i, _, _ in o.units(sc)]
    words = {i: len(x.split()) for i, _, x in o.units(sc)}
    length = {i: u["end"] - u["start"] for i, u, _ in o.units(sc) if u.get("start") is not None and u.get("end") is not None}
    rows = {}
    for line in t.splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if line.strip().startswith("|") and c[0] in ids:
            if len(c) != 6:
                bad.append(f"{c[0]}: la riga ha {len(c)} colonne, ne servono 6 (Scena, Metodo, Perché, Luce, Importanza, Costo)")
            else:
                rows[c[0]] = c
    miss = [i for i in ids if i not in rows]
    if miss:
        bad.append(f"scene senza riga valida nella tabella: {', '.join(miss)}")
    sec = {m[1].strip(): fields(m[2]) for m in re.finditer(r"(?ms)^## ([^\n]+)\n(.*?)(?=^## |\Z)", t)}
    total, unread = 0.0, []

    def cost(name, text):
        nonlocal total
        v = None if "da leggere" in text.lower() else number(text)
        if v is None:
            unread.append(name)
        else:
            total += v

    def fresh(name, f):
        if not spend or number(f.get("Costo", "")) == 0:
            return
        try:
            age = (dt.date.today() - dt.date.fromisoformat(f.get("Costo letto il", "")[:10])).days
            if not 0 <= age <= 7:
                bad.append(f"{name}: costo letto {age} giorni fa, rileggilo")
        except ValueError:
            bad.append(f"{name}: manca 'Costo letto il', nel formato 2026-12-29")

    for i, c in rows.items():
        method = c[1].strip("`")
        if method not in METHODS:
            bad.append(f"{i}: metodo '{method}' sconosciuto. Usa {', '.join(METHODS)}")
        if not all(c):
            bad.append(f"{i}: c'è una colonna vuota")
        if method in ("casa", "libreria") and number(c[5]) != 0:
            bad.append(f"{i}: '{method}' costa 0, qui c'è '{c[5]}'")
        for kind, names, on in (("Clip", CLIP, method == "clip"), ("Immagine", IMAGE, method == "immagine+casa")):
            f = sec.get(f"{kind} {i}")
            if not on:
                if kind == "Clip" and f:
                    bad.append(f"{i}: c'è una scheda Clip ma il metodo è '{method}'")
                continue
            if not f:
                bad.append(f"{i}: manca la scheda '## {kind} {i}'")
                continue
            empty = [n for n in names if not f.get(n)]
            if empty:
                bad.append(f"{kind} {i}: campi mancanti o vuoti: {', '.join(empty)}")
            cost(f"{kind} {i}", f.get("Costo", ""))
            fresh(f"{kind} {i}", f)
        f = sec.get(f"Clip {i}")
        if method != "clip" or not f:
            continue
        bad += [f"Clip {i}: {x}" for x in prompt_problems(f.get("Prompt", ""))]
        start = f.get("Immagine di partenza", "").strip("`")
        if "DA CREARE" in start.upper():
            g = sec.get(f"Immagine {i}")
            if not g or not g.get("Prompt"):
                bad.append(f"Clip {i}: l'immagine è DA CREARE, serve la scheda '## Immagine {i}' con prompt e costo")
            else:
                cost(f"Immagine {i}", g.get("Costo", ""))
                fresh(f"Immagine {i}", g)
        elif start.upper().startswith("DAL FILM"):
            pass  # il nostro fotogramma: lo ricava clips.py frames, non costa
        elif start and not (o.root() / start.split()[0].strip("`")).is_file():
            bad.append(f"Clip {i}: l'immagine di partenza '{start.split()[0]}' non esiste. Correggi il percorso o scrivi DA CREARE")
        elif start:
            size = Image.open(o.root() / start.split()[0].strip("`")).size
            if size[0] < 720 or size[1] < 1280:
                warn.append(f"Clip {i}: immagine di partenza {size[0]}×{size[1]}, servono almeno 720×1280: chiedi l'originale")
            if abs(size[0] / size[1] - 9 / 16) > 0.02:
                bad.append(f"Clip {i}: l'immagine di partenza non è 9:16 ({size[0]}×{size[1]})")
        # Prima della voce la durata si stima: circa 2,3 parole al secondo, la velocità di bed e door.
        need, sec_ = length.get(i, words[i] / 2.3), number(f.get("Durata", ""))
        if sec_ is not None and (sec_ < 3 or sec_ != int(sec_)):
            bad.append(f"Clip {i}: durata {sec_:g} s, i modelli vogliono secondi interi da 3 in su")
        if sec_ is not None and sec_ + 0.5 < need:
            warn.append(f"Clip {i}: dura {sec_:g} s ma la scena ne dura circa {need:.1f}. Prevedi {math.ceil(need)} s o scrivi come copri il resto")
    clips = [i for i, c in rows.items() if c[1].strip("`") == "clip"]
    if len(clips) > 3:
        bad.append(f"{len(clips)} clip: massimo 3 per episodio")
    fixed = [i for i in clips if i in ("hook", ids[1], "closing")]
    if fixed and not o.is_film(ep):
        bad.append(f"{', '.join(fixed)}: negli episodi a disegni apertura, prima scena e chiusura non possono essere clip")
    lights = {c[3].lower() for c in rows.values()}
    if len(rows) > 6 and len(lights) < 3:
        bad.append(f"solo {len(lights)} luci diverse in tutto il video: ne servono almeno 3")
    if unread and spend:
        bad.append(f"costi non letti: {', '.join(unread)}")
    if bad:
        raise o.OttoError("production.md da sistemare:\n" + "\n".join(f"  - {b}" for b in bad))
    for w in warn:
        print(f"ATTENZIONE: {w}")
    return clips, total, unread


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    ap.add_argument("--spesa", action="store_true")
    a = ap.parse_args()
    clips, total, unread = check(a.episode, a.spesa)
    extra = f", più {len(unread)} costi da leggere" if unread else ""
    print(f"OK piano: {len(clips)} clip ({', '.join(clips) or 'nessuna'}), {total:g} crediti letti, {total * 1.5:g} con le ripetizioni{extra}{'. TOTALE NON ANCORA NOTO' if unread else ''}")


if __name__ == "__main__":
    o.main(run)
