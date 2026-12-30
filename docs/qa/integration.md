# Integration und technische Abnahme

**Stand: Version 10.9 – Living Astral World: Depth Trial**

| Gegenstand | Geprüfter Funktionsumfang |
| --- | --- |
| 2,5D-Hauptmenü | Drei neue Bildebenen; 960 × 540 zentrale Insel, unabhängige Parallax-Bühne, korrekte Klickflächen und Spritepositionen, Tag/Abend/Nacht, fehlende Medien, deterministische reduzierte Bewegung. Keine Änderung des Spielstands beim Zeichnen. EN/DE sowie leere und voll ausgebaute Stadt visuell geprüft. |
| Entwicklerzugang | Tatsächliche Pygame-Tasteneingaben mit Passwortprüfung, keine Mutation vor Bestätigung, exakte Materialberechnung und realer Regelausbau, 28 anlegbare Kostümvarianten einschließlich sieben Standards; Portraits, Neustart, Profilisolierung, beide Bestenlisten und Altarchiv geprüft. |
| Stimmen und Ultimates | Laufzeit-Gain für Lunas leise Aufnahmen, Rens Stimme gegenüber Blitz- und Treffer-SFX hervorgehoben, Pause/Skip/Mute/Labor, neuer alleiniger 2,5D-Modus samt Altdatenmigration. Akios Phönix und Renderer unverändert. |
| Bestand | Sämtliche 226 vorhandenen Grafiken, 16 Musik-/Dokumentdateien und 21 finalen Original-WAVs byteidentisch zu 10.8. Credits bleiben enthalten; private Testausgabe. |

**380 unterschiedliche automatisierte Testfälle erfolgreich** in den
gezielt zusammengestellten Regressionsgruppen: 125 (Modell/Profil/Regeln),
106 (Oberflächen/Story/Festival/Kaskaden/Profil), 93 (Ultimate/Audio),
16 (Aoi-Renderer/Einstieg), 8 einzigartige Entwicklerfälle (zusätzlich
16 überlappende Profil- und UI-Fälle), 32 (Haven/10.0). Historische
UI-Pausentests wurden auf die aktuelle dokumentierte Escape-Steuerung
des Vollfilms umgestellt; ein Renderer-Test verifiziert nun auch das
einmalig gecachte Schlussbild. Der identifizierte Ein-Pixel-Rundungsfehler
an einer Gebäude-Klickzone wurde korrigiert und erneut geprüft.
Nach der finalen Performancekorrektur alle 14 Haven-Tests erneut bestanden.
Keine bekannten fehlgeschlagenen Fälle. Linux, Python 3.12.16,
Pygame 2.6.1, NumPy 2.x und SDL-Dummy; Drittanbieter-Pytest-Deprecation-Hinweis.

### Leistungsprüfung

Isolierte 1280 × 720 Hauptmenü-Zeichenmessung bei 90 gewerteten Frames je
Phase nach 10 Warm-up-Frames, vollständig ausgebaute Demonstrationsstadt,
Linux/SDL-Dummy, unabhängig von Videokodierung und Fensterpräsentation:

| Phase | Median (ms) | p95 (ms) |
| --- | --- | --- |
| Tag | 14,34 | 28,46 |
| Abend | 15,45 | 47,70 |
| Nacht | 16,54 | 34,02 |

Der große Farbfilter wurde durch begrenzte, wiederverwendbare getönte
Bildebenen ersetzt (maximal ein RGB-Schritt von 255 Abweichung pro Kanal).
Zuvor lagen die Mediane bei 15,29 / 41,15 / 28,70 ms; Messbedingungen
sind in dieser Umgebung variabel. Kein garantiertes 60-FPS-Ergebnis auf
dem Windows-Zielrechner. Der 15-sekündige Showcase ist ein Offline-Render
der echten Menüframes mit einem unveränderten bestehenden Soundtrack,
kein Echtzeit-FPS-Mitschnitt. Native Windows-Ausführung und subjektiver
Hörtest bleiben offen.

---

## Historische Abnahme: Version 10.8 – Astral Harmony

