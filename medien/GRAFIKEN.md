# Neue Spielgrafiken

Mit integriertem ImageGen generiert und als Sprite-Atlanten zugeschnitten: sieben individuelle, erwachsene Anime-Fantasy-Porträts (Aoi, Yuki, Hana, Luna, Ren, Kai, Akio), sechs Anime-Fantasy-Umgebungen (Kirschblüten/Himmelsinseln, magischer Wald, Unterwasserpalast, Himmelsreich, Sternendimension, magischer Marktplatz), drei detaillierte magische Inventarsymbole (Hammer, Sanduhr, Sternenwirbel) mit Türkis-, Gold- und Violett-Akzenten. Keine fremden Franchises, keine Logos, keine Texte in den Bildmotiven. KIZUNA-Titelcover: aus dem ursprünglich im Chat entworfenen SVG gerastert.

Die Original-Promptbeschreibungen:
- Sieben eigene erwachsene Anime-Fantasy-Porträts, je eine quadratische Kachel, gleiche Stilrichtung, markante Frisuren und Accessoires, ausdrucksstarke Gesichter, gut lesbar in kleinen Match-3-Kacheln.
- Sechs separate gemalte Anime-Fantasy-Landschaften, Türkis/Blau dominant, lebendige Pastellakzente, ohne Charaktere, Text oder Benutzeroberfläche.
- Drei quadratische RPG-Inventarillustrationen, gold-türkiser magischer Hammer, leuchtende cyanfarbene Sanduhr, violett-türkiser Sternenwirbel, dunkler Hintergrund.

## Version 6 – Bonds of Eternity

Drei neue integrierte ImageGen-Atlanten, zugeschnitten und als JPEG in `grafiken/` gespeichert:

- `hueter_0.jpg` bis `hueter_4.jpg` und `kristall.jpg`: fünf originale detaillierte Anime-Fantasy-Wächter (Sakura, Wald, Tiefen, Himmel und Kosmos) und ein großer facettierter Cyan-Kristall mit Goldring. Prompt: präziser 3×2 Atlas, quadratische Einzelillustrationen, keine Beschriftung, lebendige Türkis-/Juwelenfarben, zentrierte Porträts.
- `kostuem_0.jpg` bis `kostuem_6.jpg` und `kizuna_siegel.jpg`: anhand der vorhandenen sieben originalen Charakterporträts erstellter 4×2 Atlas, Identität, Frisur, Haar- und Augenfarbe bewahren, alternative individuelle festliche Fantasy-Kleidung mit strahlendem Ausdruck, magische Gold-/Türkisakzente.
- `festival_sakura.jpg`, `festival_sommer.jpg`, `festival_herbst.jpg`, `festival_winter.jpg`: vier originale detailreiche Anime-Landschaften in einem 2×2 Atlas: Sakura-Stadt bei Festbeleuchtung, tropisches Meer, gemütlicher Halloween-Wald und polarlichtgeschmücktes schneebedecktes Himmelsreich. Je 16:9, keine Figuren/Schrift, vielseitige lebendige Farben mit Schwerpunkt Türkis und Blau.

Alle neue Spielgrafiken sind im Quellcode- und im Windows-Portable-Archiv enthalten.


## Version 7 – Eclipse of the Guardians

Neue ImageGen-Originalkunst, ohne Beschriftung, fremde Franchises oder vorbestehende Spielfiguren:
- `boss_0.jpg` bis `boss_4.jpg`: 3×2 Atlas, dramatische gefährliche Anime-Fantasy-Wächter mit Sakura-Dornenkrone, Waldwächter mit Geweih, blauem Tiefenherrscher, geflügeltem Himmelsritter und violetter Eklipsenkaiserin. Originalatlas als sechs getrennte Motive; fünf Bossmotive ausgeschnitten.
- `weltenkarte.jpg`: isometrische Fantasy-Karte mit fünf schwebenden, durch Brücken und astrale Ströme verbundenen Inselreichen, Sakura-Schrein, Wald, versunkene Ruinen, Himmelspalast und Eklipsenzitadelle. Die spielbaren Levelpfade werden separat im Code gezeichnet.
- `hauptmenue.jpg`: 16:9 Original-Ensemble-Illustration auf Basis der bestehenden sieben Charakterporträts; alle sieben unterscheidbar, Figuren auf der rechten Seite, dunkler türkiser Bereich für Navigation links. Originalcover unverändert.

