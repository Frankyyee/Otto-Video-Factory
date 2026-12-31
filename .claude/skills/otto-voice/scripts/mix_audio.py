#!/usr/bin/env python3
"""Monta la colonna sonora: voce con riverbero, musica abbassata sotto la voce, un effetto per scena.

Produce audio/mix.wav, unico file audio del video. La musica draft è generata qui (note lunghe e un basso):
non costa nulla, non ha problemi di licenza e cambia tonalità per episodio.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
from voicelib import o
import numpy as np
import soundfile as sf

SR = 48000


def load(path):
    raw = o_bytes(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", SR, "-"])
    return np.frombuffer(raw, np.float32).astype(np.float64)


def o_bytes(cmd):
    import subprocess
    r = subprocess.run(list(map(str, cmd)), capture_output=True)
    if r.returncode:
        raise o.OttoError(f"ffmpeg non legge {cmd[4]}: {r.stderr.decode()[-300:]}")
    return r.stdout


def db(x):
    return 10 ** (x / 20)


def smooth(x, sec):
    n = max(1, int(sec * SR))
    c = np.cumsum(np.concatenate([np.full(n, x[0]), x, np.full(n, x[-1])]))
    y = (c[n:] - c[:-n]) / n
    return y[n // 2: n // 2 + len(x)]


def convolve(x, ir):
    n = 1 << int(np.ceil(np.log2(len(x) + len(ir))))
    return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)[: len(x)]


def room(sec, rng, dark):
    """Risposta di una stanza: rumore che si spegne, più scuro quanto più grande è lo spazio."""
    t = np.arange(int(sec * SR)) / SR
    ir = rng.standard_normal(len(t)) * np.exp(-6.9 * t / sec)
    ir = smooth(ir, dark)
    ir[: int(0.012 * SR)] = 0
    return ir / np.sqrt((ir**2).sum())


def music(total, sc, seed):
    """Note lunghe, basso profondo. Tensione ai problemi, silenzio prima del futuro, poi apertura."""
    rng = np.random.default_rng(seed)
    n = int(total * SR)
    t = np.arange(n) / SR
    root = 55.0 * 2 ** (rng.integers(-3, 4) / 12)
    L, R = np.zeros(n), np.zeros(n)

    def note(freq, a, b, amp, bright=0.35, pan=0.0, att=1.6, rel=2.2):
        i, j = max(0, int((a - att / 2) * SR)), min(n, int((b + rel) * SR))
        if j <= i:
            return
        x = t[i:j]
        env = np.clip((x - x[0]) / att, 0, 1) ** 1.5 * np.clip((x[-1] - x) / rel, 0, 1) ** 1.5
        s = np.zeros(j - i)
        for h in range(1, 7):
            det = 1 + 0.0009 * np.sin(h * 1.7 + freq)
            wob = 1 + 0.25 * np.sin(2 * np.pi * (0.07 + 0.021 * h) * x + h + freq)
            s += bright ** (h - 1) * wob * np.sin(2 * np.pi * freq * h * det * x + h * h)
        s *= env * amp
        L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))

    # Scala minore nel passato, con la terza maggiore dal futuro in poi: si sente la luce che cambia.
    chords = {"museum": [0, 7, 12, 15], "past": [0, 7, 12, 15], "present": [0, 5, 12, 17], "future": [0, 7, 14, 16, 19]}
    units = list(o.units(sc))
    first_future = next((s["start"] for s in sc["scenes"] if s["period"] == "future"), total)
    for uid, u, _ in units:
        kind = "museum" if uid == "hook" else "future" if uid == "closing" else u["period"]
        a, b = u["start"], u["end"]
        note(root, a, b, 0.55, 0.42, att=1.2)
        for k, st in enumerate(chords[kind][1:]):
            note(root * 2 ** (st / 12) * 2, a + 0.12 * k, b, 0.20 / (1 + 0.25 * k), 0.33, pan=(-1) ** k * 0.5)
        if u.get("template") == "problem-hit":
            note(root * 2 ** (13 / 12) * 2, a, b - 0.2, 0.10, 0.5, att=0.9, rel=0.8)
        if kind == "future":
            note(root * 8 * 2 ** (7 / 12), a, b, 0.035, 0.2, pan=0.7, att=2.4)
    # Battito: note pizzicate su un passo costante. Più fitte nei problemi, più alte nel futuro, assenti nel museo.
    step = 60 / 96 / 2
    for i in range(int(total / step)):
        a = i * step
        u = next(((x, y) for x, y, _ in units if y["start"] <= a < y["end"]), None)
        if not u or u[0] in ("hook", "closing"):
            continue
        fut = u[1]["period"] == "future"
        ch = chords["future" if fut else "present"]
        if i % 4 in ((0, 3) if u[1]["template"] != "problem-hit" else (0, 1, 2, 3)):
            f0 = root * (8 if fut else 4) * 2 ** (ch[(i * 3 + i // 8) % len(ch)] / 12)
            m = min(int(0.5 * SR), n - int(a * SR)); q = np.arange(m) / SR; j = int(a * SR)
            x = (np.sin(2 * np.pi * f0 * q) + 0.3 * np.sin(4 * np.pi * f0 * q) * np.exp(-q * 9)) * np.exp(-q * 8) * np.clip(q / 0.004, 0, 1) * (0.30 if i % 4 == 0 else 0.18)
            p = 0.5 * np.sin(i * 1.3)
            L[j: j + m] += x * (1 - max(0, p)); R[j: j + m] += x * (1 + min(0, p))
        if i % 8 == 0:
            m = min(int(0.35 * SR), n - int(a * SR)); q = np.arange(m) / SR; j = int(a * SR)
            x = np.sin(2 * np.pi * (48 * q + 1.6 * (1 - np.exp(-q * 30)))) * np.exp(-q * 11) * 0.55
            L[j: j + m] += x; R[j: j + m] += x
    g = np.ones(n)
    for cut in (first_future, sc["closing"]["start"]):
        g *= 1 - 0.85 * np.exp(-(((t - (cut - 0.35)) / 0.45) ** 2))  # quasi silenzio prima delle rivelazioni
    g *= np.clip(t / 0.4, 0, 1) * np.clip((total - t) / 1.3, 0, 1)
    out = np.stack([L * g, R * g], 1)
    return out / np.sqrt((out**2).mean())


def place_sfx(name, at, total):
    lib = {i["id"]: i for i in json.loads((o.root() / "library/index.json").read_text())["items"]}
    item = lib.get(f"sfx/{name}")
    if not item:
        have = ", ".join(sorted(k[4:] for k in lib if k.startswith("sfx/")))
        raise o.OttoError(f"L'effetto '{name}' non è in library/index.json. Disponibili: {have}.")
    if not item.get("license"):
        raise o.OttoError(f"L'effetto '{name}' non ha la licenza annotata in library/index.json. Aggiungila prima di usarlo.")
    x = load(o.root() / item["file"])
    x = x / (np.abs(x).max() + 1e-9)
    env = smooth(np.abs(x), 0.01)
    builds = name in ("riser", "whoosh-cinematic")
    hit = int(env.argmax()) if builds else int(np.argmax(env > 0.5 * env.max()))
    lead = min(hit, int((2.4 if builds else 0.15) * SR))
    x = x[hit - lead: hit + int(1.8 * SR)]
    f = min(len(x) // 3, int((0.8 if builds else 0.02) * SR)) or 1
    x[:f] *= np.linspace(0, 1, f) ** 2
    e = min(len(x) // 2, int(0.8 * SR)) or 1
    x[-e:] *= np.linspace(1, 0, e) ** 2
    out = np.zeros(int(total * SR))
    i = int((at + 1 / 30) * SR) - lead  # l'effetto cade un fotogramma dopo l'immagine
    a, b = max(0, i), min(len(out), i + len(x))
    out[a:b] = x[a - i: b - i]
    return out


def synth(name, sec, rng):
    """Suoni di scena costruiti qui, senza licenze. La durata segue l'azione sullo schermo."""
    n = int(sec * SR)
    t = np.arange(n) / SR
    k = t / sec
    noise = lambda dark: (lambda x: x / (np.abs(x).max() + 1e-9))(smooth(rng.standard_normal(n), dark))
    if name == "ticks":  # tante colonnine che si agganciano una dopo l'altra, dal grave all'acuto
        x = np.zeros(n)
        for i in range(30):
            a = int((i / 30 * 0.92 + rng.uniform(-0.006, 0.006)) * n)
            m = min(int(0.09 * SR), n - max(a, 0))
            q = np.arange(m) / SR
            f = 520 * 2 ** (i / 30 * 1.1) * rng.uniform(0.985, 1.015)
            x[max(a, 0): max(a, 0) + m] += (np.sin(2 * np.pi * f * q) + 0.35 * np.sin(2 * np.pi * f * 2.76 * q)) * np.exp(-q * 62) * (0.7 + 0.3 * rng.random())
    elif name == "pour":  # liquido denso
        x = noise(0.0011) * (0.55 + 0.45 * smooth(np.abs(noise(0.03)), 0.05) / 0.4) * np.sin(np.pi * k) ** 0.5
        for _ in range(int(sec * 9)):
            a = rng.integers(0, max(1, n - 6000)); q = np.arange(5000) / SR
            x[a: a + 5000] += 0.30 * np.sin(2 * np.pi * (190 + 1500 * q + 90 * rng.random()) * q) * np.exp(-q * 42)
    elif name == "air":  # aria fresca che sale
        x = (noise(0.00025) - noise(0.0016) * 0.4) * np.sin(np.pi * k ** 0.7) ** 1.4 * (0.75 + 0.25 * np.sin(2 * np.pi * 1.3 * t))
    elif name == "shimmer":  # luce che si accende
        x = sum(np.sin(2 * np.pi * f * t + i) * np.exp(-np.maximum(0, t - 0.07 * i) * (3.2 / sec)) * (t > 0.07 * i) * np.clip((t - 0.07 * i) / 0.03, 0, 1) / (1 + 0.5 * i) for i, f in enumerate((880, 1318.5, 1760, 2637, 3520)))
        x = x * np.clip((sec - t) / 0.4, 0, 1)
    elif name == "hum":  # campo che tiene sospeso l'oggetto
        x = (np.sin(2 * np.pi * 82.4 * t) + 0.5 * np.sin(2 * np.pi * 123.6 * t + np.sin(2 * np.pi * 0.7 * t)) + 0.25 * np.sin(2 * np.pi * 247.2 * t)) * np.sin(np.pi * k) ** 0.6
    elif name == "sink":  # peso che affonda: nota che scende
        x = np.sin(2 * np.pi * (70 * t + 55 * sec * (1 - np.exp(-3 * k)) / 3)) * np.exp(-2.5 * k) * np.clip(t / 0.01, 0, 1)
    elif name == "cloth":  # stoffa che scivola
        x = noise(0.0004) * (0.4 + 0.6 * np.abs(noise(0.045)) / 0.6) * np.sin(np.pi * k ** 0.8)
    else:
        return None
    return x / (np.abs(x).max() + 1e-9)


