#!/usr/bin/env python3
"""Vollständigkeitsprüfung: Steckt jeder Text und jedes Bild der alten Seite in der neuen Seite?

Aufruf:  python tools/pruefen.py ../website-backup
Ablauf:  1. Die Seite wird mit einem Stichtag weit in der Zukunft gebaut (dann stehen alle Termine im Archiv).
         2. Aus dem fertigen HTML wird der sichtbare Text gelesen (nicht aus den Quelldateien).
         3. Für jede alte Seite wird geprüft, ob alle Wörter (außer Füllwörtern) und alle Bilder im Ergebnis vorkommen.
Geprüft wird die Menge der Wörter, nicht ihre Reihenfolge. Zusätzlich vorhandene Texte (neue Seiten, Plakatangaben) stören nicht.
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
ARCH = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT.parent / "website-backup")
D = json.load(open(ARCH / "inhalte.json", encoding="utf-8"))

# Alte Seite -> Adresse im Ergebnis. Termine stehen im Archiv "Vergangene Konzerte und Termine".
ZIEL = {"00": "/", "01": "/über-mich/", "02": "/b-raholl/", "03": "/aktuelles/", "04": "/iliria-streichquartett/",
        "05": "/camerata-bottrop-2021/", "06": "/trio-camerata-bottrop-2020/", "07": "/bottroper-klavierquintett/",
        "08": "/kritiken-und-fotos/", "09": "/vergangene-konzerte-und-termine/", "10": "/unterricht/", "11": "/links-und-adressen/",
        "13": "/kontakt/", "14": "/impressum/", "15": "/impressum/notendateien/"}
TERMINSEITEN = {"03", "05", "09"}
ARCHIVSEITE = "/vergangene-konzerte-und-termine/"
FUELLWOERTER = set("""der die das den dem des ein eine einer einem einen eines und oder mit von zu zum zur im in am an auf aus bei für
ist sind war wird ich mich mir mein meine meiner meinen meinem sie ihr ihre uns wir es sich als auch nach um über vor so wie dass da
nicht nur noch wenn aber hier gern gerne u a de e v""".split())
ALIAS = {"amtshaus": "amthaus"}        # Tippfehler der alten Seite ("Amtshaus 14"), korrigiert zu "Amthaus 14"
BEWUSST_ENTFALLEN = {                  # Seite -> Wörter, die absichtlich ersetzt wurden (mit Grund)
    "13": {"unten", "stehende", "formular"},   # Satz über das Kontaktformular -> "per E-Mail oder Telefon" (kein Formular mehr)
}


MONATE = ["januar", "februar", "märz", "april", "mai", "juni", "juli", "august", "september", "oktober", "november", "dezember"]


def woerter(text):
    # 03.06.2023 -> 3 juni 2023 (die neue Seite schreibt Daten ausgeschrieben)
    text = re.sub(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b", lambda m: f"{int(m.group(1))} {MONATE[int(m.group(2)) - 1]} {m.group(3)}", text.lower())
    ws = re.findall(r"[^\W_]+", text)
    ws = [str(int(w)) if w.isdigit() else w for w in ws]          # 04 -> 4
    ws = [ALIAS.get(w, w) for w in ws]
    return {w for w in ws if w not in FUELLWOERTER and len(w) > 0}


def ohne_links(x):
    return re.sub(r"\[([^\]]*)\]\((?:[^()]|\([^)]*\))*\)", r"\1", x)


def archiv_text(blocks):
    t = []
    for b in blocks:
        if b[0] in ("text",):
            t.append(ohne_links(b[1]))
        elif b[0] == "heading":
            t.append(b[2])
        elif b[0] == "image" and b[3]:
            t.append(b[3])
        elif b[0] == "image_text":
            t.append(ohne_links(b[3]))
    return "\n".join(t)


def archiv_bilder(blocks):
    ids = set()
    for b in blocks:
        if b[0] in ("image", "image_text"):
            ids.add(b[1])
        elif b[0] == "gallery":
            ids.update(b[1])
    return ids


def html_lesen(dist, adresse):
    p = dist / adresse.strip("/") / "index.html" if adresse.strip("/") else dist / "index.html"
    if not p.exists():
        return None, ""
    s = p.read_text(encoding="utf-8")
    soup = BeautifulSoup(s, "html.parser")
    for x in soup(["script", "style", "nav", "header", "footer"]):
        x.decompose()
    return s, soup.get_text(" ")


def main():
    fehler = 0
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, str(ROOT / "site/build.py"), "--out", tmp, "--heute", "2099-01-01"], check=True, stdout=subprocess.DEVNULL)
        dist = Path(tmp)
        arch_html, arch_txt = html_lesen(dist, ARCHIVSEITE)
        for p in D["pages"]:
            nr = p["nr"]
            if nr == "12":
                continue                      # Gästebuch entfällt bewusst
            quellen = [ZIEL[nr]] + ([ARCHIVSEITE] if nr in TERMINSEITEN else [])
            html_all, txt_all = "", ""
            for q in quellen:
                h, t = html_lesen(dist, q)
                if h is None:
                    print(f"Seite {nr}: {q} fehlt im Ergebnis"); fehler += 1; continue
                html_all += h; txt_all += " " + t
            fehlend_w = woerter(archiv_text(p["blocks"])) - woerter(txt_all) - BEWUSST_ENTFALLEN.get(nr, set())
            fehlend_b = sorted(i for i in archiv_bilder(p["blocks"]) if not re.search(rf"/bilder/(t/)?{i}\.", html_all))
            status = "OK" if not (fehlend_w or fehlend_b) else "FEHLT"
            print(f"Seite {nr} {p['title'][:48]:48} Wörter {len(woerter(archiv_text(p['blocks'])))}, Bilder {len(archiv_bilder(p['blocks']))}: {status}")
            if fehlend_w:
                print("   fehlende Wörter:", sorted(fehlend_w)); fehler += 1
            if fehlend_b:
                print("   fehlende Bilder:", fehlend_b); fehler += 1
    print("\nErgebnis:", "alles vollständig." if not fehler else f"{fehler} Problem(e) gefunden.")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