Der neue Boss-Soundtrack ist eine eigene synthetische Komposition (`werkzeuge/komponiere_bossmusik.py`), ohne Fremdsamples. Grafik- und Audioeffekte sind offline integriert.

## Version 8 – Rise of Astral Haven

- `stadt.jpg`: original isometrische schwebende Stadt mit sechs unbebauten Fundamenten.
- `gebaeude_0.png` bis `gebaeude_5.png`: transparente, individuell ausgeschnittene Rathaus-, Heiligtum-, Schmiede-, Bibliothek-, Markt- und Akademie-Sprites. Größe und Sternanzeige spiegeln die Stufe.
- `boss_wandel_0.jpg` bis `boss_wandel_4.jpg`: fünf originale Phase-2-Wächter, basierend auf den bisherigen Gegnerillustrationen, mit dramatischen Energieformen.
- `aktion_0.jpg` bis `aktion_6.jpg`: sieben individuelle magische Angriffsillustrationen auf Basis der bestehenden Charaktere.
- `blinzeln_0.jpg` bis `blinzeln_6.jpg`: zusätzliche Porträtbilder mit geschlossenen Augen; zusammen mit einer kleinen beweglichen Bildebene entsteht eine stilisierte 2D-Animation.
Alle neuen Motive wurden mit ImageGen erstellt, die Atlanten anschließend für die Verwendung als Spielgrafiken zugeschnitten.


## Version 10.0 – Living Haven, Atlas & Heroes

- grafiken/haven_chibis.png: sieben eigene KI-generierte Chibi-Gefährten
  anhand der vorhandenen Originalcharaktere, transparent freigestellt in einem
  4×2-Spriteatlas. Reihenfolge Aoi, Yuki, Hana, Luna, Ren, Kai, Akio; das achte
  Feld bleibt ungenutzt. Die Spieloberfläche schneidet die einzelnen Zellen
  zu und skaliert sie passend. Geringe Positionsänderungen und Schatten werden
  prozedural animiert; es gibt keine separat gezeichneten Laufzyklen.
- Vorhandene Stadt-, Weltkarten-, Gebäude-, Wächter-, Festkostüm- und
  Figurenbilder werden in den neuen dynamischen Oberflächen wiederverwendet.
  Die gelieferten Designkonzepte dienen als visuelle Referenz, nicht als
  statische Bilddateien mit vorgezeichneten UI-Werten.


## Version 10.2 – Living Bonds

21 neue originale, KI-generierte Anime-Illustrationen (ImageGen anhand der
vorhandenen sieben eigenen Charakterporträts). Vier für dieses Spiel entworfene
Bildatlanten wurden in individuelle 512×512-JPEG-Dateien unterteilt.

- `bindung_0.jpg` bis `bindung_6.jpg`: sieben individuell gestaltete neue
  Alltags-/Bindungskostüme, getrennt von den vorhandenen Festkostümen.
- `bindung_ausdruck_{typ}_{0,1}.jpg`: zwei weitere spezifische Posen und
  Gesichtsausdrücke pro Figur für die erzählten Begegnungen. Auch die
  Körperhaltung, Motive, Kleidung und Blickrichtung wurden variiert.
- Astral Haven verwendet weiter die vorhandenen Stadt- und Gebäudegrafiken
  sowie den siebenfigurigen Chibi-Atlas. Licht, Wetter, Bewegung und Gebäude-
  effekte werden prozedural im Pygame-Renderer gezeichnet, keine vollständigen
  handanimierten Laufzyklen oder Echtzeit-3D-Lichtsimulation.

