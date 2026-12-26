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
