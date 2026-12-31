#!/usr/bin/env python3
"""Crea la voce dell'episodio con il motore audio di media-use, una riga per scena.

Rifà solo le righe cambiate. Se la durata esce dai limiti corregge pause e velocità (massimo 6%).
Dopo: apply_timing.py, poi mix_audio.py.
"""
import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
from voicelib import o, plan, spoken
import elevenlabs
import spend
import soundfile as sf
import numpy as np

ENGINE = HERE.parents[2] / "media-use/audio/scripts/audio.mjs"
GAPS = (0.38, 0.50, 0.26)


def voiced(path):
    """Inizio e fine del parlato, escludendo il silenzio che la sintesi lascia ai bordi."""
    x, sr = sf.read(path)
    if x.ndim > 1:
        x = x.mean(axis=1)
    n = int(sr * 0.01)
    e = np.sqrt(np.convolve(x**2, np.ones(n) / n, "same"))
    on = np.flatnonzero(e > max(0.004, e.max() * 0.02))
    if not len(on):
        raise o.OttoError(f"{o.rel(path)} è muto. Cancella il file e riesegui build_audio.py.")
    return max(0.0, on[0] / sr - 0.02), min(len(x) / sr, on[-1] / sr + 0.04)


def synth_eleven(ep, sc, voice, speed, force):
    """Voce finale. Ogni riga si paga una volta sola: la velocità si corregge qui, sul file, senza rigenerare."""
    d = o.episode_dir(ep) / "audio"
    meta_p = d / "audio_meta.json"
    meta = json.loads(meta_p.read_text()) if meta_p.is_file() else {"voices": {}}
    U = [(u, spoken(t)) for u, _, t in o.units(sc)]
    want = {u: {"text": t, "voice": voice["voice"], "provider": "elevenlabs", "model": voice["model"], "settings": voice.get("settings")} for u, t in U}
    raw = lambda u: d / "assets/voice" / f"{u}.raw.wav"
    todo = [u for u in want if force or meta["voices"].get(u, {}).get("key") != want[u] or not raw(u).is_file()]
    if todo:
        cost = sum(len(want[u]["text"]) for u in todo)
        spend.guard(ep, "elevenlabs", voice["model"], cost)  # prima di iniziare: niente voce a metà per crediti finiti
        print(f"ElevenLabs: {len(todo)} righe su {len(want)}, circa {cost} crediti")
    for i, (u, t) in enumerate(U):
        if u in todo:
            words = elevenlabs.speak(ep, t, voice, raw(u), U[i - 1][1] if i else None, U[i + 1][1] if i + 1 < len(U) else None)
            meta["voices"][u] = {"key": want[u], "raw_words": words}
            o.write_json(meta_p, meta)  # subito: se la riga dopo fallisce, questa non si ripaga
        out = d / "assets/voice" / f"{u}.wav"
        o.run(["ffmpeg", "-y", "-v", "error", "-i", raw(u), "-af", f"atempo={speed:.4f}", "-ar", "44100", out])
        meta["voices"][u].update(path=f"assets/voice/{u}.wav", voiced=voiced(out),
                                 words=[{**w, "start": w["start"] / speed, "end": w["end"] / speed} for w in meta["voices"][u]["raw_words"]])
    meta["voices"] = {u: meta["voices"][u] for u in want}
    meta["speed"], meta["provider"], meta["voice_id"] = round(speed, 3), "elevenlabs", voice["voice"]
    o.write_json(meta_p, meta)
    return meta


