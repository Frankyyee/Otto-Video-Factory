#!/usr/bin/env python3
"""Lavagna della produzione: ledger/board.html si apre nel browser e si aggiorna da sola ogni 5 secondi."""
import datetime as dt
import html
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ottolib as o

COLS = [("story", "Storia", "story-writer"), ("director", "Copione", "script-writer"), ("voice", "Voce", "editor"),
        ("art", "Disegni", "editor"), ("hook", "Apertura", "editor"), ("animate", "Montaggio", "editor"),
        ("qc", "Giudizio", "director"), ("delivery", "Consegna", "director")]
MARK = {"fatto": "✓", "in corso": "●", "fallito": "!", "aspetta": "…", "da fare": ""}
CSS = """body{margin:0;background:#F6F1E7;color:#2A1A17;font:16px/1.45 system-ui,sans-serif}main{max-width:1080px;margin:auto;padding:32px 20px}
h1{font-size:26px;margin:0}p{margin:4px 0}.muted{color:#6b5a53;font-size:14px}article{background:#fffdf8;border:1px solid #ddd2bf;border-radius:12px;padding:18px;margin-top:18px}
h2{font-size:19px;margin:0 0 10px}ol{list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(105px,1fr));gap:8px;padding:0;margin:0 0 12px}
li{border-radius:8px;padding:8px 10px;background:#efe8da;font-size:14px}li b{display:block}li.fatto{background:#C9D4CC}li.in-corso{background:#D9A94E}li.fallito{background:#7A3220;color:#fff}li.aspetta{background:#fff;outline:2px solid #B8431F}"""


def write() -> Path:
    cards = []
    for p in sorted((o.root() / "episodes").glob("*/status.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        try:
            st = json.loads(p.read_text("utf8"))
        except json.JSONDecodeError:
            continue
        cells, msg = [], "Pronto a partire"
        steps = st["steps"]
        done = steps.get("delivery", {}).get("state") == "fatto"
        for key, name, who in COLS:
            x = steps.get(key, {"state": "fatto" if done else "da fare"})
            state = "aspetta" if x.get("waiting") and x["state"] == "da fare" else x["state"]
            if state == "aspetta":
                msg = x["waiting"]
                m = re.match(r"(capo|director|story-writer|script-writer|editor):", msg)
                who = m[1] if m else who
            elif state == "fallito":
                msg = "Errore: " + x.get("error", "")[:240]
            elif state == "in corso":
                msg = f"In corso: {name.lower()}"
            cells.append(f'<li class="{state.replace(" ", "-")}"><b>{MARK[state]} {name}</b>{who}</li>')
        if done:
            msg = "Video consegnato" if (p.parent / "final/video.mp4").is_file() else "Consegnato, ma il file del video non è in questa copia"
        cards.append(f"<article><h2>{html.escape(p.parent.name)}</h2><ol>{''.join(cells)}</ol><p>{html.escape(msg)}</p>"
                     f"<p class=muted>Ultimo passo: {html.escape(st.get('updated', '')[:19].replace('T', ' '))} UTC</p></article>")
    out = o.root() / "ledger/board.html"
    page = (f'<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            f'<meta http-equiv="refresh" content="5"><title>Otto, produzione</title><style>{CSS}</style><main><h1>Produzione di Otto</h1>'
            f'<p class=muted>Generata alle {dt.datetime.now():%H:%M:%S}. La pagina si ricarica ogni 5 secondi.</p>{"".join(cards) or "<p>Nessun episodio.</p>"}</main></html>')
    tmp = out.with_name(f"board.{os.getpid()}.partial")
    tmp.write_text(page, "utf8")
    os.replace(tmp, out)
    return out


if __name__ == "__main__":
    o.main(lambda: print(f"FATTO: {o.rel(write())}"))
