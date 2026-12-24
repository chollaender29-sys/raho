#!/usr/bin/env python3
"""Baut die Website aus content/ und public/ in den Ordner dist/.

Aufruf:   python site/build.py                 (Ausgabe: dist/)
          python site/build.py --heute 2026-12-01   (Stichtag simulieren, z. B. zum Testen von "Aktuelles")
          python site/build.py --basis-pfad /raho --vorschau   (Vorschau auf GitHub Pages: benutzer.github.io/raho/, nicht für Google)
          python site/build.py --out dist-ionos --ionos        (Paket zum Hochladen auf einen IONOS-Webspace)

Es werden nur Python-Pakete aus requirements.txt gebraucht. Jeder Lauf baut die Seite komplett neu.
"""
import argparse, datetime as dt, html, json, os, re, shutil, sys, urllib.parse
from pathlib import Path
import yaml
from markdown_it import MarkdownIt
try:
    from PIL import Image, ImageOps
except ImportError:  # ohne Pillow: Bilder werden unverändert kopiert
    Image = None

ROOT = Path(__file__).resolve().parent.parent
WOCHENTAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
MONATE_KURZ = ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"]
MAX_BREITE = 1600       # größere Originale werden für die Website verkleinert
THUMB_BREITE = 520      # Vorschaubilder in Galerien und Terminen
WARNUNGEN = []

md = MarkdownIt("commonmark", {"breaks": True, "html": False}).enable("table")
esc = lambda s: html.escape(str(s if s is not None else ""), quote=True)
enc = lambda a: urllib.parse.quote(str(a or ""), safe="/%#?=&")      # Adresse für href/canonical (Umlaute -> %C3%BC)


def warn(msg):
    WARNUNGEN.append(msg)
    print(f"::warning::{msg}" if os.environ.get("GITHUB_ACTIONS") else f"WARNUNG: {msg}")


# ------------------------------------------------------------------ Inhalte laden
def lade_md(pfad: Path):
    s = pfad.read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", s, re.S)
    if not m:
        warn(f"{pfad.name}: kein Kopfbereich (---) gefunden")
        return {}, s
    meta = yaml.safe_load(m.group(1)) or {}
    return meta, m.group(2)


def parse_datum(v):
    if v in (None, ""):
        return None
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    try:
        return dt.date.fromisoformat(str(v).strip()[:10])
    except ValueError:
        return None


def norm_zeit(v):
    """'17.00', '17:00', '17' -> '17:00'; sonst ''."""
    if v in (None, ""):
        return ""
    m = re.match(r"^\s*(\d{1,2})(?:[:.](\d{2}))?\s*(?:Uhr)?\s*$", str(v), re.I)
    return f"{int(m.group(1)):02d}:{m.group(2) or '00'}" if m else ""


def slug_aus_pfad(p):
    return Path(str(p)).stem if p else ""


def heute_berlin():
    try:
        from zoneinfo import ZoneInfo
        return dt.datetime.now(ZoneInfo("Europe/Berlin")).date()
    except Exception:
        return (dt.datetime.utcnow() + dt.timedelta(hours=1)).date()


