# Einrichtung und Umzug (für Christian)

Stand 24.12.2026. Hier steht alles, was nötig ist, um die Seite (1) lokal anzusehen, (2) als **Vorschau auf GitHub Pages** zu veröffentlichen und (3) später die alte Seite **abzulösen** (Domain bei IONOS).

**Was getestet ist und was nicht**
- Lokal geprüft: Bau der Seite (normal, mit Unterordner `/raho/`, Vorschau-Modus), Vollständigkeitsprüfung (`tools/pruefen.py`), Linkprüfung (auch für `/raho/`), Menü, Aufklappmenü, Bildvergrößerung, Handyansicht, lokaler Start per Skript.
- **Nicht getestet** (läuft erst in der echten Umgebung): die GitHub-Workflows (`deploy.yml`, `ionos-upload.yml`), Pages CMS (`.pages.yml`), die Adresse `/über-mich/` (Umlaut) auf GitHub Pages, die Doppelklick-Datei `Website-lokal-starten.bat` auf Windows, jede Verbindung zu IONOS.

## 1. Die Seite lokal ansehen (Doppelklick)
**`Website-lokal-starten.bat`** im Projektordner doppelklicken. Die Datei sucht ein passendes Python (zuerst `.venv`, dann die frühere Conda-Umgebung `website_py313`, dann `py`/`python`), legt sonst einmalig eine eigene Umgebung `.venv` an und installiert die Pakete aus `requirements.txt`. Dann wird die Seite neu gebaut (je nach Rechner 10 bis 30 Sekunden) und der Browser öffnet `http://localhost:8000/`. Zum Beenden das schwarze Fenster schließen. Nach Änderungen an Texten oder Bildern die Datei einfach erneut doppelklicken.
- Windows fragt beim ersten Start evtl. nach („Unbekannter Herausgeber“): „Trotzdem ausführen“.
- Die frühere `run_website.ps1` ist ersetzt und entfernt (sie nutzte `activate`, das nur in einer Conda-Eingabeaufforderung funktioniert, und baute die Seite nicht neu).
- Stichtag testen (z. B. kommende Termine sehen): `python tools/lokal_starten.py --heute 2026-12-01`.

## 2. Vorschau auf GitHub Pages
Das Repository ist bereits mit GitHub verbunden (`origin` = `git@github.com:chollaender29-sys/raho.git`). Bisher gibt es dort nur einen ersten Commit mit einer `Readme.txt`; **die Website selbst ist noch nicht committet**.

1. In einer Eingabeaufforderung/Git Bash im Projektordner:
   ```
   git add -A
   git status                      # prüfen: dist/ und .venv/ dürfen nicht auftauchen (stehen in .gitignore)
   git commit -m "Website: Logo-Design, GitHub-Pages-Vorschau, lokaler Start"
   git push -u origin main
   ```
   Der Push ist ca. 90 MB groß (hauptsächlich Bilder, die größte Datei hat 4,7 MB). Funktioniert `git@github.com` (SSH) nicht, auf HTTPS umstellen: `git remote set-url origin https://github.com/chollaender29-sys/raho.git`.
2. **Repository öffentlich?** Im Free-Plan funktioniert GitHub Pages nur mit öffentlichem Repository ([GitHub Docs](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)). Inhalt = öffentliche Website. **Nie Passwörter oder private Dateien ins Repository legen.**
3. **Settings → Pages → Build and deployment → Source: GitHub Actions.** Erst danach kann der Workflow veröffentlichen. Lief der erste Lauf schon vorher und ist rot, unter **Actions** den Lauf „Website veröffentlichen“ mit **Re-run** wiederholen.
4. Nach 2 bis 5 Minuten ist die Vorschau erreichbar unter **https://chollaender29-sys.github.io/raho/**.
5. Barbara als Mitwirkende einladen (**Settings → Collaborators**, Schreibrechte). Sie braucht ein eigenes kostenloses GitHub-Konto.

