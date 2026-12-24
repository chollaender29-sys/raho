#!/usr/bin/env python3
"""Einmalige Migration: erzeugt content/ und public/bilder/ aus dem Archiv der alten Seite.

Aufruf:  python tools/migrate_content.py ../website-backup
Das Skript ist nur zur Nachvollziehbarkeit im Repository. Nach der Migration pflegt Barbara alles im CMS.
"""
import json, os, re, shutil, sys, urllib.parse
from pathlib import Path
import yaml
sys.path.insert(0, str(Path(__file__).parent))
from termine_daten import TERMINE

ROOT = Path(__file__).resolve().parent.parent
ARCH = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT.parent / "website-backup")
D = json.load(open(ARCH / "inhalte.json", encoding="utf-8"))
IMGS = D["images"]
SITE = "https://www.ravenstein-hollaender.de"
ENSEMBLE_GRUPPE = "Ensembles"

# nr: (slug, Menüname, menue, gruppe, reihenfolge)
SEITEN = {
 "00": ("home", "Home", "haupt", "", 10), "01": ("ueber-mich", "Über mich", "haupt", "", 20),
 "02": ("b-raholl", "B.RAHOLL", "haupt", "", 30), "03": ("aktuelles", "Aktuelles", "haupt", "", 40),
 "04": ("iliria-streichquartett", "Iliria Streichquartett", "haupt", ENSEMBLE_GRUPPE, 50),
 "05": ("camerata-bottrop-2021", "Camerata Bottrop 2021", "haupt", ENSEMBLE_GRUPPE, 51),
 "06": ("trio-camerata-bottrop-2020", "TRIO Camerata Bottrop 2020", "haupt", ENSEMBLE_GRUPPE, 52),
 "07": ("bottroper-klavierquintett", "Bottroper Klavierquintett", "haupt", ENSEMBLE_GRUPPE, 53),
 "08": ("kritiken-und-fotos", "Kritiken und Fotos", "haupt", "", 60),
 "09": ("vergangene-konzerte-und-termine", "Vergangene Konzerte und Termine", "haupt", "", 70),
 "10": ("unterricht", "Unterricht", "haupt", "", 80), "11": ("links-und-adressen", "Links und Adressen", "haupt", "", 90),
 "13": ("kontakt", "Kontakt", "haupt", "", 100), "14": ("impressum", "Impressum", "fuss", "", 900),
 "15": ("notendateien", "Notendateien", "keins", "", 950),
}
ADRESSEN = {"00": "/", "01": "/über-mich/", "15": "/impressum/notendateien/"}
ALT = {"85534323": "Barbara Ravenstein-Holländer mit ihrer Viola am Fenster", "29147146": "Porträt von Barbara Ravenstein-Holländer mit Viola",
       "88824266": "Notenblatt: Family Groove", "88975211": "Notenblatt: Happy Christmas"}
STANDARD_BESCHR = "Ich bin Barbara Ravenstein-Holländer aus Oberhausen und informiere Sie auf meiner Homepage über anstehende Konzerte und meine Leistungen."


class Dumper(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


def _str(d, v):
    if "\n" in v:
        v = "\n".join(x.rstrip() for x in v.split("\n"))
        return d.represent_scalar("tag:yaml.org,2002:str", v, style="|")
    return d.represent_scalar("tag:yaml.org,2002:str", v)


Dumper.add_representer(str, _str)


def schreibe(pfad: Path, meta: dict):
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text("---\n" + yaml.dump(meta, Dumper=Dumper, allow_unicode=True, sort_keys=False, width=100000) + "---\n", encoding="utf-8")


def slugify(t):
    t = t.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss"), ("é", "e")):
        t = t.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:60].strip("-")


def bildpfad(iid):
    return "/" + IMGS[iid]["local"]


def intern(u):
    """Absolute Adressen der alten Seite -> relative Adressen."""
    if u.startswith(SITE):
        u = urllib.parse.unquote(u[len(SITE):]) or "/"
    return u


