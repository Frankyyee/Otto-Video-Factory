#!/usr/bin/env python3
"""Prova i passaggi tra gli agenti su una copia temporanea del progetto. Gratis, meno di un minuto, non tocca gli episodi veri."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

R = Path(__file__).resolve().parents[4]
bad = []


def main():
    T = Path(tempfile.mkdtemp(prefix="otto-prova-")) / "p"
    files = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=R, capture_output=True, text=True).stdout.splitlines()
    for f in files:
        if (R / f).is_file() and f.startswith(("brand/", "docs/", "ledger/", "library/", "episodes/bed-2150/", ".claude/skills/otto-", "config.json", "topics.md")):
            (T / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(R / f, T / f)
    ep, S = T / "episodes/bed-2150", T / ".claude/skills"
    for f in ("approvals.json", "direction.json", "production.md"):
        (ep / f).unlink(missing_ok=True)

    # Qui si provano i passaggi, non la qualità del testo: il controllo di scrittura risponde sempre sì.
    (S / "otto-director/scripts/script_check.py").write_text("print('OK scrittura (finto)')\n")

    def run(script, *a):
        r = subprocess.run([sys.executable, S / script, *map(str, a)], cwd=T, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def expect(what, got, text, code=None):
        good = text in got[1] and (code is None or (got[0] == 0) == (code == 0))
        print(("ok   " if good else "NO   ") + what)
        if not good:
            bad.append(f"{what}\n  atteso: {text}\n  avuto:  {got[1].strip()[-500:]}")

    P = lambda *a: run("otto-produce/scripts/produce.py", *a)
    C = lambda *a: run("otto-capo/scripts/capo.py", *a)
    M = lambda *a: run("otto-produce/scripts/spend.py", *a)
    S_ = lambda *a: run("otto-social/scripts/social.py", *a)
    E, note = "bed-2150", ("--note", "la seconda miglioria non nasce dal difetto")

    expect("storia pronta: tocca al director", P("next", E), "PROSSIMO: director:")
    expect("storia rimandata: torna allo story-writer", P("reject", E, "story", *note), "PROSSIMO: story-writer:")
    expect("il capo avvisa dopo il primo rinvio", C("stato", E), "storia rimandato 1 volte")
    with (ep / "story.md").open("a") as f:
        f.write("\n")
    expect("storia rimandata due volte: decide Francesco", P("reject", E, "story", *note), "PROSSIMO: capo:")
    expect("decisione segnata", C("chiedi", E, "--domanda", "Tenere la schiuma?", "--opzioni", "A sì", "B no", "--consiglio", "A"), "decisione 1", 0)
    expect("decisione visibile nello stato", C("stato"), "DECISIONE 1 in attesa")
    expect("senza parole di Francesco non si chiude", C("risposta", E, 1), "Manca --parole", 1)
    expect("decisione chiusa", C("risposta", E, 1, "--parole", "A"), "chiusa", 0)
    expect("storia approvata: tocca al copione", P("approve", E, "story", "--note", "ora ogni passaggio nasce dal difetto", "--stop-after", "director"), "PROSSIMO: director:")
    expect("copione senza production.md: rifiutato", P("approve", E, "script", *note, "--stop-after", "director"), "production.md", 1)
    sc = json.loads((ep / "scenes.json").read_text())
    ids = ["hook", *(s["id"] for s in sc["scenes"]), "closing"]
    (ep / "production.md").write_text("s01: in casa, 0\n")
    expect("piano senza tabella: rifiutato", P("approve", E, "script", *note, "--stop-after", "director"), "scene senza riga valida", 1)
    (ep / "production.md").write_text("\n".join(f"| {x} | casa | prova | luce {i % 4} | media | 0 |" for i, x in enumerate(ids)))
    expect("copione approvato", P("approve", E, "script", "--note", "apertura forte e chiusura che la ribalta", "--stop-after", "director"), "FATTO: fermata", 0)

    st = json.loads((ep / "status.json").read_text())
    keep = json.dumps(st)
    st["steps"]["voice"] = {"state": "in corso", "tries": 0, "started": st["updated"]}
    (ep / "status.json").write_text(json.dumps(st))
    expect("lavoro interrotto: il capo lo vede subito", C("stato", E), "INTERROTTO: voce")
    import os
    (ep / ".in-corso").write_text(str(os.getpid()))
    expect("lavoro davvero in corso", C("stato", E), "IN CORSO: voce")
    (ep / ".in-corso").unlink()
    (ep / "status.json").write_text(keep)

    expect("spesa senza sì: bloccata", M("guard", E, "higgsfield", "kling", 60), "ha approvato 0", 1)
    expect("sì senza importo: rifiutato", C("si", E, "spesa", "--parole", "vai"), "senza importo", 1)
    expect("sì alla spesa: dice quale limite manca", C("si", E, "spesa", "--servizio", "Higgsfield", "--crediti", 120, "--per", "2 clip", "--parole", "sì, 120"), "ANCORA BLOCCATO", 0)
    expect("limiti spenti: ancora bloccata", M("guard", E, "higgsfield", "kling", 60), "final_enabled", 1)
    cfg = json.loads((T / "config.json").read_text())
    cfg["spend"].update(final_enabled=True, monthly_credits={"elevenlabs": 1000, "higgsfield": 2400})
    (T / "config.json").write_text(json.dumps(cfg))
    expect("spesa approvata: passa", M("guard", E, "higgsfield", "kling", 60), "coperti", 0)
    M("record", E, "higgsfield", "kling", 100, "ok")
    expect("oltre l'importo: bloccata", M("guard", E, "higgsfield", "kling", 60), "ne restano 20", 1)
    expect("il sì non vale per un altro servizio", M("guard", E, "elevenlabs", "v3", 5), "ha approvato 0", 1)
    with (T / "ledger/credits.csv").open("a") as f:
        import datetime
        f.write(f"{datetime.date.today():%Y-%m}-01,altro,higgsfield,kling,2000,ok\n")
    expect("avviso crediti quasi finiti", C("stato"), "quasi finiti")

    expect("video che non c'è: non pronto", C("pronto", E), "non c'è", 1)
    expect("video che non c'è: non si approva", C("si", E, "video", "--parole", "bello"), "non si può approvare", 1)
    V = ep / "final/video.mp4"
    V.parent.mkdir(exist_ok=True)
    make = lambda color: subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color={color}:s=1080x1920:r=1:d=62", "-f", "lavfi", "-i", "anullsrc", "-shortest", "-preset", "ultrafast", str(V)], check=True)
    make("red")
    expect("video senza voti: non pronto", C("pronto", E), "voti", 1)
    (ep / "qc.md").write_text("**Controlli automatici: superati**\n")
    (ep / "review.json").write_text(json.dumps({"giro": 2, "voti": {"bellezza": {"voto": 3, "perche": "x"}}, "da_correggere": ["s05 vuota"]}))
    expect("video pronto, con i punti deboli", C("pronto", E), "s05 vuota", 0)
    expect("accettare voti bassi: serve la frase", C("si", E, "voti"), "Manca --parole", 1)
    expect("voti bassi accettati da Francesco", C("si", E, "voti", "--parole", "va bene così"), "OK registrato", 0)
    import datetime as dt
    post = {"text": "Your bed waits in the dark.\nWho gets up first at home?\nThe ending is imagined.", "hashtags": ["bed"], "why": "x", "cover_second": 3, "cover_why": "x",
            "when": f"{dt.date.today() + dt.timedelta(days=9)}T18:00", "when_why": "x", "ai_label": True}
    social = lambda: (ep / "final/social.json").write_text(json.dumps({"episode": E, "audience_tz": "America/New_York", "posts": {"tiktok": post}}))
    social()
    code = lambda: S_("preview", E)[1].strip().split("codice ")[-1]
    ok_social = lambda: S_("approve", E, "--platforms", "tiktok", "--code", code(), "--words", "sì, TikTok")
    expect("pubblicare prima del sì al video: rifiutato", ok_social(), "non ha approvato questo video", 1)
    expect("video approvato", C("si", E, "video", "--parole", "mi piace"), "OK registrato", 0)
    expect("un video approvato non si rifà", P("next", E), "già approvato", 0)
    expect("sì a TikTok", ok_social(), "sì registrato", 0)
    expect("Instagram no", S_("begin", E, "instagram"), "non è in social.json", 1)
    post["text"] = "Your bed keeps waiting.\nWho gets up first at home?\nThe ending is imagined."
    social()
    expect("testi cambiati: il sì decade", S_("begin", E, "tiktok"), "il sì non vale", 1)
    ok_social()
    expect("nuovo sì: TikTok pubblicabile", S_("begin", E, "tiktok"), "puoi inviare", 0)
    expect("già in invio: niente doppioni", S_("begin", E, "tiktok"), "Non rinviare", 1)
    expect("il capo vede gli invii", C("stato", E), "SOCIAL: tiktok in invio")
    (ep / "final/published.json").unlink()
    make("blue")
    expect("video cambiato: serve un nuovo sì", ok_social(), "non ha approvato questo video", 1)
    expect("riaperto", C("riapri", E, "--parole", "cambia la fine"), "OK riaperto", 0)

    (ep / "approvals.json").write_text("{rotto")
    expect("registro rotto: nessun sì vale", M("guard", E, "higgsfield", "kling", 1), "illeggibile", 1)
    shutil.rmtree(T.parent)
    print("\n".join(["", "DA SISTEMARE:", *bad]) if bad else "\nPASSAGGI A POSTO")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
