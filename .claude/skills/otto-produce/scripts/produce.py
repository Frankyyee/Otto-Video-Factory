#!/usr/bin/env python3
"""Regista della catena: sa a che punto è un episodio, esegue i passaggi automatici e si ferma dove serve l'agente.

  produce.py start <argomento>     crea (o riapre) l'episodio e va avanti
  produce.py next <episodio>       va avanti fino al prossimo lavoro creativo, a un errore o alla fine (= resume)
  produce.py status [episodio]     stato dei passaggi
  produce.py batch <n>             prepara i prossimi n argomenti di topics.md
  produce.py retry <episodio>      azzera i tentativi di un passaggio fermo, dopo aver corretto la causa
  produce.py quote <episodio>      preventivo della modalità final
  produce.py final <episodio>      passa alla versione finale, solo dopo il sì di Francesco registrato dal capo
  produce.py approve <episodio> story|script --note "…"   il director approva, e la produzione va avanti
  produce.py reject  <episodio> story|script --note "…"   il director rimanda, dicendo che cosa cambiare
  produce.py board                 riscrive la lavagna ledger/board.html

Ultima riga di ogni comando:  PROSSIMO: … oppure  FATTO: … oppure  FERMO: …
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve()
SK = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
import ottolib as o
import board
import consenso
import story_check

STEPS = ["story", "director", "voice", "art", "hook", "animate", "qc", "delivery"]
S = {k: SK / f"otto-{k}/scripts" for k in ("director", "voice", "art", "hook", "animate", "produce", "clips")}
MAX_TRIES = 2


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def load(ep):
    p = o.episode_dir(ep) / "status.json"
    if p.is_file():
        try:
            return json.loads(p.read_text())
        except json.JSONDecodeError:
            p.replace(p.with_name("status.rotto.json"))
            print("status.json era illeggibile: l'ho messo da parte e ricontrollo ogni passaggio.")
    return {"episode": ep, "created": now(), "steps": {s: {"state": "da fare", "tries": 0} for s in STEPS}}


def save(ep, st):
    st["updated"] = now()
    o.write_json(o.episode_dir(ep) / "status.json", st)
    try:
        board.write()
    except Exception as e:  # la lavagna è un aiuto: se fallisce, la produzione non si ferma
        print(f"(lavagna non aggiornata: {e})")


def text_hash(*x):
    import hashlib
    return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def story(sc, *drop):
    """La parte di scenes.json scritta dal direttore, senza i campi degli altri."""
    skip = {"start", "end", "words", "audio", "assets", "clip", *drop}
    f = lambda d: {k: v for k, v in d.items() if k not in skip}
    return {**f(sc), "hook": f(sc["hook"]), "scenes": [f(s) for s in sc["scenes"]], "closing": f(sc["closing"])}


def legacy(ep):
    """Gli episodi nati prima degli agenti non hanno story.md né approvazioni: restano validi così."""
    p = o.episode_dir(ep) / "scenes.json"
    return p.is_file() and not o.today(o.load_scenes(ep))


def direction(ep):
    p = o.episode_dir(ep) / "direction.json"
    return json.loads(p.read_text("utf8")) if p.is_file() else {}


def content(ep, gate):
    """Impronta di ciò che il director ha letto: se il testo cambia dopo il sì, il sì non vale più."""
    d = o.episode_dir(ep)
    if gate == "story":
        return o.file_hash([d / "story.md", d / "facts.md"])
    if not (d / "scenes.json").is_file():
        return None
    return text_hash(story(o.load_scenes(ep), "variant", "mode"), o.file_hash([d / "script.md"]))


def gate(ep, name, writer):
    g = direction(ep).get(name, {})
    same = g.get("hash") == content(ep, name)
    if same and g.get("verdict") == "approvato":
        return
    if same and g.get("verdict") == "da rifare":
        if g["rounds"] >= 2:
            raise NeedsAgent(f"capo: {name} rimandato {g['rounds']} volte, serve una decisione di Francesco. Ultima nota: {g['note']}")
        raise NeedsAgent(f"{writer}: correggi {name} di '{ep}'. Nota del director: {g['note']}")
    raise NeedsAgent(f"director: leggi e giudica {name} di '{ep}', poi produce.py approve oppure reject {ep} {name} --note \"…\"")


def decide(ep, name, verdict, note):
    if name not in ("story", "script"):
        raise o.OttoError("Indica che cosa giudichi: story oppure script.")
    if not note or len(note.split()) < 4:
        raise o.OttoError("Scrivi in --note il motivo concreto, almeno quattro parole: chi ha scritto deve sapere che cosa funziona o che cosa cambiare.")
    if name == "story":
        story_check.check(ep)
    else:
        py(S["produce"] / "validate.py", ep, "--stage", "director")
        py(S["director"] / "chain_check.py", ep)
        if verdict == "approvato":
            py(S["director"] / "script_check.py", ep)
            py(S["clips"] / "plan_check.py", ep)
    D = direction(ep)
    old = D.get(name, {})
    D[name] = {"verdict": verdict, "note": note, "hash": content(ep, name), "date": now(),
               "rounds": old.get("rounds", 0) + (verdict == "da rifare"),
               "history": [*old.get("history", []), f"{now()} {verdict}: {note}"]}
    o.write_json(o.episode_dir(ep) / "direction.json", D)
    print(f"{name}: {verdict}")


def fingerprint(ep, step):
    """Impronta di ciò che entra nel passaggio. Se non cambia, il passaggio non si rifà."""
    d, cfg = o.episode_dir(ep), o.config()
    old = legacy(ep)
    if step == "story":
        return text_hash(ep) if old else text_hash(ep, content(ep, "story"), direction(ep).get("story", {}).get("verdict"))
    if step == "director":
        return text_hash(ep) if old else text_hash(ep, content(ep, "story"), content(ep, "script"), direction(ep).get("script", {}).get("verdict"))
    if not (d / "scenes.json").is_file():
        return None
    sc = o.load_scenes(ep)
    timing = [[u.get("start"), u.get("end"), u.get("words")] for _, u, _ in o.units(sc)]
    art = [d / "assets" / f.name for f in sorted((d / "assets").glob("*.svg"))] + [d / "assets/parts"] * (d / "assets/parts").is_dir()
    look = [o.root() / "brand/tokens.css", o.root() / "brand/otto", *(o.root() / "library" / x for x in ("backdrops", "characters", "museum", "places"))]
    lines = [[i, t, u.get("key_word"), u.get("sfx"), u.get("period"), u.get("template")] for i, u, t in o.units(sc)]
    film = o.is_film(ep, sc)
    own = [d / "film", o.root() / "library/sets", o.root() / "brand/plates", SK / "otto-animate/assets/js"]
    if film and step == "art":
        return text_hash(story(sc, "sfx", "variant", "mode", "fact_refs", "title"), timing, o.file_hash(own))
    if film and step == "hook":
        return text_hash("film", ep)
    if film and step == "animate":
        return text_hash(timing, cfg["captions"], cfg["video"], o.file_hash([*own, d / "audio/mix.wav", SK / "otto-animate/assets/captions.html", S["animate"] / "film.py", S["animate"] / "compose.py"]))
    if step == "voice":
        return text_hash(o.file_hash([d / "film/sounds.json"]) if film else "", lines, cfg["voice"][sc["mode"]], cfg["voice"]["max_speed_change"], cfg["video"], cfg["audio"], o.file_hash([S["voice"], o.root() / "library/sfx"]))
    if step == "art":
        return text_hash(story(sc, "sfx", "variant", "key_word", "mode", "fact_refs", "title"), o.file_hash(art + look))
    if step == "hook":
        return text_hash(timing[:2], sc["hook"]["variant"], sc["scenes"][0], o.file_hash(art + look + [SK / "otto-hook/assets", S["hook"], SK / "otto-animate/assets", S["animate"] / "compose.py"]))
    if step == "animate":
        return text_hash(timing, story(sc), cfg["captions"], cfg["video"], o.file_hash(art + look + [d / "audio/mix.wav", d / "hook/hook.html", SK / "otto-animate/assets", SK / "otto-hook/assets", *(S["animate"] / x for x in ("compose.py", "build.py", "render.py"))]))
    if step == "qc":
        return text_hash(o.file_hash([d / "composition/renders/video.mp4", d / "review.json"]), cfg["safe_area"], cfg["audio"])
    return text_hash(o.file_hash([d / "composition/renders/video.mp4", d / "qc.md", d / "script.md"]), sc["title"])


def py(script, *args):
    r = subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True)
    for line in r.stdout.strip().splitlines():
        print("  " + line)
    if r.returncode:
        raise o.OttoError(r.stderr.strip()[-1800:] or f"{script.name} si è fermato senza spiegazioni")


class NeedsAgent(Exception):
    """Il passaggio richiede scrittura, disegno o giudizio: tocca all'agente."""


