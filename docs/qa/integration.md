# Integration und technische Abnahme

**Stand: Version 11.3 – Living Astral World: Living Companions**

| Prüfbereich | Funktionsumfang und Prüfmethode |
| --- | --- |
| Tagesabläufe | 21 neue Originalposen für Morgen/Abend/Nacht, sieben Aktivitätsbeschreibungen pro Phase; Fußanker, Alpha, Beleuchtung, reduzierte Bewegung, Fallbacks sowie Darstellung im tatsächlichen Spielrenderer geprüft. Die ursprünglichen Tagposen und Gruppenszenen bleiben. |
| Bindungen | Vier Stufen je Figur, deutsche/englische Varianten, tatsächliche abgeschlossene Begegnungen statt EP, explizite Beziehungspfadwahl, Wiederholung, profilbezogener Neustart und Textgrenzen in HUD, Gespräch und Heldenprofil geprüft. |
| Persönliche Gespräche | Sieben optionale Dialoge mit je zwei Antworten; Zeit/Vertrautheit/Fortschritt, Dialognavigation, Eingabesperre, Layout und unveränderte Save-Bytes geprüft. |
| Stadtleben | Sechs Berufsrollen/Alltagsaktivitäten nach Ausbau, fünf Besuche und fünf Stadtspuren nach abgeschlossenen Bosslevels. Gezielte Tests zu Fallbacks, Darstellung, Modalzuständen, Eingaben, sauberen Speicherständen und Profilwechsel. |
| Medien | 343 von 344 bisherigen Mediendateien byteidentisch; nur GRAFIKEN.md um neue Provenienz ergänzt. Sämtliche vorhandenen Bild- und Audiodateien unverändert. Vier neue Originalbildatlanten. Keine neuen Sprachaufnahmen. |
| Bildschirmbilder | Zehn englische 1280×720-Screenshots aus dem tatsächlichen Renderer mit separatem Demonstrationsprofil (Ausbau, Bindungen und abgeschlossene Levels ausschließlich in diesem Testprofil). |
| Animationsvorschau | 30 Sekunden, 1280×720, 24 Bilder/s, zeitgesteuerter echter Spielrenderer mit inszenierten Szenenwechseln und vorhandener Originalmusik Azure Reverie. Kein Echtzeit-FPS-Mitschnitt und kein Hörtest des Spielaudiomixes. |

### Regression

Python 3.12.16, Pygame 2.6.1, Linux, SDL-Dummy (Video/Audio).
Vollständige Sammlung: 497 Fälle in 56 Dateien (40 zusätzliche Fälle gegenüber 11.2),
verteilt auf drei disjunkte Gruppen mit 166 / 166 / 165 Fällen.

Die drei Gruppen ergaben 166/166, 166/166 sowie 164/165 (241,49 / 169,43 / 231,57 s). Der einzige Alt-Test erwartete im Heldenprofil noch den zuvor gezeigten unveränderlichen narrativen Satz. Seine Sollprüfung wurde an die neue Begrüßungsfunktion angepasst; die Überprüfung der Textgrenzen, Texte je Figur/Sprache und unveränderter Speicherdaten bleibt bestehen. Abschließende gezielte Wiederholung dieses Tests: 1/1 bestanden (5,96 s). **Damit 497 unterschiedliche bestandene Testfälle.** Je eine bekannte externe Pytest-Plugin-Deprecation-Warnung pro Gruppe und gezieltem Wiederholungslauf.

Keine native Windows-Ausführung, physische Audioprüfung oder neue FPS-Messreihe.

---

**Historischer Stand: Version 11.2 – Living Astral World: Haven Moments**

