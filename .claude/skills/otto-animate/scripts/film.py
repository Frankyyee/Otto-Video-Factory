#!/usr/bin/env python3
"""Monta un film: episodes/<id>/film/film.js + voce + sottotitoli, in un solo progetto HyperFrames.

  film.py build bed-2050                     prepara composition/
  film.py frames bed-2050 --at 1,6.5,s05     fotogrammi in 10-60 secondi, per guardare prima di rendere
  film.py frames bed-2050 --strip s02        8 fotogrammi di una scena: si vede il movimento
  film.py render bed-2050 [--draft]          video completo in composition/renders/video.mp4
  film.py render bed-2050 --scenes s02,s05   solo un tratto, in composition/renders/prova.mp4
"""
import argparse
import html
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compose as c
from compose import o

W, H = 1080, 1920


CLOCKS = re.compile(r"Math\.random|\bDate\b|performance\.now|requestAnimationFrame|setTimeout|setInterval")


def source_check(files):
    """Ogni fotogramma deve dipendere solo da t: con un orologio o il caso, due pezzi di video non combaciano."""
    bad = []
    for f in files:
        for i, line in enumerate(f.read_text("utf8").splitlines(), 1):
            code = re.sub(r"/\*.*?\*/|//.*", "", line)
            if not line.lstrip().startswith(("/*", "*")) and (m := CLOCKS.search(code)):
                bad.append(f"{o.rel(f)}:{i} usa {m[0]}")
    if bad:
        raise o.OttoError("Vietati orologi e numeri a caso (usa t e rnd(i)): " + "; ".join(bad[:5]))


def spans(sc):
    return {uid: (u["start"], u["end"]) for uid, u, _ in o.units(sc)}


def free(ep):
    """Un render legge la stessa cartella che build riscrive: finché gira, nessuno la tocca."""
    lock = o.episode_dir(ep) / "composition/.in-corso"
    if lock.is_file():
        try:
            os.kill(int(lock.read_text()), 0)
        except (ProcessLookupError, ValueError):
            lock.unlink()
        else:
            raise o.OttoError("Un render di questo episodio è in corso e usa la stessa cartella: aspetta che finisca.")
    return lock


def build(ep):
    sc, cfg, d = o.load_scenes(ep), o.config(), o.episode_dir(ep)
    src = d / "film/film.js"
    if not src.is_file():
        raise o.OttoError(f"Manca {o.rel(src)}: si scrive con la skill otto-art (scene) e otto-animate (movimento).")
    if sc["closing"].get("end") is None:
        raise o.OttoError(f"Mancano i tempi: esegui prima la voce di '{ep}' (otto-voice).")
    free(ep)
    source_check([src, *sorted((o.root() / "library/sets").glob("*.js"))])
    dst, total = d / "composition", sc["closing"]["end"]
    c.shared_files(dst)
    shutil.copy(c.ANIM / "js/otto-set.js", dst / "assets/js/otto-set.js")
    shutil.copytree(c.ANIM / "js/vendor", dst / "assets/js/vendor", dirs_exist_ok=True)
    for name, a in (("sets", o.root() / "library/sets"), ("plates", o.root() / "brand/plates"), ("film", d / "film/assets")):
        if a.is_dir():
            shutil.copytree(a, dst / name, dirs_exist_ok=True)
    shutil.copy(src, dst / "film.js")
    audio = d / "audio/mix.wav"
    if audio.is_file():
        shutil.copy(audio, dst / "assets/mix.wav")
    groups = c.captions(sc, cfg)
    c.write_if_changed(dst / "compositions/captions.html", c.captions_html(groups, total))
    o.write_json(dst / "captions.json", groups)
    units = [{"id": uid, "start": u["start"], "end": u["end"], "key_word": u.get("key_word"), "words": u["words"]} for uid, u, _ in o.units(sc)]
    clips = clip_layers(d, dst, sc)
    c.write_if_changed(dst / "index.html", page(ep, units, total, audio.is_file(), clips))
    o.write_json(dst / "timeline.json", units)
    return dst, sc, total