def do_story(ep):
    if legacy(ep):
        return
    p = o.episode_dir(ep) / "story.md"
    if not p.is_file() or "TODO" in p.read_text("utf8"):
        raise NeedsAgent(f"story-writer: scrivi story.md e facts.md di '{ep}'")
    story_check.check(ep)
    gate(ep, "story", "story-writer")


def do_director(ep):
    d = o.episode_dir(ep)
    if not (d / "scenes.json").is_file() or json.loads((d / "scenes.json").read_text()).get("id") != ep or "TODO" in (d / "scenes.json").read_text() + (d / "script.md").read_text():
        raise NeedsAgent(f"script-writer: scrivi script.md e scenes.json di '{ep}' (skill otto-director)")
    py(S["produce"] / "validate.py", ep, "--stage", "director")
    py(S["director"] / "chain_check.py", ep)
    if not legacy(ep):
        py(S["director"] / "script_check.py", ep)
        gate(ep, "script", "script-writer")


def do_voice(ep):
    for f in ("build_audio.py", "apply_timing.py", "mix_audio.py", "check_audio.py"):
        py(S["voice"] / f, ep)
    py(S["produce"] / "validate.py", ep, "--stage", "voice")


def missing_art(ep):
    return [n for n in [*(s["id"] for s in o.load_scenes(ep)["scenes"]), "object-2050"] if not (o.episode_dir(ep) / f"assets/{n}.svg").is_file()]


