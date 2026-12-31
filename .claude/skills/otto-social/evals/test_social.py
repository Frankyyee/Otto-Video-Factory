#!/usr/bin/env python3
"""Prove degli script social in una cartella finta: nessun invio, nessun file vero toccato.  python3 test_social.py"""
import copy
import datetime as dt
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SK = Path(__file__).resolve().parents[2]
SOON = (dt.date.today() + dt.timedelta(days=9)).isoformat()
TEXT = {
    "tiktok": "Your lamp waits for you in the dark.\nWho gets up to turn it off at home?\nThe 2150 part is imagined.",
    "instagram": "Someone you know sleeps with the light on and blames a good book.\nThe ending is imagined.",
    "youtube": "How a reading lamp lost its switch, its cable and then its bulb. The future in this film is imagined.",
    "facebook": "First the cable was too short. Then the switch was too far. What did your grandparents read by? Imagined future.",
}


class T(unittest.TestCase):
    def setUp(self):
        self.r = Path(tempfile.mkdtemp())
        for s in ("otto-social", "otto-results"):
            shutil.copytree(SK / s, self.r / ".claude/skills" / s)
        self.d = self.r / "episodes/lamp"
        (self.d / "final").mkdir(parents=True)
        (self.d / "final/video.mp4").write_bytes(b"video")
        (self.d / "qc.md").write_text("**Controlli automatici: superati**")
        self.j("review.json", {"voti": {"apertura": {"voto": 4}}})
        self.j("status.json", {"steps": {"animate": {"finished": "2026-01-01T10:00"}, "qc": {"finished": "2026-01-01T11:00"}}})
        (self.d / "facts.md").write_text("F1 patented in 1861")
        self.j("scenes.json", {"mode": "final", "hook": {"line": "a", "start": 0, "end": 5}, "scenes": [{"id": "s01", "narration": "b", "start": 5, "end": 30}],
                               "closing": {"line": "c", "start": 30, "end": 60}})
        self.s = {"episode": "lamp", "audience_tz": "America/New_York", "posts": {k: {
            "text": t, "hashtags": ["lamp", "design"], "why": "x", "cover_second": 3, "cover_why": "x", "when": f"{SOON}T18:00", "when_why": "x", "ai_label": True,
            **({"title": "The lamp without a switch", "made_for_kids": False} if k == "youtube" else {})} for k, t in TEXT.items()}}
        self.put()

    def tearDown(self):
        shutil.rmtree(self.r)

    def j(self, n, x):
        (self.d / n).write_text(json.dumps(x))

    def put(self, s=None):
        self.j("final/social.json", s or self.s)

    def run_(self, tool, *a):
        p = subprocess.run([sys.executable, self.r / f".claude/skills/otto-{tool}/scripts/{tool}.py", *map(str, a)], capture_output=True, text=True)
        self.assertEqual(p.stderr, "")
        return p.returncode == 0, p.stdout

    def yes(self, *a, tool="social"):
        ok, o = self.run_(tool, *a)
        self.assertTrue(ok, o)
        return o

    def no(self, word, *a, tool="social"):
        ok, o = self.run_(tool, *a)
        self.assertFalse(ok, o)
        self.assertIn(word, o)

    def video_yes(self):
        f = self.d / "approvals.json"
        x = json.loads(f.read_text()) if f.is_file() else {}
        h = hashlib.sha256((self.d / "final/video.mp4").read_bytes()).hexdigest()[:16]
        self.j("approvals.json", {**x, "video": {"words": "mi piace", "date": "oggi", "hash": h}})

    def approve(self, pl="tiktok"):
        self.video_yes()
        c = self.yes("preview", "lamp").split("codice ")[1].strip()
        self.yes("approve", "lamp", "--platforms", pl, "--code", c, "--words", "ok vai")

    def bad(self, word, k, **kw):
        s = copy.deepcopy(self.s)
        s["posts"][k].update(kw)
        self.put(s)
        self.no(word, "check", "lamp")

    def test_testi(self):
        self.yes("check", "lamp")
        self.bad("hashtag", "instagram", hashtags=list("abcdef"))
        self.bad("non dicono", "tiktok", hashtags=["fyp"])
        self.bad("ai_label", "tiktok", ai_label=False)
        self.bad("made_for_kids", "youtube", made_for_kids=None)
        self.bad("imagined", "facebook", text="A lamp story.")
        self.bad("numero 1492", "facebook", text="Since 1492. Imagined.")
        self.bad("interazioni", "tiktok", text="Wait for it. Imagined.")
        self.bad("passato", "tiktok", when="2020-01-01T10:00")
        self.bad("righe diverse", "tiktok", text="Who turns it off? The 2150 part is imagined.")
        self.bad("quasi lo stesso", "instagram", text="Oh. " + TEXT["tiktok"])
        self.bad("fuori dal video", "tiktok", cover_second=99)
        self.bad("titolo", "youtube", title="x" * 101)
        s = copy.deepcopy(self.s)
        s["posts"]["facebook"]["text"] = "Patented in 1861. " + TEXT["facebook"]
        self.put(s)
        self.yes("check", "lamp")

    def test_si_e_doppioni(self):
        self.no("manca il sì", "begin", "lamp", "tiktok")
        self.j("approvals.json", {"publish": {"platforms": ["tiktok"], "words": "pubblica tutto", "date": "ieri"}})
        self.no("non vale", "begin", "lamp", "tiktok")
        self.approve()
        self.no("manca il sì", "begin", "lamp", "instagram")
        self.yes("begin", "lamp", "tiktok")
        self.no("Non rinviare", "begin", "lamp", "tiktok")
        self.no("--checked", "failed", "lamp", "tiktok", "--checked", "boh")
        self.yes("failed", "lamp", "tiktok", "--checked", "niente tra i programmati e niente sul profilo")
        self.yes("begin", "lamp", "tiktok")
        self.no("--url", "record", "lamp", "tiktok", "--state", "pubblicato")
        self.yes("record", "lamp", "tiktok", "--state", "pubblicato", "--url", "https://x.test/1")
        self.no("Non rinviare", "begin", "lamp", "tiktok")
        self.no("non si può", "failed", "lamp", "tiktok", "--checked", "uno due tre quattro cinque sei")

    def test_cambio_dopo_il_si(self):
        self.approve()
        self.s["posts"]["tiktok"]["text"] += " More."
        self.put()
        self.no("non vale", "begin", "lamp", "tiktok")
        self.approve()
        (self.d / "final/video.mp4").write_bytes(b"altro")
        self.no("non vale", "begin", "lamp", "tiktok")

    def test_video_non_visto_da_francesco(self):
        c = self.yes("preview", "lamp").split("codice ")[1].strip()
        self.no("non ha approvato questo video", "approve", "lamp", "--platforms", "tiktok", "--code", c, "--words", "ok")

    def test_si_aggiunto_e_invio_esterno(self):
        self.approve()
        self.approve("instagram")
        self.yes("begin", "lamp", "tiktok")
        self.no("registralo prima", "record", "lamp", "instagram", "--state", "pubblicato", "--url", "https://x.test/2")
        self.yes("doubt", "lamp", "instagram", "--checked", "inviato da altra chat, attesa scaduta, esito ignoto")
        self.no("Non rinviare", "begin", "lamp", "instagram")
        self.yes("record", "lamp", "instagram", "--state", "pubblicato", "--url", "https://x.test/2")

    def test_ora_di_uscita(self):
        self.approve()
        self.yes("begin", "lamp", "tiktok")
        self.no("--at", "record", "lamp", "tiktok", "--state", "programmato", "--id", "7", "--at", "domani")
        self.yes("record", "lamp", "tiktok", "--state", "programmato", "--id", "7")
        at = json.loads((self.d / "final/published.json").read_text())["tiktok"]["at"]
        self.assertTrue(at.startswith(f"{SOON}T18:00"), at)

    def test_video_mancante(self):
        (self.d / "final/video.mp4").unlink()
        c = self.yes("preview", "lamp").split("codice ")[1].strip()
        self.assertIn("Solo testi", (self.d / "final/social.md").read_text())
        self.no("adesso non vale", "approve", "lamp", "--platforms", "tiktok", "--code", c, "--words", "ok")

    def test_video_non_pronto(self):
        self.approve()
        self.j("status.json", {"steps": {"animate": {"finished": "2026-01-01T12:00"}, "qc": {"finished": "2026-01-01T11:00"}}})
        self.no("rimontato", "begin", "lamp", "tiktok")

    def test_giudizio_del_director(self):
        self.approve()
        self.j("review.json", {"fase": "prova", "voti": {"apertura": {"voto": 4}}})
        self.no("prova gratuita", "begin", "lamp", "tiktok")
        self.j("review.json", {"voti": {"apertura": {"voto": 3}}})
        self.no("sotto 4", "begin", "lamp", "tiktok")
        x = json.loads((self.d / "approvals.json").read_text())
        self.j("approvals.json", {**x, "weak": {"words": "va bene anche così"}})
        self.assertIn("accettato da Francesco", self.yes("check", "lamp"))
        self.yes("begin", "lamp", "tiktok")

    def test_risultati(self):
        a = ("add", "lamp", "tiktok", "--hours", 24, "--source", "app", "--views", 400)
        self.no("non risulta uscito", *a, tool="results")
        self.no("vuoto", "report", tool="results")
        self.approve()
        self.yes("begin", "lamp", "tiktok")
        self.yes("record", "lamp", "tiktok", "--state", "pubblicato", "--url", "https://x.test/1")
        self.no("sono passate", *a, tool="results")
        p = json.loads((self.d / "final/published.json").read_text())
        p["tiktok"]["at"] = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=60)).isoformat()
        self.j("final/published.json", p)
        self.no("sono passate", *a, tool="results")
        p["tiktok"]["at"] = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=26)).isoformat()
        self.j("final/published.json", p)
        self.no("non è possibile", *a, "--drop", 70, tool="results")
        self.assertIn("mancanti", self.yes(*a, "--avg-watch", 30, tool="results"))
        self.no("c'è già", *a, tool="results")
        o = self.yes("report", tool="results")
        self.assertIn("SOLO OSSERVAZIONE", o)
        self.assertIn("| 50 |", o)
        self.assertIn("manca", o)
        self.assertIn("s01", self.yes("scene", "lamp", 12, tool="results"))


if __name__ == "__main__":
    unittest.main()