| Gegenstand | Geprüfter Funktionsumfang |
| --- | --- |
| Profilwechsel | Veraltete Parallelprozesse reproduziert und Schreibkonflikt abgesichert. Vier echte Anwendungsstarts, zwei Installationsverzeichnisse, zwei Nutzer, getrennte Fortschritte, gemeinsame Bestenliste. Wiederherstellung nur aus gültigen Sicherungen. |
| Finale Stimmen | 21 kanonische WAV-Dateien mit SHA-256 und Laufzeitprüfung, volle individuelle Zeitplanung, eigener Ultimate-Kanal, Kaskaden-FIFO, Pause/Mute/Skip, Fallbacks und Vorschau aller sieben Figuren. |
| Credits | Menüpfad per Maus/Tastatur, deutsche und englische Ansicht, japanische Glyphen des neuen OFL-Subsets. Archivierte IDs gegen offizielle Modellliste abgeglichen; ursprüngliche Engine-Version nicht verifiziert. |
| Phönix | Vier transparente Flug-Keyposes, 33 gecachte Zwischenbilder, Anflug und Flügelschlag; 45 geprüfte Vergleichsbilder der anderen fünf neuen Helden pixelidentisch zu 10.7. Aois Renderer unverändert. |
| Siegesrotation | Drei neue Motive, fünf für normale Siege, vier für Bosssiege; pro Ergebnis einmal ausgewählt, keine direkte Wiederholung innerhalb der Sitzung bei mehreren verfügbaren Bildern. |

**359 unterschiedliche automatisierte Testfälle erfolgreich**: In vier
Regressionsgruppen zunächst 356 von 358 bestanden. Ein früher Test für
Profile über Neustarts wurde nach finaler Test-/Integrationskorrektur
erneut ausgeführt; ein älterer Kaskaden-Test wurde auf die neuen
individuellen Kampfrufe umgestellt (er prüft weiterhin alle drei
FIFO-Ereignisse und keine Unterbrechung). Beide sowie die neue Credit-Prüfung
und die sieben finalen Profiltests bestanden im abschließenden gezielten
Lauf (9 Fälle). Zusätzlich 24 profilbezogene Fälle im unabhängigen
Agentenlauf, 23 Sieges-/Rotationstests und 15 Phönix-/Renderer-Tests.
Linux, Python 3.12.16, Pygame 2.6.1, SDL-Dummy; ein
Drittanbieter-Deprecation-Hinweis je Testprozess. Native Windows-Sperren,
Bildrate auf dem Zielgerät und physische Hörprüfung sind offen.
Der 40-sekündige Showcase benutzt tatsächlich gerenderte Laborframes,
gemessene Sprachzeitpunkte, Spiel-SFX und den abschließenden Credit-Screen;
kein Echtzeit-FPS-Mitschnitt.

---

## Historische Abnahme: Version 10.7 – Astral Ascendants

| Gegenstand | Geprüfter Funktionsumfang |
| --- | --- |
| Filmsteuerung | Alle sechs neuen Kämpfer Voll-/Kurzsequenz, Skip per Taste/Klick, Pause und Echtzeit-Filmfortschritt, genau ein Ruf und ein Treffer, unveränderte Trefferfelder/Züge/Kosten. |
| Labor und Einstieg | Identische deterministische Bretter/Ergebnisse je Optik, alle Figuren vergleichen, kein Profil-Write, Rens Einstieg mit Skip und Abbruch. Sofort/Reduziert bleiben bei allen Figuren funktionsfähig. |
| Audio | 12 neue Ogg-Vorbis-Klänge; 3,60 bzw. 0,92 s, eindeutige PCM-Daten, exklusiver Filmkanal, Pause/Mute/Stop, fehlende Medien erlauben weiterhin den Treffer. |
| Renderer | 10 neue Tests: sechs deterministische Mehrphasenfolgen inkl. Kurzfassung, Brett-Reveal bis exakt unverändertem Brett, perspektivische Tiefe und Kamerapfade, individuelle VFX-Formen und fehlende Medien/NumPy. |
| Grafik | 24 neue Originale (12 Keyposes, 6 Kulissen, 6 Effekttexturen), freigestellte PNGs geprüft; separate OFL-Japanischschrift für sechs Signaturen. Unabhängige Sichtprüfung aller Figuren und Entfesselungsbilder. |
| Bestand | 195 alte Spielgrafiken, 41 Stimmdateien/Dokumente, 16 Soundtrackdateien/Dokumente, Aois alte Töne, Schrift und alle vier Aoi-Renderermodule sowie Spielregeln, Kampagnendaten, Story und Speicherlogik byteidentisch zu 10.6.2. |

