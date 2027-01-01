# Living Astral World – Astral Haven Alive (11.0)

## Ziel

Die bestätigte 2,5D-Insel aus Version 10.9 bleibt die Welt von KIZUNA.
Ihre Landschaft ist jetzt nicht nur durch Himmel und Parallaxbewegung,
sondern auch durch lokale Materialanimation und sichtbare Aktivitäten
belebt. Sechs Bauplots, sieben Gefährten, Ressourcen und bestehende
Navigation bleiben mit dem tatsächlichen Profil verbunden.

## Umsetzung

- Originalillustrationen bleiben unverändert. Lokale Texturverformung und
  animierte Elemente im Renderer bewegen Wasser, Pflanzen und Stoff an
  den passenden Ortskoordinaten, statt das gesamte Bild zu verziehen.
- Eigenes Requisiten-Atlas und individuelle Tätigkeiten: Aoi Gezeitenmagie,
  Yuki Kristallchroniken, Hana Blumen gießen, Luna Sternbilder,
  Ren Schwerttraining, Kai Baum pflegen, Akio Phönix trainieren.
- Klick auf Gefährten: persönliches, zweisprachiges Mini-Gespräch mit
  Rückfrage und direktem Zugang zu Heldenprofil und Begegnungen. Tag und
  Abend/Nacht haben verschiedene Antworten. Kein Einfluss auf Bindung,
  Ressourcen, Questabschluss oder Story.
- Kamerafahrt zum angeklickten Bauplot und zurück: zeitbasierte
  Ausschnittanimation der Welt vor dem festen HUD. Keine verlagerten
  unsichtbaren Hitboxen. Eingaben gesperrt, Enter/Leertaste überspringt,
  Escape bricht ab. Keine Fahrt bei reduzierter Bewegung.
- Wettertafel/T: Automatik, Morgen, Tag, Abend, Nacht sowie Umgebungsgeräusche.
  Gespeichert je Profil in den validierten Einstellungen
  `haven_tageszeit` und `haven_atmosphaere`. Wetter bleibt eigenständig.
- Tages-/Nacht-/Regenatmosphäre als drei eigene, nichtmusikalische Ogg-Loops.
  Drei dedizierte Audiokanäle mit weichem Mix; Stummschaltung und
  Effektlautstärke werden berücksichtigt. Wiedergabe endet außerhalb des
  Hauptmenüs, auch bei Profilwechsel. Fehlende Medien sind unkritisch.

Die reduzierte Bewegung hält die gewählte Lichtfarbe erhalten, stoppt
Wetter- und Stadtbewegung und verzichtet auf Kamerafahrten.
Die Engine bleibt Python/Pygame; keine frei begehbare 3D-Welt oder
vollständig skelettanimierte 3D-Modelle.

## Bedienung

| Aktion | Eingabe |
| --- | --- |
| Tageszeit und Atmo | Wettertafel oder T; Ziffern 1–5 im Menü |
| Stadtgespräch | Gefährte anklicken, Dialogtaste, oder I für den Avatar |
| Rückfrage | Weiterreden oder Leertaste |
| Charakterbildschirm | Held ansehen oder Enter im Dialog |
| Begegnungen | Begegnungen oder B im Dialog |
| Dialog schließen | X oder Escape |
| Gebäudeverwaltung | Bauplot anklicken oder Stadt verwalten |
| Kamerafahrt | Enter/Leertaste überspringen, Escape abbrechen |

## Historie

In 10.9 bestanden die Tiefenbühne aus Originalhimmel, zentraler Insel
und nahen Wolken, die unabhängig bewegt wurden. Zusätzliche Licht-,
Wasser- und Partikeleffekte waren bereits vorhanden.
11.0 ergänzt die lokalen Materialanimationen und individuellen Aktivitäten.
