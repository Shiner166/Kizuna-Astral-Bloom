# Haven Moments · Version 11.2

Die vier kleinen Alltagsszenen laufen zeitgesteuert im Hauptmenü und im animierten Stadtrundgang, sofern die betreffenden Charaktere bereits im Kampagnenverlauf eingeführt wurden. Beim Profilwechsel beginnt eine neue Ruhephase. Die Szene ändert die üblichen Alltagsposen nur in der Darstellung.

| Szene | Gefährten | Aktion |
| --- | --- | --- |
| Kristall und Gezeiten | Aoi, Yuki | Gemeinsames Wasser-/Kristalltraining |
| Ein Garten für Haven | Hana, Kai | Setzlinge und Blumen pflegen |
| Freundschaftliches Duell | Ren, Akio | Übungsduell mit Magie |
| Sternlaternenfest | Luna, Hana | Laternen und Wünsche |

Nach sechs Sekunden Ruhe wird eine verfügbare Szene für 22 Sekunden dargestellt. Die anschließende Ruhephase leitet zur nächsten verfügbaren Gruppe über. Ein Klick auf die sichtbaren Figurenpixel oder die Ereignisleiste, alternativ J, eröffnet vier kurze Dialogzeilen in der eingestellten Sprache. Die Dialogzeit pausiert die Rotation; Vorwärts, Zurück und Escape funktionieren ohne Änderungen am Spielstand. Die normalen Einzelgespräche, Begegnungen und Storysequenzen bleiben getrennt. Bei reduzierter Bewegung bleibt die erste oder bereits aktive Szene statisch erhalten.

Technisch: `spiel/haven_ereignisse.py` verwaltet ausschließlich flüchtigen Zustand; `spiel/haven_ereignis_bilder.py` rendert gecachte Alpha-Keyposes an festen Fußankern; `spiel/haven_bevoelkerung.py` ergänzt die Vordergrund-Flugrouten. Gebäude- und Profilaktionen werden nicht geändert. Fehlende Ereignisgrafiken führen zu normalen Charakterposen; die Dialoge bleiben über die Ereignisleiste erreichbar.

Die Einstellungen enthalten weiterhin Sprache, Musik, Effekte, Stummschaltung, Vollbild, reduzierte Bewegung, Stimmen und Kinomodus. Stimmhörproben und Variantenwahl sind nicht mehr in der Oberfläche vorhanden. Die alten gespeicherten Variantenschlüssel werden aus Kompatibilitätsgründen nicht gelöscht; die bestätigten Aufnahmen bleiben die Standard-Spielstimmen. Credits bleiben über die Schaltfläche oder C zugänglich.

Die Szenen sind 2D-Keypose-Animationen innerhalb der bestehenden 2,5D-Welt, keine durchgehend riggbaren 3D-Modelle. Die Vordergrund-Luftschiffe werfen keine künstlichen Bodenschatten auf die uneinheitliche Inselgeografie. 