def clip_layers(d, dst, sc):
    """Le clip generate approvate coprono il tratto indicato; sotto resta sempre la versione fatta in casa."""
    p = d / "film/clips.json"
    if not p.is_file():
        return []
    out = []
    for x in json.loads(p.read_text("utf8"))["clips"]:
        if x.get("state") != "approvata":
            continue
        f = d / x["matched"]
        if not f.is_file():
            raise o.OttoError(f"La clip {x['id']} è approvata ma manca {o.rel(f)}: esegui clips.py match.")
        sys.path.append(str(Path(__file__).resolve().parents[2] / "otto-voice/scripts"))
        from mix_audio import moment
        a, b = (round(moment(sc, x[k]) * 30) / 30 for k in ("start_word", "end_word"))
        if abs((b - a) - x["duration"]) > 0.12:
            raise o.OttoError(f"I tempi della voce sono cambiati: la clip {x['id']} durava {x['duration']}s, ora ne servono {b - a:.2f}. Ripeti clips.py ingest sul file originale.")
        x["start"] = round(a, 4)
        (dst / "clips").mkdir(exist_ok=True)
        shutil.copy(f, dst / "clips" / f.name)
        out.append({"id": x["id"], "file": f"clips/{f.name}", "start": x["start"], "duration": x["duration"], "fade": x.get("fade", 0.2)})
    return out


def page(ep, units, total, sound, clips):
    vids = "\n    ".join(f'<div id="w-{x["id"]}" class="gen"><video id="{x["id"]}" src="{x["file"]}" muted playsinline data-start="{x["start"]}" data-duration="{x["duration"]}" data-track-index="{3 + i}"></video></div>' for i, x in enumerate(clips))
    aud = f'<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{total}" data-track-index="10" data-volume="1"></audio>' if sound else ""
    return f"""<!doctype html>
<html lang="en">
<head>
  <title>{html.escape(ep)}</title>
  {c.head()}
  <style>
    #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #22314d; }}
    #set {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
    .gen {{ position: absolute; inset: 0; z-index: 2; opacity: 0; }} .gen video {{ width: 100%; height: 100%; object-fit: cover; }}
    #tag {{ position: absolute; z-index: 5; left: 0; right: 0; top: 300px; text-align: center; visibility: hidden; }}
    #tag span {{ display: inline-block; padding: 10px 34px 14px; border: 6px solid var(--contorno); border-radius: 18px; background: var(--avorio); color: var(--contorno); font: 800 46px "Fraunces", serif; letter-spacing: 3px; box-shadow: 0 8px 0 rgba(42,26,23,.35); }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
    <canvas id="set" width="1080" height="1920" data-layout-allow-overlap data-layout-allow-occlusion></canvas>
    {vids}
    <div id="tag" data-layout-allow-overlap><span></span></div>
    <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{total}" data-track-index="9" data-track-kind="captions" data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:6"></div>
    {aud}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = gsap.timeline({{ paused: true }});
    window.__hf = window.__hf || {{}}; window.__hf.buildReady = window.__hf.buildReady || {{}};
    window.__hf.buildReady.film = new Promise((ok, no) => {{ window.__filmOk = ok; window.__filmNo = no; }});
  </script>
  <script type="module">
    import {{ makeFilm, textures, clamp, E }} from "./assets/js/otto-set.js";
    import * as M from "./film.js";
    const film = M.default, images = M.images, data = M.data ?? {{}};
    const S = {json.dumps({"units": units, "total": total}, ensure_ascii=False)}, CLIPS = {json.dumps(clips)};
    try {{
      const [T, D] = await Promise.all([textures(images), Promise.all(Object.entries(data).map(async ([k, u]) => [k, await (await fetch(u)).json()])).then(Object.fromEntries)]);
      const def = film({{ T, D, S }}), F = makeFilm(document.getElementById("set"), 1080, 1920, def), tag = document.getElementById("tag"), lab = tag.firstElementChild;
      const seek = (t) => {{
        F.draw(Math.min(t, S.total - 1e-3));
        const g = (def.tags || []).find(([, a, b]) => t >= a && t < b); tag.style.visibility = g ? "visible" : "hidden";
        if (g) {{ const k = E.spring(clamp((t - g[1]) / 0.5)), q = clamp((g[2] - t) / 0.18); lab.textContent = g[0]; lab.style.transform = `translateY(${{(1 - k) * -60}}px) rotate(${{(1 - k) * -5 - 1.2}}deg)`; lab.style.opacity = Math.min(1, k * 1.5) * q; }}
        for (const x of CLIPS) document.getElementById("w-" + x.id).style.opacity = clamp(Math.min((t - x.start) / x.fade, (x.start + x.duration - t) / x.fade));
      }};
      window.addEventListener("hf-seek", (e) => seek(e.detail.time)); window.__film = seek; seek(0); window.__filmOk();
    }} catch (e) {{ console.error("film: " + (e.stack || e)); window.__filmNo(e); }}
  </script>
</body>
</html>
"""


