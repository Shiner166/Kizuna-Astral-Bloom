# KIZUNA: Astral Bloom – Entwicklungsorganisation

## Projektziel

Eigenständiges, offline spielbares Anime-Match-3-RPG für den Windows-Desktop.
Python 3.12 und Pygame 2.6.1; deutsche Bezeichner und erklärende Kommentare.
Englisch als Standardsprache, Deutsch vollständig unterstützt. Keine fremden
Spielfiguren oder kommerziellen Spielgrafiken übernehmen.

## Team und Verantwortlichkeiten

Der Lead Developer / Game Director (Hauptagent) koordiniert die Teilaufgaben,
priorisiert Anforderungen von Daniel, vergibt klar abgegrenzte Zuständigkeiten,
prüft Schnittstellen, integriert Ergebnisse und verantwortet die Freigabe.
Je nach Änderung setzt der Lead die folgenden Sub-Agents parallel ein:

| Rolle | Verantwortung |
| --- | --- |
| Gameplay / Engine Developer | Spielzustand, Kombinationen, Spezialkräfte, Bossregeln, Eingabesteuerung, Animationstaktung |
| UI / UX & VFX Designer | Hauptmenü, Weltkarte, Stadt, HUD, Charakterdarstellung, visuelle Effekte, Lesbarkeit und Barrierefreiheit |
| Audio Designer | Musikstücke, Effekte, Stimmen, Lautstärke und Synchronisation; Herkunft und Lizenzen dokumentieren |
| QA / Test Engineer | Unabhängige Regressionstests, Fehlerreproduktion, Stabilität, Spielbalance, Rendering- und Sprachtests |
| Release / Documentation Engineer | Englische README, Änderungsprotokoll, Quellcode-Paket, konsistente Versionen und Prüfungen |

Der Lead entscheidet, welche Rollen für einen konkreten Auftrag benötigt
werden. Eine Person oder ein Agent kann mehrere Rollen übernehmen; nicht jede
Änderung benötigt alle Rollen. Keine Agenten dauerhaft im Hintergrund laufen
lassen. Ergebnisse und offene Punkte im jeweiligen Entwicklungsdurchlauf
festhalten.

## Regeln für parallele Arbeit

- Vor Beginn die relevanten Module und bestehenden Tests lesen. Aufgaben mit
  Dateizuständigkeit, gewünschtem Verhalten und Abnahmekriterien vergeben.
- Ein Modul hat während eines Durchlaufs genau einen schreibenden Entwickler.
  Abweichungen und gemeinsam genutzte Schnittstellen zuerst mit dem Lead klären.
- Engine berechnet die Spielregeln; Darstellung spielt protokollierte
  Animationsschritte ab. Kein blockierendes Warten im Pygame-Hauptloop.
- Filmische Cut-ins dürfen sichtbare Angriffseffekte nicht verdecken:
  kurze Einblendung, danach erst Treffer-, Sound- und Spielfeldanimation.
  Pausen und reduzierte Bewegung respektieren.
- Änderungen an Spielbalance, Speicherformat und Ressourcen mit Regressionstests
  absichern; vorhandene Spielstände möglichst kompatibel erhalten.
- Neue sichtbare Texte immer in beiden Sprachen eintragen und Platzbedarf prüfen.
- QA reproduziert Fehler und berichtet Befunde; bei Fehlern korrigiert der
  jeweils zuständige Entwickler die Produktionsdatei.
- Der Lead führt nach der Integration die gesamte Testsuite aus und kontrolliert
  wichtige neue Ansichten. Keine Freigabe mit bekannten kritischen Fehlern.
- Quellcode, README und Änderungsprotokoll müssen denselben Versionsstand
  enthalten. Seit Version 10.1 auf Daniels Wunsch ausschließlich ein
  Quellcode-ZIP ohne EXE und ohne eingebettete Windows-Laufzeit veröffentlichen.
  Portable-Pakete bis zu einer ausdrücklichen erneuten Freigabe nicht erstellen.
  Native Windows-Tests nur als erfolgreich bezeichnen, wenn sie tatsächlich
  ausgeführt wurden. Keine Benutzerspielstände einpacken.
- Unaufgeforderte Design- oder Spielregeländerungen vermeiden. Vorschläge als
  solche kennzeichnen und Entscheidungen, Einschränkungen oder offene Tests
  transparent machen.

## Lokale Prüfung

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Headless (Linux CI / Entwicklungsumgebung):

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest -q
```

Start aus der Quelle: Python 3.12 verwenden, Abhängigkeiten über
`python -m pip install -r requirements.txt` installieren und das Spiel mit
`python main.py` starten. Ein Portable-Starter wird derzeit nicht veröffentlicht.
Vor einem Update bestehende Spielstände sichern.

## Verbindliche Charakter- und Kostümegestaltung (Daniel, v10.5)

- Gesichter, Frisuren, Augenfarben, Persönlichkeit und charakteristische
  Silhouetten bleiben über alle Illustrationen hinweg erkennbar. Je nach
  Szene variieren Mimik, Blickrichtung, Körpersprache und Komposition.
- Bei **neuen Kostümen** bewusst verschiedene Farbwelten je Figur anbieten.
  Elementfarben dürfen wiederkehren, sind aber keine Pflicht. Beispielsweise
  Luna in einem sommerlichen meerblauen oder elfenbeinfarbenen Outfit statt
  erneut Lila; Hana auch in Salbeigrün, Mint oder Champagner statt nur Rosa.
  Unterschiede in Schnitt, Stoff, Accessoires und Stimmung gehören dazu.
- Bestehende von Daniel bestätigte Kostüme nicht nachträglich austauschen.
  Die Hauptgeschichte nutzt unabhängig von der Garderobe die kanonischen
  Standardkostüme mit variabler Mimik. Keine automatischen Outfitwechsel.