def text_fix(t, nr):
    t = re.sub(r"\[([^\]]+)\]\(javascript:void\(0\);\)", r"\1", t)          # Link ohne Ziel (funktionierte schon auf der alten Seite nicht)
    t = t.replace("mailto:raho@meocom-online.de", "mailto:raho@ravenstein-hollaender.de")   # laut Barbara richtig: raho@ravenstein-hollaender.de
    t = re.sub(r"\((https?://www\.ravenstein-hollaender\.de[^)]*)\)", lambda m: "(" + intern(m.group(1)) + ")", t)
    t = re.sub(r"\(http://www\.ravenstein-hollaender\.de\)", "(/)", t)
    # aufeinanderfolgende Absätze, die nur aus Links auf dasselbe Ziel bestehen ("unsere" / "KONZERTTERMINE" / "finden Sie hier")
    teile = re.split(r"\n\s*\n", t.strip())
    out = []
    for p in teile:
        m = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", p.strip())
        if m and out:
            n = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", out[-1].strip())
            if n and n.group(2) == m.group(2):
                out[-1] = f"[{n.group(1)} {m.group(1)}]({m.group(2)})"
                continue
        out.append(p.strip())
    t = "\n\n".join(out)
    t = t.replace("\ufeff", "").replace("  \n", "\n")
    if nr == "13":
        t = t.replace("über das unten stehende Formular", "per E-Mail oder Telefon")
    return t.strip()


def bild_alt(iid, fallback=""):
    return ALT.get(iid) or fallback


def konvertiere(nr, blocks):
    out = []
    for b in blocks:
        k = b[0]
        if k == "text":
            tx = text_fix(b[1], nr)
            if nr == "02" and tx.startswith("FAMILY GROOVE\n\n**Jazzkomposition"):
                tx = ("FAMILY GROOVE\n\n**Jazzkomposition in AABA-Form**\n\n"
                      "Eine Jazzkomposition über Zusammengehörigkeit, neue Verbindungen und den gemeinsamen Groove :)")
            if tx:
                out.append({"typ": "text", "text": tx})
        elif k == "heading":
            out.append({"typ": "ueberschrift", "ebene": str(b[1]), "text": b[2]})
        elif k == "hr":
            if out and out[-1]["typ"] != "trenner":
                out.append({"typ": "trenner"})
        elif k == "image":
            d = {"typ": "bild", "bild": bildpfad(b[1]), "alt": bild_alt(b[1], b[3] or ""), "unterschrift": b[3] or ""}
            if b[2] and "/s/cc_images/" not in b[2]:
                d["link"] = intern(b[2])
            out.append(d)
        elif k == "image_text":
            out.append({"typ": "bild_text", "bild": bildpfad(b[1]), "alt": bild_alt(b[1]), "position": b[2], "text": text_fix(b[3], nr)})
        elif k == "gallery":
            out.append({"typ": "galerie", "bilder": [{"bild": bildpfad(i), "alt": ""} for i in b[1]]})
        elif k == "form":
            out.append({"typ": "kontaktformular"})
    while out and out[-1]["typ"] == "trenner":
        out.pop()
    out = nachbearbeiten(nr, out)
    # genau eine H1 je Seite
    if not any(x["typ"] == "ueberschrift" and str(x["ebene"]) == "1" for x in out):
        for x in out:
            if x["typ"] == "ueberschrift":
                x["ebene"] = "1"
                break
    return out


def nachbearbeiten(nr, out):
    """Seitenspezifische Aufräumarbeiten (Überschriften statt formatiertem Text, zusammengehörige Listen)."""
    neu = []
    for b in out:
        if b["typ"] == "text" and re.match(r"^(- |\d+\. )", b["text"]) and neu and neu[-1]["typ"] == "text" and re.match(r"^(- |\d+\. )", neu[-1]["text"]):
            neu[-1]["text"] += "\n" + b["text"]          # einzelne Listenpunkte wieder zu einer Liste zusammenfassen
            continue
        if nr == "02" and b["typ"] == "text":
            t = b["text"]
            if t.startswith("COMPOSITION - VIOLINE"):
                neu += [{"typ": "ueberschrift", "ebene": "1", "text": "B.RAHOLL"},
                        {"typ": "text", "text": "COMPOSITION - VIOLINE - VIOLA - JAZZ\n\nOriginal Compositions"}]
                continue
            m = re.match(r"^(FAMILY GROOVE|HAPPY CHRISTMAS)\n\n(.*)$", t, re.S)
            if m:
                neu += [{"typ": "ueberschrift", "ebene": "2", "text": m.group(1)}, {"typ": "text", "text": m.group(2)}]
                continue
        neu.append(b)
    return neu


def liste(**kw):
    return {"typ": "termine_liste", **kw}