**Wie sich die Vorschau verhält**
- Die Seite läuft unter dem Unterordner `/raho/`. Der Bau fügt dafür bei allen internen Adressen automatisch `/raho/` ein (`--basis-pfad`, kommt aus `steps.pages.outputs.base_path`).
- Sie ist für Google gesperrt: auf jeder Seite `noindex`, `robots.txt` mit `Disallow: /`, keine Sitemap, kein `canonical`. Die **alte Seite bleibt unverändert online** und bleibt bei Google die einzige.
- Die Vorschau wird bei jedem Speichern im CMS und nachts neu gebaut. Termine, die in der Vorschau angelegt werden, gehören zum Repository und stehen später auch auf der echten Seite, **Testeinträge vor dem Livegang löschen**.
- Pro Lauf entsteht außerdem der Download **`website-fuer-ionos`** (Actions → Lauf öffnen → Artifacts): die fertige Seite im Hauptverzeichnis-Format für einen IONOS-Webspace (siehe Abschnitt 5, Variante B).

## 3. Pages CMS verbinden
1. [app.pagescms.org](https://app.pagescms.org) öffnen, mit GitHub anmelden, das Repository `raho` auswählen. Die Konfiguration liegt in `.pages.yml`.
2. Erster Test: einen Termin „TEST“ anlegen und speichern. Es sollte ein Commit entstehen und die Vorschau sich nach 1 bis 3 Minuten neu bauen.
3. **Wenn die Oberfläche Warnungen zur Konfiguration zeigt**, bitte die Meldungen aufheben, `.pages.yml` wird dann angepasst. Unbekannte Schlüssel erzeugen laut Dokumentation Warnungen, falsche Typen verhindern das Speichern.
4. Die Anleitung `ANLEITUNG-Barbara.md` mit Bildschirmfotos ergänzen.

## 4. Gestaltung (Logo)
Das Design folgt dem Logo „B R H“ (`design/logo-original.jpg`):
- **Farben** aus dem Logo gemessen: Schwarz `#1b1a1a`, Rot `#d2222d`, Weiß. Rot auf Weiß hat ein Kontrastverhältnis von ca. 5,2:1 (ausreichend für Text).
- **Formelemente:** kräftige senkrechte Balken (wie die Stämme von B und R) vor Überschriften, zwei feine rote Linien als Trenner (wie der Querstrich im H), der **rote Pfeil** des Logos als Aufzählungs- und Überschriftenzeichen, Spiralen (wie die Schnecken des B) als dezentes Hintergrundmotiv in Startseite und Fußzeile, eckige Flächen mit hartem Schatten statt runder Ecken, oben ein Streifen Schwarz/Rot.
- **Logo-Einsatz:** Kopfzeile (links, neben dem Namen), Fußzeile (helle Fassung auf Schwarz), Browser-Symbol (`favicon.svg`, nur das „B“), Handy-Symbol.
- Die Logo-Dateien sind **Vektorgrafiken**, aus dem Original nachgezeichnet (`python tools/logo_erzeugen.py`, braucht einmalig `pip install numpy scikit-image cairosvg`). Das Original ist eine JPG-Datei mit weißem Hintergrund; für Druck oder große Formate sollte ein sauberes Original (SVG/PDF) vorliegen. Die Nachzeichnung ist nicht mit dem Original vektorgleich, die Spirale im Hintergrund ist eine eigene, ans Logo angelehnte Form.
- Schriften: bewusst keine Webfonts (Datenschutz). Überschriften nutzen eine geometrische Systemschrift (Avenir Next / Century Gothic / Futura, sonst Segoe UI), die dem Logo am nächsten kommt; das Aussehen kann je nach Gerät leicht abweichen.
- Alles Visuelle steht in `site/static/style.css`; die Logo-Einbindung in `site/build.py` (Kopf, Fuß, Symbole).

## 5. Die alte Seite ablösen
**Wichtig vorab:** Die E-Mail-Adresse `raho@ravenstein-hollaender.de` darf dabei nicht kaputtgehen. **MX-Einträge im DNS nicht anfassen**, und den alten Vertrag erst kündigen, wenn alles läuft und die E-Mail gesichert ist (sie hängt womöglich am selben IONOS-Paket). Vorher ein Backup des alten Auftritts behalten (liegt als Archiv in `archiv/`).

Zuerst klären: **Was ist die alte Seite bei IONOS?** Laut IONOS gibt es bei **MyWebsite-Verträgen keinen FTP-Zugang**, und reine Domain- oder E-Mail-Verträge enthalten keinen Webspace ([IONOS Hilfe](https://www.ionos.com/help/hosting/setting-up-and-managing-ftp-access/transferring-files-securely-with-ftps-and-sftp/)). Eigene Dateien kann man also nur auf einen **Webhosting-Tarif** hochladen.

**Variante A: Hosting bleibt GitHub Pages, IONOS liefert nur die Domain (empfohlen)**
Das ist der Weg, für den die Pipeline gebaut ist: Speichern im CMS → Seite ist nach 1 bis 3 Minuten online, und nachts baut GitHub neu, damit „Aktuelles“ ohne Zutun weiterwandert. Keine Zusatzkosten für Hosting, und die Datenschutzerklärung stimmt schon (Hosting bei GitHub Pages).
1. **Test unter Unterdomain** (optional, aber sinnvoll): Pages → Custom domain `neu.ravenstein-hollaender.de`; bei IONOS einen `CNAME`-Eintrag `neu` → `chollaender29-sys.github.io` anlegen.
2. Domain vorher bei GitHub bestätigen („Verify domain“) und die Domain **erst bei GitHub eintragen, dann im DNS** ([GitHub Docs](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)).
3. Custom domain `www.ravenstein-hollaender.de`. DNS bei IONOS (Domains & SSL → DNS): `www` per `CNAME` → `chollaender29-sys.github.io`; für die Adresse ohne `www` vier `A`-Einträge `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`. Der bestehende `A`-Eintrag der Hauptadresse muss vorher geändert/entfernt werden, es darf nur einer aktiv sein. Voraussetzung: Die Domain nutzt die IONOS-Nameserver. Änderungen dauern bis zu 24 Stunden.
4. **Enforce HTTPS** einschalten (sobald verfügbar).
5. **Vorschau-Sperre aufheben:** Repository → Settings → Secrets and variables → Actions → **Variables** → neue Variable `LIVE` = `true`, dann Actions → „Website veröffentlichen“ → Run workflow. Ab jetzt baut der Workflow **ohne** `noindex`, mit `canonical`, `sitemap.xml` und `robots.txt: Allow`, und ohne `/raho/`-Präfix (weil mit eigener Domain `base_path` leer ist).
6. Alten Auftritt noch 4 bis 8 Wochen weiterlaufen lassen, in der Google Search Console die neue `sitemap.xml` einreichen.

**Variante B: Seite liegt auf einem IONOS-Webspace**
Nur mit Webhosting-Tarif mit SFTP/SSH. Die Seite ersetzt dann den alten Auftritt (vorher sichern!).
1. **Manuell:** Actions → letzten Lauf öffnen → Artifact `website-fuer-ionos` herunterladen, entpacken und den Inhalt (nicht den Ordner) per SFTP (z. B. FileZilla) in das Hauptverzeichnis der Domain hochladen. Enthalten ist eine `.htaccess` (nur Fehlerseite). HTTPS und `www`-Weiterleitung im IONOS-Kundenbereich einstellen.
2. **Automatisch (optional, ungetestet):** `.github/workflows/ionos-upload.yml` lädt per SFTP hoch. Einrichtung: Settings → Secrets and variables → Actions → **Secrets** `IONOS_HOST`, `IONOS_USER`, `IONOS_PASSWORT` (SFTP-Zugangsdaten laut IONOS-Kundenbereich); **Variable** `IONOS_ZIELORDNER` (Zielordner, leer = `/`). **Erst als Trockenlauf starten** (Actions → „Auf IONOS hochladen“ → Run workflow, Haken lassen) und das Protokoll lesen. Erst danach die Variable `IONOS_AKTIV` = `true` setzen, damit es bei Änderungen und nachts läuft. Gelöscht wird nichts auf dem Webspace.
3. **Datenschutzerklärung anpassen:** Abschnitt 3 „Hosting und Server-Protokolldaten“ nennt GitHub Pages und passt dann nicht mehr. Entwurf (bitte prüfen, ggf. mit Generator abgleichen): „Diese Website wird bei IONOS (Anbieter und Anschrift laut IONOS-Impressum) gehostet. Beim Aufruf verarbeitet der Hoster technisch notwendige Verbindungsdaten (IP-Adresse, Datum und Uhrzeit, aufgerufene Seite, Browser, Betriebssystem) in Server-Protokolldateien. Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO.“ Außerdem mit IONOS einen Vertrag zur Auftragsverarbeitung prüfen. Die Datei ist `content/seiten/datenschutz.md`.
4. Die Seite baut sich nur bei einem Lauf neu: ohne Automatik (Punkt 2) bleiben Termine, die in der Vergangenheit liegen, bis zum nächsten manuellen Upload unter „Aktuelles“.

**Variante C: IONOS Deploy Now** (GitHub-Anbindung von IONOS): wäre technisch möglich, ist aber **nicht vorbereitet**. Das kostenlose Starter-Projekt hat 50 MB pro Deployment, die Seite ist ca. 89 MB; nötig wäre ein kostenpflichtiges Static-Projekt (1 GB) und ein eigener Workflow ([IONOS](https://www.ionos.de/hosting/deploy-now)).

## 6. Test-Checkliste (Vorschau, danach noch einmal nach dem Livegang)
- [ ] `/`, `/über-mich/` (Umlaut!), `/aktuelles/`, `/vergangene-konzerte-und-termine/` laden
- [ ] Logo in Kopf- und Fußzeile, Browser-Symbol, Bilder, Menü (Handy und Rechner), Aufklappmenü „Ensembles“, Bild-Vergrößerung
- [ ] Neuen Test-Termin anlegen: erscheint er nach 1 bis 3 Minuten? Wandert ein vergangener Termin von „Aktuelles“ ins Archiv (nächtlicher Lauf oder Actions → Run workflow)?
- [ ] Vorschau: Quelltext einer Seite zeigt `noindex`; `…/raho/robots.txt` zeigt `Disallow: /`
- [ ] E-Mail an `raho@…` kommt weiter an (nach DNS-Umstellung)
- [ ] `/gästebuch/` und `/sitemap/` leiten weiter (technisch ein Meta-Refresh, kein echtes 301)
- [ ] Nach Livegang: `sitemap.xml`, `robots.txt` (Allow), 404-Seite, kein `noindex` mehr
- [ ] Google: nach einigen Wochen prüfen, ob alte Adressen weiter gefunden werden (die Adressen sind unverändert)
- Hinweis: GitHub deaktiviert zeitgesteuerte Workflows in Repositories, in denen 60 Tage nichts passiert. Dann einmal „Run workflow“ drücken.

## 7. Offene Punkte
**Noch zu tun**
1. **`FAMILY GROOVE.pdf`:** liegt bisher auf OneDrive (Link auf der Seite „Notendateien“). Datei herunterladen, in `public/downloads/` legen und dort einen Block „Datei zum Herunterladen“ verwenden. Ob es Noten zu „HAPPY CHRISTMAS“ als Datei gibt, ist offen.
2. **Bildbeschreibungen (Alt-Texte)** fehlen bei den meisten Bildern der Seiten. Für die Termine sind sie ergänzt.
3. **Datenschutzerklärung** ist ein Entwurf (`/datenschutz/`) und **keine Rechtsberatung**. Er geht von diesen Annahmen aus: Hosting bei GitHub Pages (bei Variante B ändern, siehe oben), keine Cookies, kein Tracking, Kontakt nur per E-Mail und Telefon. Ändert sich eine Annahme (anderer Hoster, Kontaktformular mit Fremdanbieter, eingebettete Videos), muss der Text angepasst werden. Empfehlung: einmal mit einem Generator (z. B. eRecht24, Datenschutz-Generator) vergleichen. Bitte klären: **Welcher E-Mail-Anbieter** steckt hinter `raho@…`? Der Text sagt nur „meinen E-Mail-Anbieter“.
4. **Kontaktformular:** Das alte Formular mit Captcha gibt es nicht mehr. Die Kontaktseite zeigt jetzt E-Mail-Link und Telefon, und der Satz „über das unten stehende Formular“ wurde zu „per E-Mail oder Telefon“. Ein echtes Formular wäre nur über einen Fremdanbieter möglich (Eintrag `formular_url` in den Einstellungen). Dann muss auch die Datenschutzerklärung erweitert werden.
5. **Rechte an Fotos und Zeitungsausschnitten** (RHEINISCHE POST, WAZ, Westfälische Nachrichten, DerWesten) klären. Die Ausschnitte liegen nur bis ca. 900 px Breite vor. Falls Barbara Scans hat, wären diese besser lesbar.
6. **Logo:** Rechte und ein sauberes Original (SVG/PDF) klären (siehe Abschnitt 4). Wer hat es gestaltet?

**Von Barbara kurz gegenlesen lassen:** Für diese Termine habe ich Titel, Datum oder Ort **von Plakaten oder Zeitungsausschnitten** abgelesen, weil sie im Text der alten Seite fehlten:

| Termin | Quelle |
|---|---|
| 10.12.2026 Weihnachtskonzert zum Mitsingen (AWO) | Plakat (Titel, Einladungstext) |
| 17.12.2023 Barocke Melodien im Kapitelsaal | Plakat (Titel) |
| 14.12.2023 Weihnachtskonzert im Oberhausener Adventskalender | Plakat (Titel, Text) |
| 23.04.2023 Matinee-Konzert des Iliria Streichquartetts | Plakat (Datum, Ort, Programm) |
| 02.04.2023 Haydn in der Christuskirche Herne | Plakat (Datum, Ort) |
| 02.04.2015 Haydn in Alstaden | Zeitungsbericht DerWesten vom 27.03.2015 |
| 07.11.2015 Soirée musicale Dinslaken | Plakat |
| 14.02.2016 Hof Jünger, 21.02.2016 Schmachtendorf | Plakate |
| 18.09.2016 Ruhrsommer | Text im Bild |

**Annahme:** Die Zeitungsausschnitte „Dramatik trifft Leichtigkeit“ und „Hinreißendes Konzerterlebnis“ sowie drei Fotos standen auf der alten Seite ohne Beschriftung unter dem Plakat zum Matinee-Konzert am 23.04.2023. Ich habe sie diesem Konzert zugeordnet. Bitte bestätigen.

## 8. Inhaltliche Änderungen gegenüber der alten Seite
Texte blieben wörtlich, außer:
- **Gästebuch** entfällt, `/gästebuch/` leitet auf `/kontakt/` weiter. Facebook-Teilen-Knöpfe, Besucherzähler und Captcha entfallen.
- **Impressum:** der Mail-Link zielte auf `raho@meocom-online.de`, jetzt `raho@ravenstein-hollaender.de` (laut Barbara richtig).
- **Link „Streicherkurse für erwachsene Anfänger“** ohne Ziel funktionierte schon auf der alten Seite nicht und ist nur noch Text.
- **Tippfehler:** „Amtshaus 14“ → „Amthaus 14“ (Burg Lüdinghausen).
- **Aktuelles:** der Block „17. Dezember 2023“ stand dreimal identisch und ist ein Eintrag. Die Termine stehen jetzt als Einträge unter „Termine“.
- **Meta-Beschreibungen:** Platzhaltertext des alten Baukastens („erzähle euch ... Geschichten aus meinem Leben“) durch den Standardsatz ersetzt.
- **Neu:** Seite „Datenschutz“, Aufklappmenü „Ensembles“, Terminlisten auf Ensemble-Seiten, strukturierte Daten (schema.org) für kommende Konzerte, Druckansicht, **Logo-Design** (Abschnitt 4).
- **Zu prüfen:** Der Eintrag „Neujahrskonzert 2015“ enthält die private E-Mail-Adresse einer Drittperson (`gafekue@web.de`) für Kartenbestellungen von 2015. Sie stand so auf der alten Seite. Empfehlung: entfernen. Die Zeile „ES GILT DIE 2G-REGEL“ beim Konzert vom 12.12.2021 ist inzwischen überholt, steht aber so im Archiv.

## 9. Vollständigkeitsprüfung
`python tools/pruefen.py archiv` baut die Seite mit einem Stichtag in der Zukunft und liest den sichtbaren Text im fertigen HTML. Es wird geprüft, ob **jedes Wort** (außer Füllwörtern) und **jedes Bild** der alten Seiten vorkommen. Bewusst ersetzt sind nur die Wörter „unten“, „stehende“ und „Formular“ (Kontaktseite). Die Prüfung vergleicht Wortmengen, nicht die Reihenfolge, und bezieht sich auf das Archiv vom 13.12.2026, nicht auf die Live-Seite. Kopf und Fuß (mit Logo) zählen dabei nicht mit.
