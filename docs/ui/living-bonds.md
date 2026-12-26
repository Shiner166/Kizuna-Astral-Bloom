# Living Bonds – Charakterbindungen und Astral Haven

**Version 10.2 / 10.3** – Offline, Deutsch und Englisch.

## Einstieg

Das ursprüngliche Titelbild wird jetzt zwei Sekunden angezeigt, bevor der Namensdialog Eingaben annimmt.

- Hauptmenü: die wechselnde Begegnung anklicken oder `B` drücken.
- Heldenportal: Figur wählen, **Bindungen & Begegnungen** anklicken oder `B` drücken.
- Begegnungen geben persönliche Einblicke; die Freischaltung berücksichtigt den bisherigen Kampagnenfortschritt.
- Freundschaft bleibt freiwillig; eine optionale Romantik-Entscheidung ist von Spielwerten und Puzzle-Balance getrennt.
- Neue persönliche Kostüme werden über Bindungen freigeschaltet. Festkostüme bleiben erhalten und werden weiterhin über Kampf-EP freigeschaltet. Seit 10.3 öffnet **Kostüme** bzw. `K` im Charakterbildschirm eine Garderobe mit Standard-, Festtags- und individuellem Kostüm; Avatar, Großbild und kleine Figurenporträts folgen der Auswahl.
- Die Spielfeldporträts und Spezialkraft-Cut-ins behalten ihre gut erkennbaren bisherigen Figuren.

## Fortschritt und Charaktere

Drei persönliche Momente pro Gefährte (21 insgesamt), mit einer Entscheidung und
individueller Rückmeldung je Moment. Kein Verbrauch von Gold, Stadtmaterialien,
Spielzügen oder XP. Die erste Begegnung folgt dem Kampagnenbeitritt. Die zweite
Begegnung schaltet das individuelle Kostüm frei. Wiederholungen geben keine
weiteren Fortschrittspunkte; die letzte freiwillige Beziehungsauswahl kann bei
fünf Gefährten geändert werden. Aoi und Yuki bleiben im bestehenden Kanon ein
Paar; ihre persönlichen Begegnungen sind freundschaftlich.

| Gefährte | Individuelles Outfit | Begegnungen ab freigeschaltetem Level |
| --- | --- | --- |
| Aoi | Gezeitenseide | 1, 2, 4 |
| Yuki | Kristallarchivarin | 1, 2, 4 |
| Hana | Blütenteezeremonie | 1, 2, 4 |
| Luna | Mitternachtssternwarte | 1, 2, 4 |
| Ren | Dämmerungswache | 4, 5, 7 |
| Kai | Smaragdkräuterkundiger | 5, 6, 8 |
| Akio | Gluthandwerker | 4, 5, 7 |

Die sieben Grundmotive und 14 weiteren Gesichtsausdrücke sind eigenständige
Anime-Illustrationen. Die Bildregie unterscheidet Szene, Figur und Antwort.
`P` zeigt die Kostümvorschau, `C` wechselt nach Freischaltung das Kostüm.
`1`/`2` wählen Dialogantworten, `Enter` führt weiter bzw. bestätigt den Moment,
`Esc` bricht einen unbestätigten Moment ab. Pfeiltasten wechseln im Portal
Figur bzw. Begegnungsfokus. Die Flagge oder `Tab` wechselt die Sprache.

## Lebendiges Haven

Ein 128-sekündiger simulierter Tag (Tag, Abend, Nacht, Morgengrauen) und ein
unabhängiger 107-sekündiger Wetterzyklus (klar, Blütenwind, Regen). Licht,
Wassertropfen, Partikel, Chibi-Wanderbewegungen in festen Klickzonen und
Gebäudeeffekte werden in 2D gezeichnet. Nur gebaute Gebäude leuchten. Die
Begegnungskarte wechselt alle 24 Sekunden und bevorzugt freigeschaltete
neue Szenen; es gibt keine Wartepflicht. Reduzierte Bewegung hält die Stadt
als statische Tagesszene und deaktiviert die dekorativen Bewegungen.

## Architektur

`spiel/bindungen.py` verwaltet Fortschritt und Inhalte, `spiel/bindungsoberflaeche.py` die interaktive Darstellung; der vorhandene atomare Speicherpfad bewahrt Bindungsdaten. `spiel/havenoberflaeche.py` stellt die Stadt dar; visuelle Tageszeit und Wetter verändern keine Ressourcen oder Freischaltungen. Das Hauptprogramm bleibt für Navigation, Eingabeverarbeitung und die Zeitbasis verantwortlich. Reduzierte Bewegung erhält den Spielzugang und schränkt dekorative Animationen ein.

## Verifikation

Endgültiges Ergebnis siehe [QA](../qa/integration.md).
