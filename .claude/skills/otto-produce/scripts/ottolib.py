"""Funzioni comuni alle skill di Otto: percorsi, configurazione, scenes.json, CLI di HyperFrames.

Perché esiste: ogni skill deve trovare il progetto, leggere scenes.json e scrivere SOLO i campi
che le spettano. Tenere queste regole in un punto solo evita che sei copie divergano.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]


class OttoError(Exception):
    """Errore previsto: il messaggio dice già all'utente cosa fare."""


def project_root() -> Path:
    """La cartella che contiene config.json, cercata dalla posizione delle skill e poi da qui in su."""
    for start in (SKILLS, Path.cwd()):
        for p in (start, *start.parents):
            if (p / "config.json").is_file() and (p / "brand").is_dir():
                return p
    raise OttoError("Non trovo la cartella del progetto: serve config.json accanto a brand/. "
                    "Esegui il comando dalla cartella principale.")


ROOT = None


def root() -> Path:
    global ROOT
    if ROOT is None:
        ROOT = project_root()
    return ROOT


def config() -> dict:
    p = root() / "config.json"
    try:
        return json.loads(p.read_text("utf8"))
    except json.JSONDecodeError as e:
        raise OttoError(f"config.json non è JSON valido (riga {e.lineno}): {e.msg}. Correggilo e riprova.")


def episode_dir(ep: str, must_exist: bool = True) -> Path:
    if not ep or not all(c.isalnum() or c == "-" for c in ep) or ep != ep.lower():
        raise OttoError(f"Nome episodio non valido: '{ep}'. Usa solo minuscole, numeri e trattini, es. traffic-light.")
    d = root() / "episodes" / ep
    if must_exist and not d.is_dir():
        have = ", ".join(sorted(x.name for x in (root() / "episodes").glob("*") if x.is_dir())) or "nessuno"
        raise OttoError(f"L'episodio '{ep}' non esiste (presenti: {have}). "
                        f"Crealo con: python3 .claude/skills/otto-director/scripts/new_episode.py {ep}")
    return d


def load_scenes(ep: str) -> dict:
    p = episode_dir(ep) / "scenes.json"
    if not p.is_file():
        raise OttoError(f"Manca {rel(p)}. Lo scrive otto-director: esegui prima quella skill.")
    try:
        return json.loads(p.read_text("utf8"))
    except json.JSONDecodeError as e:
        raise OttoError(f"{rel(p)} non è JSON valido, riga {e.lineno} colonna {e.colno}: {e.msg}. "
                        "Correggi quella riga (spesso è una virgola di troppo).")


# Chi può scrivere cosa. Il validatore non basta: qui si blocca la scrittura sbagliata prima che accada.
TIMING = {"start", "end", "words", "audio"}
OWNED = {
    "voice": {"hook": TIMING, "scenes": TIMING, "closing": TIMING, "top": set()},
    "art": {"hook": set(), "scenes": {"assets"}, "closing": {"assets"}, "top": set()},
    "hook": {"hook": {"clip"}, "scenes": set(), "closing": set(), "top": set()},
}


def _strip(d: dict, keys: set) -> dict:
    return {k: v for k, v in d.items() if k not in keys}


def save_scenes(ep: str, data: dict, owner: str) -> None:
    """Scrive scenes.json solo se `owner` ha toccato esclusivamente i propri campi."""
    p = episode_dir(ep) / "scenes.json"
    if owner != "director":
        old, own = load_scenes(ep), OWNED[owner]
        problems = []
        if _strip(old, {"hook", "scenes", "closing"}) != _strip(data, {"hook", "scenes", "closing"}):
            problems.append("campi generali")
        for part in ("hook", "closing"):
            if _strip(old[part], own[part]) != _strip(data[part], own[part]):
                problems.append(part)
        if [_strip(s, own["scenes"]) for s in old["scenes"]] != [_strip(s, own["scenes"]) for s in data["scenes"]]:
            problems.append("scenes[]")
        if problems:
            raise OttoError(f"otto-{owner} ha provato a cambiare campi non suoi: {', '.join(problems)}. "
                            "Il testo si cambia con otto-director, i tempi con otto-voice, le immagini con otto-art.")
    write_json(p, data)


def write_json(p: Path, data) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".partial")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", "utf8")
    os.replace(tmp, p)


def rel(p: Path) -> str:
    try:
        return str(Path(p).resolve().relative_to(root()))
    except ValueError:
        return str(p)


def units(sc: dict):
    """Apertura, scene e chiusura come (id, dizionario, testo), nell'ordine del video."""
    yield "hook", sc["hook"], sc["hook"]["line"]
    for s in sc["scenes"]:
        yield s["id"], s, s["narration"]
    yield "closing", sc["closing"], sc["closing"]["line"]


def today(sc: dict) -> bool:
    """Vero se la storia parte dall'oggetto di oggi. Gli episodi senza il campo sono vecchi."""
    return sc.get("structure") in ("today-to-2050", "today-to-2150")


def explained(sc: dict) -> bool:
    """Vero per gli episodi del 2150: ogni miglioria deve dire perché, con quale tecnologia e che cosa migliora."""
    return sc.get("structure") == "today-to-2150"


