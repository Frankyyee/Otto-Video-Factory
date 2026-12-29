#!/usr/bin/env python3
"""Monta la colonna sonora: voce con riverbero, musica abbassata sotto la voce, un effetto per scena.

Produce audio/mix.wav, unico file audio del video. La musica draft è generata qui (note lunghe e un basso):
non costa nulla, non ha problemi di licenza e cambia tonalità per episodio.
"""
import argparse
import hashlib
import json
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
    for uid, u, _ in o.units(sc):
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
