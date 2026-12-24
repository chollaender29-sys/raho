# Website Barbara Ravenstein-Holländer

Statische Website (HTML, CSS, etwas JavaScript), gebaut mit einem kleinen Python-Skript. Gepflegt wird sie über **Pages CMS** (Formulare im Browser, ohne Programmierkenntnisse). Gestaltet nach dem Logo „B R H“ (Schwarz, Rot, Weiß). Zurzeit als **Vorschau** auf GitHub Pages (für Google gesperrt); die Ablösung der alten Seite bei IONOS steht in `SETUP-Christian.md`.

**Schnellstart:** `Website-lokal-starten.bat` doppelklicken, die Seite öffnet sich im Browser.

| Ordner / Datei | Inhalt |
|---|---|
| `content/seiten/` | die Seiten, jede als Folge von Blöcken (Text, Bild, Galerie, Terminliste ...) |
| `content/termine/` | **alle Konzerttermine**, ein Eintrag je Termin. „Aktuelles“ und „Vergangene Konzerte“ werden daraus automatisch erzeugt |
| `content/einstellungen/kontakt.yml` | Name, Telefon, E-Mail, Anschrift |
| `public/bilder/` | alle Bilder (große Fotos werden beim Bauen automatisch verkleinert, Vorschaubilder werden erzeugt) |
| `public/downloads/` | PDF-Dateien (z. B. Noten) |
| `site/build.py` | der Generator |
| `site/static/` | Stylesheet (`style.css`), Logo und Symbole (`logo.svg`, `logo-hell.svg`, `favicon.svg`, …), Hintergrundspiralen, das kleine Skript für Menü und Bildvergrößerung |
| `design/` | das Original-Logo (`logo-original.jpg`) |
| `Website-lokal-starten.bat` | **Doppelklick: baut die Seite und zeigt sie lokal im Browser** (nutzt `tools/lokal_starten.py`) |
| `.pages.yml` | beschreibt Pages CMS, was bearbeitet werden kann |
| `.github/workflows/deploy.yml` | baut und veröffentlicht die Seite (Vorschau auf GitHub Pages) bei jeder Änderung und einmal täglich; erzeugt außerdem das Paket `website-fuer-ionos` |
| `.github/workflows/ionos-upload.yml` | optional: lädt die Seite automatisch auf einen IONOS-Webspace (ungetestet, standardmäßig aus) |
| `tools/` | lokaler Start, Logo-Erzeugung, Migration, Vollständigkeitsprüfung, Linkprüfung |
| `archiv/` | Inventare der alten Seite (ohne Bilder) für die Vollständigkeitsprüfung |
| `ANLEITUNG-Barbara.md` | Bedienung für Barbara |
| `SETUP-Christian.md` | Einrichtung, Umzug, offene Punkte |

## Lokal bauen und ansehen
Am einfachsten per Doppelklick auf `Website-lokal-starten.bat`. Von Hand:
```
pip install -r requirements.txt
python tools/lokal_starten.py              # baut nach dist/ und öffnet http://localhost:8000
python tools/lokal_starten.py --heute 2026-12-01   # Stichtag simulieren (z. B. um "Aktuelles" mit kommenden Terminen zu sehen)
python site/build.py                       # nur bauen (Ausgabe: dist/)
python site/build.py --basis-pfad /raho --vorschau   # so baut GitHub die Vorschau (Unterordner /raho/, noindex)
python site/build.py --out ionos-paket --ionos       # Paket für einen IONOS-Webspace (mit .htaccess)
```

## Prüfen
```
python tools/pruefen.py archiv      # steckt jeder Text und jedes Bild der alten Seite in der neuen?
python tools/linkcheck.py dist      # existieren alle internen Links und Bilder?
python tools/linkcheck.py dist /raho   # dasselbe für einen Bau mit --basis-pfad /raho
```

## So funktioniert „Aktuelles“
Alle Termine liegen in `content/termine/`. Beim Bauen wird mit dem heutigen Datum (Europe/Berlin) entschieden:
- **Aktuelles:** kommende Termine, aufsteigend. Gibt es keine, steht dort „Zurzeit sind keine neuen Termine geplant“ und darunter die zuletzt stattgefundenen Termine.
- **Vergangene Konzerte und Termine:** alle vergangenen Termine, neueste zuerst, nach Jahren gruppiert.
- **Ensemble-Seiten** zeigen die Termine ihres Ensembles.

Damit ein Termin ohne Zutun vom „Kommenden“ ins Archiv wandert, baut GitHub die Seite jede Nacht neu (bei einem IONOS-Webspace nur mit dem optionalen Upload-Workflow).