def is_film(ep: str, sc: dict | None = None) -> bool:
    """Vero per gli episodi fatti come film unico (film/film.js). bed e door hanno i vecchi disegni SVG."""
    d = episode_dir(ep)
    if (d / "film/film.js").is_file():
        return True
    sc = sc or load_scenes(ep)
    return today(sc) and not list((d / "assets").glob("s*.svg"))


def word_count(text: str) -> int:
    return len([w for w in text.split() if any(c.isalnum() for c in w)])


def norm(word: str) -> str:
    return "".join(c for c in word.lower().replace("’", "'") if c.isalnum())


def file_hash(paths) -> str:
    h = hashlib.sha256()
    for p in sorted(Path(x) for x in paths):
        if p.is_dir():
            for f in sorted(q for q in p.rglob("*") if q.is_file() and "__pycache__" not in q.parts):
                h.update(str(f.relative_to(p)).encode()); h.update(f.read_bytes())
        elif p.is_file():
            h.update(p.name.encode()); h.update(p.read_bytes())
        else:
            h.update(f"missing:{p.name}".encode())
    return h.hexdigest()[:16]


# ── HyperFrames ──────────────────────────────────────────────────────────────
def hf_entry() -> str:
    """Percorso del CLI nella versione fissata. Fissarla evita che un aggiornamento cambi i video."""
    ver = config()["hyperframes_version"]
    cached = os.environ.get("HYPERFRAMES_CLI_ENTRY")
    if cached and Path(cached).is_file():
        return cached
    marker = Path.home() / ".cache" / "otto" / f"hf-{ver}"
    if marker.is_file() and Path(marker.read_text().strip()).is_file():
        return marker.read_text().strip()
    if not shutil.which("npx"):
        raise OttoError("Manca Node.js (npx). Installa Node 22.19 o superiore e riprova.")
    r = subprocess.run(["npx", "-y", "-p", f"hyperframes@{ver}", "sh", "-c", "command -v hyperframes"],
                       capture_output=True, text=True, cwd=Path.home())
    path = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    if r.returncode or not path:
        raise OttoError(f"Non riesco a installare hyperframes@{ver}: {r.stderr.strip()[-300:]}")
    entry = str(Path(path).resolve())
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(entry)
    return entry


def hf_env() -> dict:
    env = dict(os.environ)
    # Le note d'uso a HyperFrames restano spente: scelta dell'utente.
    env.update(HYPERFRAMES_CLI_ENTRY=hf_entry(), HYPERFRAMES_NO_TELEMETRY="1", DO_NOT_TRACK="1", CI="1")
    if env.get("HTTPS_PROXY") or env.get("https_proxy"):
        env["NODE_USE_ENV_PROXY"] = "1"  # senza, dietro un proxy Node non scarica i modelli
    return env


def hf(args: list, cwd: Path, check: bool = True, timeout: int = 1800) -> subprocess.CompletedProcess:
    r = subprocess.run(["node", hf_entry(), *map(str, args)], cwd=cwd, env=hf_env(),
                       capture_output=True, text=True, timeout=timeout)
    if check and r.returncode:
        raise OttoError(f"hyperframes {args[0]} non riuscito:\n{(r.stdout + r.stderr).strip()[-1500:]}")
    return r


def run(cmd: list, **kw) -> subprocess.CompletedProcess:
    r = subprocess.run(list(map(str, cmd)), capture_output=True, text=True, **kw)
    if r.returncode:
        raise OttoError(f"{Path(str(cmd[0])).name} non riuscito:\n{r.stderr.strip()[-1200:]}")
    return r


def history(ep: str) -> list:
    """Gli episodi già consegnati, dal più recente, escluso quello in corso."""
    out = []
    for d in (root() / "episodes").glob("*"):
        if d.name == ep or not (d / "scenes.json").is_file() or not (d / "final" / "post.md").is_file():
            continue  # post.md e non il video: il progetto copiato senza i video deve comunque ricordare gli episodi
        try:
            out.append((d.joinpath("final/post.md").stat().st_mtime, d.name, json.loads((d / "scenes.json").read_text("utf8"))))
        except json.JSONDecodeError:
            continue
    return [(n, s) for _, n, s in sorted(out, key=lambda x: x[0], reverse=True)][: config()["history_window"]]


def main(fn) -> None:
    """Avvolge ogni script: errori leggibili e codice di uscita diverso da zero."""
    try:
        code = fn()
    except OttoError as e:
        print(f"ERRORE: {e}", file=sys.stderr)
        sys.exit(1)
    except subprocess.TimeoutExpired as e:
        print(f"ERRORE: il comando ha superato il tempo massimo ({e.timeout}s). Riprova; se succede ancora, "
              "chiudi altri programmi pesanti.", file=sys.stderr)
        sys.exit(1)
    except BrokenPipeError:  # chi legge ha chiuso prima (per esempio con head): non è un errore
        sys.stderr.close()
        code = 0
    sys.exit(code or 0)


def clone(d):
    return copy.deepcopy(d)