Alle neuen Illustrationen sind offline mit dem Quellcode verfügbar.

## Version 10.3 – Astral Triumph

- 35 neue originale Story-Illustrationen, mit ImageGen aus vier Bildatlanten
  anhand der vorhandenen sieben Standardporträts erstellt. Die 28 Dateien
  `story_ausdruck_{typ}_{sanft,besorgt,erstaunt,entschlossen}.jpg` und sieben
  `story_signatur_{typ}.jpg` zeigen eindeutig unterschiedliche Emotionen,
  Blickrichtungen und Gesten in der Standardkleidung. Die Bildauswahl ist
  dialoggesteuert; keine weitere Kostümversion pro Story-Porträt.
- Drei eigenständige ImageGen-Siegesillustrationen (1672 × 941): 
  `sieg_normal.jpg` (Hana und Ren), `sieg_wald.jpg` (Yuki, Luna und Kai),
  `sieg_boss.jpg` (Aoi und Akio). Keine eingebetteten Texte, Sterne oder
  Belohnungswerte; alle Anzeigen werden live im Spiel gezeichnet.
- Vier gemalte Original-Itemzeichen (627 × 627 PNG) aus einem Bildatlas:
  `sieg_icon_muenzen.png`, `sieg_icon_holz.png`, `sieg_icon_kristall.png`,
  `sieg_icon_essenz.png`. Weiche Maskierung und Partikel beim Rendern.
- Drei kurze neue synthetische, original erzeugte Stern-Klangeffekte; vorhandene
  Musik und Stimmen unverändert. Die Siegesansicht nutzt 2D-Zeit-/Partikeleffekte,
  keine riggierte Ganzkörperanimation.

Alle Motive gehören zur eigenen KIZUNA-Welt und sind offline enthalten.

## Version 10.4 – Astral Ascension

- Sieben eigene Ultimate-Illustrationen `ultimate_0.jpg` bis
  `ultimate_6.jpg` (623 × 623, JPEG) auf Grundlage der kanonischen
  KIZUNA-Charakterreferenzen mit ImageGen erstellt und aus zwei 2×2-Atlanten
  ausgeschnitten. In der Reihenfolge Aoi, Yuki, Hana, Luna, Ren, Kai und
  Akio spiegeln Gesten, individuelle Magiemotive, Farbe und Kampfausdruck
  die jeweilige Kraft. Das achte Feld wird nicht als Spielgrafik verwendet.
  Keine fremden Figuren, keine vorgezeichneten Anzeigen. Die Cut-in-Zeit,
  bildschirmweite VFX und tatsächlichen Trefferanimationen werden separat
  im Pygame-Code gesteuert; die Motive sind keine Vollbild-Videosequenzen
  und keine riggierte 3D-Animation.
- Vier neue eigene saisonale Kostümporträts (627 × 627, JPEG):
  `festival_outfit_sakura.jpg` (Hana / Kirschblütenpoesie),
  `festival_outfit_sommer.jpg` (Kai / Sonnenküste),
  `festival_outfit_herbst.jpg` (Luna / Mondmaskerade),
  `festival_outfit_winter.jpg` (Akio / Winterglut).
  Vier eigenständige ImageGen-Motive auf Grundlage der bereits etablierten
  Figuren; die vorhandenen sieben allgemeinen Festtagskostüme bleiben
  erhalten. Die neuen Motive sind kosmetische Freischaltungen des
  jeweiligen Festivals, kein Ersatz der Standardkleidung von Story-Figuren.
- Die Umgebungen `festival_sakura.jpg`, `festival_sommer.jpg`,
  `festival_herbst.jpg` und `festival_winter.jpg` aus Version 6 werden
  wiederverwendet; passende Partikel und Menüübergänge werden im Spiel
  prozedural erzeugt. Bühnen- und Kapitelwerte bleiben live gerenderte UI.

Alle neuen Grafiken sind im Quellcode-Archiv für die Offline-Nutzung enthalten.