def do_art(ep):
    if o.is_film(ep):
        if not (o.episode_dir(ep) / "film/film.js").is_file():
            raise NeedsAgent(f"editor: scrivi il film di '{ep}' in film/film.js, con immagini in film/assets e suoni in film/sounds.json (skill otto-art e otto-animate)")
        return py(S["animate"] / "check_film.py", ep, "--source")
    miss = missing_art(ep)
    if miss:
        raise NeedsAgent(f"editor: usa la skill otto-art per disegnare: {', '.join(m + '.svg' for m in miss)}")
    py(S["art"] / "library.py", "assign", ep)
    py(S["art"] / "lint_svg.py", ep)
    py(S["art"] / "render_preview.py", ep)
    py(S["produce"] / "validate.py", ep, "--stage", "art")


def do_hook(ep):
    if o.is_film(ep):
        return print("  l'apertura è la prima inquadratura del film")
    py(S["hook"] / "build_hook.py", ep)
    py(S["hook"] / "check_hook.py", ep)


def do_animate(ep):
    if o.is_film(ep):
        return py(S["animate"] / "film.py", "render", ep)
    py(S["animate"] / "build.py", ep)
    py(S["animate"] / "render.py", ep)


def do_qc(ep):
    d = o.episode_dir(ep)
    rv, video = d / "review.json", d / "composition/renders/video.mp4"
    fresh = rv.is_file() and rv.stat().st_mtime >= video.stat().st_mtime
    py(S["produce"] / "qc.py", ep, *(["--no-frames"] if fresh else []))
    if not fresh:
        raise NeedsAgent(f"director: guarda episodes/{ep}/composition/review/*.png e scrivi episodes/{ep}/review.json (guida: otto-produce/references/controllo-visivo.md)")
    R = json.loads(rv.read_text())
    low = [k for k, v in R["voti"].items() if v["voto"] < 4]
    if legacy(ep):
        if low and R.get("giro", 1) < 2:
            raise NeedsAgent(f"editor: voti sotto 4 ({', '.join(low)}): correggi solo la scena responsabile, poi il director riguarda il video e riscrive review.json con \"giro\": 2")
        return
    if R.get("fase") not in ("prova", "finale") or len(R.get("fotogrammi", [])) < 5:
        raise NeedsAgent(f"director: review.json di '{ep}' è incompleto: servono \"fase\" (prova o finale) e almeno 5 \"fotogrammi\" aperti a grandezza piena, con che cosa hai visto")
    if R["fase"] == "prova":  # la prova gratuita verifica storia e ritmo: la bellezza si vota lo stesso, ma non la blocca
        low = [k for k in low if k not in ("bellezza", "coerenza di stile")]
    if not low:
        return
    if R.get("giro", 1) < 2:
        raise NeedsAgent(f"editor: voti sotto 4 ({', '.join(low)}): segui le note in da_correggere di review.json, poi il director riguarda il video e lo riscrive con \"giro\": 2")
    if not consenso.weak_ok(ep):
        raise NeedsAgent(f"capo: dopo due giri restano deboli {', '.join(low)}. Decide Francesco: accettarlo così (capo.py si {ep} voti --parole \"…\"), un altro giro o cambiare idea")


