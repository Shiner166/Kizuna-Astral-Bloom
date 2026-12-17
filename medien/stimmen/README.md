# Japanische Anime-Reaktionen für KIZUNA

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

Die Entwicklungsumgebung konnte den externen Audio-Download nicht durchführen. Daher werden keine Sprachsamples mitgeliefert. Die Stimme bleibt deaktiviert, solange keine Dateien installiert sind; die animierten Meldungen und eigenen Klangreaktionen funktionieren ohne Stimmen. Die Anbindung und der Import sind Bestandteil des Spiels.

Stimmen einzeln in den Einstellungen abschaltbar. Kurze Abstände und ein eigener Audiokanal verhindern gleichzeitige Rufe. Hintergrundmusik läuft weiter.
