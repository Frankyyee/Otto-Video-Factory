"""Lettura degli SVG di scena: espande i pezzi riusati e rende unici i nomi. Usato da otto-art, otto-hook e otto-animate."""
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "otto-produce/scripts"))
import ottolib as o

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)


def parse(path: Path):
    try:
        return ET.parse(path).getroot()
    except FileNotFoundError:
        raise o.OttoError(f"Manca {o.rel(path)}. Disegnalo con otto-art, poi riprova.")
    except ET.ParseError as e:
        raise o.OttoError(f"{o.rel(path)} non è un SVG valido: {e}. Apri quella riga e chiudi il tag o le virgolette mancanti.")


def resolve(ref: str, here: Path) -> Path:
    for base in (here.parent, o.root()):
        if (base / ref).is_file():
            return base / ref
    raise o.OttoError(f"{o.rel(here)} richiama '{ref}', che non esiste né accanto al file né in library/. "
                      "Cerca il nome giusto con: python3 .claude/skills/otto-art/scripts/library.py search <parola>")


def expand(path: Path, _chain=()):
    """Radice SVG con tutti i data-include sostituiti dal contenuto. Ritorna (radice, file usati)."""
    path = path.resolve()
    if path in _chain:
        raise o.OttoError(f"{o.rel(path)} richiama se stesso.")
    root, used, count = parse(path), {path}, 0
    for g in list(root.iter()):
        ref = g.attrib.pop("data-include", None)
        if not ref:
            continue
        sub, more = expand(resolve(ref, path), _chain + (path,))
        used |= more
        count += 1
        rename(sub, f"{g.get('id') or 'i' + str(count)}-")
        for child in list(sub):
            g.append(child)
    return root, used


def rename(root, prefix):
    """Aggiunge un prefisso agli id e ai richiami. Il nome semplice resta in data-name, che è ciò che usa il motore."""
    ids = {e.get("id") for e in root.iter() if e.get("id")}
    for e in root.iter():
        if e.get("id"):
            e.set("data-name", e.get("data-name") or e.get("id"))
            e.set("id", prefix + e.get("id"))
        for k, v in list(e.attrib.items()):
            if "url(#" in v:
                e.set(k, re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{prefix}{m[1]})" if m[1] in ids else m[0], v))
            elif k.endswith("href") and v.startswith("#") and v[1:] in ids:
                e.set(k, "#" + prefix + v[1:])


def inner(path: Path, prefix: str) -> str:
    """Contenuto dell'SVG pronto da inserire in una composizione."""
    root, _ = expand(path)
    rename(root, prefix)
    return "".join(ET.tostring(c, encoding="unicode") for c in root).replace(f' xmlns="{SVG}"', "")


def names(root):
    return {e.get("data-name") or e.get("id") for e in root.iter() if e.get("id")}
