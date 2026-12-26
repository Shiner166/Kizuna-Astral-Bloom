# Astral Awakening – Kampfbildschirm, Wächterarena und Startbild

**Referenzstand: Version 10.1**

Die freigegebenen Referenzbilder sind Designvorlagen. Beide realen Kampf-
Ansichten funktionieren mit dem bestehenden Modell; die UI ist keine
statische Grafik und darf keine eigenen Spielregeln definieren.

## Normalkampf

- Die große Gefährtenillustration, passende Weltatmosphäre und
  Astralkräfte-Legende bilden den visuellen Rahmen. Die sieben Figuren
  und ihre vorhandenen Bilder bleiben unverändert.
- Das klickbare Brett mit 8 × 8 Feldern (512 × 512 logische Pixel) beginnt
  in der Normalkampfansicht bei x=363, y=108. Die bereits vorhandene
  Punkte-, Zug-, Stern-, Ziel- und Inventaranzeige bleibt an den echten
  Werten des Modells gebunden.
- Die Ansatzpunkte für Effekte und Maus-/Wischaktionen verwenden
  dieselbe logische Geometrie wie die Darstellung. Die Ansicht zeigt die
  vorhandenen Power-up-Regeln auch in Endlosmodus und Atelier.
- Der goldene Rahmen, die Illustrationen und die UI-Farben bilden eine
  neue Oberfläche, keine neuen Fähigkeiten oder zusätzliche Level.

## Filmische Wächterarena

Die Arena kombiniert die vorhandenen, großformatigen Original-Wächter-
Illustrationen mit der jeweiligen Weltatmosphäre und fünf Farbschemata.
Die Bildfläche ist ohne Porträtrahmen integriert. Die HUD-Elemente lesen die
echten Kampfwerte: Bond- und Wächter-LP, Phase, Schwäche, Angriffswarnung,
Pflichtziele, verfügbare Züge und vorhandenes Inventar.

- Das Brett liegt bei x=43, y=120 (512 × 512 logische Pixel).
- Ein Auftakt von 0,9 Sekunden beginnt, sobald der erste Kampf tatsächlich
  sichtbar ist und keine Einführung oder Geschichte davorliegt.
- Der einsekündige Sieg folgt erst auf die wirkliche Niederlage des Wächters
  und abgeschlossene vorherige Animationen.
- Die bestehende Verwandlungskette wird nicht vorgezogen; Treffer,
  Spezialkräfte und Warnungen verwenden die vorhandenen Zustände.
- Pause hält die Filmsequenz an. Bei reduzierter Bewegung werden die
  neuen Filmsequenzen ausgelassen und der Zustand bleibt spielbar.

## Originales Titelbild

Beim Programmstart erscheint für eine Sekunde das Bild
`medien/grafiken/hauptmenue.jpg` mit dem ursprünglichen KIZUNA-Logo. Die
normale Namenseingabe erscheint danach automatisch. Ein Zeitgeber im
bestehenden Ereignis-/Animationszyklus hält das Programm reaktionsfähig;
es gibt kein blockierendes Warten und keine unbeabsichtigte Übernahme
der Eingabe aus dem Vorspann in das Namensformular.

## Technische Schnittstelle

Die Darstellungslogik ist in `spiel/kampfoberflaeche.py` und
`spiel/bossarena.py` getrennt. `spiel/anwendung.py` koordiniert
Bildschirmwechsel, Eingabepositionen und Filmzeitgeber. Die zugrunde
liegenden Fähigkeiten, Spielstände, Wirtschaftsregeln und der Soundtrack
sind unverändert.

Siehe [QA und Integration](../qa/integration.md) für Prüfstand und Grenzen.