**330 unterschiedliche automatisierte Testfälle erfolgreich** (312 vorherige
und 18 neue). Vier Gruppen: 43 in 121,00 s, 93 in 167,85 s,
92 in 143,54 s, 92 in 152,83 s; letzter separater Renderer-Testlauf
10 bestanden. Finale kombinierte Neuerungsabnahme: 18 in 42,12 s.
Linux, Python 3.12.16, Pygame 2.6.1, NumPy 2.3.5, SDL-Dummy; ein
Drittanbieter-Deprecation-Hinweis pro Prozess. Zwei alte Timingassertionen
wurden auf die weiterhin erhältliche Klassik-Vorführung eingegrenzt;
neue Voll-/Kurztests verifizieren das aktuelle Verhalten.
Physische Audiowiedergabe, unabhängige Hörprüfung und native Windows-FPS
bleiben offen.

### Renderer-Leistung und Grenzen

Isolierte Zusatzmessung (48 Bühnenframes je Figur, acht vorgewärmte Frames,
1280×720, Linux/SDL-Dummy, nur Renderer):

| Figur | Median (ms) | p95 (ms) |
| --- | ---: | ---: |
| Aoi | 64,44 | 97,33 |
| Yuki | 40,24 | 80,99 |
| Hana | 69,96 | 119,19 |
| Luna | 37,81 | 61,10 |
| Ren | 39,19 | 83,23 |
| Kai | 33,52 | 93,85 |
| Akio | 38,87 | 74,40 |

Kein garantierter 60-FPS-Betrieb. Die separate 30,1-s-Vorschau wurde
aus 903 echten Laborframes bei 30 FPS offline erzeugt, mit separat
gemischten Originalstimmen, Film- und Treffergeräuschen.


30 gleichmäßig verteilte Bühnenframes je Figur (1,16–2,87 s), vier
vorgewärmte Frames, gleichzeitig laufende Test-/Video-Prozesse:

| Figur | Median (ms) | p95 (ms) |
| --- | ---: | ---: |
| Yuki | 55,25 | 211,54 |
| Hana | 95,43 | 206,49 |
| Luna | 69,23 | 131,81 |
| Ren | 58,25 | 127,76 |
| Kai | 56,90 | 235,07 |
| Akio | 32,91 | 90,34 |

Diese Messung enthält erhebliche Parallelbelastung und ist kein
Windows- oder Vollspiel-FPS-Nachweis. Gemeinsame 42×56-Mesh-Verformung
mit individuell gemessenen Ankern, adaptiver Texturabtastung (480/565 px),
drei wiederverwendeten 640×360-RGBA-FX-Flächen und begrenzten Caches.
Die opaken Laborphasen sparen das vorher unsichtbar gezeichnete Brett.
Echte 1/Z-Projektion und Tiefensortierung von Raumgeometrie/Billboards;
Hintergründe und Körper bleiben animierte Illustrationen, kein vollständiges
Skelett oder physikalische Stoffsimulation. Echtzeit-Filmuhr verhindert
Zeitlupe bei langsamen Frames; Classic/Quick/Instant bleiben verfügbar.

---

**Historischer Stand: Version 10.6.2 – Aoi Cinematic 4.0: Depth Trial**

| Gegenstand | Geprüfter Funktionsumfang |
| --- | --- |
| Figur | Vier neue Tests: Texturanker an tatsächlicher Hand und Gesicht, unabhängige Verformungsregionen, deterministische Zeitpositionen, NumPy-/Medien-Rückfall. |
| Szene | Fünf neue Tests: Perspektive, Sichtgrenzen, Parallaxe, Tiefensortierung, deterministische Einzelbilder, vollständiges Brett-Reveal und Medien-Rückfall. |
| Integration | Elf neue Tests: gespeicherte Präferenz und Migration, EN/DE-Bedienung, identisches Laborbrett und keine Profiländerung, klassische und räumliche Filmphasen, identische Treffer, unabhängige Filmzeit und Pausenzustände. |
| Bestand | Acht klassische Frame-Stichproben pixelidentisch zu Version 10.6.1. 191 bestehende Grafikdateien, 41 Stimmdateien/Dokumente, 16 Soundtrackdateien/Dokumente, drei Effektdateien und Kampagnen-/Storydaten byteidentisch. |
| Darstellung | Acht englische Spielscreenshots; separates stummes 1920 × 600 Vergleichsvideo aus 300 tatsächlichen paarweisen Spielrenderings mit 60 FPS bei Offline-Erzeugung. |
| Leistung | 216 Kino-Frames pro Stil unter paralleler Testlast: 2D Median 21,33 ms, p95 75,27 ms; 2,5D Median 32,06 ms, p95 121,90 ms. Kein Echtzeit-FPS-Nachweis. |

