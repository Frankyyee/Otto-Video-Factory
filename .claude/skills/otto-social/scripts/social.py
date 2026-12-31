#!/usr/bin/env python3
"""Post social di un episodio: controlli, anteprima, sì di Francesco, registro degli invii. Non invia nulla.

  social.py new     <ep>                      crea final/social.json da compilare
  social.py check   <ep>                      controlla testi, limiti, orari, video
  social.py covers  <ep>                      estrae le copertine da final/video.mp4 in final/covers/
  social.py preview <ep>                      scrive final/social.md con il codice dell'anteprima
  social.py approve <ep> --platforms tiktok,instagram --code X --words "frase esatta di Francesco"
  social.py begin   <ep> <piattaforma>        chiede il permesso di inviare e blocca i doppioni
  social.py record  <ep> <piattaforma> --state programmato|pubblicato --id X [--url URL] [--at ORA]
  social.py failed  <ep> <piattaforma> --checked "dove ho guardato e che cosa ho visto"
  social.py doubt   <ep> <piattaforma> --checked "che cosa si sa"   invio fatto fuori da begin: lo blocca finché non si chiarisce
  social.py status                            tutti gli invii

Ultima riga:  OK: …  oppure  FERMO: …
"""
import argparse
import datetime as dt
import difflib
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

R = Path(__file__).resolve().parents[4]
ROME = ZoneInfo("Europe/Rome")
DAYS = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
# Limiti e fonti: references/piattaforme.md. "text" conta anche gli hashtag.
P = {
    "tiktok": {"name": "TikTok", "text": 2200, "tags": 5, "title": None},
    "instagram": {"name": "Instagram", "text": 2200, "tags": 5, "title": None},
    "youtube": {"name": "YouTube Shorts", "text": 5000, "tags": 3, "title": 100},
    "facebook": {"name": "Facebook", "text": 2200, "tags": 3, "title": None},
}
BAIT = r"watch (till|until|to) the end|wait for it|tag (a|your|someone)|follow for more|like and (follow|share|subscribe)|smash|comment (yes|below)|double tap|link in bio|you won'?t believe"
EMPTY_TAGS = {"fyp", "foryou", "foryoupage", "viral", "trending", "explore", "reels", "shorts"}


class Stop(Exception):
    pass


def ep_dir(ep):
    d = R / "episodes" / ep
    if not re.fullmatch(r"[a-z0-9-]+", ep) or not d.is_dir():
        raise Stop(f"l'episodio '{ep}' non esiste in episodes/")
    return d


def read(p, default=None):
    return json.loads(p.read_text("utf8")) if p.is_file() else default


def write(p, x):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".partial")
    tmp.write_text(json.dumps(x, ensure_ascii=False, indent=2) + "\n", "utf8")
    tmp.replace(p)


def social(ep):
    s = read(ep_dir(ep) / "final/social.json")
    if not s:
        raise Stop(f"manca final/social.json: prima social.py new {ep}")
    return s


def video_hash(ep):
    p = ep_dir(ep) / "final/video.mp4"
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16] if p.is_file() else None