def synth(ep, sc, voice, speed, force):
    if voice["provider"] == "elevenlabs":
        return synth_eleven(ep, sc, voice, speed, force)
    d = o.episode_dir(ep) / "audio"
    meta_p = d / "audio_meta.json"
    meta = json.loads(meta_p.read_text()) if meta_p.is_file() else {"voices": {}}
    want = {}
    for uid, _, text in o.units(sc):
        want[uid] = {"text": spoken(text), "voice": voice["voice"], "provider": voice["provider"], "speed": round(speed, 3)}
    todo = [u for u, k in want.items()
            if force or meta["voices"].get(u, {}).get("key") != k or not (d / "assets/voice" / f"{u}.wav").is_file()]
    if todo:
        print(f"Sintesi di {len(todo)} righe su {len(want)} con {voice['provider']}/{voice['voice']} a velocità {speed:.3f}")
        req = {"provider": voice["provider"], "voice": voice["voice"], "lang": voice["lang"], "speed": round(speed, 3),
               "lines": [{"id": u, "text": want[u]["text"]} for u in todo], "bgm": {"mode": "none"}}
        o.write_json(d / "audio_request.json", req)
        env = o.hf_env()
        # Fornitore sempre esplicito: senza, il motore potrebbe sceglierne uno a pagamento da solo.
        if voice["provider"] == "kokoro":
            for k in ("ELEVENLABS_API_KEY", "HEYGEN_API_KEY", "HYPERFRAMES_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY"):
                env.pop(k, None)
        o.run(["node", ENGINE, "--hyperframes", d, "--request", d / "audio_request.json", "--out", d / "engine_meta.json",
               "--provider", voice["provider"], "--only", "tts", "--no-bgm"], env=env, cwd=d, timeout=900)
        got = {v["id"]: v for v in json.loads((d / "engine_meta.json").read_text())["voices"]}
        for u in todo:
            if u not in got:
                raise o.OttoError(f"La voce di {u} non è stata creata. Riesegui; se succede ancora, controlla: npx hyperframes doctor")
            if not got[u]["words"]:
                raise o.OttoError(f"{u}: audio creato ma senza tempi delle parole. Installa la trascrizione locale: "
                                  "npx hyperframes models install parakeet")
            meta["voices"][u] = {"key": want[u], "path": f"assets/voice/{u}.wav", "words": got[u]["words"],
                                 "voiced": voiced(d / "assets/voice" / f"{u}.wav")}
    meta["voices"] = {u: meta["voices"][u] for u in want}
    meta["speed"], meta["provider"], meta["voice_id"] = round(speed, 3), voice["provider"], voice["voice"]
    o.write_json(meta_p, meta)
    return meta


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    ap.add_argument("--force", action="store_true", help="rifà tutte le righe anche se il testo non è cambiato")
    a = ap.parse_args()
    cfg, sc = o.config(), o.load_scenes(a.episode)
    if sc["mode"] == "final" and not cfg["spend"]["final_enabled"]:
        raise o.OttoError("L'episodio è in modalità final, che spende crediti, e config.json ha final_enabled=false. "
                          "Serve prima il sì di Francesco al preventivo: produce.py quote.")
    if not ENGINE.is_file():
        raise o.OttoError("Manca la skill media-use. Installa le skill di base come spiegato in README.md, sezione Installazione.")
    voice = cfg["voice"][sc["mode"]]
    if not voice["voice"]:
        raise o.OttoError(f"In config.json manca voice.{sc['mode']}.voice: scegli la voce fissa di Otto.")
    V, base, limit = cfg["video"], voice["speed"], cfg["voice"]["max_speed_change"]

    mp = o.episode_dir(a.episode) / "audio/audio_meta.json"
    old = json.loads(mp.read_text()) if mp.is_file() else {}
    got = old.get("voices", {})
    if got and all(got.get(u, {}).get("imported") and got[u]["key"]["text"] == spoken(t) for u, _, t in o.units(sc)) and not a.force:
        print(f"OK voce: importata da {old['provider']}, testo invariato, la tengo")
        return
    if any(v.get("imported") for v in got.values()) and not a.force:
        raise o.OttoError("Il testo è cambiato e la voce è di quelle a pagamento: non la sostituisco da solo. "
                          "Fai rileggere le righe cambiate (import_voice.py), oppure --force per tornare alla voce gratuita.")

    speed, meta = base, synth(a.episode, sc, voice, base, a.force)
    for attempt in range(2):
        clips = {u: v["voiced"] for u, v in meta["voices"].items()}
        best = None
        for gap in GAPS:
            _, total = plan(sc, clips, cfg, gap)
            if V["min_seconds"] + 0.5 <= total <= V["max_seconds"] - 0.5:
                best = (gap, total)
                break
        if best:
            break
        gap = GAPS[1] if total < V["min_seconds"] + 5 else GAPS[2]
        _, total = plan(sc, clips, cfg, gap)
        speech = sum(e - s for u, (s, e) in clips.items() if u != "hook")
        goal = V["min_seconds"] + 1 if total < V["min_seconds"] + 5 else V["max_seconds"] - 1
        factor = speech / max(1.0, speech + goal - total)
        if attempt or abs(factor - 1) > limit:
            words = sum(o.word_count(t) for _, _, t in o.units(sc))
            delta = round((goal - total) / (speech / max(1, words)))
            raise o.OttoError(f"Durata prevista {total:.1f}s, fuori da {V['min_seconds']}-{V['max_seconds']}s anche con la velocità corretta del "
                              f"{limit:.0%}. Rimanda il testo a otto-director: {'aggiungi' if delta > 0 else 'togli'} circa {abs(delta)} parole.")
        speed = base * factor
        meta = synth(a.episode, sc, voice, speed, False)
    meta["gap"], meta["planned_total"] = best[0], round(best[1], 3)
    o.write_json(o.episode_dir(a.episode) / "audio/audio_meta.json", meta)
    print(f"OK voce: {len(meta['voices'])} righe, velocità {speed:.3f}, pausa {best[0]}s, durata prevista {best[1]:.1f}s")


if __name__ == "__main__":
    o.main(run)