def do_delivery(ep):
    py(S["produce"] / "deliver.py", ep)


def running(pid):
    try:
        os.kill(pid, 0)
        return True
    except (ProcessLookupError, PermissionError, OverflowError):
        return False


def advance(ep, stop_after=None):
    """Un solo processo alla volta per episodio: due insieme si sovrascriverebbero i file."""
    lock = o.episode_dir(ep) / ".in-corso"
    fresh = lock.is_file() and time.time() - lock.stat().st_mtime < 3600
    if fresh and lock.read_text().strip().isdigit() and running(int(lock.read_text())):
        raise o.OttoError(f"'{ep}' è già in lavorazione (processo {lock.read_text().strip()}). Aspetta che finisca e guarda: produce.py status {ep}")
    lock.write_text(str(os.getpid()))
    try:
        return steps(ep, stop_after)
    finally:
        lock.unlink(missing_ok=True)


def lost(ep, step):
    """Nel cloud i file pesanti non sono nel repository: se manca il risultato, il passaggio si rifà."""
    film = o.is_film(ep) if (o.episode_dir(ep) / "scenes.json").is_file() else False
    if step == "art" and not film:
        return bool(missing_art(ep))
    f = {"voice": "audio/mix.wav", "art": "film/film.js", "hook": "" if film else "hook/hook.html",
         "animate": "composition/renders/video.mp4", "delivery": "final/video.mp4"}.get(step)
    return bool(f) and not (o.episode_dir(ep) / f).is_file()