def code(ep):
    """Impronta di ciò che Francesco vede: testi, impostazioni, orari e video. Se cambia qualcosa, il sì non vale più."""
    x = json.dumps([social(ep), video_hash(ep)], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(x.encode()).hexdigest()[:8]


def full_text(p):
    return (p["text"].strip() + "\n\n" + " ".join("#" + t.lstrip("#") for t in p["hashtags"])).strip()


def when(s, p):
    t = dt.datetime.fromisoformat(p["when"])
    return t if t.tzinfo else t.replace(tzinfo=ZoneInfo(s["audience_tz"]))


def published():
    out = {}
    for f in (R / "episodes").glob("*/final/published.json"):
        out[f.parts[-3]] = read(f)
    return out


def video_problems(ep):
    """Ciò che impedisce di inviare il video, anche se i testi sono perfetti."""
    d, bad, warn = ep_dir(ep), [], []
    if not (d / "final/video.mp4").is_file():
        bad.append("manca final/video.mp4: solo anteprima dei testi")
    qc = (d / "qc.md").read_text("utf8") if (d / "qc.md").is_file() else ""
    rv = read(d / "review.json", {})
    if "Controlli automatici: superati" not in qc or not rv.get("voti"):
        bad.append("il director non ha ancora approvato il video (qc.md e review.json)")
    low = [k for k, v in rv.get("voti", {}).items() if v["voto"] < 4]
    if rv.get("fase") == "prova":
        bad.append("per il director è una prova gratuita, non un video da pubblicare")
    elif low and read(d / "approvals.json", {}).get("weak", {}).get("words"):
        warn.append(f"voti sotto 4 ({', '.join(low)}), accettato da Francesco")
    elif low:
        bad.append(f"voti del director sotto 4: {', '.join(low)}")
    st = read(d / "status.json", {}).get("steps", {})
    a, q = st.get("animate", {}).get("finished"), st.get("qc", {}).get("finished")
    if a and q and q < a:
        bad.append("il video è stato rimontato dopo il controllo del director: deve riguardarlo")
    sc = read(d / "scenes.json", {})
    if sc.get("mode") == "draft":
        warn.append("è la versione di prova (voce e disegni provvisori): Francesco deve sapere che esce questa")
    facts = (d / "facts.md").read_text("utf8") if (d / "facts.md").is_file() else ""
    if re.search(r"prima di pubblicare", facts, re.I):
        warn.append("facts.md chiede di aprire i link delle fonti prima di pubblicare")
    return bad, warn


def text_problems(ep, s):
    d, bad, warn = ep_dir(ep), [], []
    sc = read(d / "scenes.json", {})
    known = "\n".join(p.read_text("utf8") for p in (d / "facts.md", d / "scenes.json") if p.is_file())
    end = (sc.get("closing") or {}).get("end")
    posts = s.get("posts", {})
    for k in set(posts) - set(P):
        bad.append(f"piattaforma sconosciuta: {k}")
    posts = {k: v for k, v in posts.items() if k in P}
    if not posts:
        raise Stop("social.json non contiene nessun post")
    for k, p in posts.items():
        L, b = P[k], lambda m, k=k: bad.append(f"{P[k]['name']}: {m}")
        miss = [f for f in ("text", "why", "when", "when_why", "cover_why") if not str(p.get(f) or "").strip() or "TODO" in str(p.get(f))]
        if miss or not isinstance(p.get("cover_second"), (int, float)):
            b(f"campi da compilare: {', '.join(miss) or 'cover_second'}")
            continue
        t, body = full_text(p), p["text"] + " " + (p.get("title") or "")
        if len(t) > L["text"]:
            b(f"testo di {len(t)} caratteri, massimo {L['text']}")
        if "#" in p["text"]:
            b("gli hashtag vanno solo nel campo hashtags, così si contano")
        if not 1 <= len(p["hashtags"]) <= L["tags"]:
            b(f"{len(p['hashtags'])} hashtag, da 1 a {L['tags']}")
        junk = EMPTY_TAGS & {h.lstrip("#").lower() for h in p["hashtags"]}
        if junk:
            b(f"hashtag che non dicono di che cosa parla il video: {', '.join(sorted(junk))}")
        if L["title"]:
            n = len(p.get("title") or "")
            if not 1 <= n <= L["title"]:
                b(f"titolo di {n} caratteri, da 1 a {L['title']}")
            if "<" in body or ">" in body:
                b("i segni < e > non sono ammessi")
        if not re.search(r"\bimagined\b", p["text"], re.I):
            b('manca la frase che dice che il futuro mostrato è immaginato ("imagined")')
        if any("?" in l and re.search(r"\bimagined\b", l, re.I) for l in p["text"].splitlines()) and k in ("tiktok", "instagram"):
            b("la domanda e la frase 'imagined' vanno su righe diverse: insieme la domanda si perde")
        if p.get("ai_label") is not True:
            b("ai_label deve essere true: voce e immagini sono sintetiche")
        if k == "youtube" and p.get("made_for_kids") is not False:
            b("made_for_kids deve essere false: la serie è per adulti")
        if re.search(r"https?://|www\.", body):
            b("niente link nel testo: su Shorts, TikTok e Instagram non si possono toccare")
        m = re.search(BAIT, body, re.I)
        if m:
            b(f"richiesta vuota di interazioni: '{m[0]}'")
        for n in set(re.findall(r"\d[\d,.]*\d|\d", body)) - {"2150"}:
            if not re.search(rf"(?<!\d){re.escape(n)}(?!\d)", known):
                b(f"il numero {n} non c'è né in facts.md né nel copione")
        if p["cover_second"] < 0 or (end and p["cover_second"] > end):
            b(f"cover_second fuori dal video (0-{end})")
        try:
            w = when(s, p)
        except (ValueError, KeyError) as e:
            b(f"orario non leggibile: {e}")
            continue
        if w < dt.datetime.now(dt.timezone.utc):
            b(f"l'orario {p['when']} è già passato")
        for other, pub in published().items():
            x = (pub or {}).get(k, {})
            if other != ep and x.get("at") and x["state"] != "non uscito" and x["at"][:10] == w.astimezone(ROME).date().isoformat():
                warn.append(f"{L['name']}: lo stesso giorno esce già '{other}'")
    ks = list(posts)
    clean = {k: re.sub(r"[^.!?\n]*\bimagined\b[^.!?\n]*[.!?]?", "", posts[k].get("text") or "", flags=re.I).strip() for k in ks}
    for i, a in enumerate(ks):
        for c in ks[i + 1:]:
            if clean[a] and clean[a].splitlines()[0] == (clean[c].splitlines() or [""])[0]:
                bad.append(f"{P[a]['name']} e {P[c]['name']} iniziano con la stessa riga")
            elif clean[a] and difflib.SequenceMatcher(None, clean[a].lower(), clean[c].lower(), autojunk=False).ratio() > 0.6:
                bad.append(f"{P[a]['name']} e {P[c]['name']} hanno quasi lo stesso testo: ogni piattaforma vuole il suo")
    return bad, warn


def new(ep):
    d = ep_dir(ep)
    f = d / "final/social.json"
    if f.is_file():
        raise Stop("final/social.json esiste già: modificalo")
    x = read(Path(__file__).parents[1] / "assets/social.json")
    x["episode"] = ep
    write(f, x)
    return f"creato {f.relative_to(R)}: compila ogni TODO, togli le piattaforme non usate"


def check(ep):
    s = social(ep)
    tb, tw = text_problems(ep, s)
    vb, vw = video_problems(ep)
    for x in tb:
        print(f"  DA CORREGGERE  {x}")
    for x in vb:
        print(f"  BLOCCA L'INVIO {x}")
    for x in tw + vw:
        print(f"  AVVISO         {x}")
    if tb:
        raise Stop(f"{len(tb)} cose da correggere in final/social.json")
    return "testi a posto" + ("; il video però non si può ancora inviare" if vb else "")


def covers(ep):
    d, s = ep_dir(ep), social(ep)
    v = d / "final/video.mp4"
    if not v.is_file():
        raise Stop("manca final/video.mp4: le copertine si scelgono dal video vero")
    out = d / "final/covers"
    out.mkdir(exist_ok=True)
    made = {}
    for k, p in s["posts"].items():
        f = out / f"{k}.jpg"
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(p["cover_second"]), "-i", str(v), "-frames:v", "1", "-q:v", "3", str(f)], capture_output=True, text=True)
        if r.returncode or not f.is_file():
            raise Stop(f"copertina {k} non creata: {r.stderr[-300:]}")
        made[k] = f
    # La griglia del profilo taglia sopra e sotto: a destra di ogni copertina c'è il ritaglio 3:4 in piccolo.
    a = [x for f in made.values() for x in ("-i", str(f))]
    n = len(made)
    g = ";".join(f"[{i}:v]split[a{i}][b{i}];[a{i}]scale=360:640[c{i}];[b{i}]crop=iw:iw*4/3,scale=180:240,pad=200:640:10:200:white[d{i}];[c{i}][d{i}]hstack[e{i}]" for i in range(n))
    g += ";" + "".join(f"[e{i}]" for i in range(n)) + (f"hstack=inputs={n}[o]" if n > 1 else "null[o]")
    sheet = out / "tavola.jpg"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *a, "-filter_complex", g, "-map", "[o]", "-frames:v", "1", "-q:v", "3", str(sheet)], capture_output=True, text=True)
    if r.returncode:
        raise Stop(f"tavola non creata: {r.stderr[-300:]}")
    return f"{sheet.relative_to(R)} (ordine: {', '.join(made)}). Aprila e guardala"


