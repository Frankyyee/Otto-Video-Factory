#!/usr/bin/env python3
"""Controlla la composizione e la trasforma in MP4.

  render.py bed                 controllo + video completo in composition/renders/video.mp4
  render.py bed --check-only    solo i controlli di HyperFrames
  render.py bed --quality draft     prova veloce; looks e delivery per la consegna
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compose import o


def check(comp):
    r = o.hf(["check", "--json"], cwd=comp, check=False, timeout=900)
    text = r.stdout[r.stdout.find("{"):] if "{" in r.stdout else ""
    try:
        data = json.JSONDecoder().raw_decode(text)[0]
    except ValueError:
        raise o.OttoError(f"hyperframes check non ha risposto in JSON:\n{(r.stdout + r.stderr)[-800:]}")
    o.write_json(comp / "check.json", data)
    return data


def problems(data):
    """Tutti i rilievi, ovunque HyperFrames li metta, come (gravità, codice, messaggio)."""
    out = []

    def walk(x):
        if isinstance(x, dict):
            if "severity" in x and ("message" in x or "code" in x):
                out.append((x["severity"], x.get("code") or x.get("ruleId") or "", x.get("message", "")))
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(data)
    return list(dict.fromkeys(out))


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    ap.add_argument("--quality", choices=["draft", "looks", "delivery"], help="predefinita: video.quality in config.json")
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--skip-check", action="store_true", help="solo se il controllo è appena passato")
    a = ap.parse_args()
    comp = o.episode_dir(a.episode) / "composition"
    if not (comp / "index.html").is_file():
        raise o.OttoError(f"Manca la composizione: esegui prima build.py {a.episode}")
    if not a.skip_check:
        P = problems(check(comp))
        err = [p for p in P if p[0] == "error"]
        for s, code, msg in P:
            if s == "error":
                print(f"  - {code}: {msg[:400]}", file=sys.stderr)
        print(f"{'ERRORI' if err else 'OK'} check: {len(err)} errori, {len([p for p in P if p[0] == 'warning'])} avvisi (dettagli in {o.rel(comp / 'check.json')})")
        if err or a.check_only:
            return 1 if err else 0
    out = comp / "renders/video.mp4"
    out.parent.mkdir(exist_ok=True)
    tmp, t0 = out.with_name("video.partial.mp4"), time.time()
    o.hf(["render", "--quality", a.quality or o.config()["video"].get("quality", "looks"), "-w", min(4, os.cpu_count() or 1), "-o", tmp], cwd=comp, timeout=3600)
    if not tmp.is_file():
        raise o.OttoError("Il render è finito ma non ha creato il file. Controlla lo spazio su disco e riprova.")
    tmp.replace(out)  # il video precedente resta valido finché il nuovo non è completo
    print(f"OK render: {o.rel(out)} in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    o.main(run)
