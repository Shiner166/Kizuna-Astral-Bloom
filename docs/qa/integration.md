# Integration und technische Abnahme

**Stand: Version 10.4 – Astral Ascension**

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