| Prüfbereich | Funktionsumfang und Prüfmethode |
| --- | --- |
| Gruppenleben | Vier Original-Spriteduos mit je zwei Posen, tatsächliche Alpha-Frames und feste Fußpunkte; Nachtlicht, Bounds, reduziert, beschädigte/fehlende Atlanten und exakte Klickmasken getestet. Mondmarkt-Anker nach visueller Prüfung korrigiert. |
| Ereignissystem | Kampagnenabhängige Auswahl, Ruhe-/Aktivphase, Vor-/Zurück und Escape, beide Sprachvarianten inkl. Textbreite, Modalschutz, Profilwechsel, reduzierte Bewegung und unveränderte Save-Bytes geprüft. |
| Vordergrundverkehr | Wechselnde Flugrouten, Bildschirmgrenzen, Flügelphasen, Segelbewegung, Tiefenskalierung und ruhige reduzierte Ansicht; im realen Pygame-Renderer überprüft. |
| Einstellungen | Alte Vorschauklicks und A/H-Kürzel rufen keinen Sprachkanal auf; alter Variantenstatus bleibt erhalten. Echter Ein-/Aus-Schalter, persistierte Lautstärken, Kinomodus, beide Sprachen, Credits, Profilwechsel geprüft. |
| Bestand | 341/342 bisherige Mediendateien byteidentisch; nur GRAFIKEN.md ergänzt. Genau zwei neue Originalbildatlanten. Keine Änderung der bestehenden Audio-Bytes, keine neue Sprachsynthese. |
| Vorschau | 32 Sekunden, 1280×720, 24 Bilder/s, zeitgesteuerter echter Spielrenderer mit gekürzten Ruhezeiten und separatem bestehenden Track Azure Reverie. Kein Echtzeit-FPS-Mitschnitt, kein Hörtest des Spielaudiomixes. |

### Regression

Python 3.12.16, Pygame 2.6.1, Linux, SDL-Dummy (Video/Audio).
Vollständige Sammlung zum Start des Regressionslaufs: 453 Fälle in 52 Dateien.
Drei disjunkte Gruppen mit je 151 Fällen: 151/151, 151/151 und 151/151;
Laufzeiten 197,48 / 147,18 / 195,27 Sekunden. Danach finaler gezielter Lauf
über die vier neuen Testdateien mit korrigiertem Mondmarkt-Anker und vier
zusätzlichen Maskentests: 27/27 bestanden (9,66 s). Damit 457 unterschiedliche
bestandene Fälle; drei bekannte Pytest-Plugin-Deprecation-Warnungen im
Regressionslauf, eine im gezielten Lauf. Kein nativer Windows-Test und keine
physische Audioprüfung. Keine neue FPS-Messreihe.

---

**Historischer Stand: Version 11.1 – Living Astral World: Haven Streets**

| Prüfbereich | Funktionsumfang und Prüfmethode |
| --- | --- |
| Yuki und Kai | Zwei originale Körperposen pro Figur; Hände/Blick mit Buch bzw. Pflanze abgestimmt. Ortsfeste Fußpunkte, unveränderte Klickflächen; Topfunterkante und Schatten bleiben am identischen Bodenpunkt. Vermisste Grafiken führen zu ruhigem Rückfall. |
| Bewohner & Verkehr | Vier Bewohner; Schritt-Keyposes, zeitbasierte Wege, Haltepausen, Laufrichtung, Fähr-Anflug, Halt, Fracht, Ausfahrt; alle Atlaszellen im echten Renderer, deterministische reduzierte Bewegung und unveränderte Spielstandsbytes geprüft. |
| Stadtrundgang | Drei Orte, je Detailansicht, Kamera unterbrechbar, sofortige reduzierte Bewegung, Maus-/Tastatur, Sicherheitsabgrenzung, Profilreset, Ambience. Je Sprachvariante zwölf Ansichts-/Atmosphärenkombinationen gerendert. |
| GUI | Neue Menüaktion inklusive Tastaturfokus und echter Navigation; unveränderte bestehende Indizes und Beenden weiterhin unterster sichtbarer Menüpunkt. Englische Screenshots aus tatsächlichem Spielprofil mit Entwickler-Bauausbau. |
| Bestand | 338 der 339 bisherigen Mediendateien byteidentisch; nur die Medien-Dokumentation wurde ergänzt. Bestehende Grafiken und Audio, insbesondere alle 21 finalen Sprachaufnahmen und spiel/audio.py, unverändert. |
| Vorschau | 1280 × 720, 24 Bilder/s, 32 Sekunden, über echte Mausaktionen gerenderte zeitbasierte Welt inkl. Ortswechsel, Detailansicht sowie Nachtwahl. Offline-Video mit dem bestehenden originalen Track Azure Reverie, kein FPS-Mitschnitt und kein Hörtest des Spielaudiomixes. |

