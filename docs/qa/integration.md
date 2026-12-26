# Integration und technische Abnahme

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