def preview(ep):
    check(ep)
    s, c = social(ep), code(ep)
    vb, vw = video_problems(ep)
    _, tw = text_problems(ep, s)
    draft = [] if video_hash(ep) else ["**Solo testi: il video non c'è ancora.** Date e copertine sono provvisorie; serviranno una nuova anteprima e un nuovo sì.", ""]
    o = [f"# Social: {ep}", "", *draft, f"**Codice anteprima: `{c}`**. Se cambia un testo, un orario o il video, cambia il codice e serve un nuovo sì.", ""]
    if vb:
        o += ["**Non si può ancora inviare:**", *[f"- {x}" for x in vb], ""]
    if vw + tw:
        o += ["**Da sapere:**", *[f"- {x}" for x in vw + tw], ""]
    o += ["| Piattaforma | Esce (ora italiana) | Ora del pubblico |", "|---|---|---|"]
    for k, p in s["posts"].items():
        w = when(s, p)
        it = w.astimezone(ROME)
        o.append(f"| {P[k]['name']} | {DAYS[it.weekday()]} {it:%d/%m/%Y %H:%M} | {DAYS[w.weekday()]} {w:%H:%M}, {s['audience_tz'].split('/')[-1].replace('_', ' ')} |")
    for k, p in s["posts"].items():
        t = full_text(p)
        o += ["", f"## {P[k]['name']}", ""]
        if p.get("title"):
            o += [f"**Titolo** ({len(p['title'])} caratteri): {p['title']}", ""]
        o += [f"**Testo** ({len(t)} caratteri):", "", *["> " + x if x else ">" for x in t.splitlines()], "",
              f"- **Perché questo testo:** {p['why']}",
              f"- **Copertina:** secondo {p['cover_second']}. {p['cover_why']}",
              f"- **Orario:** {p['when_why']}",
              "- **Etichetta AI:** attiva" + ("; non destinato ai bambini" if k == "youtube" else "")]
    f = ep_dir(ep) / "final/social.md"
    f.write_text("\n".join(o) + "\n", "utf8")
    return f"{f.relative_to(R)}, codice {c}"


