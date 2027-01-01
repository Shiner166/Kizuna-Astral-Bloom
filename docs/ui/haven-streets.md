# Living Astral World – Haven Streets (11.1)

Daniels Feedback zur Version 11.0: Kai soll nicht von einem schwebenden
Topf verfolgt werden, Yuki soll tatsächlich in ihr Buch sehen. Das
Luftschiff und die fließenden Wasserfälle sind gelungen und bleiben
erhalten. Rens Ultimate-Stimme bleibt auf dem bestätigten Pegel.

## Zwei echte Alltagshandlungen

- Yuki: zwei eigens illustrierte Leseposen mit gehaltenem Buch. Ihre Füße
  bleiben am selben Ort, Blick und Hände bilden die Lesehandlung.
- Kai: zwei eigens illustrierte, zur Pflanze gewandte Posen. Der Topf hat
  einen festen Bodenanker und eigenen Schatten; kein Mitfahren mit der Figur.
- Keine Änderung an den fünf anderen Charakteraktivitäten, Klickbereichen
  oder an bestehenden Kostümen, Story-Illustrationen und Figurenstimmen.

## Bewohner und Himmelsverkehr

Vier Einwohner in drei individuellen Zivilrollen haben zusammen zwölf
gezeichnete Laufposen. Sie folgen fest definierten Kurven auf den realen
Steinwegen/Brücken, wenden am Wegende und pausieren. Fußposition und
Schatten stimmen überein. Zwei Flugformationen mit Flügelschlag
passieren die Insel hinter ihrer Bildebene. Unten links nähert sich
eine Lastenfähre, legt an, senkt ihre Kiste am Seil und verlässt den
Bildschirm. Das ist rein dekorativer Verkehr, kein Ressourcengewinn
oder eine neue Handelsmechanik. Reduzierte Bewegung: Bewohner stehen
an festen Positionen, Flug- und Frachtverkehr halten an.

## Rundgang

Der neue optionale Menüpunkt Stadtrundgang / City Tour (G) zeigt dieselbe
laufend gerenderte Stadt ohne Hauptmenü-HUD, in näheren Ausschnitten.
Die Ansicht behält den tatsächlichen Bau- und Profilfortschritt und ist
kein Ersatz für die Gebäudeverwaltung. Drei Orte (Brunnenplatz, Blütenufer, Kristallterrasse) bieten jeweils
eine nähere Detailansicht. Die Ortswahl reagiert auch während einer
Kamerabewegung, ohne Sprung des Kamerastandorts. Die reduzierte Bewegung bleibt
wirksam. Es werden keine Quest-, Ranglisten-, Beziehungs- oder
Belohnungsdaten geschrieben.

| Bedienung | Eingabe |
| --- | --- |
| Öffnen / Schließen | G im Hauptmenü / Escape oder G im Rundgang |
| Orte wählen | Klick auf Reiter, 1–3, Pfeil links/rechts |
| Detailansicht | Taste „Näher ansehen“, Enter/Leertaste |
| Kamerafahrt beenden | Enter/Leertaste während der Fahrt |

## Technik

Das Hauptmenü und der Rundgang verwenden eine gemeinsame Weltfunktion
`zeichne_haven_welt`. Namensschilder und Hover-Markierungen sind nur in der
interaktiven Übersicht sichtbar. Sternenglanz und Brunnenlicht verwenden
lokale wiederverwendbare Ebenen; Wetter liegt vor der Welt, aber hinter der
Bedienoberfläche. Native Windows-Tests und Zielhardware-FPS bleiben offen.
