"""Da scenes.json alle composizioni HyperFrames. Usato da build.py, build_hook.py e render_preview.py."""
import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
SK = HERE.parents[2]
sys.path[:0] = [str(SK / "otto-produce/scripts"), str(SK / "otto-art/scripts")]
import ottolib as o
from svgkit import expand, inner

ANIM, HOOK = SK / "otto-animate/assets", SK / "otto-hook/assets"
LAG = 0.05  # l'azione si vede 50 ms dopo l'attacco della parola: prima sembrerebbe in anticipo
DUST = {"past": "caldo", "present": "neutro-ombra", "future": "bianco"}
# Arrivo della camera per modello (scala, x, y). Lo spaccato si avvicina, il resto alterna due distanze.
CAM_IN, CAM_OUT = (1.13, 0, -70), (1.04, 0, -30)
CAM_BY = {"cutaway": (1.24, 0, -110), "time-jump": (1.04, 0, -30)}


def attrs(path):
    root, used = expand(path)
    places = sorted(p.stem for p in used if p.parent.name == "places")
    return {k: v for k, v in root.attrib.items() if k.startswith("data-")}, places


def cam(t):
    return dict(zip("sxy", t))


def key_time(u):
    k = u.get("key_word")
    for w in u["words"]:
        if k and o.norm(w["text"]) == o.norm(k):
            return w["start"] - u["start"] + LAG
    return (u["end"] - u["start"]) * 0.35


def object_svg(ep):
    return o.episode_dir(ep) / "assets/object-2050.svg"


def clip_file(ep, scene):
    """La clip generata di una scena, se c'è (skill otto-clips). Altrimenti si usa il disegno."""
    p = o.episode_dir(ep) / f"clips/{scene}.mp4"
    return p if p.is_file() else None


def plan(ep, sc):
    """Una scheda per ogni scena: durata, camera, transizioni, parola chiave."""
    cfg, S, out = o.config(), sc["scenes"], []
    if sc["closing"].get("end") is None:
        raise o.OttoError(f"Mancano i tempi in scenes.json: esegui prima otto-voice su '{ep}'.")
    places, own = [], []
    for s in S:
        if not s["assets"]:
            raise o.OttoError(f"{s['id']} non ha immagini: esegui otto-art su '{ep}'.")
        a, p = attrs(o.root() / s["assets"][0])
        own.append(a); places.append(p)
    cams = [cam(CAM_OUT)]
    for i, s in enumerate(S):
        custom = own[i].get("data-cam")
        cams.append(cam([float(v) for v in custom.split(",")]) if custom else cam(CAM_BY.get(s["template"], CAM_IN if i % 2 == 0 else CAM_OUT)))
    seams = [("cut", 0.0)]
    for i in range(1, len(S)):
        a, b = S[i - 1], S[i]
        if own[i].get("data-seam"):
            kind = own[i]["data-seam"]
        elif a["template"] == "time-jump":
            kind = "fade"                      # il mondo è già cambiato dentro la scena
        elif a["period"] != "future" and b["period"] == "future":
            kind = "up"                        # verso il futuro si sale
        elif places[i] and places[i - 1] and places[i] != places[i - 1]:
            kind = "left"                      # nuova epoca: il tempo scorre sempre nella stessa direzione
        else:
            kind = "fade"
        seams.append((kind, {"fade": 0.2, "cut": 0.0}.get(kind, 0.34)))
    seams.append(("fade", 0.45))
    for i, s in enumerate(S):
        n = s["end"] - s["start"]
        nxt = seams[i + 1]
        out.append({
            "id": s["id"], "pre": f"{s['id']}-", "template": "clip" if clip_file(ep, s["id"]) else s["template"], "period": s["period"], "start": s["start"],
            "len": round(n, 4), "total": round(n + nxt[1], 4), "key": round(min(max(key_time(s), 0.25), n - 0.1), 4),
            "words": [{"text": w["text"], "start": round(w["start"] - s["start"], 3)} for w in s["words"]],
            "cam": [cams[i], cams[i + 1]], "in": dict(kind=seams[i][0], d=seams[i][1]), "out": dict(kind=nxt[0], d=nxt[1]),
            "tag": s["on_screen_text"], "tagWidth": text_width(s["on_screen_text"] or "", 60), "dust": DUST[s["period"]],
            "seed": int(hashlib.sha256(f"{ep}/{s['id']}".encode()).hexdigest()[:6], 16),
            "next_period": S[i + 1]["period"] if i + 1 < len(S) else "future", "art": s["assets"][0]})
    c = sc["closing"]
    out.append({"id": "closing", "pre": "closing-", "template": "end-loop", "start": c["start"], "len": round(c["end"] - c["start"], 4),
                "total": round(c["end"] - c["start"], 4), "in": dict(kind="fade", d=0.45), "cam": [cams[-1], cams[-1]],
                "words": [{"text": w["text"], "start": round(w["start"] - c["start"], 3)} for w in c["words"]],
                "key": closing_key(c)})
    return out