SYNTH = ("ticks", "pour", "air", "shimmer", "hum", "sink", "cloth")


def moment(sc, where):
    """"s05.columns-0.1", "s05", "s05:end+0.2", "closing.you#2": lo stesso appiglio usato dalle immagini."""
    m = re.fullmatch(r"(hook|closing|s\d+)(:end|\.([\w'’]+)(?:#(\d))?)?([+-][\d.]+)?", where)
    if not m:
        raise o.OttoError(f"sounds.json: non capisco il momento '{where}'. Esempi: s05.columns-0.1, s05:end, closing.you#2")
    u = next(u for uid, u, _ in o.units(sc) if uid == m[1])
    t = u["end"] if m[2] == ":end" else u["start"]
    if m[3]:
        hits = [w["start"] for w in u["words"] if o.norm(w["text"]) == o.norm(m[3])]
        if len(hits) < int(m[4] or 1):
            raise o.OttoError(f"sounds.json: la parola '{m[3]}' non è in {m[1]}.")
        t = hits[int(m[4] or 1) - 1]
    return t + float(m[5] or 0)


def cues(sc, path, total, rng):
    """film/sounds.json: più suoni per scena, ognuno legato a una parola come l'azione che accompagna."""
    out, used = np.zeros(int(total * SR)), []
    for q in json.loads(path.read_text("utf8")):
        at, name = moment(sc, q["at"]), q["sfx"]
        if name in SYNTH:
            x = synth(name, q.get("seconds", 1.0), rng)
            f = int(0.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
            i = max(0, int(at * SR)); x = x[: len(out) - i]
            y = np.zeros(len(out)); y[i: i + len(x)] = x
        else:
            y = place_sfx(name, at, total)[: len(out)]
        out[: len(y)] += y * db(q.get("db", -18))
        used.append({"at": round(at, 3), "sfx": name})
    return out, used


def key_time(u):
    k = u.get("key_word")
    for w in u["words"]:
        if k and o.norm(w["text"]) == o.norm(k):
            return w["start"]
    return u["start"] + (u["end"] - u["start"]) * 0.35


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    a = ap.parse_args()
    cfg, sc = o.config(), o.load_scenes(a.episode)
    d = o.episode_dir(a.episode) / "audio"
    if sc["closing"].get("end") is None:
        raise o.OttoError("Mancano i tempi in scenes.json: esegui prima build_audio.py e apply_timing.py.")
    meta, total = json.loads((d / "audio_meta.json").read_text()), sc["closing"]["end"]
    n, A = int(total * SR), cfg["audio"]
    seed = int(hashlib.sha256(a.episode.encode()).hexdigest()[:8], 16)
    rng = np.random.default_rng(seed)

    dry, big, small = np.zeros(n), np.zeros(n), np.zeros(n)
    for uid, u, _ in o.units(sc):
        v = meta["voices"][uid]
        x = load(d / v["path"])
        lo, hi = (int(q * SR) for q in v["voiced"])
        x = x[lo:hi].copy()
        f = int(0.012 * SR)
        x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        x *= 0.1 / (np.sqrt((x**2).mean()) + 1e-9)  # stessa voce, stesso volume in ogni scena
        i = int((v["voiced"][0] + v["offset"]) * SR)
        x = x[: n - i]
        dry[i: i + len(x)] += x
        museum = uid in ("hook", "closing")
        (big if museum else small)[i: i + len(x)] += x * (1.0 if museum else 0.55 if u.get("period") == "future" else 0.3)
    # Il museo è enorme e risuona; dentro l'oggetto lo spazio è piccolo e la voce più vicina.
    wet = np.stack([convolve(big, room(2.4, rng, 0.00012)) * 0.30 + convolve(small, room(0.7, rng, 0.00008)) * 0.28 for _ in range(2)], 1)
    voice = np.stack([dry, dry], 1) + wet

    talk = np.clip(smooth((np.abs(dry) > 0.008).astype(float), 0.35) * 1.6, 0, 1)
    m = music(total, sc, seed)[:n] * db(A["music_db"]) * (db(-A["duck_db"]) ** talk)[:, None] * 0.9
    fx = np.zeros(n)
    used = []
    enter = sc["hook"]["end"] - 0.55
    film = d.parent / "film/sounds.json"
    if film.is_file():
        fx, used = cues(sc, film, total, rng)
        fx = fx[:n]
    for uid, u, _ in [] if film.is_file() else o.units(sc):
        name = "whoosh-cinematic" if uid == "hook" else u.get("sfx")
        if name:
            at = enter if uid == "hook" else key_time(u)
            fx += place_sfx(name, at, total)[:n] * db(-15)
            used.append({"scene": uid, "sfx": name, "at": round(at, 3)})
    mix = voice + m + fx[:, None]
    mix *= 0.5 / np.abs(mix).max()
    raw = d / "mix.raw.wav"
    sf.write(raw, mix, SR, subtype="FLOAT")

    # Due passaggi: prima si misura, poi si porta al livello giusto lasciando margine per la compressione AAC.
    def measure(path):
        r = __import__("subprocess").run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        s = r[r.rindex("Summary:"):]
        return float(s.split("I:")[1].split("LUFS")[0]), float(s.split("Peak:")[1].split("dBFS")[0])
    out, gain = d / "mix.wav", A["lufs"] - measure(raw)[0]
    for _ in range(3):
        o.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
               f"volume={gain:.2f}dB,aresample=192000,alimiter=limit={db(A['true_peak_db'] - 1.0):.4f}:attack=3:release=60:level=false,aresample={SR}",
               "-c:a", "pcm_s24le", out])
        lufs, peak = measure(out)
        if abs(lufs - A["lufs"]) < 0.25:
            break
        gain += A["lufs"] - lufs
    raw.unlink()
    o.write_json(d / "mix.json", {"lufs": lufs, "true_peak_db": peak, "seconds": round(total, 3), "sfx": used,
                                  "music": "generata da mix_audio.py, nessuna licenza di terzi", "seed": seed})
    print(f"OK mix: {o.rel(out)}, {lufs:.1f} LUFS, picco {peak:.1f} dBTP, {len(used)} effetti")


if __name__ == "__main__":
    o.main(run)
