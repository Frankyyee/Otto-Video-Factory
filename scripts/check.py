#!/usr/bin/env python3
"""Controllo veloce prima di salvare: agenti, impostazioni, script, episodi, segreti. Non serve installare nulla oltre a jsonschema."""
import json
import re
import subprocess
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
bad = []
# Chi può affidare lavoro a chi, e come si chiude ogni passaggio: sono le regole che tengono insieme la catena.
# Il capo avvia chi lavora sotto il director solo per la staffetta (AFFIDA:), quando il director non può farlo da sé.
WRITERS = {"story-writer", "script-writer", "editor"}
TEAM = {"capo": {"director", "social-manager"} | WRITERS, "director": WRITERS}
CLOSE = ("CONSEGNA:", "SERVE DECISIONE:", "BLOCCO:")


def ok(cond, msg):
    if not cond:
        bad.append(msg)


for n in ("capo", "director", "story-writer", "script-writer", "editor", "social-manager"):
    p = R / f".claude/agents/{n}.md"
    m = re.match(r"---\n(.*?)\n---\n\s*\S", p.read_text("utf8"), re.S) if p.is_file() else None
    ok(m and re.search(rf"(?m)^name: {n}$", m[1]) and re.search(r"(?m)^description: \S", m[1]), f"agente {n}: file mancante o intestazione errata")
    for s in re.findall(r"[\w-]+", (re.search(r"(?m)^skills: \[(.*)\]", m[1]) or ["", ""])[1]) if m else []:
        ok((R / f".claude/skills/{s}/SKILL.md").is_file(), f"agente {n}: la skill {s} non esiste")
    if m and n in TEAM:
        got = re.search(r"\bAgent(?:\(([^)]*)\))?", m[1])
        ok(got and got[1] and {x.strip() for x in got[1].split(",")} == TEAM[n], f"agente {n}: può avviare solo {', '.join(sorted(TEAM[n]))}")
    if m and n in ("capo", "director"):
        ok("`AFFIDA:" in p.read_text("utf8"), f"agente {n}: manca la staffetta AFFIDA:")
    if m and n != "capo":
        ok(all(f"`{x}" in p.read_text("utf8") for x in CLOSE), f"agente {n}: deve dire che chiude con {' oppure '.join(CLOSE)}")
for f in (".claude/settings.json", "config.json", "library/index.json"):
    try:
        json.loads((R / f).read_text("utf8"))
    except (OSError, ValueError) as e:
        bad.append(f"{f}: {e}")
for p in (R / ".claude/skills").glob("otto-*/scripts/*.py"):
    try:
        compile(p.read_text("utf8"), str(p), "exec")
    except SyntaxError as e:
        bad.append(f"{p.relative_to(R)}: {e}")
S = R / ".claude/skills/otto-produce/scripts"
for d in sorted((R / "episodes").glob("*/")):
    if (d / "scenes.json").is_file():
        r = subprocess.run([sys.executable, S / "validate.py", d.name], capture_output=True, text=True)
        ok(r.returncode == 0, r.stderr.strip())
files = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=R, capture_output=True, text=True).stdout.splitlines()
key = re.compile(r"sk_[A-Za-z0-9]{24,}|sk-ant-[\w-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY")
for f in files:
    p = R / f
    if not p.is_file():
        continue
    ok(p.stat().st_size < 95e6, f"{f}: troppo grande per GitHub")
    if p.stat().st_size < 2e6 and key.search(p.read_text("utf8", errors="ignore")):
        bad.append(f"{f}: sembra contenere una chiave segreta")
print("\n".join(["DA SISTEMARE:"] + [f"  - {b}" for b in bad]) if bad else f"TUTTO A POSTO: {len(files)} file controllati")
sys.exit(bool(bad))
