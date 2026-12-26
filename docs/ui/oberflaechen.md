# Living Haven, Atlas & Heroes – Oberflächen v10.0

**Status: implementiert und automatisiert geprüft.**

Die drei Designkonzepte dienen als visuelle Referenz. Die Ansichten
verwenden den echten Spielstand und die bestehenden Modellaktionen.

## Living Haven – Hauptmenü

- Profilkopf: Name, Avatar, Rang/XP; Anklicken öffnet die Profilansicht.
- Ressourcenleiste: Münzen, Holz, Kristall, Essenz und Sterne aus dem Spielstand.
- Sechs Bauplätze: Rathaus, Heiligtum, Schmiede, Bibliothek, Markt und Akademie.
  Ein Klick führt in die Stadtverwaltung mit dem zugehörigen Gebäude ausgewählt.
  Noch unbebaute Grundstücke zeigen transparente Planungsprojektionen,
  vorhandene Gebäude ihre tatsächliche Ausbaustufe. Die regulären Kosten und
  Voraussetzungen gelten weiter.
- Sieben Gefährten im zentralen Stadtbereich: Klick führt zur jeweiligen
  Figur in Helden & Talente. Originale KI-generierte Chibi-Illustrationen
  (medien/grafiken/haven_chibis.png, transparenter 4×2-Spriteatlas) werden
  prozedural geringfügig bewegt. Fehlende Chibi-Grafiken haben einen
  Porträtrückfall. Reduzierte Bewegung stoppt die dekorativen Versätze.
- Die zwölf bisherigen Hauptmenü-Aktionen bleiben erhalten. Die unteren
  Tasten führen zum Abenteuer bzw. zur Stadtverwaltung, die Seitennavigation
  erreicht unter anderem Atlas, Helden, Training, Archiv und Einstellungen.

## World Atlas – Weltenkarte

Die fünf gemalten Inselreiche enthalten jeweils vier echte Levelknoten. Ein
Klick (oder die Tastaturauswahl) wählt einen Knoten; der separate Spielbutton
bzw. Enter startet ein ausgewähltes, tatsächlich freigeschaltetes Level.

Die Detailansicht zeigt die Region bzw. den Wächter, den Status, die
Punktzahl als Ziel, die Zahl der Züge einschließlich vorhandener Stadt- und
Talentboni, weitere Pflichtziele, Bestwert sowie alle drei Sternschwellen.
Auch gesperrte Level lassen sich zur Vorschau auswählen, aber nicht starten.
Pfade, erreichte Sterne und Wächterknoten spiegeln den Kampagnenfortschritt.
Die untere Navigation bietet Stadtverwaltung, Helden & Talente, Astral Academy,
Story-Archiv, Soundtrack, Shop und Rückkehr ins Hauptmenü.

## Heroes & Talents – Heldendashboard

Die sieben Figuren werden durch ihre vorhandenen individuellen Illustrationen,
Porträts und Kostümvarianten dargestellt. Die große Figurenansicht zeigt
ihren Namen, ihre Rolle, ihre Dialogzeile sowie Rang, XP und Talentpunkte.
Die Auswahl ändert nicht automatisch den aktiven Avatar.

- Figur per Porträtklick oder Pfeiltasten auswählen.
- Talentbaum öffnen (auch T), vorhandene Talentpunkte investieren.
- Story-Ansicht und Festkostüm-Taste verwenden; das Kostüm ist wie bisher erst
  ab 90 Figuren-XP verfügbar.
- Avatar ausdrücklich auswählen; die aktive Figur ist gekennzeichnet.
- Direktzugang zu Weltatlas und Akademie; Rückkehr ins Hauptmenü.

## Technische Grenzen und Datenkontinuität

UI-Flächen sind keine statischen Konzeptbilder. Die existierenden
Modellaktionen entscheiden über Baukosten, Freischaltungen, Talente und
Levelstarts. Die Ansichtsmodule spiel/havenoberflaeche.py,
spiel/atlasoberflaeche.py und spiel/heldenoberflaeche.py lesen den
gespeicherten Zustand; ein Wechsel der Ansicht erzeugt keine neue
Spielökonomie. Die bestehenden 20 Level, 55 Akademielektionen, Story und
Regeln der Version 9.1 bleiben erhalten. Die Chibi- und Umgebungsanimationen
sind prozedurale 2D-Effekte, keine Skelett- oder vollständigen
Laufzyklusanimationen. Die bestehenden Gemälde und Figurenillustrationen
werden wiederverwendet; das ausgeführte Layout ist keine pixelidentische
Vorlage der Entwurfsgrafiken.

Für die Verifikationsgrenzen siehe [QA und Integration](../qa/integration.md).
