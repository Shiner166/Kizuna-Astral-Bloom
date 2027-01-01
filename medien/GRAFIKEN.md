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

### Version 10.5 – Erinnerungsalbum

`grafiken/album_0.jpg` bis `grafiken/album_4.jpg`: fünf originale
Kapitelabschluss-Illustrationen, mit ImageGen aus den bereits für KIZUNA
erstellten Charakterreferenzen und Szenenbeschreibungen entwickelt.
Die ersten vier Bilder stammen aus einer vierteiligen Komposition, exakt
in Einzelbilder getrennt; das Finale ist eine separate Illustration.
Keine externen Spielfiguren oder fremden Spielgrafiken, keine Änderungen
der bisherigen Charakter- oder Kostümbilder.

`grafiken/andenken_0.jpg` bis `grafiken/andenken_6.jpg`:
eigene Expeditions-Andenken, in einem achtteiligen Icon-Atlas mit ImageGen
auf Basis der im Code definierten sieben Gegenstände erstellt. Sieben
verwendete Bildzellen einzeln getrennt; die achte Reserve bleibt ungenutzt.

## Version 10.6 – Starlight Beginnings

- 21 individuelle Begegnungsmotive `begegnung_{typ}_{idx}.jpg` aus drei
  eigenen ImageGen-Atlanten; die Figuren behalten Identität und unterscheiden
  sich in Pose, Mimik und Szenenumgebung.
- `astralsegen.jpg`: eigenes ImageGen-Inventarsymbol für den neuen Booster.
- Drei vom Projektinhaber gelieferte saisonale Porträts (Aoi Sommer, Yuki
  Halloween, Ren Weihnachten) als separate 864 × 1152 WebP-Dateien
  (`festival_outfit_sommer_0.webp`, `festival_outfit_herbst_1.webp`,
  `festival_outfit_winter_4.webp`), byteidentische Originaldaten erhalten.
  Laufzeit-Ausschnitte für kleine Avatare, keine Bearbeitung der gelieferten Dateien.
- `kino_aoi_lotus.jpg` und `kino_aoi_augen.jpg`: zwei neue 1672 × 941 ImageGen-Originalmotive für Aois filmische
  Gezeitenkrone. Kamera-, Blüten-, Wasser- und Lichteffekte entstehen
  zeitbasiert im 2D-Spielrenderer.

## Version 10.6.1 – Aoi Cinematic 3.0

- `kino_aoi_v3_buehne.jpg`: charakterfreie, originale ImageGen-Wasserbühne.
- `kino_aoi_v3_pose_0.png`, `kino_aoi_v3_pose_1.png`, `kino_aoi_v3_pose_2.png`: drei originale freigestellte Keyposes (Energie sammeln, Krone erheben, Vorwärtsstoß) mit konsistentem kanonischem Aoi-Design.
- `kino_aoi_v3_bluete.png`, `kino_aoi_v3_krone.png` und `kino_aoi_v3_welle.png`: separat bewegte transparente Magieebenen aus ImageGen. Bestehende Augen-/Lotusmotive bleiben erhalten. Alle Bewegungs- und Lichtschichten werden zur Laufzeit komponiert; keine fremden Spielgrafiken.

## Version 10.6.2 – Aoi Cinematic 4.0: Depth Trial

Vier zusätzliche ImageGen-Originalmotive mit der bisherigen Aoi-3.0-Bühne bzw. Welle als Referenz. Alle bestehenden Grafiken wurden beibehalten; keine externen Spielgrafiken:
- `kino_aoi_v4_fern.jpg` (1672 × 941): fernes Wasserpalast-Panorama, verlustarm als JPEG exportiert.
- `kino_aoi_v4_mitte.png` (1145 × 1374): freigestellte schwebende Portalinsel mit Wasserfällen und transparenter Torbogenöffnung.
- `kino_aoi_v4_vorn.png` (887 × 1774): freigestellter naher geschmückter Marmorpfeiler.
- `kino_aoi_v4_tropfen.png` (512 × 512): freigestellter magischer Wassertropfen, für ressourcenschonende Projektion skaliert.
Die PNG-Dateien besitzen echte Alphakanäle; die Bühnenpositionen und Bewegungen werden erst im Spielrenderer berechnet. Die drei vorhandenen Aoi-Posebilder und die Augenaufnahme werden weiterverwendet.