def steps(ep, stop_after=None):
    if consenso.video_ok(ep):
        print(f"FATTO: episodes/{ep}/final/video.mp4 è già approvato da Francesco, non lo rifaccio. Se vuole cambiarlo, il capo lo riapre con capo.py riapri {ep}")
        return 0
    st = load(ep)
    if o.episode_dir(ep).joinpath("scenes.json").is_file() and o.load_scenes(ep)["mode"] == "final":
        if not consenso.load(ep).get("spend"):
            print(f"PROSSIMO: capo: '{ep}' è in modalità final e non c'è un sì di Francesco alla spesa. Preventivo: produce.py quote {ep}")
            return 0
        ready(ep)
    for step in STEPS:
        x = st["steps"].setdefault(step, {"state": "da fare", "tries": 0})
        fp = fingerprint(ep, step)
        if x["state"] == "fatto" and x.get("input") == fp and not lost(ep, step):
            if step == stop_after:
                print(f"FATTO: {step} era già a posto, mi fermo qui come richiesto")
                return 0
            continue
        if x["state"] == "fatto":
            print(f"{step}: file cambiati o mancanti, lo rifaccio")
            x.update(tries=0)
        if x["state"] == "fallito" and x["tries"] >= MAX_TRIES:
            print(f"FERMO: {step} è fallito {x['tries']} volte. Ultimo errore: {x['error']}\nCorreggi la causa, poi: produce.py retry {ep}")
            return 1
        x.update(state="in corso", started=now())
        save(ep, st)
        t0 = time.time()
        try:
            print(f"{step}…" + (" (da 3 a 20 minuti: lancialo in sottofondo e aspetta FATTO o PROSSIMO)" if step == "animate" else ""), flush=True)
            globals()[f"do_{step}"](ep)
        except NeedsAgent as e:
            x.update(state="da fare", waiting=str(e), seconds=round(x.get("seconds", 0) + time.time() - t0, 1))
            save(ep, st)
            print(f"PROSSIMO: {e}\nPoi: python3 .claude/skills/otto-produce/scripts/produce.py next {ep}")
            return 0
        except (o.OttoError, subprocess.TimeoutExpired, KeyError, ValueError) as e:
            x.update(state="fallito", tries=x["tries"] + 1, error=f"{e}"[:1500], seconds=round(time.time() - t0, 1))
            save(ep, st)
            print(f"FERMO: {step} non riuscito (tentativo {x['tries']} di {MAX_TRIES}).\n{e}\nCorreggi la causa e rilancia: produce.py next {ep}")
            return 1
        x.pop("waiting", None); x.pop("error", None)
        # L'impronta si riprende alla fine: alcuni passaggi collegano file che prima non c'erano.
        x.update(state="fatto", input=fingerprint(ep, step), seconds=round(time.time() - t0, 1), finished=now(), runs=x.get("runs", 0) + 1)
        save(ep, st)
        if step == stop_after:
            print(f"FATTO: fermata richiesta dopo {step}")
            return 0
    print(f"FATTO: episodes/{ep}/final/video.mp4")
    return 0


def ready(ep):
    """La versione finale parte solo con interruttore acceso, voce scelta e il sì di Francesco."""
    cfg = o.config()
    if not cfg["spend"]["final_enabled"]:
        raise o.OttoError("Versione finale spenta (spend.final_enabled in config.json). Mostra il preventivo con produce.py quote e aspetta il sì di Francesco.")
    if not cfg["voice"]["final"]["voice"]:
        raise o.OttoError("Manca la voce definitiva di Otto: voice.final.voice in config.json.")
    if not consenso.spend_left(ep, "elevenlabs")[0]:
        raise o.OttoError(f"Manca il sì di Francesco ai crediti ElevenLabs per '{ep}'. Lo registra il capo: capo.py si {ep} spesa …")


def final(ep):
    sc = o.load_scenes(ep)
    ready(ep)
    sc["mode"] = "final"
    o.write_json(o.episode_dir(ep) / "scenes.json", sc)
    print("Versione finale attiva: la voce verrà rifatta con ElevenLabs.")
    return advance(ep)


def slug(topic):
    s = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")
    if not s:
        raise o.OttoError("Scrivi un argomento in inglese, per esempio: door")
    return s