**312 unterschiedliche automatisierte Tests erfolgreich** (292 bestehende, 20 neue).
Gruppen: 90 in 108,28 s, 69 in 120,64 s, 80 in 69,41 s,
62 in 75,52 s; anschließend zwei neue Filmzeitprüfungen und neun
isolierte Renderer-Checks. Finale gezielte Abnahme: 44 Tests in 77,56 s.
Linux, Python 3.12.16, Pygame 2.6.1, NumPy 2.3.5, SDL-Dummy; ein
Drittanbieter-Deprecation-Hinweis je Testprozess. Native Windows-Ausführung,
physische Audioausgabe und Zielgeräte-FPS offen. Perspektivisch projizierte
2,5D-Komposition mit gewichteter 42 × 56 Texturverformung, drei illustrierten
Schlüsselposen und echten Anime-Schnitten; kein vollständiges 3D-Skelett.

---

**Historischer Stand: Version 10.6.1 – Aoi Cinematic 3.0**

| Gegenstand | Geprüfter Funktionsumfang |
| --- | --- |
| Choreografie | Fünf neue Renderer-Tests: Zeitkurve, Vollbildgrenzen, echte Posefolge, Tiefenebenen, deterministische Frame-Wiedergabe und Medien-Rückfall. |
| Integration | Sechs neue Tests: Kinoeffektton beginnt und endet mit Cut-in, Pause/Fortsetzen/Skip, keine doppelten Treffer, Sofort/Reduziert/andere Figur, Labor-Abbruch und Wiederholung. |
| Audio | Fünf neue Tests: beide Ogg-Dateien dekodierbar, exakte Zeitdauer, Pegel, separater Kanal, Lautstärke/Stumm, Pause und fehlende Medien. |
| Bestand | 184 alte Grafiken, 41 Stimmdateien/Dokumente, 16 Soundtrackdateien/Dokumente und vier Spieldatendateien byteidentisch zu Version 10.6. |
| Rendering | Echte englische Kampf-Screenshots der sechs Phasen; 216-Frame-Only-Benchmark unter Linux: Median 20,34 ms, Mittel 19,55 ms, p95 36,32 ms pro gerendertem Frame. Kein garantierter Vollspiel-FPS-Wert unter Windows. |

**292 unterschiedliche Tests erfolgreich** (276 bestehende, 16 neue).
Gruppen: 90 in 136,93 s, 69 in 154,27 s, 80 in 120,91 s,
48 in 58,62 s und 5 isolierte neue Renderer-Tests.
Linux, Python 3.12.16, Pygame 2.6.1, SDL-Dummy; ein Deprecation-Hinweis
je Testprozess. Native Windows-Ausführung, physische Audioausgabe und
unabhängige Hörprüfung offen. Keine vollständige Skelettanimation, sondern
illustrierte 2D-Pose-Keyframes und bewegte Laufzeit-Ebenen.

---

**Historischer Stand: Version 10.6 – Starlight Beginnings**

| Gegenstand | Geprüfter Funktionsumfang |
| --- | --- |
| Profile | Neue Spieler, Laden nach Namen, Fallunabhängigkeit, gemeinsame Ranglisten, Altstandmigration, atomare Wechsel und Schreibfehler, getrennte Einstellungen |
| Einstieg | Drei echte deterministische Übungen vor Level 1, Abbruch, Speicherfehler, keine Beute, Akademie-Hinweis, Expeditions-Einführung |
| Shop | Vier Booster, Preise 50/150/100/250, Zielauswahl für Astralsegen, kein Verbrauch bei Fehler oder Abbruch, unverändertes Ultimate-Limit |
| Festival und Album | Sieben saisonale Outfits inklusive drei exakter Nutzerdateien, 28 Outfits/90 Album-Einträge, rückwirkende Freischaltung, kein zweiter Bonus, 21 eigene Begegnungsmotive |
| Kino | Aoi 3,60/0,92/0 s, Pause, Skip, reduzierte Bewegung, Stimme einmal, sichtbare Treffer erst nach Kino, isoliertes Ultimate-Labor |
| Stimmen | 14 getrennte Ausschnitte aus drei bestätigten MP3-Aufnahmen, geprüfte Original-Prüfsummen, 14 verschiedene PCM-Daten, A/B-Auswahl, FIFO, Stumm und Rückfall ohne optionale Dateien |
| Dokumentation | Englische echte Spielscreenshots, Deutsche/Englische Texte, Herkunft und private Medienfreigabe dokumentiert |
| Paket | Nur Quellcode, Tests und lokale Spielmedien; keine EXE, Laufzeit, private Stimmprofile oder Spielstände. Die optionalen HeyGen-Aufnahmen sind nur zur persönlichen Evaluation enthalten; keine öffentliche Weitergabe ohne nachgewiesene Rechte. |