GRAB = r"""
const { chromium } = require("playwright"), http = require("http"), fs = require("fs"), path = require("path");
const [root, out, times, scale] = [process.argv[2], process.argv[3], JSON.parse(process.argv[4]), +process.argv[5]], clean = process.argv[6] === "1";
const types = { ".js": "text/javascript", ".html": "text/html", ".json": "application/json", ".webp": "image/webp", ".woff2": "font/woff2", ".mp4": "video/mp4" };
(async () => {
  const s = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split("?")[0])); fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { "content-type": types[path.extname(f)] || "application/octet-stream" }); r.end(b); }); }).listen(0, "127.0.0.1");
  await new Promise((k) => s.once("listening", k));
  const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }), p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: scale }), bad = [];
  p.on("console", (m) => { if (["error", "warning"].includes(m.type()) && !/GPU stall|favicon|404/.test(m.text())) bad.push(m.text()); }); p.on("pageerror", (e) => bad.push(String(e)));
  await p.goto(`http://127.0.0.1:${s.address().port}/index.html`); await p.waitForFunction(() => window.__film, null, { timeout: 40000 }).catch(() => bad.push("film: la pagina non parte"));
  if (bad.length) console.error(bad.slice(0, 5).join("\n").slice(0, 3000)); if (bad.some((x) => /non parte/.test(x))) process.exit(1);
  if (clean) await p.addStyleTag({ content: "#tag,#captions,.gen{display:none!important}" });
  const G = clean ? [] : JSON.parse(fs.readFileSync(path.join(root, "captions.json"))); let ms = 0;
  // le clip si caricano intere: così si possono fermare sul fotogramma giusto come nel render
  if (!clean) await p.evaluate(() => Promise.all([...document.querySelectorAll(".gen video")].map(async (v) => { v.src = URL.createObjectURL(await (await fetch(v.getAttribute("src"))).blob()); await new Promise((k) => { v.onloadeddata = k; v.load(); }); })));
  for (const [i, t] of times.entries()) { const a = Date.now();
    if (!clean) await p.evaluate((t) => Promise.all([...document.querySelectorAll(".gen video")].map((v) => new Promise((k) => { const u = Math.min(Math.max(0, t - v.dataset.start), v.dataset.duration - 0.03); if (Math.abs(v.currentTime - u) < 1e-3) return k(); v.onseeked = k; v.currentTime = u; }))), t); await p.evaluate(([t, g]) => { window.__film(t); let c = document.getElementById("prev"); if (!c) { c = document.createElement("div"); c.id = "prev"; c.style.cssText = "position:absolute;z-index:9;left:0;right:0;top:1352px;text-align:center;font:800 88px Fraunces;color:#2A1A17;-webkit-text-stroke:20px #F6F1E7;paint-order:stroke fill"; document.getElementById("root").append(c); } c.textContent = g ? g.words.map((w) => w.text).join(" ") : ""; }, [t, G.find((g) => t >= g.start && t < g.end)]); ms += Date.now() - a; await p.screenshot({ path: path.join(out, `f${String(i).padStart(3, "0")}.png`) }); }
  console.log(`${Math.round(ms / times.length)} ms a fotogramma`); await b.close(); s.close(); if (bad.some((x) => /film:|shader|Error/i.test(x))) process.exit(1);
})();
"""