# ------------------------------------------------------------------ Bilder
class Bilder:
    def __init__(self, quelle: Path, ziel: Path):
        self.info = {}
        (ziel / "bilder" / "t").mkdir(parents=True, exist_ok=True)
        if not quelle.exists():
            return
        for f in sorted(quelle.iterdir()):
            if f.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp", ".gif"):
                continue
            try:
                self.verarbeite(f, ziel)
            except Exception as e:
                warn(f"Bild {f.name} konnte nicht verarbeitet werden: {e}")
                shutil.copy(f, ziel / "bilder" / f.name)

    def verarbeite(self, f: Path, ziel: Path):
        out = ziel / "bilder" / f.name
        if Image is None or f.suffix.lower() == ".gif":
            shutil.copy(f, out)
            self.info["/bilder/" + f.name] = dict(w=0, h=0, t=None, tw=0, th=0)
            return
        with Image.open(f) as im0:
            im = ImageOps.exif_transpose(im0)
            w, h = im.size
            if w > MAX_BREITE or h > MAX_BREITE or im0.getexif().get(274, 1) != 1:
                r = min(1.0, MAX_BREITE / max(w, h))
                big = im.resize((round(w * r), round(h * r)), Image.LANCZOS) if r < 1 else im
                if f.suffix.lower() in (".jpg", ".jpeg"):
                    big.convert("RGB").save(out, quality=86, optimize=True)
                else:
                    big.save(out)
                w, h = big.size
            else:
                shutil.copy(f, out)
            tr = min(1.0, THUMB_BREITE / w)
            th = im.resize((max(1, round(w * tr)), max(1, round(h * tr))), Image.LANCZOS)
            th = th.convert("RGBA" if th.mode in ("RGBA", "LA", "P") else "RGB")
            tpath = ziel / "bilder" / "t" / (f.stem + ".webp")
            th.save(tpath, "WEBP", quality=78)
        self.info["/bilder/" + f.name] = dict(w=w, h=h, t="/bilder/t/" + f.stem + ".webp", tw=th.size[0], th=th.size[1])

    def get(self, src):
        src = src or ""
        i = self.info.get(src)
        if i is None and src:
            warn(f"Bild nicht gefunden: {src}")
            i = dict(w=0, h=0, t=None, tw=0, th=0)
        return i or dict(w=0, h=0, t=None, tw=0, th=0)


# ------------------------------------------------------------------ Hilfsfunktionen für HTML
def md_html(text):
    out = md.render(str(text or ""))
    # externe Links: ohne Referrer/Opener öffnen
    out = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" rel="noopener noreferrer"', out)
    return out


def datum_lang(d, zeit=""):
    s = f"{WOCHENTAGE[d.weekday()]}, {d.day}. {MONATE[d.month - 1]} {d.year}"
    return s + (f", {zeit} Uhr" if zeit else "")