**276 Tests erfolgreich** (239 bisherige, 37 neue Fälle):
90 in 56,23 s, 69 in 64,57 s, 80 in 46,21 s, 37 in 25,59 s.
Linux, Python 3.12.16, Pygame 2.6.1, SDL-Dummy; pro Prozess ein
Drittanbieter-Deprecation-Hinweis. Alle vier Prüfgruppen bestanden.
Nach abschließender Renderer-Optimierung nochmals alle 8 Aoi-Kinotests bestanden.
Native Windows-Ausführung, physische Audioausgabe und unabhängige
Hörkontrolle bleiben offen. Neue HeyGen-Synthese nicht möglich
(Kontingent erschöpft); zurückgewonnene Ausschnitte statt neu vertonter
Ultimate-Namen.

---

**Historischer Stand: Version 10.5 – Echoes of Adventure**

| Gegenstand | Geprüfter Funktionsumfang |
| --- | --- |
| Expeditionen | Neun Tests: Migration, Routen-/Gefährtenfreischaltung, zwei Aufträge, echte Siege und Wiederholungen, Abbruch, atomare Speicherfehler, Ressourcengrenzen, sieben Fundstücke, UI |
| Album | Fünf Tests: 87 Einträge, Originalgrafiken, Freischaltungen, Wiedergabe ohne Änderung, Klickflächen, Sprachwechsel, Vollbild und EP-/Festival-Anzeige |
| Begegnungen | 21 erweiterte zweisprachige Szenen mit allen Antwortzweigen, Neun-Seiten-Navigation, unveränderte gespeicherte Wahl im Album, Textlayout. 588 neue Sprachzeilen auf vollständiges Passen geprüft. |
| Audio | Sechs unterschiedliche japanische Rufe, Ren-Fallback und Warteschlange; alle 16 Musikdateien und Musikdokumente bitgenau erhalten |
| Grafiken | Fünf Kapitel-CGs, sieben Fundstückbilder, reale Screenshots von Album, Expeditionen, Haven, Begegnungen und EP-Anzeige |
| Lieferung | Quellcode-ZIP ohne EXE, Windows-Runtime, private Sprachprofile oder Spielstände |

**239 unterschiedliche automatisierte Tests erfolgreich** (223 bisherige,
16 neue). Parallelgruppen: 90 bestanden in 184,64 s; 65 bestanden und 2
zunächst fehlgeschlagen in 181,61 s (vor finalen Anpassungen gesammelte
Haven-/Begegnungstests); 80 bestanden in 151,52 s. Die betroffenen
Haven-/Atlas-/Album-/Expeditionstests bestanden zusammen mit den anderen
gezielt wiederholten Fällen (16 in 35,03 s). Die finale Begegnungsprüfung
inklusive zweier zusätzlicher Tests bestand (3 in 12,33 s). Damit sind
alle 239 unterschiedlichen Fälle abgedeckt. Linux, Python 3.12.16,
Pygame 2.6.1 und SDL-Dummy-Treiber; je ein Drittanbieter-Deprecation-Hinweis.
Native Windows-Ausführung, physische Audioausgabe und unabhängige
Aussprachekontrolle sind nicht geprüft.

---

**Historischer Stand: Version 10.4 – Astral Ascension**

| Gegenstand | Geprüfter Funktionsumfang |
| --- | --- |
| Ultimates | Sieben deterministische Trefferformen, getrennte Ladungsleisten, zwei Aktivierungen gesamt, keine Zugkosten; normale Trefferwertung inkl. Kristall- und Bossschaden |
| Animation | Cut-in vor Treffer und Effekt, Pausensperre, reduzierte Bewegung, Reihenfolge der Stimmen; echte Spielfeldpositionen und Vorschau |
| Akademie | Sieben separat wiederholbare Übungen mit realem Modell, kein Profil-/Inventareingriff |
| Festivals | Vier Festepisoden, je drei Etappen, getrennte Rekorde, einmalige Prämien, Etappensperren, beide Sprachen, Rückkehr und Fortschritt |
| Garderobe | Vier saisonale Outfit-Varianten, Vorschau, Freischaltung, Auswahl und spielstandübergreifende Avatare, Story in Standardkleidung |
| Musik | 4 neue musikalische Schleifen und 7 individuelle Stimmen erfolgreich dekodiert; SDL-Mixer, Warteschlange, Fallbacks und separater Effektkanal |
| Balance | 200 simulierte Kampagnenpartien: ab Level 5 erreichte jede untersuchte Partie mindestens eine volle Ultimate. Alle 12 Festetappen in je einem Testlauf gewonnen; Winteretappen 2/3 erhielten danach vier zusätzliche Züge. Keine statistische Garantie für alle möglichen Zufallsfelder |
| Grafik | Tatsächliche Pygame-Screenshots mit isolierten Demonstrationsprofilen, Kontrolle von Normalkampf, Bossarena, Ultimate-Labor, Festivalmenü, Garderobe und Ergebnis |
| Lieferung | Quellcode, Medien und Tests; keine EXE, Windows-Laufzeit oder privaten Spielstände |