def start(topic):
    ep = slug(topic)
    if not (o.root() / "episodes" / ep).is_dir():
        py(S["director"] / "new_episode.py", ep)
        save(ep, load(ep))
    else:
        print(f"L'episodio '{ep}' esiste già: riprendo da dove era.")
    return ep


def status(ep):
    st = load(ep)
    print(f"{ep}")
    for k in STEPS:
        x = st["steps"].get(k, {"state": "da fare"})
        changed = x["state"] == "fatto" and x.get("input") != fingerprint(ep, k)
        gone = x["state"] == "fatto" and lost(ep, k)
        note = "  il risultato non è qui: verrà rifatto" if gone else "  file in ingresso cambiati: verrà rifatto" if changed else f"  {x['waiting']}" if x.get("waiting") else f"  {x['error'][:160]}" if x.get("error") else ""
        print(f"  {k:9} {x['state']:9} {str(x.get('seconds', '')):>7}{'s' if x.get('seconds') is not None else ' '} eseguito {x.get('runs', 0)} volte{note}")


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["start", "next", "resume", "status", "batch", "retry", "quote", "final", "approve", "reject", "board"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("what", nargs="?", help="per approve e reject: story oppure script")
    ap.add_argument("--note", help="per approve e reject: il motivo")
    ap.add_argument("--stop-after", choices=STEPS, help="si ferma dopo questo passaggio (per le prove)")
    ap.add_argument("--final", action="store_true", help="mostra solo il preventivo: non spende nulla")
    a = ap.parse_args()
    if a.cmd == "board":
        print(f"FATTO: {o.rel(board.write())}")
        return
    if a.cmd == "status" and not a.arg:
        for d in sorted((o.root() / "episodes").glob("*/")):
            status(d.name)
        return
    if not a.arg:
        raise o.OttoError(f"Dopo '{a.cmd}' serve un argomento o il nome di un episodio, per esempio: {a.cmd} door")
    if a.cmd == "batch":
        try:
            n = int(a.arg)
        except ValueError:
            raise o.OttoError("Dopo batch serve un numero, per esempio: batch 4")
        if n < 1:
            raise o.OttoError("Dopo batch serve un numero da 1 in su, per esempio: batch 4")
        todo = re.findall(r"^- \[ \] *([^\n:(]+)", (o.root() / "topics.md").read_text("utf8"), re.M)[:n]
        if not todo:
            raise o.OttoError("In topics.md non ci sono argomenti liberi: aggiungi righe come '- [ ] umbrella'.")
        for t in todo:
            try:
                print(f"- {start(t)}")
            except o.OttoError as e:
                print(f"- {t}: non creato ({e})")
        print(f"PROSSIMO: porta avanti un episodio alla volta con produce.py next. Se uno resta FERMO passa al successivo e raccontalo alla fine: {', '.join(slug(t) for t in todo)}")
        return
    if a.final:
        if not (o.episode_dir(a.arg) / "scenes.json").is_file():
            raise o.OttoError(f"Prima serve la bozza: produce.py start {a.arg}. Il preventivo si calcola sul testo finito.")
        a.cmd = "quote"
    if a.cmd in ("approve", "reject"):
        decide(a.arg, a.what, "approvato" if a.cmd == "approve" else "da rifare", a.note)
    if a.cmd == "start":
        return advance(start(a.arg), a.stop_after)
    if a.cmd == "status":
        return status(a.arg)
    if a.cmd == "quote":
        return py(S["produce"] / "spend.py", "quote", a.arg)
    if a.cmd == "final":
        return final(a.arg)
    if a.cmd == "retry":
        st = load(a.arg)
        for x in st["steps"].values():
            if x["state"] == "fallito":
                x.update(state="da fare", tries=0)
        save(a.arg, st)
        print("Tentativi azzerati.")
    return advance(a.arg, a.stop_after)


if __name__ == "__main__":
    o.main(run)