def seen(ep):
    """Francesco deve aver approvato proprio questo video (capo.py si <ep> video)."""
    y = read(ep_dir(ep) / "approvals.json", {}).get("video", {})
    if not y.get("words") or y.get("hash") != video_hash(ep):
        raise Stop("Francesco non ha approvato questo video: prima capo.py si " + ep + " video")


def approve(ep, a):
    want = [x.strip() for x in (a.platforms or "").split(",") if x.strip()]
    if not want or set(want) - set(social(ep)["posts"]):
        raise Stop(f"--platforms: scegli tra {', '.join(social(ep)['posts'])}")
    if a.code != code(ep):
        raise Stop(f"il codice {a.code} non è quello dell'anteprima attuale ({code(ep)}): Francesco deve vedere la versione nuova")
    if not (a.words or "").strip():
        raise Stop("--words: serve la frase esatta di Francesco")
    vb, _ = video_problems(ep)
    if vb:
        raise Stop("un sì a pubblicare adesso non vale: " + "; ".join(vb))
    seen(ep)
    f = ep_dir(ep) / "approvals.json"
    x = read(f, {})
    old = x.get("publish", {})
    if old.get("code") == a.code:  # stessa anteprima: il nuovo sì si aggiunge al precedente
        want = list(dict.fromkeys(old["platforms"] + want))
        a.words = old["words"] if a.words == old["words"] else f"{old['words']} | {a.words}"
    x["publish"] = {"platforms": want, "words": a.words, "date": dt.datetime.now(ROME).isoformat(timespec="minutes"), "code": a.code}
    write(f, x)
    return f"sì registrato per {', '.join(want)}"


def begin(ep, k):
    s = social(ep)
    if k not in s["posts"]:
        raise Stop(f"{k} non è in social.json")
    f = ep_dir(ep) / "final/published.json"
    pub = read(f, {})
    x = pub.get(k)
    if x and x["state"] != "non uscito":
        raise Stop(f"{k} risulta già '{x['state']}' dal {x['at']}. Non rinviare. Se l'esito è incerto, controlla strumento e profilo, poi usa record oppure failed")
    v = video_hash(ep)
    for other, o in published().items():
        y = (o or {}).get(k, {})
        if other != ep and v and y.get("video") == v and y["state"] != "non uscito":
            raise Stop(f"questo stesso video è già uscito su {k} come '{other}'")
    ap = read(ep_dir(ep) / "approvals.json", {}).get("publish", {})
    if k not in ap.get("platforms", []) or not ap.get("words"):
        raise Stop(f"manca il sì di Francesco per {k}")
    if ap.get("code") != code(ep):
        raise Stop(f"il sì non vale per questa versione (sì: {ap.get('code') or 'senza codice'}, adesso: {code(ep)}). Mostra l'anteprima e chiedi un nuovo sì")
    seen(ep)
    tb, _ = text_problems(ep, s)
    vb, _ = video_problems(ep)
    if tb or vb:
        raise Stop("; ".join(tb + vb))
    pub[k] = {"state": "in invio", "at": dt.datetime.now(ROME).isoformat(timespec="minutes"), "code": ap["code"], "video": v, "history": (x or {}).get("history", [])}
    write(f, pub)
    return f"puoi inviare {k}, una volta sola. Subito dopo: social.py record {ep} {k} …"