**Abnahmeprotokoll:** 223/223 Tests bestanden (188 bisherige, 35 neue).
Drei abschließende parallele isolierte Prozesse: 90 + 67 + 66 Tests in
160,88 s, 167,92 s und 124,28 s unter Python 3.12.16 / Pygame 2.6.1 /
Linux mit SDL-Dummy-Treibern. Je eine Deprecation-Warnung eines
Drittanbieter-pytest-Plugins, keine Fehlschläge.
Native Windows-Ausführung, physische Audioausgabe sowie unabhängige
Hörbeurteilung der neuen Musik und Stimme bleiben offen.

---

# Historischer Abnahmestand v10.3

**Stand: Version 10.3 – Astral Triumph**

| Gegenstand | Geprüfter Funktionsumfang |
| --- | --- |
| Kostümwahl | Drei Vorschauen, exakte Auswahl, Sperre, Speichern und erneutes Laden, kleine Avatare und große Porträts; Standardsymbole im Brett |
| Story | 216 Dialogzeilen, 42 Porträtvarianten, feste Mimikregie, fehlende Bilder, unveränderte Standardkleidung, Deutsch/Englisch |
| Sieg | Tatsächliche Punkt-, Stern-, Rekord- und XP-Werte; sequenzielle Sternklänge; Ressourcenlimit; keine doppelte Gutschrift |
| Navigation | Weltkarte, nächstes freigeschaltetes Level, Wiederholen, Niederlagen, Kampagnenende, drei Zusatzmodi |
| Stabilität | Fehlgeschlagene Speichertransaktion, Gameplay-Regression, reduzierte Bewegung, wiederholte Pygame-Initialisierung |
| Grafik | Wirkliche Pygame-Screenshots von Sieg, Wächter-Sieg, Garderobe und Story; eigene Motive ohne fest eingebettete UI-Werte |
| Lieferumfang | Nur Quellarchiv. Keine EXE, Windows-Laufzeit oder privaten Spielstände. |

**Abnahmeprotokoll:** 188/188 Tests bestanden (157 bestehende, 31 neue).
Drei parallele isolierte Prozesse: 55 + 72 + 61 Tests, 153 Sekunden
Wandzeit, Python 3.12.16 / Pygame 2.6.1 / Linux mit SDL-Dummy-Treibern.
Je eine Deprecation-Warnung eines Drittanbieter-pytest-Plugins, keine
Fehler. Native Windows-Ausführung und physische Audioausgabe sind nicht
getestet. In der Entwicklung wurde ein beim Pygame-Neustart ungültiger
global gecachter Font erkannt und auf instanzgebundene Schriftobjekte
umgestellt; die vollständige anschließende Testsuite war erfolgreich.

---

# Historischer Abnahmestand v10.2

**Stand: Version 10.2 – Living Bonds. Automatisierte Abnahme bestanden.**

| Gegenstand | Geprüfter Funktionsumfang |
| --- | --- |
| Bindungsmodell | 21 individuelle Begegnungen, Kampagnenfreischaltung, Entscheidungen und Wiederholungen ohne erneute Progression |
| Beziehungsauswahl | Freiwillige, reversible Romantik für fünf Figuren; Aoi/Yuki freundschaftlich, bestehender Kanon bleibt |
| Kostüme | Sieben Grundmotive und 14 eigene Ausdrucksillustrationen; Freischaltung nach zweitem Moment, Fest- und Bindungsoutfit gegenseitig exklusiv |
| Speicherstand | Migration v10.1, beschädigte optionale Felder, atomare Änderungen und Rollback bei Speicherfehler |
| Haven | Vier Tagesphasen, Wetterinterpolation, reduzierte Bewegung, Stadtbeleuchtung nur bei gebauten Gebäuden, begrenzte Chibi-Bewegung |
| Bedienung und Lokalisation | Maus, Tastatur, beide Sprachen, feste Klickflächen, Dialoggrenzen und sichere Abbrüche |
| Start | Originalmotiv zwei Sekunden vor Eingabe, keine durchgereichten Eingaben |
| Integration | Altes Gameplay, Akademie, Boss- und Sound-Events unverändert; vollständige Testsuite | 
| Distribution | Nur Quellarchiv, keine EXE oder Windows-Laufzeit |

