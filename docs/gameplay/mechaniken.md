# Technische Regelübersicht

**BESTAND – Version 9.1.** Für konkrete Randfälle stets echten Code und Tests verwenden. Die Spielregeln werden nicht von Animationen oder erzählerischen Dialogen berechnet.

## Grundspiel

8×8 Felder, sieben Figuren-IDs (siehe [Kanon](../story/kanon.md)), orthogonale Nachbar-Tausche und mindestens drei gleiche Porträts waagerecht/senkrecht. Auch 2×2-Quadrate ergeben Treffer; rein diagonale Dreierreihen nicht. Ungültige Tausche kosten keinen Zug. Treffer und nachfallende Figuren können Kaskaden auslösen. Normale Kaskaden verbrauchen keinen weiteren Zug. Kristallsiegel sind Hindernisse mit einer oder zwei Schichten, keine fehlerhaften leeren Felder. Sie werden bei Treffern auf dem Feld oder orthogonal benachbart um eine Schicht pro Welle geschwächt. Das Feld soll nach Rückfüllung stabil bzw. wieder spielbar werden.

## Astralkräfte

Eine geeignete Treffergruppe **erzeugt** eine Spezialfigur. Die Figur **aktiviert** ihre Kraft später durch einen orthogonalen Tausch (auch ohne normalen Treffer) oder eine Treffer-/Kettenreaktion. Nicht gleichsetzen!

| Kraft-ID | Erzeugung | Einzelwirkung |
| --- | --- | --- |
| `linie_h` | 4 waagerecht | Reihe |
| `linie_v` | 4 senkrecht | Spalte |
| `diagonal` | 2×2 | beide Diagonalen durch das Feld |
| `explosion` | T/L-Form | 3×3-Umgebung |
| `kreuz` | Plus-Form | Reihe und Spalte |
| `aura` | 5 gerade | Partnertyp beim Tausch mit normaler Figur; eigener Typ bei indirekter Auslösung |
| `nova` | 6 oder mehr gerade | 5×5-Umgebung |

Priorität zusammenhängender Treffergruppen: Nova → Aura → Kreuz → Explosion → Diagonal → Linie. Flächen werden am Spielfeldrand begrenzt.

Zwei Spezialfiguren ergeben 28 ungeordnete Kraftpaare (inklusive gleicher Paare), aber nur sechs Regelklassen: Aura/Aura, Aura/andere Kraft, Linie/Linie, Explosion/Linie, Explosion/Explosion, übrige Paare (Vereinigung der Einzeleffekte). Exakte Geometrie, Typbezug, Positionsabhängigkeit und zusätzliche Folgeaktivierungen aus `_kombinationswirkung` in [spielzustand.py](../../spiel/spielzustand.py) prüfen; 28 Varianten sind nicht 28 verschiedene Regeltypen.

### Teamkräfte

Nur beim Tausch zweier Spezialfiguren der folgenden Typ-ID-Paare. Zusätzlich zur normalen Paarwirkung gibt es eine Teamwirkung und 100 zusätzliche Punkte.

| Partner | ID | Zusatzwirkung |
| --- | --- | --- |
| Aoi + Yuki (0,1) | `flut` | Reihen und Spalten beider Ausgangspositionen |
| Hana + Kai (2,5) | `hain` | zwei 5×5-Bereiche |
| Luna + Ren (3,4) | `nacht` | Diagonalen durch beide Positionen |
| Ren + Akio (4,6) | `feuer` | zwei Rauten (Manhattan-Abstand ≤3 je Position) |

## Level und Bosskampf

20 Level, fünf Welten, je drei Sternschwellen. Sieg benötigt erfüllte Punkte-, Sammel-, Hindernis- und ggf. Bossziele bei positiven Team-LP. Wächterkämpfe in Level 4/8/12/16/20. Basis-Team-LP 100, Angriffszähler anfangs vier gültige Züge. Abwehr bei Warnung (Zähler eins): passende Figurenschwäche oder Astralkraft erzeugen/aktivieren. Verpasste Abwehr: LP-Schaden, Schild, temporäre Tauschsperren. Flüche sperren einen gültigen Zug lang den Tausch, nicht die Gravitation; wenigstens ein legaler Zug bleibt möglich. Schild halbiert normalen Schaden, kann durch Schwäche oder aktivierte Astralkraft gebrochen werden. Bei höchstens halben positiven Boss-LP Phase 2; nach dem nächsten Angriff kürzeres Intervall (drei statt vier), höherer Schaden. Besiegter Wächter: einmaliger Bonus von 25 % des Level-Punktziels; übrige Ziele bleiben maßgeblich.

Die vorhandene Einführung beim ersten Wächter umfasst drei kurze Seiten, eine Lernfrage und einen Academy-Zugang. In Version 9.1 trainiert die separate Astral Academy die bestehenden Regeln in 55 deterministischen Übungen, darunter sieben aufeinanderfolgende Lehrwege Erzeugen → Aktivieren auf dem gleichen Brett. Die 28 Paarvarianten und die vier Teamkräfte werden mit den tatsächlichen Teilnehmerporträts visualisiert. Unterricht erzeugt keine neuen Kampagnenregeln, und Vorführungen zählen nicht als Lernfortschritt. Siehe [Akademie-Dokumentation](../tutorial/anforderungen.md).

## Weitere Systeme

- Hammer, Zeitkristall (+ bis zu fünf Züge, maximal 99), Sternenwirbel; tatsächliche Ziel- und Zugregeln im Modell prüfen.
- Kampagnenboni aus Stadt und aktivem Avatar, nicht in Zusatzmodi; Stadtressourcen Holz, Kristall, Essenz. Gebäude bis Rang drei, Talentknoten bis Rang zwei.
- Shop, lokale Rangliste, Album, Weltkarte, Festivals, Endlosmodus, Levelatelier; neue Profile starten mit null Münzen.
- Englische Standardsprache, deutsche Lokalisierung, reduzierte Bewegung, regelbare Lautstärke; ausdrücklicher Akademie- und Talenthinweis im Einstieg. Spezial-Cut-in ca. 750 ms vor Treffer-/Magieeffekt; Voice-Warteschlange spielt Kombo-/Kaskadenreaktionen nacheinander.

## Maßgebliche Quellpfade (relativ zum Projekt)

| Thema | Dateien |
| --- | --- |
| Figuren und Erkennung | `spiel/figur.py`, `spiel/kombinationen.py` |
| Kernregeln, Kaskaden, Boss, Spezialwirkung | `spiel/spielzustand.py`, `spiel/spielfeld.py`, `spiel/spielmodi.py`, `spiel/animationen.py` |
| Levelkonfiguration | `spiel/level.py`, `daten/level/level.json` |
| Spielstand/Stadt/Talente | `spiel/speicherung.py`, `spiel/ausbau.py`, `spiel/fortschritt.py` |
| UI / Audio / Effekte | `spiel/anwendung.py`, `spiel/darstellung.py`, `spiel/effekte.py`, `spiel/audio.py`, `spiel/bossarena.py`, `spiel/weltoberflaeche.py`, `spiel/ausbauoberflaeche.py` |
| Text und Ressourcen | `spiel/sprache.py`, `spiel/ressourcen.py`, `daten/sprachen/en.json`, `daten/sprachen/de.json` |
| Trainingsstände und Oberfläche | `spiel/akademie.py`, `spiel/akademieoberflaeche.py` |
| Erzählung und Archiv | `spiel/narrativ.py`, `daten/story/szenen.json` |
| Regression | `tests/test_kizuna.py`, `tests/test_v8.py`, `tests/test_v8_1.py`, `tests/test_v9.py` |