def frames(comp, times, out, scale=0.5, clean=False):
    """Fotogrammi rapidi dal browser: stessa pagina del render, senza passare dal video. clean: senza scritte né clip."""
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("f*.png"):
        f.unlink()
    js = Path.home() / ".cache/otto/grab.cjs"
    js.parent.mkdir(parents=True, exist_ok=True)
    js.write_text(GRAB)
    import subprocess
    n = min(3, max(1, len(times) // 4), os.cpu_count() or 1)
    jobs = []
    for k in range(n):
        q = out / f"p{k}"
        q.mkdir(exist_ok=True)
        jobs.append((q, times[k::n], subprocess.Popen(["node", str(js), str(comp), str(q), json.dumps(times[k::n]), str(scale), str(int(clean))], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)))
    files = [None] * len(times)
    for k, (q, ts, p) in enumerate(jobs):
        a, b = p.communicate(timeout=600)
        if b.strip():
            print(b.strip()[:3000], file=sys.stderr)
        if p.returncode:
            raise o.OttoError("La pagina del film ha un errore JavaScript (vedi sopra): correggi film.js.")
        for i, f in enumerate(sorted(q.glob("f*.png"))):
            dst = out / f"f{k + i * n:03}.png"
            f.replace(dst)
            files[k + i * n] = dst
        q.rmdir()
        if k == 0:
            print("  " + a.strip())
    return files


def hf_check(comp, full=True):
    """Controllo di HyperFrames. three.js contiene orologi che non usiamo mai: i rilievi sui file vendor non contano."""
    r = o.hf(["check", "--json", "--cache", "--no-contrast"] if full else ["lint", "--json"], cwd=comp, check=False, timeout=600)
    if "{" not in r.stdout:
        raise o.OttoError(f"HyperFrames non ha risposto: {(r.stdout + r.stderr)[-600:]}")
    data = json.JSONDecoder().raw_decode(r.stdout[r.stdout.find("{"):])[0]
    o.write_json(comp / "check.json", data)
    out = []

    def walk(x):
        if isinstance(x, dict):
            if x.get("severity") == "error" and "/vendor/" not in str(x.get("sourceFile", x.get("file", ""))) and not x.get("code", "").startswith("requestanimationframe"):  # i nostri file li controlla source_check
                out.append(f"{x.get('code', '')}: {x.get('message', '')}")
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(data)
    return list(dict.fromkeys(out))


def times_of(text, S):
    out = []
    for x in text.split(","):
        x = x.strip()
        m = re.fullmatch(r"(hook|closing|s\d+)(?:\+([\d.]+))?", x)
        if m:
            a, b = S[m[1]]
            out.append(a + float(m[2]) if m[2] else (a + b) / 2)
        else:
            out.append(float(x))
    return out


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "frames", "render", "sound"])
    ap.add_argument("episode")
    ap.add_argument("--at", help="secondi o scene, separati da virgola: 1.5,s04,s05+0.8")
    ap.add_argument("--strip", help="una scena, o a-b in secondi: fotogrammi in sequenza")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--full", action="store_true", help="fotogrammi a grandezza piena")
    ap.add_argument("--scenes", help="tratto da rendere: s02 oppure s02,s05")
    ap.add_argument("--draft", action="store_true")
    a = ap.parse_args()
    renders, lock = o.episode_dir(a.episode) / "composition/renders", free(a.episode)
    if a.cmd == "sound":
        v, m = renders / "video.mp4", o.episode_dir(a.episode) / "audio/mix.wav"
        if not v.is_file():
            raise o.OttoError("Non c'è ancora un video: esegui film.py render.")
        tmp = v.with_name("video.partial.mp4")
        o.run(["ffmpeg", "-y", "-v", "error", "-i", v, "-i", m, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", tmp], timeout=300)
        tmp.replace(v)
        print(f"OK {o.rel(v)}: suono aggiornato, immagini invariate")
        return
    comp, sc, total = build(a.episode)
    S = spans(sc)
    if a.cmd == "build":
        print(f"OK film: {total:.2f}s in {o.rel(comp)}")
        return
    if a.cmd == "frames":
        if a.strip:
            lo, hi = S[a.strip] if a.strip in S else map(float, a.strip.split("-"))
            T = [lo + (hi - lo) * (i + 0.5) / a.n for i in range(a.n)]
        else:
            T = times_of(a.at, S) if a.at else [t for t in (x * total / 30 + 0.3 for x in range(30)) if t < total]
        out = comp / "frames"
        F = frames(comp, T, out, 1 if a.full else 0.34)
        c.sheet(F, [f"{t:.2f}s" for t in T], out / "sheet.png", width=360 if len(T) > 4 else 480, cols=min(len(T), 6))
        print(f"OK {o.rel(out / 'sheet.png')}")
        return
    lock.write_text(str(os.getpid()))
    try:
        render(a, comp, S)
    finally:
        lock.unlink(missing_ok=True)


def render(a, comp, S):
    errors = hf_check(comp, full=not (a.draft or a.scenes))
    if errors:
        raise o.OttoError("Controllo di HyperFrames: " + "; ".join(errors)[:1500])
    if not (comp / "assets/mix.wav").is_file():
        raise o.OttoError(f"Manca audio/mix.wav: esegui mix_audio.py {a.episode}")
    out = comp / "renders" / ("prova.mp4" if a.scenes else "video.mp4")
    out.parent.mkdir(exist_ok=True)
    args = ["render", "--quality", "draft" if a.draft else o.config()["video"]["quality"], "-w", min(4, os.cpu_count() or 1)]
    if a.scenes:
        ids = a.scenes.split(",")
        args += ["--start", S[ids[0]][0], "--end", S[ids[-1]][1]]
    t0, tmp = time.time(), out.with_name(out.stem + ".partial.mp4")
    o.hf([*args, "-o", tmp], cwd=comp, timeout=3600)
    tmp.replace(out)
    print(f"OK {o.rel(out)} in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    o.main(run)
