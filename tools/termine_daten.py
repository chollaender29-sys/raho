"""Die Termine der alten Seite als strukturierte Einträge (einmalige Migration).

Quelle: Text der alten Seiten "Aktuelles", "Camerata Bottrop 2021" und "Vergangene Konzerte und Termine"
sowie lesbare Angaben auf den dort eingebundenen Plakaten und Pressebildern (Titel, Datum, Ort).
Plakat- und Presseangaben sind mit  # PLAKAT  bzw.  # PRESSE  markiert und sollten Barbara kurz gegenlesen.
"""
ILIRIA, CAMERATA, KLAVIERQUINTETT = "iliria-streichquartett", "camerata-bottrop-2021", "bottroper-klavierquintett"
BARBARA = "Barbara Ravenstein-Holländer"

TERMINE = [
 dict(quelle="03", titel="Weihnachtskonzert zum Mitsingen", datum="2026-12-10", uhrzeit="15:00",   # PLAKAT: Titel, Einladungstext
      ort="AWO-Begegnungsstätte Oberhausen Sterkrade-Nord", adresse="Julius-Brecht-Anger 33, 46147 Oberhausen",
      mitwirkende=[f"{BARBARA}, Viola", "Gabriele Richter, Gitarre"],
      beschreibung="Freuen Sie sich auf ein besonderes Konzert und einen gemütlichen Nachmittag mit Kaffee und Kuchen. Sie sind herzlich eingeladen.",
      bilder=[("88906985", "Plakat: Weihnachtskonzert zum Mitsingen, Donnerstag, 10.12.2026, 15 Uhr")]),
 dict(quelle="03", titel="Barocke Melodien im Kapitelsaal", datum="2023-12-17", uhrzeit="11:00",   # PLAKAT: Titel
      ort="Burg Lüdinghausen", adresse="Amthaus 14, 59348 Lüdinghausen", ensemble=ILIRIA,
      beschreibung="**Iliria-Kammerensemble**",
      bilder=[("85169042", "Plakat: Barocke Melodien im Kapitelsaal, Iliria-Kammerensemble, 17.12.2023")]),
 dict(quelle="03", titel="Weihnachtskonzert im Oberhausener Adventskalender", datum="2023-12-14", uhrzeit="15:00",   # PLAKAT: Titel, Text
      ort="Hermann und Luise Albertz-Wohndorf, AWO Oberhausen", adresse="Julius-Brecht-Anger 33, 46147 Oberhausen",
      mitwirkende=[f"{BARBARA}, Viola", "Gabriele Richter, Gitarre"],
      beschreibung="Konzert der Bratschistin Barbara Ravenstein-Holländer und der Gitarristin Gabriele Richter mit weihnachtlichen Liedern. Kostenlos, keine Anmeldung erforderlich. Veranstaltung im „Bewegenden Oberhausener Adventskalender 2023“ (Türchen 14).",
      bilder=[("85168978", "Oberhausener Adventskalender 2023"), ("85168979", "Ankündigung: Weihnachtskonzert, Donnerstag, 14.12.2023, 15.00 Uhr")]),
 dict(quelle="03", titel="Bottroper Stadtfest", datum="2023-06-03", uhrzeit="17:30",
      ort="Bühne am Pferdemarkt", ensemble=ILIRIA,
      beschreibung="Das ILIRIA Streichquartett präsentiert Highlights aus Klassik und U-Musik",
      mitwirkende=["Alban Pengili, Violine", "Denis Kryukov, Violine", f"{BARBARA}, Viola", "Ruth Ansorge, Violoncello"],
      bilder=[("84419433", "Bild zum Auftritt beim Bottroper Stadtfest"), ("84419434", "Bild zum Auftritt beim Bottroper Stadtfest"),
              ("84419435", "Bild zum Auftritt beim Bottroper Stadtfest"), ("84366889", "Bild zum Auftritt beim Bottroper Stadtfest")]),
 dict(quelle="03", titel="Der Mai ist gekommen", datum="2023-05-25",
      ort="AWO-Begegnungsstätte Sterkrade-Nord", adresse="Julius-Brecht-Anger 33",
      beschreibung="Fotos von unserem Konzert im schönen Saal der AWO-Begegnungsstätte in Sterkrade-Nord.",
      bilder=[(i, "Foto vom Konzert „Der Mai ist gekommen“") for i in
              ["84419398", "84419399", "84419400", "84419401", "84419402", "84419403", "84419404", "84419405", "84419406", "84358247"]]),
 dict(quelle="03", titel="Matinee-Konzert des Iliria Streichquartetts", datum="2023-04-23", uhrzeit="11:00",   # PLAKAT: Titel, Programm; PRESSE: Zuordnung der Zeitungsausschnitte (Annahme)
      ort="Burg Lüdinghausen", adresse="Amthaus 14, 59348 Lüdinghausen", ensemble=ILIRIA,
      beschreibung="Das Iliria Streichquartett präsentiert Werke von Haydn, Mozart, Massenet, Brahms, Monti und Gardel.",
      mitwirkende=["Alban Pengili, Violine", "Denis Kryukov, Violine", f"{BARBARA}, Viola", "Ruth Ansorge, Violoncello"],
      bilder=[("84145828", "Plakat: Matinee-Konzert, Sonntag, 23.04.2023, 11.00 Uhr"),
              ("84207643", "Zeitungsbericht: Dramatik trifft Leichtigkeit"), ("84234191", "Zeitungsbericht: Hinreißendes Konzerterlebnis"),
              ("84234195", "Foto vom Konzert im Kapitelsaal"), ("84207645", "Foto vom Konzert im Kapitelsaal"), ("84207646", "Bildunterschrift zum Zeitungsbericht")]),
 dict(quelle="09", titel="Haydn: Die sieben letzten Worte unseres Erlösers am Kreuze", datum="2023-04-02", uhrzeit="17:00",   # PLAKAT
      ort="Ev. Christuskirche Herne", adresse="Wiescherstraße 120",
      beschreibung="**Rhein-Herne-Quartett**\n\n**„Die sieben letzten Worte unseres Erlösers am Kreuze“**\n\n**eine Passionsmusik von Joseph Haydn**\n\nEine Veranstaltung der Ev. Petrus-Kirchengemeinde Herne. Der Eintritt ist frei, am Ausgang wird um eine Spende gebeten.",
      mitwirkende=["Gisela Röbbelen, Violine", "Elisabeth Kronen, Violine", f"{BARBARA}, Viola", "Bernhard Schwarz, Violoncello"],
      bilder=[("84145838", "Plakat: Kammerkonzert, Sonntag, 02.04.2023, 17 Uhr, Ev. Christuskirche Herne"),
              ("76383052", "Rhein-Herne-Quartett", "nicht auf dem Bild: Bernhard Schwarz, Violoncello")]),
 dict(quelle="05", titel="Camerata Bottrop: Forellenquintett und Vier Jahreszeiten", datum="2021-12-12", uhrzeit="17:00", ensemble=CAMERATA,
      ort="Burg Lüdinghausen, Kapitelsaal", adresse="Amthaus 14, 59348 Lüdinghausen",
      beschreibung="Schubert „Forellenquintett“\n\nVivaldi „Die vier Jahreszeiten“\n\nES GILT DIE 2G-REGEL",
      mitwirkende=["Alban Pengili, Violine", "Denis Kryukov, Violine", "Birgit Cangonja, Violine", f"{BARBARA}, Viola",
                   "Ruth Ansorge, Violoncello", "Anke Göntgen, Kontrabass", "Leah Dominy, Klavier"]),
 dict(quelle="05", titel="Camerata Bottrop in der Kulturkirche Heilig Kreuz", datum="2020-04-04", uhrzeit="18:00", ensemble=CAMERATA,
      ort="Kulturkirche Heilig Kreuz Bottrop", adresse="Scharnhölzstr. 37, 46236 Bottrop",
      beschreibung="A. Dvorak, Quintett op. 77\n\nW. A. Mozart, Eine kleine Nachtmusik u. a."),
 dict(quelle="05", titel="Camerata Bottrop in der Burg Lüdinghausen", datum="2020-03-01", uhrzeit="17:00", ensemble=CAMERATA,
      ort="Burg Lüdinghausen, Kapitelsaal", bilder=[("76674725", "Bild zum Konzert in der Burg Lüdinghausen")]),
 dict(quelle="05", titel="Camerata Bottrop in der evangelischen Kirche", datum="2020-02-16", uhrzeit="17:00", ensemble=CAMERATA,
      ort="evangelische Kirche", adresse="Buchenweg 275",
      beschreibung="A. Dvorak, Quintett op. 77\n\nW. A. Mozart, Eine kleine Nachtmusik u. a.",
      mitwirkende=["Alban Pengili, 1. Violine", "Oksana Popsuy, 2. Violine", f"{BARBARA}, Viola", "Ruth Ansorge, Violoncello", "Anke Göntgen, Kontrabass"],
      bilder=[("76382654", "Bild zum Konzert der Camerata Bottrop")]),
 dict(quelle="05", titel="Camerata Bottrop in der Martinskirche", datum="2019-09-15", uhrzeit="18:00", ensemble=CAMERATA,
      ort="evangelische Martinskirche Bottrop", adresse="Osterfelder Straße 11, 46236 Bottrop",
      bilder=[("75446048", "Camerata Bottrop kurz vor dem Konzert", "kurz vor unserem Konzert")]),
 dict(quelle="09", titel="Bottroper Klavierquintett", datum="2017-01-01", datum_text="2017", ensemble=KLAVIERQUINTETT,
      beschreibung="**Das Bottroper Klavierquintett mit**",
      mitwirkende=["Gisela Hegewald, Klavier", "Alban Pengili, Violine", f"{BARBARA}, Viola", "Ruth Ansorge, Violoncello", "Anke Göntgen, Kontrabass"],
      bilder=[("61341389", "Das Bottroper Klavierquintett")]),
 dict(quelle="09", titel="Bottroper Klavierquintett im Ruhrsommer 2016", datum="2016-09-18", uhrzeit="17:00", ensemble=KLAVIERQUINTETT,   # PLAKAT (Zeitungs-/Webtext)
      ort="Vortragssaal der Musikschule",
      beschreibung="Konzert im Rahmen des „Ruhrsommer 2016“. Der Eintritt ist frei. Zum Programm gehören „Die vier Jahreszeiten“ von Vivaldi und das „Forellenquintett“ von Franz Schubert. Als Gastmusiker treten Denis Kryukov (Violine) und Gjergji Lalazi (Violine) auf.",
      mitwirkende=["Gisela Hegewald, Klavier", "Alban Pengili, Violine", f"{BARBARA}, Viola", "Ruth Ansorge, Violoncello", "Anke Göntgen, Kontrabass"],
      bilder=[("58848231", "Ankündigung: Bottroper Klavierquintett im Ruhrsommer 2016")]),
 dict(quelle="09", titel="Schmachtendorfer Abendmusiken: Kammerkonzert mit dem Bottroper Klavierquintett", datum="2016-02-21", uhrzeit="17:00", ensemble=KLAVIERQUINTETT,   # PLAKAT
      ort="Ev. Gemeindehaus Oberhausen-Schmachtendorf", adresse="Forststr. 71",
      beschreibung="Antonio Vivaldi „Die vier Jahreszeiten“, Franz Schubert „Forellenquintett“. Eintritt frei, Spende erbeten.",
      mitwirkende=["Gisela Hegewald, Klavier", "Alban Pengili, Violine", f"{BARBARA}, Viola", "Ruth Ansorge, Violoncello", "Anke Göntgen, Kontrabass"],
      bilder=[("53574328", "Plakat: Schmachtendorfer Abendmusiken, 21. Februar 2016"), ("53574398", "Foto vom Konzert")]),
 dict(quelle="09", titel="Musik mit sprudelnder Lebendigkeit im Hof Jünger", datum="2016-02-14", uhrzeit="17:00", ensemble=KLAVIERQUINTETT,   # PLAKAT
      ort="Kulturzentrum Hof Jünger, Haus 2 / Theatersaal", adresse="Wellbrauckweg 2–4, 46244 Bottrop-Kirchhellen",
      beschreibung="**Bottroper Klavierquintett**\n\nAntonio Vivaldi, Franz Schubert. Eintritt 15 €, Schüler/Studenten 13 €, freie Platzwahl.",
      mitwirkende=["Gisela Hegewald, Klavier", "Alban Pengili, Violine", f"{BARBARA}, Viola", "Ruth Ansorge, Violoncello", "Anke Göntgen, Kontrabass"],
      bilder=[("53130760", "Plakat: Hof Jünger, Februar 2016"), ("52541523", "Foto vom Konzert"), ("51278048", "Foto vom Konzert"), ("51277993", "Foto vom Konzert")]),
 dict(quelle="09", titel="Soirée musicale mit dem Dinslakener Kammerorchester", datum="2015-11-07", uhrzeit="17:00",   # PLAKAT
      ort="Kathrin-Türks-Halle, Dinslaken",
      beschreibung="Musikschullehrkräfte stellen sich vor. Werke von Bach, Beethoven, Haydn, Svendsen, Glasunow, Saint-Saëns, Weber, Bruch und Schumann. Dinslakener Kammerorchester, Solistinnen und Solisten der Musikschule Dinslaken e. V. Leitung: Sebastian Rakow.",
      bilder=[("50730858", "Plakat: Soirée musicale, Samstag, 7. November 2015, 17 Uhr, Kathrin-Türks-Halle")]),
 dict(quelle="09", titel="Kabarett und Klassik", datum="2015-09-27", uhrzeit="18:00",
      ort="Bernarduskapelle, Oberhausen-Sterkrade", adresse="Dorstener Str. 188",
      beschreibung="Matthias Reuter präsentiert Ausschnitte aus seinem Programm. Mit seinen skurrilen Liedern und seiner kabarettistischen Weitsicht bietet er allerbeste Unterhaltung.\n\nFür ein perfektes musikalisches Zusammenspiel sorgt das Bratschenquartett mit einer wunderschönen Musikzusammenstellung aus Klassik, Rock und Pop.\n\n[www.kulturflur-sterkrade.de](http://www.kulturflur-sterkrade.de)",
      mitwirkende=[BARBARA, "Willi Wirtz", "Burkhard Tillmann", "Detlev Bruß"],
      bilder=[("48755873", "Logo: Bratschen Power Oberhausen"), ("48756767", "Barbara Ravenstein-Holländer", BARBARA), ("48756773", "Willi Wirtz", "Willi Wirtz"),
              ("48756770", "Burkhard Tillmann", "Burkhard Tillmann"), ("48756778", "Detlev Bruß", "Detlev Bruß")]),
 dict(quelle="09", titel="Haydn: Die sieben letzten Worte unseres Erlösers am Kreuz (Rhein-Herne-Quartett)", datum="2015-04-02", uhrzeit="19:00",   # PRESSE (DerWesten, 27.03.2015)
      ort="Ev. Kirche Alstaden", adresse="Bebelstraße 234",
      beschreibung="Das Rhein-Herne-Quartett bringt die „Sieben letzten Worte unseres Erlösers am Kreuz“ von Joseph Haydn in der Streichquartett-Fassung zu Gehör. Diese Passionsmusik erklingt im gottesdienstlichen Rahmen.",
      mitwirkende=["Gisela Röbbelen, Violine", "Elisabeth Kronen, Violine", f"{BARBARA}, Viola", "Carolin Schröder, Violoncello"],
      bilder=[("43372634", "Zeitungsbericht (DerWesten, 27.03.2015): Haydns Musik erklingt in Alstaden")]),
 dict(quelle="09", titel="Neujahrskonzert mit dem Orchester Oberhausen e.V.", datum="2015-01-04", uhrzeit="11:00",
      ort="Kongresszentrum Luise-Albertz-Halle, Oberhausen",
      beschreibung=("Musikalische Leitung: Joachim Mayer-Ullmann\n\n"
                    "**Kartenvorverkauf**\n\nTourist Information Oberhausen (direkt am Hauptbahnhof), Willy-Brandt-Platz 2, 46045 Oberhausen, 0208 8245713\n\n"
                    "Wiebus's Buchhandlung & Antiquariat, Steinbrinkstraße 249, 46145 Oberhausen, 0208 668255\n\n"
                    "Vorbestellung: 0208/803011 oder [email](mailto:gafekue@web.de)\n\n"
                    "**Preise:** 25 € auf allen Plätzen, 10 € Schüler/Studenten\n\n"
                    "Vorbestellte Karten können am Sonntag, den 4. Januar 2015 ab 10:00 Uhr an der Tageskasse der Luise-Albertz-Halle abgeholt werden."),
      mitwirkende=["Susanna Risch, Sopran", "Stefan Lex, Tenor", "Klaus Schröter, Moderation"],
      bilder=[("38548709", "Plakat: Neujahrskonzert 2015, Orchester Oberhausen e.V.")]),
]
