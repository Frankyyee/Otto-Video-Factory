#!/usr/bin/env python3
"""Controlla la colonna sonora finita: la ritrascrive, la confronta con lo script e misura i livelli."""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from voicelib import align, o


def transcribe(path):
    with tempfile.TemporaryDirectory() as tmp:
        o.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", f"{tmp}/a.wav"])
        r = o.hf(["transcribe", f"{tmp}/a.wav", "--engine", "parakeet", "--json", "-d", tmp], cwd=Path(tmp), timeout=300)
        files = [p for p in Path(tmp).rglob("*.json") if "transcript" in p.name]
        if not files:
            raise o.OttoError(f"La trascrizione non ha prodotto file: {r.stdout[-300:]}")
        data = json.loads(files[0].read_text())
    return data if isinstance(data, list) else data.get("words", [])


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    s = r[r.rindex("Summary:"):]
    return float(s.split("I:")[1].split("LUFS")[0]), float(s.split("Peak:")[1].split("dBFS")[0])


def silences(path, minimum=1.2):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-map", "0:a:0", "-af", f"silencedetect=noise=-50dB:d={minimum}", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return [(float(a), float(b)) for a, b in zip(re.findall(r"silence_start: ([\d.]+)", r), re.findall(r"silence_end: ([\d.]+)", r))]


def onset_error(ep, sc):
    """Distanza massima tra la prima parola scritta e il primo suono, scena per scena."""
    import numpy as np
    import soundfile as sf
    d = o.episode_dir(ep) / "audio"
    meta, worst = json.loads((d / "audio_meta.json").read_text()), 0.0
    for uid, u, _ in o.units(sc):
        x, sr = sf.read(d / meta["voices"][uid]["path"])
        n = int(sr * 0.01)
        e = np.sqrt(np.convolve(x**2, np.ones(n) / n, "same"))
        t = np.flatnonzero(e > e.max() * 0.03)[0] / sr + meta["voices"][uid]["offset"]
        worst = max(worst, abs(t - u["words"][0]["start"]))
    return worst


def check(ep, path, cfg, sc):
    """Ritorna (problemi, misure). Usato anche da qc.py sul video finito."""
    bad, A = [], cfg["audio"]
    text = " ".join(t for _, _, t in o.units(sc))
    planned = [w for _, u, _ in o.units(sc) for w in u["words"]]
    heard = transcribe(path)
    words, good = align(text, heard)
    ratio = good / len(words)
    if ratio < 0.97:
        bad.append(f"parole riconosciute {ratio:.1%}, minimo 97%: riascolta e riscrivi le parole che la voce pronuncia male")
    # Il trascrittore anticipa fino a 0,25 s la prima parola dopo una pausa. Quelle parole si controllano quindi
    # sull'attacco vero del suono nel file (lo fa onset_error), tutte le altre sulla trascrizione.
    first, k = set(), 0
    for _, u, _ in o.units(sc):
        first |= {k, k + 1}
        k += len(u["words"])
    diff = [a["start"] - b["start"] for i, (a, b) in enumerate(zip(words, planned)) if i not in first]
    mid = sorted(diff)[len(diff) // 2]
    off = sorted(map(abs, diff))
    p95 = max(off[int(len(off) * 0.95)], abs(mid))
    lead = onset_error(ep, sc)
    if p95 > 0.15:
        bad.append(f"voce e tempi scritti distano {p95:.2f}s (95% delle parole), massimo 0,15: riesegui apply_timing.py e mix_audio.py")
    if lead > 0.15:
        bad.append(f"l'attacco di una scena dista {lead:.2f}s dal suono, massimo 0,15: riesegui apply_timing.py")
    lufs, peak = loudness(path)
    if abs(lufs - A["lufs"]) > A["lufs_tolerance"]:
        bad.append(f"livello {lufs:.1f} LUFS, atteso {A['lufs']} ±{A['lufs_tolerance']}: riesegui mix_audio.py")
    if peak > A["true_peak_db"]:
        bad.append(f"picco {peak:.1f} dBTP, massimo {A['true_peak_db']}")
    bad += [f"silenzio di {b - a:.1f}s a {a:.1f}s" for a, b in silences(path)]
    return bad, {"parole_riconosciute": round(ratio, 4), "scarto_95_s": round(p95, 3), "scarto_attacchi_s": round(lead, 3), "lufs": lufs, "picco_dbtp": peak}


def run():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("episode")
    a = ap.parse_args()
    cfg, sc = o.config(), o.load_scenes(a.episode)
    mix = o.episode_dir(a.episode) / "audio/mix.wav"
    if not mix.is_file():
        raise o.OttoError("Manca audio/mix.wav: esegui mix_audio.py.")
    bad, m = check(a.episode, mix, cfg, sc)
    lib = json.loads((o.root() / "library/index.json").read_text())["items"]
    bad += [f"{i['id']}: licenza mancante in library/index.json" for i in lib if i["file"].startswith("library/sfx") and not i.get("license")]
    print(json.dumps(m, ensure_ascii=False))
    for b in bad:
        print(f"  - {b}", file=sys.stderr)
    print("AUDIO DA SISTEMARE" if bad else "OK audio", file=sys.stderr if bad else sys.stdout)
    return 1 if bad else 0


if __name__ == "__main__":
    o.main(run)