def seiten_schreiben():
    seiten_dir = ROOT / "content/seiten"
    for p in D["pages"]:
        nr = p["nr"]
        if nr == "12":
            continue                                    # Gästebuch entfällt
        slug, titel, menue, gruppe, reihe = SEITEN[nr]
        bl = konvertiere(nr, p["blocks"])
        if nr == "00":
            bl.append(liste(ueberschrift="Aktuelle Termine", modus="aktuell", anzahl=3, rueckblick=2))
        elif nr == "03":
            bl = [{"typ": "ueberschrift", "ebene": "1", "text": "Aktuelles"}, liste(modus="aktuell", anzahl=6, rueckblick=3)]
        elif nr == "05":
            bl = [{"typ": "ueberschrift", "ebene": "1", "text": "Camerata Bottrop 2021"},
                  liste(modus="alle", ensemble=f"content/seiten/{slug}.md", nach_jahr=True)]
        elif nr == "09":
            bl = [{"typ": "ueberschrift", "ebene": "1", "text": "Vergangene Konzerte und Termine"},
                  liste(modus="vergangen", nach_jahr=True)]
        elif nr in ("04", "07"):
            bl.append(liste(ueberschrift="Termine", modus="alle", ensemble=f"content/seiten/{slug}.md", nach_jahr=False))
        besch = (p["description"] or "").strip()
        if not besch or "erzähle euch" in besch:
            besch = STANDARD_BESCHR            # Platzhaltertext des alten Baukastens ersetzt
        seo = p["title"]
        seo = "" if seo.startswith("Ravenstein-Holländer - ") else seo     # eigene SEO-Titel (z. B. B.RAHOLL) bleiben erhalten
        meta = {"titel": titel, "seo_titel": seo, "beschreibung": besch, "menue": menue, "menue_gruppe": gruppe, "reihenfolge": reihe}
        if nr in ADRESSEN:
            meta["adresse"] = ADRESSEN[nr]
        if nr == "00":
            meta["layout"] = "start"
        if nr == "15":
            meta["versteckt"] = True
        meta["bloecke"] = bl
        schreibe(seiten_dir / f"{slug}.md", meta)


DATENSCHUTZ = """Der Schutz Ihrer persönlichen Daten ist mir wichtig. Hier erfahren Sie, welche Daten beim Besuch dieser Website verarbeitet werden.

## 1. Verantwortliche

Barbara Ravenstein-Holländer
Emmericher Straße 263
46147 Oberhausen
Telefon: 0208 / 682283
E-Mail: [raho@ravenstein-hollaender.de](mailto:raho@ravenstein-hollaender.de)

## 2. Kurzfassung

Diese Website verwendet keine Cookies, keine Analyse- oder Werbedienste, keine eingebetteten Videos, Karten oder Social-Media-Plugins und lädt keine Schriftarten von fremden Servern. Es gibt kein Benutzerkonto und keine Kommentarfunktion. Personenbezogene Daten fallen nur an, wenn Sie die Seite aufrufen (technisch notwendig, siehe Punkt 3) oder wenn Sie mir selbst schreiben oder anrufen (Punkt 4).

## 3. Hosting und Server-Protokolldaten

Diese Website wird bei GitHub Pages betrieben und ist per HTTPS verschlüsselt erreichbar. Anbieter ist die GitHub Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA.

Beim Aufruf der Seiten verarbeitet der Anbieter technisch notwendige Verbindungsdaten, insbesondere Ihre IP-Adresse, Datum und Uhrzeit des Abrufs, die angeforderte Seite oder Datei, den Antwortstatus, die übertragene Datenmenge sowie Angaben zu Browser und Betriebssystem. Das ist nötig, um die Seite auszuliefern und ihre Sicherheit und Stabilität zu gewährleisten. Ich selbst erhalte diese Protokolle nicht und werte sie nicht aus.

Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse an einem sicheren und effizienten Betrieb der Website).

Die Daten können in den USA verarbeitet werden. GitHub stützt die Übermittlung von Daten in Drittländer nach eigenen Angaben auf die Standardvertragsklauseln der EU-Kommission. Weitere Informationen finden Sie in der [Datenschutzerklärung von GitHub](https://docs.github.com/de/site-policy/privacy-policies/github-general-privacy-statement).

## 4. Kontaktaufnahme

Wenn Sie mir per E-Mail schreiben oder mich anrufen, verarbeite ich Ihre Angaben (zum Beispiel Name, E-Mail-Adresse, Telefonnummer und den Inhalt Ihrer Nachricht), um Ihre Anfrage zu beantworten. E-Mails werden über meinen E-Mail-Anbieter übertragen und dort gespeichert.

Rechtsgrundlage ist Art. 6 Abs. 1 lit. b DSGVO, wenn es um einen Vertrag oder vorvertragliche Maßnahmen geht (zum Beispiel eine Anfrage zum Unterricht), sonst Art. 6 Abs. 1 lit. f DSGVO. Ich lösche Ihre Daten, sobald sie für den Zweck nicht mehr erforderlich sind und keine gesetzlichen Aufbewahrungspflichten entgegenstehen. Ich gebe Ihre Daten nicht an Dritte weiter.

## 5. Externe Links

Diese Website enthält Links zu anderen Websites, zum Beispiel zu Musikschulen, Veranstaltern oder zu einer Aufnahme bei SoundCloud. Beim Anklicken verlassen Sie meine Seite. Für die dortige Datenverarbeitung sind die jeweiligen Betreiber verantwortlich.

## 6. Ihre Rechte

Sie haben nach der DSGVO das Recht auf Auskunft (Art. 15), Berichtigung (Art. 16), Löschung (Art. 17), Einschränkung der Verarbeitung (Art. 18), Datenübertragbarkeit (Art. 20) und Widerspruch gegen Verarbeitungen, die auf berechtigten Interessen beruhen (Art. 21). Wenden Sie sich dazu an die oben genannte Adresse.

Außerdem können Sie sich bei einer Datenschutz-Aufsichtsbehörde beschweren. Für mich zuständig ist die Landesbeauftragte für Datenschutz und Informationsfreiheit Nordrhein-Westfalen, Postfach 20 04 44, 40102 Düsseldorf, Telefon 0211 38424-0, E-Mail poststelle@ldi.nrw.de, [www.ldi.nrw.de](https://www.ldi.nrw.de).

## 7. Aktualität

Stand: Dezember 2026. Ich passe diese Erklärung an, wenn sich die Website oder die Rechtslage ändern."""


