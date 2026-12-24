#!/usr/bin/env python3
"""Baut die Website neu und zeigt sie lokal im Browser an (nur auf diesem Rechner erreichbar).

Wird normalerweise über "Website-lokal-starten.bat" (Doppelklick) aufgerufen.
Direkt:  python tools/lokal_starten.py [--heute 2026-12-01] [--port 8000] [--kein-browser]
"""
import argparse
import functools
import http.server
import os
import shutil
import stat
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):      # nur Fehler (z. B. 404) anzeigen, sonst wird das Fenster unübersichtlich
        pass

    def log_error(self, fmt, *args):
        sys.stderr.write("  Fehler: " + (fmt % args) + "\n")

    def end_headers(self):                  # nie zwischenspeichern: nach einem Neustart soll man immer den neuen Stand sehen
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def _schreibschutz_aufheben(func, pfad, *_):
    """Fehlerbehandlung für rmtree: Schreibschutz entfernen und den Löschvorgang wiederholen."""
    for p in (os.path.dirname(pfad), pfad):      # Ordner selbst und den darüberliegenden Ordner beschreibbar machen
        try:
            os.chmod(p, stat.S_IWRITE | stat.S_IREAD | stat.S_IEXEC)
        except OSError:
            pass
    func(pfad)


def dist_loeschen():
    """Löscht den alten Ausgabeordner dist/ - auch wenn er schreibgeschützt ist (z. B. weil er aus einer ZIP-Datei stammt)."""
    if not DIST.exists():
        return True
    for versuch in range(3):
        try:
            if sys.version_info >= (3, 12):
                shutil.rmtree(DIST, onexc=_schreibschutz_aufheben)
            else:
                shutil.rmtree(DIST, onerror=_schreibschutz_aufheben)
            return True
        except OSError:
            if os.name == "nt":      # Windows: Schreibschutz-Attribut aller Dateien und Ordner entfernen, dann nochmal
                subprocess.run(["attrib", "-R", str(DIST / "*"), "/S", "/D"], capture_output=True)
                subprocess.run(["attrib", "-R", str(DIST), "/D"], capture_output=True)
    # Letzter Ausweg: Ordner umbenennen, damit der Bau trotzdem laufen kann
    try:
        DIST.rename(ROOT / f"dist_alt_{os.getpid()}")
        print("Hinweis: Der alte Ordner dist/ ließ sich nicht löschen und wurde in dist_alt_... umbenannt.")
        print("         Er kann später von Hand gelöscht werden (steht nicht im Repository).")
        return True
    except OSError:
        print("\nFEHLER: Der Ordner dist/ ließ sich weder löschen noch umbenennen.")
        print("Bitte prüfen: Ist der Ordner (oder eine Datei darin) im Explorer, in einem Browser oder in einem")
        print("anderen Programm geöffnet? Ist ein früheres Website-Fenster noch offen? Dann schließen und erneut")
        print("versuchen. Sonst den Ordner dist von Hand löschen (Rechtsklick -> Löschen).")
        return False


def main():
    try:                                    # Windows-Konsole: Umlaute sicher ausgeben, Meldungen sofort anzeigen
        sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--heute", help="Stichtag JJJJ-MM-TT simulieren (z. B. um kommende Termine zu sehen)")
    ap.add_argument("--kein-browser", action="store_true")
    a = ap.parse_args()

    print("Website wird gebaut ...")
    if not dist_loeschen():
        return 1
    cmd = [sys.executable, str(ROOT / "site" / "build.py"), "--out", str(DIST)]
    if a.heute:
        cmd += ["--heute", a.heute]
    if subprocess.run(cmd, cwd=ROOT).returncode != 0:
        print("\nDer Bau der Website ist fehlgeschlagen (siehe Meldung oben).")
        return 1

    handler = functools.partial(Handler, directory=str(DIST))
    server = None
    for port in range(a.port, a.port + 20):      # ist der Port belegt, den nächsten nehmen
        try:
            server = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
            break
        except OSError:
            continue
    if server is None:
        print(f"Kein freier Port zwischen {a.port} und {a.port + 19} gefunden.")
        return 1

    url = f"http://localhost:{server.server_address[1]}/"
    print("\n" + "=" * 62)
    print(f"  Die Website läuft jetzt auf Ihrem Rechner:  {url}")
    print("  Zum Beenden dieses Fenster schließen (oder Strg+C).")
    print("  Nach Änderungen an Texten/Bildern: Fenster schließen und die")
    print("  Datei erneut doppelklicken - die Seite wird dann neu gebaut.")
    print("=" * 62 + "\n")
    if not a.kein_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nBeendet.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
