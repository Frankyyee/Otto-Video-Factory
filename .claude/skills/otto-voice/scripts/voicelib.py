"""Parti comuni di otto-voice: testo parlato, allineamento delle parole, piano dei tempi."""
import difflib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "otto-produce/scripts"))
import ottolib as o

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "x x twenty thirty forty fifty sixty seventy eighty ninety".split()


def _two(n):
    return ONES[n] if n < 20 else TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])


def year_words(m):
    """2150 -> twenty one fifty. Senza, la voce può leggere 'two thousand one hundred and fifty', più lungo e piatto."""
    n = int(m.group(0))
    hi, lo = divmod(n, 100)
    if lo == 0:
        return "two thousand" if n == 2000 else f"{_two(hi)} hundred"
    if 2000 < n < 2010:
        return "two thousand " + _two(lo)
    return f"{_two(hi)} {'oh ' if lo < 10 else ''}{_two(lo)}"


def spoken(text):
    return re.sub(r"\b(1[1-9]|2[01])\d\d\b", year_words, text)


def tokens(words):
    """[(testo normalizzato, indice della parola di partenza)], con i numeri scritti in lettere."""
    out = []
    for i, w in enumerate(words):
        for part in re.split(r"[\s\-–—]+", spoken(w)):
            n = o.norm(part)
            if n:
                out.append((n, i))
    return out


def align(text, asr):
    """Dà a ogni parola del copione i tempi della trascrizione. Ritorna (parole, parole riconosciute)."""
    script = text.split()
    a, b = tokens(script), tokens([w["text"] for w in asr])
    hit = {}
    sm = difflib.SequenceMatcher(None, [x[0] for x in a], [x[0] for x in b], autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                hit.setdefault(a[i1 + k][1], []).append(b[j1 + k][1])
    good = sum(1 for i, w in enumerate(script) if len(hit.get(i, [])) >= max(1, len([t for t in a if t[1] == i])))
    out = [None] * len(script)
    for i, js in hit.items():
        out[i] = [asr[min(js)]["start"], asr[max(js)]["end"]]
    # Le parole non riconosciute si spartiscono lo spazio tra le vicine, in proporzione alle lettere.
    end = asr[-1]["end"] if asr else 0.0
    i = 0
    while i < len(out):
        if out[i] is None:
            j = i
            while j < len(out) and out[j] is None:
                j += 1
            t0 = out[i - 1][1] if i else (asr[0]["start"] if asr else 0.0)
            t1 = out[j][0] if j < len(out) else max(end, t0 + 0.2 * (j - i))
            size = [max(1, len(w)) for w in script[i:j]]
            t = t0
            for k, n in enumerate(size):
                step = max(0.02, (t1 - t0) * n / sum(size))
                out[i + k] = [t, t + step]
                t += step
            i = j
        else:
            i += 1
    prev = 0.0
    for w in out:  # tempi sempre crescenti
        w[0] = max(w[0], prev)
        w[1] = max(w[1], w[0] + 0.04)
        prev = w[1]
    return [{"text": s, "start": w[0], "end": w[1]} for s, w in zip(script, out)], good


def plan(sc, clips, cfg, gap):
    """Piano dei tempi: la voce comanda, le scene la seguono.

    clips: {id: (inizio voce, fine voce)} dentro ogni file audio.
    Ogni scena parte LEAD secondi prima della sua voce, così l'immagine arriva un soffio prima della parola.
    """
    LEAD = 0.12
    V = cfg["video"]
    ids = [i for i, _, _ in o.units(sc)]
    per = {s["id"]: s["period"] for s in sc["scenes"]}
    starts, t = {}, 0.0
    first = clips["hook"][1] - clips["hook"][0]
    H = V["hook_seconds"]
    if first > H - 0.55:
        raise o.OttoError(f"L'apertura dura {first:.1f}s: deve stare in {H - 0.55:.1f}s. "
                          "Rimandala a otto-director e togli circa "
                          f"{int((first - H + 0.55) / 0.33) + 1} parole.")
    starts["hook"] = 0.30
    t = H
    rows = [{"id": "hook", "start": 0.0, "voice": 0.30}]
    for prev, uid in zip(ids, ids[1:]):
        if uid != ids[1]:
            pause = gap
            if uid == "closing" or (per.get(uid) == "future" and per.get(prev) != "future"):
                pause = max(0.60, gap)  # le due pause lunghe: prima del futuro e prima della chiusura
            t += pause
        voice = t + (0.18 if uid == ids[1] else 0.0)
        rows.append({"id": uid, "start": voice - (0.18 if uid == ids[1] else LEAD), "voice": voice})
        t = voice + clips[uid][1] - clips[uid][0]
    total = t + V["end_tail_seconds"]
    for r, nxt in zip(rows, rows[1:]):
        r["end"] = nxt["start"]
    rows[-1]["end"] = total
    return rows, total
