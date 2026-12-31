#!/usr/bin/env python3
"""Porta nell'episodio una voce fatta altrove (ElevenLabs), già pagata e scaricata. Non chiama nessun servizio.

  import_voice.py bed-2050 --lines                    il testo da far leggere, riga per riga
  import_voice.py bed-2050 --dir /percorso/voce       un file per riga: hook.mp3, s01.mp3 … closing.mp3 (o .wav)
  import_voice.py bed-2050 --remove                   torna alla voce gratuita al prossimo build_audio.py

I tempi delle parole li misura Parakeet in locale: valgono anche se il servizio non li restituisce.
Dopo: apply_timing.py, mix_audio.py, check_audio.py. I tempi cambiano, quindi il film va rivisto.
"""
import argparse
import json
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_audio import GAPS, voiced
from voicelib import align, o, plan, spoken


def words_of(wav):
    with tempfile.TemporaryDirectory() as t:
        r = o.hf(["transcribe", wav, "--json", "--engine", "parakeet", "--dir", t], cwd=Path(t), timeout=300)
    for line in r.stdout.splitlines() + r.stderr.splitlines():
        if line.startswith('{"type":"words"'):
            return json.loads(line)["words"]
    raise o.OttoError(f"Parakeet non ha riconosciuto parole in {wav.name}: il file è giusto?")


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    ap.add_argument("--dir")
    ap.add_argument("--lines", action="store_true")
    ap.add_argument("--remove", action="store_true")
    ap.add_argument("--name", default="elevenlabs", help="chi ha fatto la voce, per il registro")
    a = ap.parse_args()
    cfg, sc = o.config(), o.load_scenes(a.episode)
    U = list(o.units(sc))
    if a.lines:
        for uid, _, text in U:
            print(f"{uid}\t{spoken(text)}")
        print(f"Totale: {sum(len(spoken(t)) for _, _, t in U)} caratteri", file=sys.stderr)
        return
    d = o.episode_dir(a.episode) / "audio"
    if a.remove:
        meta = json.loads((d / "audio_meta.json").read_text())
        for v in meta["voices"].values():
            v.pop("imported", None)
        o.write_json(d / "audio_meta.json", meta)
        print("OK: al prossimo build_audio.py torna la voce gratuita.")
        return
    if not a.dir:
        raise o.OttoError("Indica --dir con la cartella dei file, oppure --lines per vedere i testi.")
    src = {}
    for uid, _, _ in U:
        f = next((p for e in ("wav", "mp3", "m4a", "flac") if (p := Path(a.dir) / f"{uid}.{e}").is_file()), None)
        if not f:
            raise o.OttoError(f"Manca il file della riga {uid} in {a.dir}: servono tutte, {', '.join(u for u, _, _ in U)}.")
        src[uid] = f
    # Si prepara tutto a parte: la voce in uso cambia solo se ogni riga è a posto.
    with tempfile.TemporaryDirectory(dir=d) as t:
        t = Path(t)

        def one(x):
            uid, _, text = x
            w = t / f"{uid}.wav"
            o.run(["ffmpeg", "-y", "-v", "error", "-i", src[uid], "-ac", 1, "-ar", 48000, "-c:a", "pcm_s16le", w])
            asr = words_of(w)
            _, good = align(text, asr)
            return uid, {"key": {"text": spoken(text), "provider": a.name}, "imported": a.name, "path": f"assets/voice/{uid}.wav", "words": asr, "voiced": voiced(w)}, good, len(text.split())
        with ThreadPoolExecutor(2) as ex:
            R = list(ex.map(one, U))
        weak = [f"{u} ({g}/{n})" for u, _, g, n in R if g < n * 0.8]
        if weak:
            raise o.OttoError(f"La voce non corrisponde al copione in: {', '.join(weak)}. Nulla è stato cambiato.")
        voices = {u: v for u, v, _, _ in R}
        V, clips = cfg["video"], {u: v["voiced"] for u, v in voices.items()}
        totals = [(g, plan(sc, clips, cfg, g)[1]) for g in GAPS]
        ok = next(((g, x) for g, x in totals if V["min_seconds"] <= x <= V["max_seconds"]), None)
        if not ok:
            raise o.OttoError(f"Con questa voce il video durerebbe {totals[0][1]:.1f}s, fuori da {V['min_seconds']}-{V['max_seconds']}s. Serve un'altra velocità di lettura. Nulla è stato cambiato.")
        (d / "assets/voice").mkdir(parents=True, exist_ok=True)
        for u in voices:
            (t / f"{u}.wav").replace(d / "assets/voice" / f"{u}.wav")
    o.write_json(d / "audio_meta.json", {"voices": voices, "speed": 1.0, "provider": a.name, "voice_id": a.name, "gap": ok[0], "planned_total": round(ok[1], 3)})
    print(f"OK voce importata: {len(voices)} righe, durata prevista {ok[1]:.1f}s. Ora apply_timing.py, mix_audio.py, check_audio.py.")


if __name__ == "__main__":
    o.main(run)
