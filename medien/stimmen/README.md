# Japanische Anime-Reaktionen für KIZUNA

## In Version 6 direkt enthalten

Fünf kurze fertige OGG-Dateien unter `standard/`: Sugoi, Kawaii, Perfect, Kirameke, Yatta. Synthetisiert mit OpenJTalk / HTS Voice Mei (CC BY 3.0), lizenziert und nachbearbeitet. Sie funktionieren offline, ohne dass eine zusätzliche Installation erforderlich ist. Attribution und Lizenz in `standard/QUELLE.txt` und `standard/LICENSE-Mei-CC-BY-3.0.txt`. Keine echten Anime-Aufnahmen; du kannst deine eigenen Dateien weiterhin im übergeordneten Ordner ablegen. Diese werden bevorzugt. In Einstellungen → Stimmenpaket testet der Button die fünf Rufe nacheinander.

Die nachfolgende OYU-Quelle ist nur eine optionale Alternative für eigene Downloads.

## Empfohlen: OYU KAWAII VOICE SAMPLE PACK VOL.1

Originalquelle des kostenlosen Pakets von おゆひよこ (Oyu Hiyoko):
- Übersicht, Hörbeispiele, vollständige Dateiliste und Angaben zur Erlaubnis: https://oyu-sound.com/oyu-kawaii-voice-sample-pack-v1/
- Offizieller Gratisdownload: https://oyu-bgm.booth.pm/items/6322979

Die Stimme ist Anneli, erzeugt mit AivisSpeech. Laut Anbieter sind private und kommerzielle Nutzung der Samples in eigenen Werken erlaubt, ohne Pflicht zur Namensnennung; das Paket selbst darf nicht gewinnorientiert weiterverteilt werden. Es ist **kein CC0-/Open-Source-Paket**. Für eine Veröffentlichung nochmals die aktuellen Bedingungen prüfen.

## Installation unter Windows / VS Code

1. Lade das kostenlose Paket von der Originalseite herunter.
2. Lass die heruntergeladene ZIP-Datei geschlossen.
3. Im Projektordner im VS-Code-Terminal: `python werkzeuge/stimmen_importieren.py`
4. Wähle die OYU-ZIP-Datei. Der Importer kopiert nur die unten zugeordneten Dateien, ohne die restlichen Dateien auszupacken und ohne vorhandene eigene Stimmen zu überschreiben.
5. Starte das Spiel neu; teste unter Einstellungen > Stimmenpaket.

Alternativ: `python werkzeuge/stimmen_importieren.py "C:\Users\DeinName\Downloads\Paket.zip"`

| Ereignis | Ruf | Quelldatei (ohne Endung) | Zielname |
|---|---|---|---|
| Zweier-Kaskade / Mehrfachtreffer | Sugoi ne! | OKVP1_Positive_04_Sugoi | combo2 |
| Dreier-Kaskade | Wa, sugoi! | OKVP1_Reactions_05_WaSugo | combo3 |
| Vier oder mehr | Saikou! (großartig!) | OKVP1_Positive_07_Saikou | combo4 |
| Astralkraft | Kirameki time! (Zeit zu funkeln!) | OKVP1_Commands_08_Kirameki | spezial |
| Sieg | Yatta ne! | OKVP1_Positive_05_Yatta | sieg |

Manuell sind auch eigene lizenzierte Dateien als `combo2.ogg`, `combo3.ogg`, `combo4.ogg`, `spezial.ogg`, `sieg.ogg` möglich (alternativ WAV/MP3). Der frühere Dateiname `combo.ogg` bleibt ein Fallback. Für „Kawaii!“ oder „Perfect!“ können eigene passende Reaktionen verwendet werden; diese exakten Samples sind im empfohlenen Paket nicht verifiziert.

Die OYU-Dateien wurden nicht heruntergeladen und sind nicht Bestandteil des Archivs. Die mitgelieferten Standardrufe übernehmen die Wiedergabe. Die Anbindung und der optionale Import bleiben Bestandteil des Spiels.

Stimmen einzeln in den Einstellungen abschaltbar. Kurze Abstände und ein eigener Audiokanal verhindern gleichzeitige Rufe. Hintergrundmusik läuft weiter.

## In Version 10.4: individuelle Ultimates

Für Aoi, Yuki, Hana, Luna, Ren, Kai und Akio werden sieben eigene kurze
englische Kampfrufe in `standard/ultimate_0.ogg` bis
`standard/ultimate_6.ogg` mitgeliefert. Sie begleiten die charakterbezogenen
Ultimate-Angriffe und nutzen dieselbe Sprachsteuerung wie die bisherigen
Reaktionen. Die Stimmen wurden eigens für KIZUNA mit Sound aus sieben
verschiedenen Katalogstimmen erzeugt; die Herkunft und die Rufnamen sind in
`standard/QUELLE-ULTIMATES.txt` dokumentiert. Sie sind keine Aufnahmen aus
kommerziellen Anime-Serien.

Für eigene lizenzierte Ultimate-Stimmen genügt eine Datei mit dem
entsprechenden Namen im Verzeichnis `medien/stimmen/` (OGG, WAV oder MP3).
Diese hat Vorrang vor der mitgelieferten Fassung. Falls beide fehlen,
verwendet das Spiel nach Möglichkeit den vorhandenen Spezialruf.
