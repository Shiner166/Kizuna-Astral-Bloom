# Astral Academy – Lernprinzip und technische Umsetzung

**Stand: Version 9.1 – Zweischritt-Kurse implementiert und automatisiert geprüft.**
Die ursprünglichen Entwürfe im Gemini-Briefing (v8.1) sind historische
Anforderungen. Maßgeblich für die tatsächlich vorhandenen Lektionen sind
`spiel/akademie.py` und die Regressionstests.

## Lernprinzip

Die frei wiederholbare Akademie bietet eine optionale Vorführung auf einem
vorbereiteten Spielbrett. Nach einer kurzen Ergebnisansicht wird das Brett für
den eigenen Versuch zurückgesetzt. Bei den sieben Einzelkräften folgen Erzeugung und Aktivierung auf demselben Modellzustand: Die erzeugte Spezialfigur bleibt auf dem fortgeführten Brett. Beide Teilaktionen müssen erfolgreich sein. Eine passende vollständige Modellaktion oder -sequenz führt zum Lernerfolg; Hinweise können ein- und ausgeschaltet werden. Restart, Auswahl und
Verlassen sind ohne Kosten möglich.

| Lernblock | Anzahl | Implementierter Umfang |
| --- | ---: | --- |
| Grundlagen | 3 | Normaler Dreiertausch, Kristallsiegel, Dreifachkaskade; Rückmeldung bei ungültigem Zug |
| Erzeugen + aktivieren | 7 | Jede der sieben Einzelkräfte erstellen und danach auf demselben Brett einsetzen |
| Kettenreaktionen | 2 | Kettenreaktion und indirekte Aura |
| Kraftkombinationen | 28 | Alle ungeordneten Paarvarianten (sechs zugrunde liegende Regelklassen) |
| Teamkräfte | 4 | Vier tatsächliche Partnerkombinationen |
| Power-ups | 3 | Hammer, Zeitkristall und Sternenwirbel |
| Wächter-Training | 8 | Angriffswarnung, Schwäche-/Magie-Abwehr, Fehlschlag, Fluch, Schild, Phasenwechsel und Sieg/Bonus |

Die konkrete Aufgaben-ID und Modellprüfung entscheiden über den Lernerfolg. Der geprüfte Katalog umfasst 55 Lektionen: 48 Einzelaktionen und sieben Zweischritt-Sequenzen, insgesamt 62 erforderliche Modellaktionen.

## Deterministischer Trainingsdatensatz

Anders als der ursprüngliche Vorschlag einer separaten JSON-Fixture-Datei
verwendet dieses Release deklarative, vorbereitete Übungsstände direkt in
`spiel/akademie.py` (Datenklasse `AkademieLektion`). Sie besitzen stabile IDs,
8×8-Felder (Typen 0–6), Spezialmarkierungen, Hindernis- und Bosszustände,
vorgesehene Modellaktionen mit passenden Ergebnisprüfungen. Koordinaten
sind nullbasiert `[zeile, spalte]`. Jede Wiederholung baut das unabhängige
Modell und dessen Nachfüllzufall neu auf.

Vorführung und eigener Versuch benutzen dieselben echten
`Spielzustand.zug()`- bzw. Power-up-Methoden. Prüffunktionen lesen
Modellzustände und protokollierte Treffer; sie erzwingen keine Spezialeffekte.
Die aktuelle Modellprüfung umfasst zehn Wiederholungen aller 55 Lektionen
mit insgesamt 620 Modellaktionen (zehnmal 48 Einzelaktionen plus sieben
Zweischritt-Lektionen). Die Gesamtprüfungen von Lead und unabhängiger QA bestanden jeweils alle 90 Testfälle.

## UX und Datensicherheit

- Zugang über **Astral Academy** im Hauptmenü; auch über Einführungen des ersten
  Levels und des ersten Wächterkampfes mit Rückkehr zur Kampagne.
- Tastatur: D Vorführung, R Neustart, H Hinweis, N nächste bestandene Lektion,
  Pfeile/Enter für Feldwahl, 1–3 Übungs-Power-ups, Esc zurück/verlassen.
- Die eigene Darstellungsinstanz verwendet den vorhandenen Animationstakt,
  einschließlich 750-ms-Spezial-Cut-in vor Treffern, Effekten und Kaskaden.
  Reduzierte Bewegung wird berücksichtigt.
- Die Demo vergibt keinen Lernfortschritt. Nur der selbstständige Erfolg nach
  Abschluss seiner Darstellung wird dauerhaft gespeichert.
- `akademie_abgeschlossen` speichert IDs getrennt vom Kampagnenfortschritt;
  simulierte Power-ups greifen nicht auf echte Shopbestände, Münzen oder XP zu.
- Bei der Migration aus 9.0 bleibt das Abschlussmerkmal einer zuvor getrennten
  Einzelkraft nur erhalten, wenn sowohl Erzeugen als auch Aktivieren gemeistert
  wurden. Der neue Speicherstand markiert die Akademieversion 2.
- Die Academy zeigt kombinierte Angriffe mit beiden tatsächlichen
  Teilnehmern. Die bestehende Charakterkunst bleibt Teil des Designs.

## Quellpfade und Abnahme

- Modell und Übungen: [akademie.py](../../spiel/akademie.py)
- Bedienung und Darstellung: [akademieoberflaeche.py](../../spiel/akademieoberflaeche.py)
- Integration: [anwendung.py](../../spiel/anwendung.py)
- Speichern: [speicherung.py](../../spiel/speicherung.py)
- [Regelreferenz](../gameplay/mechaniken.md), [QA-Abnahme](../qa/integration.md)
- [Ursprüngliches Briefing v8.1](../ai/gemini-instructions.md): historische Planung,
  nicht alle früher gewünschten Einzelheiten sind damit automatisch ausgeliefert.