def doubt(ep, k, a):
    f = ep_dir(ep) / "final/published.json"
    pub = read(f, {})
    if k in pub and pub[k]["state"] != "non uscito":
        raise Stop(f"{k} è già nel registro come '{pub[k]['state']}'")
    if len((a.checked or "").split()) < 6:
        raise Stop("--checked: scrivi che cosa si sa dell'invio: chi, quando, con quale strumento")
    t = dt.datetime.now(ROME)
    pub[k] = {"state": "in invio", "at": t.isoformat(timespec="minutes"), "code": None, "video": video_hash(ep),
              "history": [*pub.get(k, {}).get("history", []), f"{t:%Y-%m-%d %H:%M} invio non registrato: {a.checked}"]}
    write(f, pub)
    return f"{k} bloccato finché non si chiarisce: poi record oppure failed. Salva published.json su GitHub"


def finish(ep, k, a, state):
    f = ep_dir(ep) / "final/published.json"
    pub = read(f, {})
    x = pub.get(k)
    if not x:
        raise Stop(f"nessun invio iniziato per {k}. Se è partito da un'altra parte, registralo prima con doubt")
    if state == "non uscito":
        if x["state"] not in ("in invio", "programmato"):
            raise Stop(f"{k} risulta '{x['state']}': non si può segnare come non uscito")
        if len((a.checked or "").split()) < 6:
            raise Stop("--checked: scrivi dove hai guardato e che cosa hai visto, sia nello strumento sia sul profilo")
        x["history"].append(f"{dt.datetime.now(ROME):%Y-%m-%d %H:%M} non uscito: {a.checked}")
    else:
        if state not in ("programmato", "pubblicato"):
            raise Stop("--state: programmato oppure pubblicato")
        if x["state"] == "non uscito":
            raise Stop(f"{k} è segnato come non uscito: prima serve begin")
        if not (a.url if state == "pubblicato" else a.id):
            raise Stop("per 'pubblicato' serve --url, per 'programmato' serve --id dello strumento")
        if state == "programmato" and not a.at:  # l'ora che conta è quella di uscita, non quella dell'invio
            s = social(ep)
            a.at = when(s, s["posts"][k]).isoformat(timespec="minutes")
        if a.at:
            try:
                t = dt.datetime.fromisoformat(a.at)
            except ValueError:
                raise Stop("--at: scrivi l'ora di uscita così: 2027-01-12T19:00-05:00")
            a.at = (t if t.tzinfo else t.replace(tzinfo=ROME)).isoformat(timespec="minutes")
        x.update({n: v for n, v in (("id", a.id), ("url", a.url), ("at", a.at)) if v})
        x["history"].append(f"{dt.datetime.now(ROME):%Y-%m-%d %H:%M} {state}")
    x["state"] = state
    write(f, pub)
    return f"{k}: {state}. Salva published.json su GitHub adesso, così un'altra chat non lo rimanda"


def status():
    rows = [(e, k, x["state"], x["at"], x.get("url") or x.get("id") or "") for e, p in sorted(published().items()) for k, x in p.items()]
    for r in rows:
        print("  " + "  ".join(r))
    doubt = sum(r[2] == "in invio" for r in rows)
    return f"{len(rows)} invii" + (f", {doubt} con esito da controllare" if doubt else "")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["new", "check", "covers", "preview", "approve", "begin", "record", "failed", "doubt", "status"])
    ap.add_argument("ep", nargs="?")
    ap.add_argument("platform", nargs="?")
    for n in ("platforms", "code", "words", "state", "id", "url", "at", "checked"):
        ap.add_argument(f"--{n}")
    a = ap.parse_args()
    try:
        if a.cmd == "status":
            msg = status()
        elif not a.ep:
            raise Stop("indica l'episodio")
        elif a.cmd in ("begin", "record", "failed", "doubt"):
            if a.platform not in P:
                raise Stop(f"indica la piattaforma: {', '.join(P)}")
            msg = begin(a.ep, a.platform) if a.cmd == "begin" else doubt(a.ep, a.platform, a) if a.cmd == "doubt" else finish(a.ep, a.platform, a, "non uscito" if a.cmd == "failed" else a.state)
        elif a.cmd == "approve":
            msg = approve(a.ep, a)
        else:
            msg = {"new": new, "check": check, "covers": covers, "preview": preview}[a.cmd](a.ep)
    except (Stop, json.JSONDecodeError) as e:
        print(f"FERMO: {e}")
        return 1
    print(f"OK: {msg}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