### Regression

Vollständige Sammlung: 430 Fälle in 48 Testdateien, 17 neue Fälle
gegenüber 11.0. Ausgeführt in drei disjunkten, parallel laufenden
Dateigruppen (144/143/143 Fälle, getrennte temporäre Verzeichnisse,
SDL-Dummy-Video/Audio). **430 bestanden, 0 fehlgeschlagen**;
je eine bekannte externe Pytest-Plugin-Deprecation-Warnung, keine
Programmfehler. Laufzeiten 176,61 / 128,58 / 190,80 s.
Keine native Windows-Ausführung.

### Renderer-Vergleich

Gleiche Umgebung und vollständig ausgebaute Demonstrationsstadt, 1280×720,
Linux, Python 3.12.16, Pygame 2.6.1, SDL-Dummy; nacheinander Version 11.0
aus dem Originalarchiv und 11.1. Je 72 gemessene Hauptmenü-Zeichenframes
nach 12 Aufwärmframes; keine Fensterpräsentation und kein Videoencoding.
Zeitintervalle in ms (Median / p95, kleinere Werte besser):

| Phase | 11.0 | 11.1 |
| --- | ---: | ---: |
| Tag / klar | 23,03 / 31,80 | 22,95 / 32,20 |
| Abend / klar | 27,51 / 50,16 | 27,67 / 40,06 |
| Nacht / klar | 21,49 / 30,86 | 22,11 / 42,52 |
| Nacht / Regen | 26,75 / 64,21 | 26,43 / 36,33 |

Die zusätzlichen Bewohner, Fährbewegungen und Posen halten den Median in
dieser Stichprobe annähernd auf dem vorherigen Stand; p95 schwankt
lastabhängig. Das ist keine Garantie für native 60 FPS auf Windows und
kein separater Benchmark des Stadt-Rundgangs.

Die Rundgang-Detailkamera vergrößert den tatsächlichen 1280×720-Renderer. Bei stärkerem Zoom wird die Darstellung etwas weicher; kein echter 3D-Spaziergang oder Vollbild-Neurendern auf höherer Detailstufe. Neue Stadtaktivitäten und Fracht sind rein visuell und verändern weder Stadtwirtschaft noch Story, Beziehungen oder Spielstandschema.

---

## Historische Version 11.0 – Astral Haven Alive

**Stand: Version 11.0 – Living Astral World: Astral Haven Alive**

