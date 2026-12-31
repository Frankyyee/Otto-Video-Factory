#!/usr/bin/env python3
"""Clip generate (Kling, Higgsfield) dentro il film: dal piano del director alla clip che sembra lo stesso cartone.

  clips.py status  bed-2050                      le clip previste e a che punto sono
  clips.py frames  bed-2050 turn                 primo e ultimo fotogramma, presi dal nostro film
  clips.py brief   bed-2050 turn                 richiesta pronta da incollare nel servizio
  clips.py guard   bed-2050 turn --credits 35    si può spendere? Controlla il sì di Francesco e i limiti
  clips.py ingest  bed-2050 turn file.mp4 --credits 35   registra la spesa, adatta, uniforma i colori, controlla
  clips.py accept  bed-2050 turn --note "…"      entra nel video   (reject: resta la versione fatta in casa)

Non chiama mai un servizio a pagamento e non spende: prepara, controlla e registra.
Piano in episodes/<id>/film/clips.json:
  {"clips":[{"id":"turn","start":"s07.turn-0.4","end":"s07.still","provider":"higgsfield","model":"…","action":"…","why":"…"}]}
"""
import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
SK = HERE.parents[2]
sys.path[:0] = [str(SK / "otto-produce/scripts"), str(SK / "otto-voice/scripts"), str(SK / "otto-animate/scripts")]
import ottolib as o
import spend
import numpy as np

FPS = 30
KEEP = ("Same hand-drawn cartoon as the first frame: identical dark ink outlines of the same thickness, identical flat cel shading and colours, "
        "identical background. Do not redraw, restyle or add anything.")
NEGATIVE = ("photorealistic, 3D render look, new objects, text, letters, watermark, extra limbs, extra or merged tentacles, changing face, "
            "flickering outlines, camera cut, scene change, blur")


def load(ep):
    p = o.episode_dir(ep) / "film/clips.json"
    if not p.is_file():
        raise o.OttoError(f"Manca {o.rel(p)}: il piano delle clip lo decide il director. Senza piano il video si fa tutto in casa.")
    return p, json.loads(p.read_text("utf8"))


def pick(ep, cid):
    p, D = load(ep)
    x = next((c for c in D["clips"] if c["id"] == cid), None)
    if not x:
        raise o.OttoError(f"La clip '{cid}' non è nel piano. Presenti: {', '.join(c['id'] for c in D['clips'])}")
    if not all(ch.isalnum() or ch == "-" for ch in cid):
        raise o.OttoError("L'id di una clip contiene solo lettere, numeri e trattini.")
    return p, D, x


def span(ep, x):
    """Inizio e fine sul fotogramma, dagli stessi appigli alle parole usati dal film."""
    from mix_audio import moment
    sc = o.load_scenes(ep)
    f = lambda v: moment(sc, v) if isinstance(v, str) else float(v)
    a, b = (round(f(x.get(k + "_word", x[k])) * FPS) / FPS for k in ("start", "end"))
    if not 0.8 <= b - a <= 10:
        raise o.OttoError(f"La clip {x['id']} dura {b - a:.1f}s: deve stare tra 0,8 e 10 secondi.")
    return a, b


def folder(ep, cid):
    d = o.episode_dir(ep) / "film/clips" / cid
    d.mkdir(parents=True, exist_ok=True)
    return d


def ours(ep, times, out, scale=1):
    import film
    comp, _, _ = film.build(ep)
    return film.frames(comp, times, out, scale, clean=True)


def ends(ep, x):
    a, b = span(ep, x)
    d = folder(ep, x["id"])
    F = ours(ep, [a, b - 1 / FPS], d / "_f")
    F[0].replace(d / "first.png"); F[1].replace(d / "last.png")
    (d / "_f").rmdir()
    print(f"OK {o.rel(d)}/first.png e last.png ({a:.2f}s e {b:.2f}s). Se non sono belli, prima si corregge il film: la clip non migliora un brutto disegno.")


def brief(ep, x):
    a, b = span(ep, x)
    sec = 5 if b - a <= 5.6 else 10
    return f"""CLIP {x['id']} · {x.get('provider', 'da scegliere')} · {x.get('model', 'da scegliere')}
Durata da chiedere: {sec} s (nel video ne servono {b - a:.1f}). Formato 9:16. Audio spento. Una sola generazione.
Primo fotogramma: film/clips/{x['id']}/first.png · Ultimo fotogramma: film/clips/{x['id']}/last.png

Richiesta:
{x['action']} {x.get('camera', 'Locked camera, no zoom, no pan.')} {KEEP}

Da evitare:
{NEGATIVE}

Perché generarla: {x.get('why', '-')}
Se non va: resta la versione fatta in casa, che è già nel film."""


