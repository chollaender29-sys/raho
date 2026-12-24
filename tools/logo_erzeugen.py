#!/usr/bin/env python3
"""Erzeugt aus design/logo-original.jpg die Logo-Dateien der Website (Vektorgrafiken).

Aufruf:  python tools/logo_erzeugen.py
Benötigt (nur für dieses Skript, nicht für den Website-Bau):  pip install numpy scikit-image pillow cairosvg

Ergebnis in site/static/:
  logo.svg            Logo in Schwarz und Rot (für helle Flächen)
  logo-hell.svg       Logo in Weiß und Rot (für dunkle Flächen, z. B. Fußzeile)
  favicon.svg         Browser-Symbol (das "B" mit dem roten Pfeil)
  apple-touch-icon.png, favicon-32.png   Symbole für Handy-Startbildschirm und ältere Browser
  spirale.svg, spirale-hell.svg   dezente Spirale als Hintergrundmotiv (angelehnt an die Schnecken des "B")
Die Farben wurden aus dem Original gemessen: Schwarz #1b1a1a, Rot #d2222d.
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image
from skimage import measure

ROOT = Path(__file__).resolve().parent.parent
QUELLE = ROOT / "design" / "logo-original.jpg"
ZIEL = ROOT / "site" / "static"
SCHWARZ, ROT, WEISS = "#1b1a1a", "#d2222d", "#ffffff"


def felder(img):
    a = np.asarray(img.convert("RGB")).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    schwarz = 1.0 - a.max(axis=2) / 255.0                    # 1 = tiefschwarz, das Rot ergibt nur ca. 0,18
    rot = np.clip((r - np.maximum(g, b)) / 175.0, 0, 1)      # 1 = reines Rot
    return schwarz, rot


def pfad(feld, offset, toleranz=0.35):
    """Konturen (teilpixelgenau) -> SVG-Pfad; evenodd füllt Löcher korrekt."""
    f = np.pad(feld, 2)
    d = []
    for c in measure.find_contours(f, 0.5):
        c = measure.approximate_polygon(c, toleranz)
        if len(c) < 4:
            continue
        pts = [((x - 2 - offset[0]), (y - 2 - offset[1])) for y, x in c]
        d.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts[:-1]) + "Z")
    return "".join(d)


def svg(breite, hoehe, teile, titel):
    inhalt = "".join(f'<path fill="{farbe}" fill-rule="evenodd" d="{d}"/>' for farbe, d in teile)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {breite:.0f} {hoehe:.0f}" role="img" aria-label="{titel}">'
            f"<title>{titel}</title>{inhalt}</svg>")


def spirale(farbe, deckkraft, runden=3.4, steigung=34.0):
    """Archimedische Spirale, Strich so breit wie die Lücke (wie bei den Schnecken im Logo)."""
    pts, n = [], int(runden * 120)
    for i in range(n + 1):
        t = i / n * runden * 2 * math.pi
        r = 14 + steigung * t / (2 * math.pi)
        pts.append((200 + r * math.cos(t), 200 + r * math.sin(t)))
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" aria-hidden="true">'
            f'<path d="{d}" fill="none" stroke="{farbe}" stroke-opacity="{deckkraft}" stroke-width="{steigung / 2:.0f}" '
            f'stroke-linecap="round" stroke-linejoin="round"/></svg>')


def main():
    img = Image.open(QUELLE)
    schwarz, rot = felder(img)
    tinte = (schwarz > 0.5) | (rot > 0.5)
    ys, xs = np.where(tinte)
    rand = 14
    x0, x1, y0, y1 = xs.min() - rand, xs.max() + rand, ys.min() - rand, ys.max() + rand
    sub_s, sub_r = schwarz[y0:y1, x0:x1], rot[y0:y1, x0:x1]
    b, h = x1 - x0, y1 - y0
    d_s, d_r = pfad(sub_s, (0, 0)), pfad(sub_r, (0, 0))
    ZIEL.mkdir(parents=True, exist_ok=True)
    name = "Logo von Barbara Ravenstein-Holländer (B R H)"
    (ZIEL / "logo.svg").write_text(svg(b, h, [(SCHWARZ, d_s), (ROT, d_r)], name), encoding="utf-8")
    (ZIEL / "logo-hell.svg").write_text(svg(b, h, [(WEISS, d_s), (ROT, d_r)], name), encoding="utf-8")

    # Favicon: nur das "B" (linkes Drittel). Die Grenze liegt in der Lücke zwischen B und R.
    grenze = 780 - x0
    bs, br = sub_s[:, :grenze], sub_r[:, :grenze]
    ys2, xs2 = np.where((bs > 0.5) | (br > 0.5))
    bx0, bx1, by0, by1 = xs2.min() - 6, xs2.max() + 6, ys2.min() - 6, ys2.max() + 6
    bs, br = bs[by0:by1, bx0:bx1], br[by0:by1, bx0:bx1]
    bb, bh = bx1 - bx0, by1 - by0
    seite = max(bb, bh) * 1.34
    ox, oy = (seite - bb) / 2, (seite - bh) / 2
    ds, dr = pfad(bs, (-ox, -oy)), pfad(br, (-ox, -oy))
    fav = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {seite:.0f} {seite:.0f}">'
           f'<rect width="{seite:.0f}" height="{seite:.0f}" rx="{seite * 0.16:.0f}" fill="#fff"/>'
           f'<path fill="{SCHWARZ}" fill-rule="evenodd" d="{ds}"/><path fill="{ROT}" fill-rule="evenodd" d="{dr}"/></svg>')
    (ZIEL / "favicon.svg").write_text(fav, encoding="utf-8")
    import cairosvg
    cairosvg.svg2png(bytestring=fav.encode(), write_to=str(ZIEL / "apple-touch-icon.png"), output_width=180, output_height=180)
    cairosvg.svg2png(bytestring=fav.encode(), write_to=str(ZIEL / "favicon-32.png"), output_width=32, output_height=32)

    (ZIEL / "spirale.svg").write_text(spirale(SCHWARZ, 0.08), encoding="utf-8")
    (ZIEL / "spirale-hell.svg").write_text(spirale(WEISS, 0.09), encoding="utf-8")
    print(f"Logo {b}x{h}px (Verhältnis {b / h:.3f}); Pfadgröße schwarz {len(d_s) // 1024} kB, rot {len(d_r) // 1024} kB")


if __name__ == "__main__":
    main()