| Bereich | Geprüfter Funktionsumfang |
| --- | --- |
| Stadtleben | Lokale deterministische Materialanimation von vier Materialtypen, Wasser, Blätter/Blütenkronen, Banner, Teiche, Fontäne, Lebewesen und Luftschiffe; sechs gebaute Häuser und sieben individuelle Tätigkeitseffekte. Acht neue Requisiten, unveränderte Baulogik, Originalgrafiken und Hitboxen. |
| Interaktion | Alle sieben persönliche Gespräche Tag/Abend-Nacht in beiden Sprachen, Rückfrage, Heldenprofil und Bindungsportal; 56 Textvarianten auf tatsächlichen Bildschirmumbruch geprüft. Keine Spielstandsänderung durch Gespräch oder Rendern. |
| Kamera | Hin- und Rückfahrt zur angewählten Gebäudeverwaltung, keine sich verschiebenden Eingabeflächen, gesperrte Fremdeingaben, Enter/Leertaste, Escape und reduzierte Bewegung. Namensschilder während der Fahrt nicht vergrößert. |
| Tageszeit und Atmo | Automatik/Morgen/Tag/Abend/Nacht, gültige und migrierte profilbezogene Einstellungen, unabhängiges Wetter, drei Ogg-Loops, Crossfade und dedizierte Kanäle. Fehlende Medien, Mute, Lautstärke und Ende beim Menüwechsel geprüft. |
| Entwickler | Alle 20 Level und 22 Story-Sequenzen einschließlich Stadtgespräche und Kapitelillustrationen; alte Entwicklerprofile wiederholbar; kein vorgetäuschter Sieg, keine Belohnungen, keine Bindungs-, Lese- oder Storyabschlussmarkierung. |
| Ren | Laufzeitverstärkung 1,62 statt 1,35; .92 Spitzenpegelgrenze erhalten, nur konkurrierende Effekte während Rens Ruf zusätzlich gedämpft. Default relativ zum Effekt etwa +2,7–3,0 dB. PCM-Mischung Stimme + Effekte Full/Quick/Instant ohne Musikphase, höchster geprüfter Peak .9801 FS. |
| Bestand | 229 bisherige Grafiken, 26 Dateien des finalen Stimmarchivs (inklusive aller 21 WAVs) und 16 Musik-/Dokumentdateien byteidentisch zur Version 10.9. Credits enthalten. |

### Regression

Vollständiger Lauf: 412 bestanden, ein älterer Test-Dummy für Audiokanäle akzeptierte das neue pygame-Argument `loops` nicht. Nach Anpassung des Dummys (kein Produktionscode geändert) wurden alle 28 Fälle aus `test_v8_1.py` und `test_haven_interaktion_v110.py` erfolgreich erneut ausgeführt. Damit sind alle 413 unterschiedlichen Fälle bestanden. Zwei externe Warnungen im Gesamtlauf (pytest-Plugin-Alias und einmaliges fc-list-Timeout), eine Plugin-Warnung beim Nachtest.

### Leistungsprüfung

1280 × 720 reine Hauptmenü-Zeichenmessung, voll ausgebaute Demonstrationsstadt,
je 90 Messframes nach 12 Aufwärmframes; Linux, Python 3.12.16,
Pygame 2.6.1, NumPy 2.3.5, SDL-Dummy, parallel zum Regressionslauf
und ohne Fensterpräsentation oder Videoencoding:

| Phase | Median (ms) | p95 (ms) |
| --- | --- | --- |
| Tag / klar | 21,72 | 32,05 |
| Abend / klar | 21,31 | 29,70 |
| Nacht / klar | 26,13 | 55,81 |
| Nacht / Regen | 27,99 | 52,69 |

Die aufwändigeren lokalen Materialanimationen aktualisieren ihre Patches mit
25 Keyframes pro Sekunde, gecacht und deterministisch; der Hauptloop bleibt
auf 60 Hz ausgerichtet. Gegenüber 10.9 entstehen zusätzliche Zeichenkosten.
Diese Stichprobe ist hardware- und lastabhängig; keine 60-FPS-Garantie auf
dem Windows-Rechner. 
Die 28-sekündige Vorschau nutzt echte Spielrenderer-Frames des
vollständig ausgebauten Demonstrationsprofils und einen Offline-Mix aus
bestehender Musik, protokolliertem Laufzeit-Ambiente und Hanas Begrüßung.
Sie ist kein Echtzeit-FPS-Mitschnitt. Alle drei Ogg-Loops wurden dekodiert,
auf Pegel und Übergang geprüft; physisches Hören und native Windows-Ausführung
bleiben offen.

---

## Historische Abnahme: Version 10.9 – Living Astral World: Depth Trial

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