def datenschutz_schreiben():
    meta = {"titel": "Datenschutz", "seo_titel": "Datenschutzerklärung – Barbara Ravenstein-Holländer",
            "beschreibung": "Datenschutzerklärung der Website von Barbara Ravenstein-Holländer.", "menue": "fuss", "menue_gruppe": "", "reihenfolge": 910,
            "bloecke": [{"typ": "ueberschrift", "ebene": "1", "text": "Datenschutzerklärung"}, {"typ": "text", "text": DATENSCHUTZ}]}
    schreibe(ROOT / "content/seiten/datenschutz.md", meta)


def termine_schreiben():
    for t in TERMINE:
        d = {"titel": t["titel"], "datum": t["datum"], "uhrzeit": t.get("uhrzeit", ""), "datum_text": t.get("datum_text", ""),
             "ort": t.get("ort", ""), "adresse": t.get("adresse", ""),
             "ensemble": f"content/seiten/{t['ensemble']}.md" if t.get("ensemble") else "",
             "mitwirkende": "\n".join(t.get("mitwirkende", [])), "beschreibung": t.get("beschreibung", ""), "bilder": []}
        for b in t.get("bilder", []):
            d["bilder"].append({"bild": bildpfad(b[0]), "alt": b[1], "unterschrift": b[2] if len(b) > 2 else ""})
        schreibe(ROOT / "content/termine" / f"{t['datum']}-{slugify(t['titel'])}.md", d)


def bilder_kopieren():
    ziel = ROOT / "public/bilder"
    ziel.mkdir(parents=True, exist_ok=True)
    for iid, r in IMGS.items():
        quelle = ARCH / r["local"]
        if quelle.exists():                    # liegt im Repository nur ein Teil-Archiv (ohne Bilder), sind sie schon in public/bilder
            shutil.copy(quelle, ziel / Path(r["local"]).name)


if __name__ == "__main__":
    bilder_kopieren()
    seiten_schreiben()
    datenschutz_schreiben()
    termine_schreiben()
    print("Migration fertig:", len(list((ROOT / "content/seiten").glob("*.md"))), "Seiten,", len(list((ROOT / "content/termine").glob("*.md"))), "Termine")