def closing_key(c):
    """Il momento in cui la chiave pulsa: l'inizio dell'ultima frase che nomina il 2150, o metà del testo."""
    W = c["words"]
    for w in W:
        if re.search(r"2[01]50", w["text"]):
            return round(w["start"] - c["start"] + LAG, 3)
    return round(W[len(W) // 2]["start"] - c["start"], 3)


_W = None


def text_width(text, size):
    global _W
    if _W is None:
        _W = json.loads((o.root() / "brand/fonts/Fraunces-800.widths.json").read_text())["widths"]
    return round(sum(_W.get(ch, 0.62) for ch in text) * size, 1)


def backdrop(period, pre):
    return inner(o.root() / f"library/backdrops/{period}.svg", pre)


def museum(ep, pre):
    """Il museo con Otto e l'oggetto dell'episodio già al loro posto."""
    svg = inner(o.root() / "library/museum/stage.svg", pre + "m-")
    otto = inner(o.root() / "brand/otto/otto.svg", pre + "otto-")
    obj = inner(object_svg(ep), pre + "obj-")
    for slot, body in (("otto", otto), ("object", obj)):
        svg, n = re.subn(rf'<g data-slot="{slot}"\s*/>', lambda _: f'<g data-slot="{slot}">{body}</g>', svg)
        if n != 1:
            raise o.OttoError(f"library/museum/stage.svg deve contenere una sola volta <g data-slot=\"{slot}\"/>.")
    return svg


def variants():
    return {p.stem: json.loads(p.read_text()) for p in sorted((HOOK / "variants").glob("*.json"))}


def lock(ep):
    a, _ = attrs(object_svg(ep))
    return [float(v) for v in a.get("data-lock", "540,1040").split(",")]


def scene_html(ep, c, variant=None):
    data = {k: v for k, v in c.items() if k not in ("art", "next_period", "start")}
    tpl = (ANIM / "templates" / f"{c['template']}.html").read_text("utf8")
    if c["id"] == "closing":
        data.update(variant=variant, lock=lock(ep))
        body = {"MUSEUM": museum(ep, "closing-")}
    elif c["template"] == "clip":
        body = {"CLIP": f"assets/clips/{c['id']}.mp4", "TOTAL": str(c["total"])}
    else:
        body = {"BACKDROP": backdrop(c["period"], c["pre"] + "bg-"), "ART": inner(o.root() / c["art"], c["pre"])}
        if c["template"] == "time-jump":
            body["BACKDROP_NEXT"] = backdrop(c["next_period"], c["pre"] + "nx-")
    return fill(tpl, {"ID": c["id"], "DATA": json.dumps(data, ensure_ascii=False), **body})


def fill(tpl, values):
    tpl = re.sub(r"<!--.*?-->\s*", "", tpl, flags=re.S)
    out = re.sub(r"\{\{(\w+)\}\}", lambda m: values.get(m[1], m[0]), tpl)
    left = re.findall(r"\{\{[A-Z_]+\}\}", out)
    if left:
        raise o.OttoError(f"Segnaposto non riempiti nel modello: {', '.join(sorted(set(left)))}")
    return out


def shared_files(dst: Path):
    """Copia in locale tutto ciò che serve al render: nessuna richiesta di rete."""
    for sub in ("assets/js", "assets/fonts", "compositions"):
        (dst / sub).mkdir(parents=True, exist_ok=True)
    for f in ("gsap.min.js", "otto-engine.js"):
        shutil.copy(ANIM / "js" / f, dst / "assets/js" / f)
    shutil.copy(HOOK / "otto-museum.js", dst / "assets/js/otto-museum.js")
    shutil.copy(o.root() / "brand/fonts/Fraunces-800.woff2", dst / "assets/fonts/Fraunces-800.woff2")


def head(prefix=""):
    css = (o.root() / "brand/tokens.css").read_text("utf8")
    return f"""<meta charset="utf-8" />
  <meta name="viewport" content="width=1080, height=1920" />
  <style>
    @font-face {{ font-family: "Fraunces"; font-weight: 800; src: url("{prefix}assets/fonts/Fraunces-800.woff2") format("woff2"); }}
{css}
    html, body {{ margin: 0; background: var(--avorio); }}
    .otto-tag {{ font-family: "Fraunces", serif; font-weight: 800; font-size: 60px; }}
  </style>
  <script src="{prefix}assets/js/gsap.min.js"></script>
  <script src="{prefix}assets/js/otto-engine.js"></script>
  <script src="{prefix}assets/js/otto-museum.js"></script>"""


# ── sottotitoli ──────────────────────────────────────────────────────────────
def captions(sc, cfg):
    """Gruppi di 1-3 parole. Si spezza su punteggiatura, pause e larghezza, mai a metà di un'idea breve."""
    C, A, V = cfg["captions"], cfg["safe_area"], cfg["video"]
    # Il margine destro è più largo: per restare centrati si usa la stessa misura anche a sinistra.
    room = V["width"] * (1 - 2 * A["right"]) - 40
    groups = []
    for uid, u, _ in o.units(sc):
        cur = []
        for i, w in enumerate(u["words"]):
            line = " ".join(x["text"] for x in cur + [w])
            if cur and (len(cur) >= C["max_words"] or text_width(line, C["size_px"]) > room or w["start"] - cur[-1]["end"] > 0.28):
                groups.append((uid, cur)); cur = []
            cur.append(w)
            if re.search(r"[.,;:!?…]$", w["text"]):
                groups.append((uid, cur)); cur = []
        if cur:
            groups.append((uid, cur))
    out = []
    for i, (uid, g) in enumerate(groups):
        nxt = groups[i + 1][1][0]["start"] if i + 1 < len(groups) else sc["closing"]["end"]
        text = " ".join(w["text"] for w in g)
        size = min(C["size_px"], int(C["size_px"] * room / max(1, text_width(text, C["size_px"]))))
        if size < 64:
            raise o.OttoError(f"'{text}' non entra nei sottotitoli nemmeno a 64 px: chiedi a otto-director una parola più corta.")
        out.append({"unit": uid, "start": round(max(0.1, g[0]["start"] - 0.04), 3), "end": round(min(nxt - 0.04, g[-1]["end"] + 0.35), 3),
                    "size": size, "width": text_width(text, size), "words": g})
    return out


# ── pagina principale ────────────────────────────────────────────────────────
CAPTION_TOP = 1352


def index_html(ep, units, total, audio):
    hosts = []
    for i, u in enumerate(units):
        kind = "captions" if u["id"] == "captions" else "graphics"
        hosts.append(f'<div id="{u["id"]}" data-composition-id="{u["id"]}" data-composition-src="compositions/{u["id"]}.html" '
                     f'data-start="{u["start"]}" data-duration="{u["total"]}" data-track-index="{9 if kind == "captions" else 1 + i % 2}" data-track-kind="{kind}" '
                     f'data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:{i + 1}"></div>')
    sound = f'<audio id="mix" src="{audio}" data-start="0" data-duration="{total}" data-track-index="10" data-volume="1"></audio>' if audio else ""
    nl = "\n      "
    return f"""<!doctype html>
<html lang="en">
<head>
  <title>{html.escape(ep)}</title>
  {head()}
  <style>#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; }}</style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
      {nl.join(hosts)}
      {sound}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = gsap.timeline({{ paused: true }});
  </script>
</body>
</html>
"""


def captions_html(groups, total):
    data = [{"start": g["start"], "end": g["end"], "at": [w["start"] for w in g["words"]]} for g in groups]
    body = "".join(f'<div class="g" style="font-size:{g["size"]}px">' + " ".join(f"<span>{html.escape(w['text'])}</span>" for w in g["words"]) + "</div>" for g in groups)
    return fill((ANIM / "captions.html").read_text("utf8"), {"TOP": str(CAPTION_TOP), "GROUPS": body, "DATA": json.dumps(data), "TOTAL": str(total)})


def write_if_changed(p, text):
    if not p.is_file() or p.read_text("utf8") != text:
        p.write_text(text, "utf8")


def excerpt(ep, dst, units, t0, total, groups=None):
    """Mini progetto con un solo tratto del video: serve a rifare o guardare una scena senza montare tutto.
    units: [(id, inizio, durata, html)] con i tempi del video intero."""
    shared_files(dst)
    rows = []
    for uid, start, dur, page in units:
        write_if_changed(dst / "compositions" / f"{uid}.html", page)
        rows.append({"id": uid, "start": round(start - t0, 4), "total": round(min(dur, t0 + total - start), 4)})
    if groups is not None:
        inside = [g for g in groups if g["end"] > t0 and g["start"] < t0 + total]
        moved = [{**g, "start": round(max(0.0, g["start"] - t0), 3), "end": round(g["end"] - t0, 3),
                  "words": [{**w, "start": w["start"] - t0} for w in g["words"]]} for g in inside]
        write_if_changed(dst / "compositions/captions.html", captions_html(moved, total))
        rows.append({"id": "captions", "start": 0, "total": total})
    write_if_changed(dst / "index.html", index_html(ep, rows, total, None))
    return dst


def shots(comp: Path, times, out: Path):
    """Fotogrammi veri di HyperFrames agli istanti richiesti. Ritorna i percorsi nello stesso ordine."""
    if out.exists():
        for f in out.glob("*.*"):
            f.unlink()
    o.hf(["snapshot", "--at", ",".join(f"{t:.4f}" for t in times), "--no-end", "-o", out], cwd=comp, timeout=600)
    files = sorted(out.glob("frame-*.png"))
    if len(files) != len(times):
        raise o.OttoError(f"Attesi {len(times)} fotogrammi, creati {len(files)} in {o.rel(out)}. Riprova; se succede ancora esegui: npx hyperframes doctor")
    return files


def sheet(files, labels, out: Path, width=270, cols=7):
    """Tavola di fotogrammi con il tempo scritto sopra, da guardare in un colpo solo."""
    from PIL import Image, ImageDraw
    ims = [Image.open(f).convert("RGB") for f in files]
    h = round(width * ims[0].height / ims[0].width)
    page = Image.new("RGB", (cols * (width + 6), ((len(ims) - 1) // cols + 1) * (h + 24)), "white")
    d = ImageDraw.Draw(page)
    for i, (im, lab) in enumerate(zip(ims, labels)):
        x, y = (i % cols) * (width + 6), (i // cols) * (h + 24)
        d.text((x + 4, y + 5), str(lab), fill="black")
        page.paste(im.resize((width, h), Image.LANCZOS), (x, y + 22))
    out.parent.mkdir(parents=True, exist_ok=True)
    page.save(out)
    return out