class Site:
    def __init__(self, args):
        self.args = args
        bp = (args.basis_pfad or "").strip("/")
        self.prefix = "/" + bp if bp else ""      # z. B. "/raho"; leer = Seite liegt im Hauptverzeichnis
        self.vorschau = bool(args.vorschau)      # Vorschau: Google aussperren, keine Adressen der echten Domain
        self.heute = dt.date.fromisoformat(args.heute) if args.heute else heute_berlin()
        self.out = Path(args.out).resolve()
        if self.out.exists():
            shutil.rmtree(self.out)
        self.out.mkdir(parents=True)
        self.settings = yaml.safe_load((ROOT / "content/einstellungen/kontakt.yml").read_text(encoding="utf-8")) or {}
        self.base = (self.settings.get("website_adresse") or "").rstrip("/")
        self.bilder = Bilder(ROOT / "public/bilder", self.out)
        self.seiten, self.termine = {}, []
        self.lade()

    # -------- laden
    def lade(self):
        for f in sorted((ROOT / "content/seiten").glob("*.md")):
            try:
                meta, body = lade_md(f)
            except Exception as e:
                warn(f"Seite {f.name} konnte nicht gelesen werden und wird übersprungen: {e}")
                continue
            slug = f.stem
            adr = meta.get("adresse") or ("/" if slug == "home" else f"/{slug}/")
            adr = "/" + adr.strip("/") + ("/" if adr.strip("/") else "")
            meta.update(slug=slug, adresse=adr, pfad=f"content/seiten/{f.name}", body=body.strip())
            meta.setdefault("titel", slug)
            self.seiten[slug] = meta
        for f in sorted((ROOT / "content/termine").glob("*.md")):
            try:
                meta, body = lade_md(f)
            except Exception as e:
                warn(f"Termin {f.name} konnte nicht gelesen werden und wird übersprungen: {e}")
                continue
            d = parse_datum(meta.get("datum"))
            if not d:
                warn(f"Termin {f.name}: Datum fehlt oder ist ungültig – wird übersprungen")
                continue
            meta.update(slug=f.stem, d=d, zeit=norm_zeit(meta.get("uhrzeit")), pfad=f"content/termine/{f.name}")
            if body.strip() and not meta.get("beschreibung"):
                meta["beschreibung"] = body.strip()
            self.termine.append(meta)
        self.termine.sort(key=lambda t: (t["d"], t["zeit"]))

    # -------- Navigation
    def navigation(self, aktuell):
        items = [s for s in self.seiten.values() if s.get("menue", "haupt") == "haupt"]
        items.sort(key=lambda s: (s.get("reihenfolge", 999), s["titel"]))
        teile, gruppen = [], {}
        for s in items:
            g = (s.get("menue_gruppe") or "").strip()
            if g:
                if g not in gruppen:
                    gruppen[g] = []
                    teile.append(("gruppe", g))
                gruppen[g].append(s)
            else:
                teile.append(("seite", s))
        h = []
        for typ, x in teile:
            if typ == "seite":
                cur = ' aria-current="page"' if x["slug"] == aktuell else ""
                h.append(f'<li><a href="{esc(enc(x["adresse"]))}"{cur}>{esc(x["titel"])}</a></li>')
            else:
                akt = any(s["slug"] == aktuell for s in gruppen[x])
                sub = "".join(
                    f'<li><a href="{esc(enc(s["adresse"]))}"{" aria-current=page" if s["slug"] == aktuell else ""}>{esc(s["titel"])}</a></li>'
                    for s in gruppen[x])
                h.append(f'<li class="gruppe{" aktiv" if akt else ""}"><details><summary>{esc(x)}</summary><ul>{sub}</ul></details></li>')
        return "\n".join(h)

    # -------- Blöcke
    def bild_html(self, src, alt="", gruppe="", thumb=False, caption="", extra_cls=""):
        i = self.bilder.get(src)
        use = (i["t"] if (thumb and i["t"]) else src)
        w, h = (i["tw"], i["th"]) if (thumb and i["t"]) else (i["w"], i["h"])
        dim = f' width="{w}" height="{h}"' if w and h else ""
        img = f'<img src="{esc(use)}" alt="{esc(alt)}"{dim} loading="lazy" decoding="async">'
        grp = f' data-gruppe="{esc(gruppe)}"' if gruppe else ""
        cap = f' data-caption="{esc(caption)}"' if caption else ""
        return f'<a class="lb {extra_cls}" href="{esc(src)}"{grp}{cap}>{img}</a>'

    def block(self, b, seite, nr):
        try:
            return self._block(b, seite, nr)
        except Exception as e:           # ein fehlerhafter Block darf nie die ganze Website verhindern
            warn(f"Seite {seite.get('slug')}: Block {nr + 1} ({b.get('typ') if isinstance(b, dict) else '?'}) übersprungen: {e!r}")
            return ""

    def _block(self, b, seite, nr):
        t = b.get("typ")
        if t == "text":
            return f'<div class="prose">{md_html(b.get("text"))}</div>'
        if t == "ueberschrift":
            n = min(max(int(b.get("ebene") or 2), 1), 4)
            return f"<h{n}>{esc(b.get('text'))}</h{n}>"
        if t == "trenner":
            return "<hr>"
        if t == "bild":
            alt = b.get("alt") or b.get("unterschrift") or ""
            im = self.bild_html(b.get("bild"), alt, caption=b.get("unterschrift") or "")
            if b.get("link"):
                i = self.bilder.get(b["bild"])
                im = (f'<a href="{esc(b["link"])}"><img src="{esc(b["bild"])}" alt="{esc(alt)}" '
                      f'width="{i["w"]}" height="{i["h"]}" loading="lazy"></a>')
            cap = f"<figcaption>{esc(b['unterschrift'])}</figcaption>" if b.get("unterschrift") else ""
            return f'<figure class="einzelbild">{im}{cap}</figure>'
        if t == "bild_text":
            pos = "rechts" if b.get("position") == "rechts" else "links"
            im = self.bild_html(b.get("bild"), b.get("alt") or "")
            return f'<div class="bildtext {pos}"><div class="bt-bild">{im}</div><div class="bt-text prose">{md_html(b.get("text"))}</div></div>'
        if t == "galerie":
            gid = f"g{nr}"
            zellen = "".join(self.bild_html(x.get("bild"), x.get("alt") or "", gid, thumb=True) for x in (b.get("bilder") or []) if x.get("bild"))
            return f'<div class="galerie">{zellen}</div>'
        if t == "download":
            return (f'<p class="download"><a class="knopf" href="{esc(b.get("datei"))}" download>'
                    f'{esc(b.get("titel") or "Datei herunterladen")}</a></p>')
        if t == "termine_liste":
            return self.termine_block(b, seite, nr)
        if t == "kontaktformular":
            return self.kontakt_block()
        warn(f"Seite {seite['slug']}: unbekannter Blocktyp '{t}'")
        return ""

    def kontakt_block(self):
        s = self.settings
        mail, tel = s.get("email", ""), s.get("telefon", "")
        url = (s.get("formular_url") or "").strip()
        if url:
            return (f'<form class="formular" method="post" action="{esc(url)}">'
                    '<label>Name *<input name="name" required autocomplete="name"></label>'
                    '<label>E-Mail-Adresse *<input type="email" name="email" required autocomplete="email"></label>'
                    '<label>Nachricht *<textarea name="nachricht" rows="6" required></textarea></label>'
                    '<input type="text" name="_gotcha" tabindex="-1" autocomplete="off" class="honigtopf" aria-hidden="true">'
                    '<button class="knopf" type="submit">Senden</button>'
                    '<p class="klein">Pflichtfelder sind mit * markiert. Hinweise zum Datenschutz finden Sie in der '
                    '<a href="/datenschutz/">Datenschutzerklärung</a>.</p></form>')
        return ('<div class="kontaktbox"><p><strong>So erreichen Sie mich</strong></p>'
                f'<p><a class="knopf" href="mailto:{esc(mail)}">E-Mail schreiben</a></p>'
                f'<p>E-Mail: <a href="mailto:{esc(mail)}">{esc(mail)}</a><br>Telefon: <a href="tel:{esc(re.sub(r"[^0-9+]", "", tel))}">{esc(tel)}</a></p></div>')

    # -------- Termine
    def termin_vorschau(self, t):
        return t

    def sichtbare_termine(self, b):
        ens = slug_aus_pfad(b.get("ensemble"))
        lst = [t for t in self.termine if not ens or slug_aus_pfad(t.get("ensemble")) == ens]
        return lst

    def termine_block(self, b, seite, nr):
        modus = b.get("modus") or "aktuell"
        try:
            n = int(b.get("anzahl") or 0)
        except (TypeError, ValueError):
            n = 0
        alle = self.sichtbare_termine(b)
        kommend = [t for t in alle if t["d"] >= self.heute]
        vergangen = sorted([t for t in alle if t["d"] < self.heute], key=lambda t: (t["d"], t["zeit"]), reverse=True)
        kopf = f"<h2>{esc(b['ueberschrift'])}</h2>" if b.get("ueberschrift") else ""
        parts, ld = [kopf], []
        jahr = bool(b.get("nach_jahr"))
        if modus == "aktuell":
            liste = kommend[: n or 6]
            if liste:
                parts.append(self.termin_liste_html(liste, seite, False))
                ld = liste
            else:
                parts.append('<p class="leer">Zurzeit sind keine neuen Termine geplant.</p>')
                rueck = vergangen[: int(b.get("rueckblick") or 3)]
                if rueck:
                    parts.append("<h2>Zuletzt</h2>" + self.termin_liste_html(rueck, seite, False))
        elif modus == "kommend":
            liste = kommend[: n or None]
            parts.append(self.termin_liste_html(liste, seite, False) if liste else '<p class="leer">Zurzeit sind keine neuen Termine geplant.</p>')
            ld = liste
        elif modus == "vergangen":
            liste = vergangen[: n or None]
            parts.append(self.termin_liste_html(liste, seite, jahr) if liste else '<p class="leer">Keine Termine vorhanden.</p>')
        else:  # alle, neueste zuerst
            liste = sorted(alle, key=lambda t: (t["d"], t["zeit"]), reverse=True)[: n or None]
            parts.append(self.termin_liste_html(liste, seite, jahr) if liste else '<p class="leer">Keine Termine vorhanden.</p>')
            ld = [t for t in liste if t["d"] >= self.heute]
        if ld:
            parts.append('<script type="application/ld+json">' + json.dumps([self.jsonld(t) for t in ld], ensure_ascii=False) + "</script>")
        return "\n".join(p for p in parts if p)

    def termin_liste_html(self, liste, seite, nach_jahr):
        if not nach_jahr:
            return '<div class="termine">' + "".join(self.termin_html(t, seite) for t in liste) + "</div>"
        out, jahr = [], None
        for t in liste:
            if t["d"].year != jahr:
                if jahr is not None:
                    out.append("</div>")
                jahr = t["d"].year
                out.append(f'<h2 class="jahr" id="jahr-{jahr}">{jahr}</h2><div class="termine">')
            out.append(self.termin_html(t, seite))
        if out:
            out.append("</div>")
        return "".join(out)

    def termin_html(self, t, seite):
        d = t["d"]
        text = (t.get("datum_text") or "").strip()
        badge = (f'<span class="jahr">{esc(text)}</span>' if text else
                 f'<span class="tag">{d.day}</span><span class="monat">{MONATE_KURZ[d.month - 1]}</span><span class="jahr">{d.year}</span>')
        wann = esc(text) if text else esc(datum_lang(d, t["zeit"]))
        meta = [f'<li class="wann">{wann}</li>']
        ort = ", ".join(x.strip() for x in [t.get("ort") or "", t.get("adresse") or ""] if x and x.strip())
        if ort:
            meta.append(f'<li class="wo">{esc(ort)}</li>')
        ens = slug_aus_pfad(t.get("ensemble"))
        if ens and ens in self.seiten and ens != seite["slug"]:
            meta.append(f'<li class="wer"><a href="{esc(enc(self.seiten[ens]["adresse"]))}">{esc(self.seiten[ens]["titel"])}</a></li>')
        body = []
        if t.get("beschreibung"):
            body.append(f'<div class="prose">{md_html(t["beschreibung"])}</div>')
        zeilen = [z.strip() for z in str(t.get("mitwirkende") or "").splitlines() if z.strip()]
        if zeilen:
            body.append('<p class="mw-titel">Mitwirkende</p><ul class="mitwirkende">' + "".join(f"<li>{esc(z)}</li>" for z in zeilen) + "</ul>")
        bilder = t.get("bilder") or []
        if bilder:
            gid = "t-" + t["slug"]
            cells = []
            for x in bilder:
                if not x.get("bild"):
                    continue
                alt = x.get("alt") or x.get("unterschrift") or f"Bild zu: {t.get('titel', '')}"
                cap = x.get("unterschrift") or ""
                cells.append(f'<figure>{self.bild_html(x.get("bild"), alt, gid, thumb=True, caption=cap or t.get("titel", ""))}'
                             + (f"<figcaption>{esc(cap)}</figcaption>" if cap else "") + "</figure>")
            body.append('<div class="termin-bilder">' + "".join(cells) + "</div>")
        zukunft = " kommend" if d >= self.heute else ""
        return (f'<article class="termin{zukunft}" id="termin-{esc(t["slug"])}"><div class="datum" aria-hidden="true">{badge}</div>'
                f'<div class="inhalt"><h3>{esc(t.get("titel"))}</h3><ul class="meta">{"".join(meta)}</ul>{"".join(body)}</div></article>')

    def jsonld(self, t):
        d = t["d"].isoformat() + (f"T{t['zeit']}:00" if t["zeit"] else "")
        o = {"@context": "https://schema.org", "@type": "MusicEvent", "name": t.get("titel"), "startDate": d,
             "eventStatus": "https://schema.org/EventScheduled",
             "location": {"@type": "Place", "name": t.get("ort") or "", "address": t.get("adresse") or t.get("ort") or ""}}
        if t.get("beschreibung"):
            o["description"] = re.sub(r"\s+", " ", re.sub(r"[*_#>\[\]]|\(http[^)]*\)", "", str(t["beschreibung"]))).strip()[:300]
        zeilen = [z.strip() for z in str(t.get("mitwirkende") or "").splitlines() if z.strip()]
        if zeilen:
            o["performer"] = [{"@type": "Person", "name": z.split(",")[0].strip()} for z in zeilen]
        return o

    # -------- Seite rendern
    def seite_html(self, s):
        bl = list(s.get("bloecke") or [])
        if s.get("body"):
            bl.insert(0, {"typ": "text", "text": s["body"]})
        hero = ""
        if s.get("layout") == "start":
            h1 = next((b for b in bl if b.get("typ") == "ueberschrift"), None)
            tx = next((b for b in bl if b.get("typ") == "text"), None)
            im = next((b for b in bl if b.get("typ") == "bild" and b.get("bild")), None)
            if h1 and tx and im:
                bl = [b for b in bl if b is not h1 and b is not tx and b is not im]
                i = self.bilder.get(im["bild"])
                hero = (f'<div class="hero-wrap"><section class="hero"><div class="hero-text"><p class="kicker">{esc(self.settings.get("untertitel", ""))}</p>'
                        f'<h1>{esc(h1["text"])}</h1><div class="prose">{md_html(tx["text"])}</div>'
                        f'<p class="hero-knoepfe"><a class="knopf" href="{esc(enc(self.seiten.get("ueber-mich", {}).get("adresse", "/")))}">Über mich</a> '
                        f'<a class="knopf zweit" href="{esc(enc(self.seiten.get("aktuelles", {}).get("adresse", "/")))}">Aktuelle Termine</a></p></div>'
                        f'<div class="hero-bild"><img src="{esc(im["bild"])}" alt="{esc(im.get("alt") or "Barbara Ravenstein-Holländer mit Viola")}" '
                        f'width="{i["w"]}" height="{i["h"]}" fetchpriority="high"></div></section></div>')
        inhalt = []
        for n, b in enumerate(bl):
            h = self.block(b, s, n)
            if b.get("typ") == "ueberschrift" and b.get("ebene") in (1, "1") and hero:
                continue
            inhalt.append(h)
        return hero, "\n".join(inhalt)

    def seite_og_bild(self, s):
        for b in (s.get("bloecke") or []):
            if isinstance(b, dict) and b.get("typ") in ("bild", "bild_text") and b.get("bild"):
                return b["bild"]
        h = self.seiten.get("home", {})
        for b in (h.get("bloecke") or []):
            if b.get("typ") == "bild" and b.get("bild"):
                return b["bild"]
        return ""

    def seitenkopf(self, s):
        st = self.settings
        name = st.get("name", "")
        titel = s.get("seo_titel") or (name if s["slug"] == "home" else f'{s["titel"]} – {name}')
        besch = s.get("beschreibung") or st.get("standard_beschreibung") or ""
        kanon = self.base + enc(s["adresse"]) if self.base else enc(s["adresse"])
        og = self.seite_og_bild(s)
        ogtag = f'<meta property="og:image" content="{esc(self.base + og)}">' if (og and self.base and not self.vorschau) else ""
        robots = '<meta name="robots" content="noindex">' if (s.get("versteckt") or self.vorschau) else ""
        # In der Vorschau gibt es keine "echte" Adresse: kein canonical, kein og:url (sonst würde die Vorschau auf die Live-Seite verweisen)
        kanon_tags = "" if self.vorschau else f'<link rel="canonical" href="{esc(kanon)}"><meta property="og:url" content="{esc(kanon)}">'
        return (f'<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                f'<title>{esc(titel)}</title><meta name="description" content="{esc(besch)}">{robots}'
                f'{kanon_tags}<meta property="og:type" content="website"><meta property="og:locale" content="de_DE">'
                f'<meta property="og:title" content="{esc(titel)}"><meta property="og:description" content="{esc(besch)}">{ogtag}'
                '<meta name="theme-color" content="#1b1a1a">'
                '<link rel="icon" href="/static/favicon.svg" type="image/svg+xml"><link rel="icon" href="/static/favicon-32.png" sizes="32x32" type="image/png">'
                '<link rel="apple-touch-icon" href="/static/apple-touch-icon.png"><link rel="stylesheet" href="/static/style.css"></head>')

    def seitenrahmen(self, s, main, hero=""):
        st = self.settings
        fuss = sorted([x for x in self.seiten.values() if x.get("menue") == "fuss"], key=lambda x: (x.get("reihenfolge", 999), x["titel"]))
        fusslinks = "".join(f'<a href="{esc(enc(x["adresse"]))}">{esc(x["titel"])}</a>' for x in fuss)
        tel, mail = st.get("telefon", ""), st.get("email", "")
        return (self.seitenkopf(s) + '<body><a class="skip" href="#inhalt">Zum Inhalt springen</a>'
                '<header class="kopf"><div class="kopf-innen">'
                f'<a class="marke" href="/"><img class="marke-logo" src="/static/logo.svg" alt="" width="94" height="50">'
                f'<span class="marke-text"><span class="marke-name">{esc(st.get("name", ""))}</span>'
                f'<span class="marke-sub">{esc(st.get("untertitel", ""))}</span></span></a>'
                '<button class="menue-knopf" type="button" aria-expanded="false" aria-controls="hauptmenue">Menü</button>'
                f'<nav id="hauptmenue" aria-label="Hauptmenü"><ul>{self.navigation(s["slug"])}</ul></nav></div></header>'
                f'{hero}<main id="inhalt" class="seite">{main}</main>'
                '<footer class="fuss"><div class="fuss-innen">'
                '<p class="fuss-logo"><img src="/static/logo-hell.svg" alt="Logo B R H" width="141" height="75" loading="lazy"></p>'
                f'<p><strong>{esc(st.get("name", ""))}</strong><br>{esc(st.get("anschrift", ""))}</p>'
                f'<p>Telefon: <a href="tel:{esc(re.sub(r"[^0-9+]", "", tel))}">{esc(tel)}</a><br>E-Mail: <a href="mailto:{esc(mail)}">{esc(mail)}</a></p>'
                f'<p class="fuss-links">{fusslinks}</p><p class="klein">© {self.heute.year} {esc(st.get("name", ""))}</p>'
                '</div></footer><script src="/static/site.js" defer></script></body></html>')

    # -------- schreiben
    def pfadfix(self, html_text):
        """Läuft die Seite nicht im Hauptverzeichnis (GitHub Pages: /raho/), bekommen alle internen Adressen den Präfix."""
        if not self.prefix:
            return html_text
        p = self.prefix
        html_text = re.sub(r'(\s(?:href|src|action)=")/(?!/)', lambda m: m.group(1) + p + "/", html_text)
        return re.sub(r'(content="\d+;\s*url=)/(?!/)', lambda m: m.group(1) + p + "/", html_text)

    def schreibe(self, adresse, inhalt):
        pfad = urllib.parse.unquote(adresse).strip("/")
        ziel = self.out / pfad / "index.html" if pfad else self.out / "index.html"
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(self.pfadfix(inhalt), encoding="utf-8")

    def bauen(self):
        for s in self.seiten.values():
            hero, main = self.seite_html(s)
            self.schreibe(s["adresse"], self.seitenrahmen(s, main, hero))
        # Weiterleitungen alter Adressen (statische Seiten können nur per Meta-Refresh weiterleiten)
        wl = ROOT / "site/weiterleitungen.yml"
        for r in (yaml.safe_load(wl.read_text(encoding="utf-8")) if wl.exists() else None) or []:
            von, nach = "/" + r["von"].strip("/") + "/", r["nach"]
            kanon = "" if self.vorschau else '<link rel="canonical" href="' + esc(self.base + enc(nach)) + '">'
            self.schreibe(von, f'<!doctype html><html lang="de"><head><meta charset="utf-8"><title>Weiterleitung</title>'
                               f'<meta name="robots" content="noindex">{kanon}'
                               f'<meta http-equiv="refresh" content="0; url={esc(enc(nach))}"></head><body>'
                               f'<p>Diese Seite gibt es nicht mehr. <a href="{esc(nach)}">Weiter</a></p></body></html>')
        # 404
        fake = dict(slug="404", titel="Seite nicht gefunden", adresse="/404.html", menue="keins")
        main = ('<h1>Seite nicht gefunden</h1><p>Diese Seite gibt es leider nicht (mehr). '
                '<a href="/">Zur Startseite</a> oder <a href="/aktuelles/">zu den aktuellen Terminen</a>.</p>')
        (self.out / "404.html").write_text(self.pfadfix(self.seitenrahmen(fake, main).replace('<meta name="description"', '<meta name="robots" content="noindex"><meta name="description"', 1)), encoding="utf-8")
        # statische Dateien
        shutil.copytree(ROOT / "site/static", self.out / "static")
        shutil.copy(ROOT / "site/static/favicon.svg", self.out / "favicon.svg")
        if (ROOT / "public/downloads").exists():
            shutil.copytree(ROOT / "public/downloads", self.out / "downloads", dirs_exist_ok=True)
        # robots + sitemap (in der Vorschau: alles für Suchmaschinen gesperrt, keine Sitemap)
        urls = [s for s in self.seiten.values() if not s.get("versteckt")]
        loc = lambda a: self.base + urllib.parse.quote(a, safe="/")
        if self.vorschau:
            (self.out / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
        else:
            (self.out / "sitemap.xml").write_text(
                '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + "".join(f"  <url><loc>{esc(loc(s['adresse']))}</loc></url>\n" for s in urls) + "</urlset>\n", encoding="utf-8")
            (self.out / "robots.txt").write_text("User-agent: *\nAllow: /\n" + (f"Sitemap: {self.base}/sitemap.xml\n" if self.base else ""), encoding="utf-8")
        if self.args.ionos:          # Apache-Webspace bei IONOS: eigene Fehlerseite statt der Standardseite des Anbieters
            (self.out / ".htaccess").write_text("ErrorDocument 404 /404.html\n", encoding="utf-8")
        (self.out / ".nojekyll").write_text("", encoding="utf-8")
        print(f"Fertig: {len(self.seiten)} Seiten, {len(self.termine)} Termine, {len(self.bilder.info)} Bilder -> {self.out} (Stichtag {self.heute}{', Vorschau' if self.vorschau else ''}{', Präfix ' + self.prefix if self.prefix else ''})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "dist"))
    ap.add_argument("--heute", help="Stichtag JJJJ-MM-TT (nur zum Testen)")
    ap.add_argument("--strikt", action="store_true", help="bei Warnungen mit Fehler beenden")
    ap.add_argument("--basis-pfad", default="", help='Unterordner, unter dem die Seite läuft, z. B. "/raho" (GitHub Pages ohne eigene Domain)')
    ap.add_argument("--vorschau", action="store_true", help="Vorschau-Bau: noindex, robots.txt sperrt alles, keine Adressen der echten Domain")
    ap.add_argument("--ionos", action="store_true", help="legt zusätzlich eine .htaccess (Fehlerseite) für einen Apache-Webspace an")
    a = ap.parse_args()
    Site(a).bauen()
    if WARNUNGEN and a.strikt:
        sys.exit(1)


if __name__ == "__main__":
    main()
