#!/usr/bin/env python3
"""Costruisce l'apertura di 5 secondi: sceglie l'inquadratura e prepara hook/hook.html.

L'inquadratura è quella indicata in scenes.json (hook.variant) oppure, con "auto", la prima non usata
negli ultimi tre episodi consegnati.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / "otto-animate/scripts"))
import compose as c
from compose import o


def recent(ep):
    out = []
    for name, _ in o.history(ep)[:3]:
        p = o.root() / "episodes" / name / "hook/hook.json"
        if p.is_file():
            out.append(json.loads(p.read_text())["variant"])
    return out


def choose(ep, wanted):
    V, used = c.variants(), recent(ep)
    if wanted and wanted != "auto":
        if wanted not in V:
            raise o.OttoError(f"Inquadratura '{wanted}' sconosciuta. Disponibili: {', '.join(V)}.")
        if wanted in used:
            raise o.OttoError(f"'{wanted}' è già negli ultimi tre episodi ({', '.join(used)}). Usa una di: {', '.join(v for v in V if v not in used)}, "
                              "oppure hook.variant = \"auto\".")
        return V[wanted]
    done = json.loads(p.read_text())["variant"] if (p := o.episode_dir(ep) / "hook/hook.json").is_file() else None
    if done in V and done not in used:
        return V[done]  # rifare l'episodio non cambia l'inquadratura senza motivo
    order = ["balcony", "pullback", "lateral", "awakening", "altar", "giant"]
    free = [v for v in order + sorted(set(V) - set(order)) if v in V and v not in used]
    return V[free[0]]


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode", nargs="?")
    ap.add_argument("--variant", help="prova un'inquadratura senza cambiare scenes.json")
    ap.add_argument("--list", action="store_true", help="elenca le inquadrature")
    a = ap.parse_args()
    if a.list:
        for k, v in c.variants().items():
            print(f"{k:10} {v['description']}")
        return
    if not a.episode:
        ap.error("indica l'episodio")
    sc, d = o.load_scenes(a.episode), o.episode_dir(a.episode)
    if sc["mode"] == "final" and not o.config()["spend"]["final_enabled"]:
        raise o.OttoError("La modalità final spende crediti e non è attiva: serve il sì dell'utente al preventivo di otto-produce --final.")
    cards, v = c.plan(a.episode, sc), choose(a.episode, a.variant or sc["hook"]["variant"])
    first, H = cards[0], sc["hook"]["end"]
    data = {"id": "hook", "pre": "hook-", "total": H, "len": H, "variant": v, "lock": c.lock(a.episode),
            "enter": {"key": 3.0, "go": 3.7, "iris": 4.2, "gone": 4.6, "end": round(H - 0.06, 3)},
            "next": {k: first[k] for k in ("id", "template", "len", "key", "words", "cam", "seed", "dust")} | {"pre": "hook-n-", "tag": None}}
    nxt = c.backdrop(first["period"], "hook-n-bg-") + f'<g data-role="art">{c.inner(o.root() / first["art"], "hook-n-")}</g>'
    page = c.fill((c.HOOK / "hook.html").read_text("utf8"), {"MUSEUM": c.museum(a.episode, "hook-"), "NEXT": nxt, "DATA": json.dumps(data, ensure_ascii=False)})
    (d / "hook").mkdir(exist_ok=True)
    (d / "hook/hook.html").write_text(page, "utf8")
    o.write_json(d / "hook/hook.json", {"variant": v["name"], "avoided": recent(a.episode), "enter": data["enter"]})
    sc["hook"]["clip"] = o.rel(d / "hook/hook.html")
    o.save_scenes(a.episode, sc, "hook")
    print(f"OK apertura: inquadratura '{v['name']}', {H:.2f}s")


if __name__ == "__main__":
    o.main(run)
