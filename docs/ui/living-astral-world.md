# Living Astral World – Depth Trial (10.9)

## Ziel

Astral Haven ist keine statische Menüillustration mehr: Mehrere räumlich
getrennte, original illustrierte Ebenen erzeugen einen Blick über eine
schwebende Fantasy-Stadt. Die Spieler behalten die gewohnte Navigation,
die sechs Bauplätze und die sieben Gefährten. Der Prototyp verwendet
Pygame/Python und keine neue 3D-Engine.

## Gestaltungs- und Funktionsanforderungen

- Das Himmelsreich ist als eigener Hintergrund vom zentralen Stadtboden
  und den nahen Wolken getrennt; die Ebenen reagieren verschieden stark
  auf Zeit und Mausposition. Der zentrale Spielbereich bleibt eindeutig
  bedienbar; Dekorationen haben keine eigenen falschen Klickflächen.
- Sanfte, zeitbasierte Bewegungen statt blockierender Animationen.
  Licht-, Wasser- und Partikeleffekte behalten den ursprünglichen
  illustrierten Charakter der Welt.
- Die sechs Bauzustände, ausgewählte Gefährten und Dialoge werden aus
  der tatsächlich gespeicherten Stadt und dem aktiven Profil abgeleitet.
- Tages- und Wetterzyklus sowie die vorhandene dynamische Hauptmenülogik
  bleiben erhalten. Reduzierte Bewegung deaktiviert die neue Bewegung.
- Keine Änderungen an Spielbalance, Story, Belohnungen oder Kostümen.
  Keine Vermischung von regulären und Entwicklerprofilen.

## Weiterentwicklung (nicht Bestandteil dieses Prototyps)

Authentische Alltagshandlungen für die sieben Gefährten, wählbare Tageszeit,
nahtlose Kamerafahrten zu interessanten Orten sowie zusätzliche
Umgebungsgeräusche gehören zum nächsten großen Meilenstein 11.0. Dafür
werden weitere, individuell angefertigte Animationen benötigt. Vollständige
3D-Figuren, skelettbasierte Animation und eine frei begehbare 3D-Welt sind
nicht Bestandteil der aktuellen Version.