def allowed(ep, x, credits):
    p = o.episode_dir(ep) / "approvals.json"
    A = json.loads(p.read_text("utf8")) if p.is_file() else {}
    yes = next((c for c in A.get("clips", []) if c.get("id") == x["id"]), None)
    if not yes or not yes.get("said") or not yes.get("max_credits"):
        raise o.OttoError(f"Nessun sì per la clip '{x['id']}' in {o.rel(p)}. Serve la risposta di Francesco in chat a una cifra precisa; la annota il capo con id, max_credits, said, date.")
    if credits > float(yes["max_credits"]):
        raise o.OttoError(f"Il preventivo è {credits:g} crediti, Francesco ne ha approvati {yes['max_credits']}: chiedi di nuovo.")
    spend.guard(ep, x.get("provider", "clip"), f"{x.get('model', '?')}:{x['id']}", credits)


def read(video, w=270, h=480):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    if r.returncode or not r.stdout:
        raise o.OttoError(f"Non riesco a leggere {video}: {r.stderr.decode()[-200:]}")
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w, 3)


def ingest(ep, x, src, credits, trial):
    from PIL import Image
    src = Path(src)
    if not src.is_file():
        raise o.OttoError(f"Il file {src} non esiste.")
    d = folder(ep, x["id"])
    if not (d / "first.png").is_file():
        ends(ep, x)
    if not trial:
        spend.record(ep, x.get("provider", "clip"), f"{x.get('model', '?')}:{x['id']}", credits, "ok")
    a, b = span(ep, x)
    need = round((b - a) * FPS)
    have = float(json.loads(o.run(["ffprobe", "-v", "error", "-show_format", "-of", "json", src]).stdout)["format"]["duration"])
    # Tutta la clip entra nel tratto: così l'ultimo fotogramma combacia. Oltre 2,2 volte si vede, e allora si taglia.
    rate = have / (b - a)
    k, warn = 1 / rate, []
    if rate > 2.2:
        k, _ = 1 / 2.2, warn.append(f"clip lunga {have:.1f}s per {b - a:.1f}s: accelerata 2,2 volte e tagliata, la fine non combacia")
    if rate < 0.8:
        warn.append(f"clip corta {have:.1f}s per {b - a:.1f}s: rallentata, controlla che non sia molle")
    fit = f"setpts={k:.6f}*(PTS-STARTPTS),fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,tpad=stop_mode=clone:stop=3"
    raw = d / "raw.mp4"
    o.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-an", "-vf", fit, "-frames:v", need, "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", raw], timeout=600)
    X = read(raw).astype(np.float32)
    ref = [np.asarray(Image.open(d / f).convert("RGB").resize((270, 480), Image.LANCZOS), np.float32) for f in ("first.png", "last.png")]

    # Colore: ai due estremi conosciamo l'immagine giusta. Si calcola la correzione lì e si sfuma da una all'altra.
    def fitc(c, r):
        """Matrice 3×3 più scostamento: corregge anche la saturazione. Resta vicina all'identità dove le immagini non combaciano."""
        A = np.c_[c.reshape(-1, 3) / 255, np.ones(c.size // 3)]
        d = np.abs(c - r).mean(2).ravel()
        k = d <= np.percentile(d, 85)  # i pezzi che si sono mossi non devono sporcare il colore
        A, B, lam, I = A[k], (r.reshape(-1, 3) / 255)[k], 0.002 * k.sum() * np.diag([1, 1, 1, 1]), np.eye(4)[:, :3]
        return np.clip(np.linalg.solve(A.T @ A + lam, A.T @ B + lam @ I), -1.9, 1.9)
    P = [fitc(X[0], ref[0]), fitc(X[-1], ref[1])]
    T = f"(N/{max(1, need - 1)})"
    done = d / "matched.mp4"
    # lutrgb non conosce il numero del fotogramma: si mescolano due correzioni fisse
    one = lambda m: "colorchannelmixer=" + ":".join(f"{q}{n}={m[j][i]:.4f}" for i, q in enumerate("rgb") for j, n in enumerate("rgb")) + ",lutrgb=" + ":".join(f"{q}='clip(val+{m[3][i] * 255:.2f},0,255)'" for i, q in enumerate("rgb"))
    o.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-filter_complex",
           f"[0:v]format=gbrp,split[a][b];[a]{one(P[0])}[c];[b]{one(P[1])}[e];[c][e]blend=all_expr='A*(1-{T})+B*{T}',format=yuv420p",
           "-c:v", "libx264", "-crf", "14", "-g", "1", "-movflags", "+faststart", done], timeout=600)
    Y = read(done).astype(np.float32)
    lum = Y.mean((1, 2, 3))
    step = np.abs(np.diff(Y, axis=0)).mean((1, 2, 3))
    m = {"scarto_inizio": round(float(np.abs(Y[0] - ref[0]).mean()), 1), "scarto_fine": round(float(np.abs(Y[-1] - ref[1]).mean()), 1),
         "movimento": round(float(np.median(step)), 2), "sfarfallio": round(float(np.abs(np.diff(lum, 2)).mean()), 2), "salto_massimo": round(float(step.max() / (np.median(step) + 0.3)), 1)}
    bad = list(warn)
    if m["scarto_inizio"] > 14: bad.append("il primo fotogramma non è il nostro: si vedrà lo stacco")
    if m["scarto_fine"] > 16: bad.append("l'ultimo fotogramma non è il nostro: si vedrà lo stacco")
    if m["movimento"] < 0.25: bad.append("la clip è quasi ferma: non vale la spesa")
    if m["sfarfallio"] > 1.6: bad.append("la luce sfarfalla")
    if m["salto_massimo"] > 9: bad.append("dentro la clip c'è uno stacco o uno scatto")
    import compose as c
    n = 10
    o.run(["ffmpeg", "-y", "-v", "error", "-i", done, "-vf", f"select='not(mod(n,{max(1, need // n)}))',scale=270:-1", "-fps_mode", "vfr", "-frames:v", n, d / "_s%02d.png"])
    S = sorted(d.glob("_s*.png"))
    c.sheet([d / "first.png", *S, d / "last.png"], ["NOSTRO primo", *[f"clip {i + 1}" for i in range(len(S))], "NOSTRO ultimo"], d / "sheet.png", width=240, cols=6)
    for f in S:
        f.unlink()
    raw.unlink()
    x.update(state="prova" if trial else "da guardare", start_word=x.get("start_word", x["start"]), end_word=x.get("end_word", x["end"]), start=round(a, 4), end=round(b, 4), duration=round(b - a, 4),
             matched=str(done.relative_to(o.episode_dir(ep))), measures=m, problems=bad, credits=0 if trial else credits)
    print("\n".join(f"  - {q}" for q in bad) or "  nessun difetto misurabile")
    print(f"{'DA GUARDARE CON ATTENZIONE' if bad else 'OK'}: {o.rel(d / 'sheet.png')} {m}\nA occhio: otto tentacoli distinti, viso e contorni identici, nessun oggetto nuovo. Poi accept o reject.")


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["status", "frames", "brief", "guard", "ingest", "accept", "reject", "failed"])
    ap.add_argument("episode")
    ap.add_argument("clip", nargs="?")
    ap.add_argument("file", nargs="?")
    ap.add_argument("--credits", type=float)
    ap.add_argument("--trial", action="store_true", help="file di prova non generato a pagamento: nessuna spesa registrata, non può essere accettato")
    ap.add_argument("--note")
    a = ap.parse_args()
    if a.cmd == "status":
        _, D = load(a.episode)
        for x in D["clips"]:
            s, e = span(a.episode, x)
            print(f"{x['id']:12} {s:6.2f}-{e:5.2f}s  {x.get('state', 'da generare'):13} {x.get('provider', '?')}  {x['action'][:70]}")
        return
    if not a.clip:
        raise o.OttoError("Indica anche l'id della clip.")
    p, D, x = pick(a.episode, a.clip)
    if a.cmd == "frames":
        return ends(a.episode, x)
    if a.cmd == "brief":
        t = brief(a.episode, x)
        (folder(a.episode, a.clip) / "brief.txt").write_text(t + "\n", "utf8")
        return print(t)
    if a.cmd in ("guard", "failed") or a.cmd == "ingest" and not a.trial:
        if a.credits is None:
            raise o.OttoError("Serve --credits con il costo letto sull'account.")
    if a.cmd == "guard":
        allowed(a.episode, x, a.credits)
        return print(f"VIA LIBERA: una sola generazione, massimo {a.credits:g} crediti.")
    if a.cmd == "failed":
        spend.record(a.episode, x.get("provider", "clip"), f"{x.get('model', '?')}:{x['id']}", a.credits, "failed")
        x["state"] = "fallita"
    if a.cmd == "ingest":
        if not a.file:
            raise o.OttoError("Indica il file scaricato.")
        ingest(a.episode, x, a.file, a.credits or 0, a.trial)
    if a.cmd in ("accept", "reject"):
        if not a.note or len(a.note.split()) < 4:
            raise o.OttoError("Scrivi in --note che cosa hai visto, almeno quattro parole.")
        if a.cmd == "accept" and x.get("state") != "da guardare":
            raise o.OttoError(f"La clip è '{x.get('state', 'da generare')}': si accetta solo dopo ingest di una clip vera.")
        x.update(state="approvata" if a.cmd == "accept" else "scartata", note=a.note, decided=dt.date.today().isoformat())
    o.write_json(p, D)
    print(f"{a.clip}: {x['state']}")


if __name__ == "__main__":
    o.main(run)
