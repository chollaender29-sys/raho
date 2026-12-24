#!/usr/bin/env python3
"""Prüft die gebaute Website (dist/): Existieren alle internen Links, Bilder und Dateien?

Aufruf:  python tools/linkcheck.py dist            (Seite im Hauptverzeichnis)
         python tools/linkcheck.py dist /raho      (Vorschau-Bau mit --basis-pfad /raho)
"""
import sys, urllib.parse
from pathlib import Path
from bs4 import BeautifulSoup

dist = Path(sys.argv[1] if len(sys.argv) > 1 else "dist").resolve()
prefix = "/" + sys.argv[2].strip("/") if len(sys.argv) > 2 and sys.argv[2].strip("/") else ""   # Basis-Pfad, z. B. /raho
fehler, geprueft = [], 0
for f in dist.rglob("*.html"):
    soup = BeautifulSoup(f.read_text(encoding="utf-8"), "html.parser")
    seite = "/" + f.relative_to(dist).parent.as_posix().strip(".") + "/"
    for tag, attr in (("a", "href"), ("img", "src"), ("link", "href"), ("script", "src")):
        for el in soup.find_all(tag):
            u = el.get(attr)
            if not u or u.startswith(("mailto:", "tel:", "http://", "https://", "#", "data:", "javascript:")):
                continue
            geprueft += 1
            ziel = urllib.parse.unquote(urllib.parse.urlparse(u).path)
            if prefix:
                if not (ziel == prefix or ziel.startswith(prefix + "/")):
                    fehler.append(f"{seite}: {u} (Basis-Pfad {prefix} fehlt)")
                    continue
                ziel = ziel[len(prefix):] or "/"
            p = dist / ziel.lstrip("/")
            if not (p.is_file() or (p.is_dir() and (p / "index.html").is_file())):
                fehler.append(f"{seite}: {u}")
            if "#" in u:
                frag = u.split("#", 1)[1]
                if ziel in ("", "/"):
                    pass
print(f"{geprueft} interne Verweise geprüft.")
print("Alle vorhanden." if not fehler else "FEHLENDE ZIELE:\n" + "\n".join(sorted(set(fehler))))
sys.exit(1 if fehler else 0)