## Version 10.7 – Astral Ascendants

24 zusätzliche, ausschließlich für KIZUNA erzeugte Grafiken: je zwei
freigestellte Original-Keyposes, eine eigene 16:9-Kulisse und eine eigene
freigestellte Magietextur für Yuki (1),
Hana (2), Luna (3), Ren (4), Kai (5) und Akio (6).
ImageGen-Erzeugung mit den kanonischen Porträts/Ultimates als Referenz.
Die beiden Posen je Figur wurden aus separat arrangierten, transparenten
Sprite-Sheets mechanisch extrahiert, mit echtem Alphakanal und Sicherheitsrand.
Die Kulissen wurden in JPEG gespeichert. Bestehende Grafikdateien,
einschließlich Aois Kino 3.0/4.0 und aller Garderoben, blieben erhalten.
Dateien: `kino_held_{typ}_pose_0.png`, `kino_held_{typ}_pose_1.png`,
`kino_held_{typ}_buehne.jpg`, `kino_held_{typ}_vfx.png`. Die sechs
VFX-Originale (Kristall, Blütenblatt, Eklipse, Klingenhieb, Ranke, Phönix)
wurden in zwei zusätzlichen transparenten ImageGen-Bögen erstellt und
mechanisch einzeln extrahiert. Szenentitel, Effekte, Augen-Cutin,
Perspektive und Animationsbewegungen entstehen erst im Spielrenderer.

Das separate japanische Titel-Fontsubset `medien/schriften/Kizuna-AscendantTitle.otf`
ist aus dem lokal vorhandenen Noto Serif CJK JP Bold (Adobe, SIL OFL 1.1)
generiert und umbenannt; Lizenz liegt daneben in OFL-AscendantTitle.txt.
Aois bisherige Schriftdatei wurde nicht verändert.


## Version 10.8 – Astral Harmony / Phoenix Flight

Vier eigene, transparente Phönix-Flugposen, mit dem vorhandenen
Akio-Phönix (`kino_held_6_vfx.png`) als ImageGen-Referenz in einem
konsistenten 2×2-Atlas erzeugt und mechanisch einzeln extrahiert:
`kino_akio_phoenix_0.png` (Flügel oben), `_1.png` (ausgebreitet),
`_2.png` (Abwärtsschlag), `_3.png` (Zwischenpose).
Alle vier RGBA-Dateien besitzen dieselbe 887 × 444 px große Bildfläche
und transparente Ränder. Die ursprüngliche Phönix-Textur bleibt erhalten.
Flug, Tiefenposition und die zeitbasierte Bildfolge werden im Spiel
berechnet; kein vorgerendertes Video.


Drei weitere eigenständige ImageGen-Siegesillustrationen (1672 × 941 px)
auf Basis unserer bestehenden Heldendesigns: `sieg_aurora.jpg` (Aoi/Kai),
`sieg_jubel.jpg` (Hana/Luna), `sieg_sternennacht.jpg` (Ren/Yuki/Akio).
Die Bildmotive enthalten keine fremden Figuren oder Marken. Ergebniswerte,
Sterne und Schaltflächen werden im echten Spiel darüber gezeichnet.

Das japanische Credits-Fontsubset `schriften/Kizuna-VoiceCredits.otf`
entstammt Noto Sans CJK JP Regular (Adobe, SIL OFL 1.1); mit neuem Namen,
Lizenz neben der Schrift, nur die tatsächlich benötigten Zeichen.


## Version 10.9 – Living Astral World: Depth Trial