Die unabhängige QA hat 22 neue Modell- und UI-Tests erfolgreich durchgeführt.
Die vollständige integrierte Abschlussprüfung nach Korrektur des EP-Sprachlabels
hat **157/157 Tests** bestanden (127 bestehende und 30 neue). Fünf isolierte
parallele Testprozesse, Python 3.12.16 / Pygame 2.6.1 / Linux, SDL-Dummy-Video
und -Audio: 55 + 35 + 18 + 19 + 30 Tests, insgesamt 74 Sekunden Wandzeit.
Je Prozess eine Deprecation-Warnung eines Drittanbieter-pytest-Plugins, keine
Fehler. Native Windows-Ausführung und physische Audioausgabe sind nicht geprüft.

---

# Historischer Abnahmestand v10.1

**Stand: Version 10.1 – Astral Awakening. Automatisierte Abnahme bestanden.**

## Abnahmepunkte Version 10.1

| Gegenstand | Geprüfter Funktionsumfang |
| --- | --- |
| Normalkampf | Tatsächliche 64 Brettfelder, korrekt getroffene Bedienzonen, echte Ziele/Züge/Sterne/Werkzeugbestände |
| Wächterarena | Reale Lebenspunkte, Phase, Angriffswarnung und Sieg; keine Fake-Werte |
| Startbild | Originalmotiv + Logo, eine Sekunde vor Name; keine durchgereichten Eingaben |
| Filmsequenzen | Einmalig; Auftakt erst bei sichtbarem Kampf, Sieg nach vorherigen Effekten; Pause und Reduced Motion respektiert |
| Spezial-VFX | Ursprünge entsprechend tatsächlicher Brettposition in beiden Layouts |
| Darstellung | Beide Sprachen, alle 20 Level, Zusatzmodi, Textgrenzen und Bewegungsreduktion |
| Regelkontinuität | Keine neue Regel, keine Balanceänderung oder Spielstandmigration |
| Distribution | Nur Quellarchiv, keine EXE oder eingebettete Laufzeit; CRC und SHA256-Dateivergleich |
| Native Windows-Prüfung | Nicht in der Entwicklungsumgebung verfügbar |

**Gesamtsuite:** 127 Tests bestanden (108 bestehende, 19 neue Fälle) in
103,08 Sekunden unter Linux/Pygame mit SDL-Dummy-Treibern. Eine
Deprecation-Warnung eines Drittanbieter-pytest-Plugins, keine Fehlschläge.
Physische Audioausgabe und native Windows-Ausführung bleiben ungetestet.

---

# Historischer Abnahmestand v10.0

**Stand: Version 10.0 – Living Haven, Atlas & Heroes. Automatisierte Abnahme bestanden.**

## Abnahmepunkte Version 10.0

| Gegenstand | Geprüfter Funktionsumfang |
| --- | --- |
| Stadt-Hub | Sechs echte anklickbare Bauplätze, Gebäude- und Profilwerte aus Spielstand, Animationen unter Reduced Motion abgeschaltet oder begrenzt |
| Weltatlas | 20 tatsächliche Levelknoten, Auswahl und Start, tatsächliche Levelziele/Bestwerte/Sterne, Sperren, vorhandene Navigation |
| Heldendashboard | Sieben individuell dargestellte Figuren, Auswahl, vorhandene Talente, Story, Kostüme und Avatar |
| Bedienung und Lokalisation | EN/DE, Maus/Tastatur, Rückkehr, Textgrenzen, reduzierte Bewegung |
| Regelkontinuität | Keine neue Mechanik, kein Level- oder Balancewechsel; gespeicherte Ressourcen, Talente und Fortschritt unverändert |
| Regression | 55 Akademie-Lektionen, Story, Stimmen und vorhandene Spielaktionen |
| Paket | Vorhandene v9.1 Windows-x64-Runtime, aktuelle Quelldateien, CRC und SHA-256-Dateivergleich |
| Native Windows-Prüfung | Nicht in der Entwicklungsumgebung verfügbar |

