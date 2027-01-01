#!/usr/bin/env python3
"""Controlla la scrittura del copione: apertura, tensione, connettivi, finale, ritmo, importanza, fedeltà alla storia.

Misura ciò che si può contare. Se una frase è bella lo decidono script-writer e director.
Le regole sono spiegate in references/scrittura.md e references/scene.md.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "otto-produce/scripts"))
import ottolib as o
from chain_check import LINK, keys
from story_check import LINE, new_method
from wordcount import estimate, LINE_GAP

HOOK_FIRST, CLOSE_MAX, LAST_MAX, CONNECT_MAX = 7, 18, 8, 3
WORDS_MIN = 165  # con il ritmo veloce. config.json resta a 140 per gli episodi già fatti
FIELDS = {"motion": "che cosa si muove", "pace": "il ritmo", "importance": "l'importanza"}
# Parole da documentario o da pubblicità: Otto non le direbbe.
FLAT = ("evolve evolved evolution improve improved improvement innovative innovation technology technologies solution solutions "
        "smart revolutionary seamless seamlessly experience design designed system device amazing amazingly incredible "
        "scientists researchers journey realm whisper whispers ancient destiny").split()
TOOLS = r"kling|higgsfield|hyperframes|after effects|svg|three\.js|prompt|render(?:ed|ing)?|keyframe|crossfade|cut to"


def sentences(t):
    return [s for s in re.split(r"(?<=[.!?])\s+", t.strip()) if s]


def bare(t):
    return re.findall(r"[a-z0-9']+", t.lower().replace("’", "'"))


def grams(t, n):
    w = bare(t)
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def section(text, name):
    m = re.search(rf"(?ms)^## {name}\s*$(.*?)(?=^## |\Z)", text)
    return m.group(1).strip() if m else ""


def runs(items):
    """Gruppi di valori uguali di fila: [(valore, primo indice, quanti)]."""
    out = []
    for i, x in enumerate(items):
        if out and out[-1][0] == x:
            out[-1][2] += 1
        else:
            out.append([x, i, 1])
    return out


ORDER = ["problem", "invention", "how", "result"]


def jobs(text, chain, body):
    """Ogni scena ha un compito, e ogni invenzione passa da problema, invenzione, meccanismo, risultato."""
    bad, seq, seen = [], [], []
    for sid, rest in re.findall(r"(?m)^-\s*(s\d\d):\s*(.+)$", text):
        seen.append(sid)
        step = None
        for part in rest.split("+"):
            m = re.fullmatch(r"(?:(\d+)\s+)?(problem|invention|how|result)", part.strip())
            if not m or not (m[1] or step):
                bad.append(f"{sid}: compito '{part.strip()}' non valido. Formato: - {sid}: 2 problem, oppure - {sid}: 2 invention + how")
                continue
            step = int(m[1] or step)
            seq.append((step, ORDER.index(m[2])))
    ids = [s["id"] for s in body]
    if seen != ids:
        bad.append(f"'## Line jobs': una riga per scena, in ordine. Senza compito: {', '.join(i for i in ids if i not in seen) or 'nessuna, ma ordine o doppioni sbagliati'}")
    if seq != sorted(seq):
        bad.append("'## Line jobs': i compiti non sono in ordine. Per ogni invenzione: problem, invention, how, result, poi la successiva")
    for i in range(1, len(re.findall(r"(?m)^\s*\d+\.", chain)) + 1):
        if miss := [x for k, x in enumerate(ORDER) if (i, k) not in seq]:
            bad.append(f"invenzione {i}: manca {', '.join(miss)}. Chi guarda non può capirla")
    return bad


def check(ep):
    sc, d, bad = o.load_scenes(ep), o.episode_dir(ep), []
    U = list(o.units(sc))
    script = (d / "script.md").read_text("utf8") if (d / "script.md").is_file() else ""
    hook, close, body = sc["hook"]["line"], sc["closing"]["line"], sc["scenes"]
    whole = " ".join(t for _, _, t in U)
    new = new_method(ep)  # direttiva del 1 gennaio 2027: ogni frase ha un compito, ritmo più veloce

    # Apertura
    n = o.word_count(sentences(hook)[0])
    if n > HOOK_FIRST:
        bad.append(f"apertura: la prima frase ha {n} parole, massimo {HOOK_FIRST}")
    if re.match(r"(?i)(this is|these are|meet|welcome|here is|here's)\b", hook):
        bad.append("apertura: parte con una presentazione. Parti dalla stranezza")
    if re.match(r"(?i)(this is|these are|here is|here's) (your|a|an|the)\b", body[0]["narration"]):
        bad.append(f"{body[0]['id']}: presenta l'oggetto. Parti da un gesto che chi guarda ha fatto oggi")

    # Connettivi: tutti "But" e "So" suonano come un metronomo
    for w in ("But", "So"):
        hit = [s["id"] for s in body if re.match(rf"{w}\b", s["narration"])]
        if len(hit) > CONNECT_MAX:
            bad.append(f"{len(hit)} scene iniziano con \"{w}\" ({', '.join(hit)}), massimo {CONNECT_MAX}")

    # Voce
    L = [o.word_count(s) for s in sentences(whole)]
    if min(L) > 3 or sum(x >= 8 for x in L) < 4 or max(L) < 11:
        bad.append(f"ritmo delle frasi: serve almeno una da 1-3 parole, quattro da 8 o più (ora {sum(x >= 8 for x in L)}) e una da 11-14 (la più lunga ne ha {max(L)})")
    for short, i, k in runs([x < 6 for x in L]):
        if short and k > 4:
            bad.append(f"{k} frasi di fila sotto le 6 parole, da '{sentences(whole)[i]}': massimo 4, a raffica sembrano slogan")
    lo, hi = (1, 4) if new else (2, 5)
    if not lo <= (me := len(re.findall(r"\bI\b", whole))) <= hi:
        bad.append(f"Otto dice \"I\" {me} volte: deve dirlo da {lo} a {hi}")
    if whole.count("?") > 1 or "?" in close or "!" in whole:
        bad.append("massimo una domanda, mai nel finale, e nessuna esclamazione")
    for s in body:
        if s["template"] == "time-jump" and re.search(r"(?i)\b(real|exists?|built|invented|imagined?|fiction|stops here)\b", s["narration"]):
            bad.append(f"{s['id']}: la soglia è un avviso. Che è immaginato lo dice la scritta; qui Otto confida qualcosa")
    if (nxt := next((s for s in body if s["period"] == "future"), None)) and nxt.get("on_screen_text") != "IMAGINED":
        bad.append(f"{nxt['id']}: è la prima scena immaginata, in on_screen_text va scritto IMAGINED")
    if len(re.findall(r"(?i)\bnot (?:just|only)\b|\b(?:isn't|is not|not) [^.,?]{1,30}, but\b", whole)) > 1:
        bad.append("più di un'antitesi \"not X, but Y\"")
    for uid, _, t in U:
        if hit := [w for w in bare(t) if w in FLAT]:
            bad.append(f"{uid}: '{hit[0]}' è una parola da documentario. Di' che cosa succede al corpo o all'oggetto")
        if re.search(r"\d", t):
            bad.append(f"{uid}: numero nella voce. Mettilo in on_screen_text")

    for name in ("Last lines", "Facts to check", "Wit"):
        if not section(script, name) or "TODO" in section(script, name):
            bad.append(f"script.md: la sezione '## {name}' è vuota")

    # Finale
    n, last = o.word_count(close), sentences(close)[-1]
    if n > CLOSE_MAX:
        bad.append(f"finale di {n} parole, massimo {CLOSE_MAX}")
    if o.word_count(last) > LAST_MAX:
        bad.append(f"l'ultima frase ha {o.word_count(last)} parole, massimo {LAST_MAX}: '{last}'")
    if not keys(hook) & keys(close):
        bad.append("il finale non riprende nessuna parola dell'apertura: l'orecchio non sente il ritorno")
    turn = section(script, "Turn")
    got = {k: v.strip() for k, v in re.findall(r"(?m)^(Heard first|Heard last|Doubt left):\s*(\S.*)$", turn)}
    if len(got) < 3:
        bad.append("script.md: in '## Turn' servono le righe 'Heard first:', 'Heard last:', 'Doubt left:'")
    elif bare(got["Heard first"]) == bare(got["Heard last"]):
        bad.append("'## Turn': il finale non cambia il senso dell'apertura")

    least = 180 if new else WORDS_MIN
    if (n := sum(o.word_count(t) for _, _, t in U)) < least:
        bad.append(f"{n} parole: con il ritmo veloce ne servono almeno {least}")

    # Perché e battute
    ids = [s["id"] for s in body]
    AIR = r"(?i)\b(float|hover|mid-air|suspend)"
    if any(re.search(AIR, u["visual"]) for _, u, _ in U) and not any(re.search(AIR, x["detail"]) for x in sc["future_object"]["strange_details"]):
        bad.append("qualcosa sta sospeso in visual, ma strange_details non dice perché e che cosa lo tiene su")
    if not o.explained(sc):
        bad.append('structure deve essere "today-to-2150": ogni miglioria spiega perché, tecnologia e vantaggio')
    wit = re.findall(r"(?m)^- (s\d\d|hook)\s", section(script, "Wit"))
    first_future = next((i for i, s in enumerate(body) if s["period"] == "future"), len(body))
    if new and len(wit) > 2:
        bad.append(f"'## Wit': {len(wit)} battute, massimo 2, e solo se spiegano anche qualcosa")
    if not new and not 3 <= len(wit) <= 5 or not new and not any(w == "hook" or (w in ids and ids.index(w) < first_future) for w in wit):
        bad.append(f"'## Wit': {len(wit)} battute. Ne servono da 3 a 5, almeno una prima del futuro. Formato: - s02 \"la frase\"")
    if not any(u.get("on_screen_text") == "2150 AD" for u in body):
        bad.append("nessuna scena mostra '2150 AD' in on_screen_text")

    # Tensione
    T = re.findall(r"(?m)^\s*\d+\.\s*\[([1-5])\]\s*(s\d\d)\b", section(script, "Tension"))
    lv = [int(a) for a, _ in T]
    if new:
        bad += jobs(section(script, "Line jobs"), section(script, "Chain"), body)
    elif len(T) < 4:
        bad.append("script.md: in '## Tension' serve una riga per problema, almeno 4. Formato: 1. [2] s02 what it does to you")
    else:
        if lv != sorted(lv):
            bad.append(f"la tensione scende: {' '.join(map(str, lv))}. Ogni problema tocca più da vicino del precedente")
        if lv[0] > 2 or lv[-1] != 5 or lv.count(5) > 1:
            bad.append(f"la scala è {' '.join(map(str, lv))}: parte da 1 o 2 e solo l'ultimo problema è 5")
        if [b for _, b in T] != sorted(b for _, b in T) or any(b not in ids for _, b in T):
            bad.append("'## Tension': scene inesistenti o fuori ordine")

    # Scene: movimento, ritmo, importanza
    for uid, u, t in U:
        for f, what in FIELDS.items():
            if not u.get(f):
                bad.append(f"{uid}: manca {f} ({what})")
        if re.search(rf"(?i)\b(?:{TOOLS})\b", f"{u['visual']} {u.get('motion', '')}"):
            bad.append(f"{uid}: nomina uno strumento o una tecnica di montaggio. Descrivi solo che cosa si vede e si muove")
        if uid != "hook" and estimate(t) + LINE_GAP > 5.5 and not re.search(r"(?i)\bthen\b", u.get("motion") or ""):
            bad.append(f"{uid}: dura circa {estimate(t) + LINE_GAP:.0f} s, serve un secondo movimento in motion, introdotto da 'then'")
    imp = [u.get("importance") for _, u, _ in U]
    if all(imp):
        if not 3 <= imp.count("alta") <= 4:
            bad.append(f"{imp.count('alta')} scene di importanza alta: devono essere 3 o 4, apertura compresa")
        if sc["hook"]["importance"] != "alta":
            bad.append("l'apertura ha sempre importanza alta")
        if imp.count("bassa") < 3:
            bad.append(f"{imp.count('bassa')} scene di importanza bassa: almeno 3, altrimenti il director non sa dove risparmiare")
    pace = [u.get("pace") for _, u, _ in U]
    if all(pace):
        for v, i, k in runs(pace):
            if k > (5 if new else 3):
                bad.append(f"da {U[i][0]}: {k} scene di fila con ritmo {v}, massimo {5 if new else 3}")
        fast, slow = (8, 2) if new else (5, 5)
        if pace.count("fast") < fast or pace.count("slow") > slow:
            bad.append(f"ritmo: {pace.count('fast')} scene fast e {pace.count('slow')} slow. Servono almeno {fast} fast e al massimo {slow} slow")
    if new:
        bad += [f"{uid}: {n} parole, massimo 14 per scena: dividila" for uid, _, t in U if (n := o.word_count(t)) > 14]
        if sum(bool(u.get("hold")) for _, u, _ in U) > 1:
            bad.append("più di una scena ferma (hold): il ritmo si rompe")

    # Fedeltà: stesse migliorie della storia, nello stesso ordine
    story = d / "story.md"
    if story.is_file():
        A = [m.groups() for l in section(story.read_text("utf8"), "Evolution").splitlines() if (m := LINE.match(l))]
        B = [m.groups() for l in section(script, "Chain").splitlines() if (m := LINK.match(l))]
        if [a[0] for a in A] != [b[0] for b in B]:
            bad.append(f"la storia ha {len(A)} migliorie ({', '.join(a[0] for a in A)}), il copione {len(B)} ({', '.join(b[0] for b in B)})")
        else:
            bad += [f"miglioria {i}: la storia dice '{a[2]}', il copione '{b[2]}'. La storia non si cambia"
                    for i, (a, b) in enumerate(zip(A, B), 1) if not keys(a[2]) & keys(b[2])]

    # Ripetizioni tra episodi. bed-2050 e bed-2150 sono lo stesso video rifatto: non si confrontano
    subject = re.sub(r"-\d{4}$", "", ep)
    for p in sorted((o.root() / "episodes").glob("*/scenes.json")):
        if p.parent.name == ep or (re.search(r"-\d{4}$", ep) and re.fullmatch(rf"{re.escape(subject)}-\d{{4}}", p.parent.name)):
            continue
        old = json.loads(p.read_text("utf8"))
        was = [t for _, _, t in o.units(old)]
        for uid, _, t in U:
            if same := grams(t, 5) & set().union(*(grams(x, 5) for x in was)):
                bad.append(f"{uid}: '{sorted(same)[0]}' c'è già in {p.parent.name}")
        if bare(hook)[:2] == bare(old["hook"]["line"])[:2]:
            bad.append(f"apertura: inizia come {p.parent.name} ('{' '.join(bare(hook)[:2])}')")
    return bad


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    a = ap.parse_args()
    bad = check(a.episode)
    if bad:
        print(f"SCRITTURA DA SISTEMARE: {len(bad)} problemi", file=sys.stderr)
        for b in bad:
            print(f"  - {b}", file=sys.stderr)
        return 1
    print("OK scrittura: apertura, voce, tensione, finale, ritmo e importanza a posto")


if __name__ == "__main__":
    o.main(run)