Drei neue eigenständige ImageGen-Szenenebenen für Astral Haven:
`grafiken/haven_tiefe_himmel.png` (weitläufiges Himmelsreich mit
schwebenden Inseln und türkisfarbenen Lichtakzenten),
`grafiken/haven_tiefe_insel.png` (freigestellter, illustrierter Stadtboden
mit den sechs aus der ursprünglichen Stadtansicht bekannten Bauplätzen),
`grafiken/haven_tiefe_wolken.png` (transparente vordere Wolken).
Die drei Ebenen werden vom Pygame-Renderer mit zeit- und mausabhängiger
Parallaxbewegung kombiniert. Die bereits vorhandenen Gebäude- und
Gefährtensprites werden weiterhin aus dem tatsächlichen Profil gezeichnet.
Keine externen Spielfiguren oder wiederverwendeten fremden Spielkulissen.


## Version 11.0 – Astral Haven Alive

- `grafiken/haven_aktivitaeten.png`: neuer transparenter Original-Requisitenatlas für sieben Alltagstätigkeiten und ein fantastisches Luftschiff.
- Keine vorhandene Originalillustration ersetzt. Materialbewegung entsteht zur Laufzeit im Spielrenderer.
- Englische Spielscreenshots in `docs/screenshots/haven-alive-*.jpg`; keine Designmockups.


## Version 11.1 – Haven Streets

- `grafiken/haven_aktionsposen.png`: eigener transparenter 2×2-Aktionsatlas
  aus ImageGen auf Basis der bestehenden Charakterentwürfe. Zwei
  Leseposen (Yuki) sowie zwei Pflanzpflegeposen (Kai); keine bestehende
  Figurillustration ersetzt. Requisiten und Posen werden in der laufenden
  Welt zusammengesetzt.
- `grafiken/haven_bewohner_lauf.png`: 1448 × 1086, transparenter 4×3
  ImageGen-Atlas, zwölf Lauf-/Stehposen für drei eigene Zivilfiguren.
- `grafiken/haven_verkehr.png`: 1774 × 887, transparenter 4×2 ImageGen-Atlas
  mit vier Vogelposen, zwei Lastenfähren-Segelposen, Frachtkiste und
  ungenutzter Laternen-Reserve. Sichtbare Animationen laufen in Pygame.
- Englische Spielscreenshots `docs/screenshots/haven-streets-*.jpg`.

## Version 11.2 – Haven Moments

- `grafiken/haven_ereignisse_wasser_garten.png`: eigener transparenter
  ImageGen-2×2-Gruppenatlas, Aoi/Yuki mit Wasser- und Kristallmagie sowie
  Hana/Kai bei der gemeinsamen Pflanzenpflege, jeweils zwei eigenständige Posen.
- `grafiken/haven_ereignisse_training_laternen.png`: eigener transparenter
  ImageGen-2×2-Gruppenatlas, Ren/Akio beim Sparring sowie Luna/Hana mit
  Sternlaternen, jeweils zwei individuell illustrierte Posen.
- Beide Originale basieren auf den KIZUNA-eigenen Chibi-Referenzen. Der
  Renderer beschneidet und skaliert vollständige Alphabilder, hält die
  Fußanker und ergänzt lokale Bewegungs- und Lichteffekte. Die neuen
  Vordergrundflugrouten verwenden den vorhandenen Verkehrs-Atlas.
- Aktuelle englische Spielscreenshots: `docs/screenshots/haven-moments-*.jpg`.


## Version 11.3 – Living Companions

- `grafiken/haven_tagesablauf_morgen.png`, `grafiken/haven_tagesablauf_abend.png` und `grafiken/haven_tagesablauf_nacht.png`: drei originale transparente ImageGen-Atlanten (je 1774 × 887), jeweils sieben individuelle Chibi-Tätigkeiten auf Basis der bestehenden KIZUNA-Charakterentwürfe. Der Renderer verwendet stabile Fußanker, dezente Posebewegung und passende Beleuchtung. Bestehende Tages- und Gruppenszenen bleiben erhalten.
- `grafiken/haven_gebaeude_alltag.png`: originaler transparenter ImageGen-Atlas (1536 × 1024, 3×2), sechs Gebäude-/Bewohneraktivitäten passend zur bestehenden Stadt. Ausbaustufen, Besuche und Stadtspuren werden im Renderer kombiniert.
- Englische Spielscreenshots aus einem separaten Demonstrationsprofil: `docs/screenshots/living-companions-*.jpg`.