**Gesamtsuite:** 108 bestanden, 92,06 s (90 bestehende + 18 neue Tests),
Python 3.12.16 / Pygame 2.6.1, Linux, SDL-Dummy-Audio und -Video. Eine
Deprecation-Warnung eines Drittanbieter-pytest-Plugins, keine Testfehler.
Ein ergänzender Test der angepassten Talentpunkt-Beschriftung in Deutsch und
Englisch war erfolgreich (1 bestanden). UI-Spezialprüfungen deckten
wiederholte Pygame-Initialisierung, nicht überlappende Klickflächen,
tatsächliche Datenwerte, Textgrenzen, Navigation und Reduced Motion ab.
Die Designkonzepte gelten als Referenz, nicht als pixelidentische Vorlage.
Physische Audioausgabe und native Windows-Ausführung blieben ungetestet.
Die vorherige QA-Dokumentation bleibt nachstehend als historischer Stand
erhalten.

---

# Historischer Abnahmestand v9.1

**Stand: Version 9.1 – Academy & Combat Polish. Automatisierte Abnahme bestanden.**

## Teststand

| Gegenstand | Ergebnis |
| --- | --- |
| Gesamtsuite | **90 bestanden** im Lead-Testlauf (37,61 s) und unabhängigen QA-Testlauf (38,36 s) |
| Warnungen | Eine Deprecation-Warnung eines Drittanbieter-pytest-Plugins im Lead-Lauf |
| Umgebung | Linux-Entwicklungsumgebung, Python 3.12, Pygame 2.6.1, SDL-Dummy-Video-/Audiotreiber |
| Kampagne und Story | 20 Level, 22 stabile Szenen-IDs (15 Hauptszenen, sieben Stadtgespräche), 216 zweisprachige Dialogzeilen |
| Akademie | 55 Lektionen, davon sieben kombinierte Erzeugungs-/Aktivierungslektionen auf demselben fortgeführten Brett |
| Modellprüfung | 620 Modellaktionen, zehn Wiederholungen der vollständigen Lernsequenzen |
| Kombinationsdarstellung | Tatsächliche zwei Teilnehmer, auch im Folgeeffekt und bei gleichartigen Figuren |
| Originalmusik | Eclipse of the Guardians neu komponiert, 168 BPM, 85,714 s |
| Zusätzliche Grafik | Festkostüm-Atlas mit sieben eigenständigen Posen und Rückfalldateien |
| Native Windows-Prüfung | Ausstehend; physische Audioausgabe ebenfalls nicht geprüft |

## Abnahmepunkte

- Kombinierte Lektionen: Erzeugung und anschließende Aktivierung derselben
  Spezialfigur. Keine Lernerfolge für Vorführungen, nur für erfolgreiche
  eigenständige Aufgaben. Bei Neustart, Verlassen oder Fehlschlag keine
  unbeabsichtigte Änderung an Kampagne oder Wirtschaft.
- Save-Migration: Die Meisterschaft einer zusammengelegten v9.0-Kraft nur
  bei beiden früheren abgeschlossenen Teilaufgaben übernehmen.
- Spezialkräfte: Tatsächliche Teilnehmer der direkten Paar- und Teamangriffe,
  korrekte Darstellung im Cut-in und Folgeeffekt; alte Animationstaktung
  und schlanke Darstellung bei reduzierter Bewegung bleiben bestehen.
- Hinweise: Kein veralteter Hinweis nach einer durch Power-ups vorgenommenen
  Feldänderung. Erst aus dem aktuellen Modell einen neuen Zug auswählen.
- Onboarding: Academy und Zugang zur Talentübersicht deutlich erklären,
  Text innerhalb der sichtbaren Tutorial-Fläche.
- Neue Musikdatei: Dekodierung, Loop und Kontextwechsel. Physische
  Windows-Audioausgabe bleibt offen; siehe `medien/musik/QUELLE-BOSS.txt`.
- Neue Festkostüme: Alle sieben Atlaspositionen, Figurenidentität und Fallback.
- Portable: vorhandene v9.0-Laufzeit mit aktuellen Dateien, CRC und
  SHA-256-Dateivergleich; kein nativer Windows-Start.

Historisch: Die v9.0-Testsuite hatte 73 bestandene Fälle. Die v9.1-Prüfung
umfasst 90 bestandene Fälle in beiden Läufen. Bereits gelesene Story-Szenen
bleiben abgeschlossen, ihre erweiterten Dialoge lassen sich freiwillig
über das Story-Archiv noch einmal lesen. Eine grundlegende UI-Neugestaltung
ist nicht Gegenstand dieser Abnahme.

## Testbefehle

Vom Projektstamm in der eingerichteten Python-/Pygame-Umgebung:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Headless Linux:

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest -q
```

Automatisierte Tests sind keine Garantie absoluter Absturzfreiheit oder
Spielbalance aller zufälligen Bretter. Bestehende Spielstände vor einem
Versionswechsel sichern.
