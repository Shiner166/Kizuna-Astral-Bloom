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

## In Version 10.5: japanische individuelle Ultimates

Für Aoi, Yuki, Hana, Luna, Kai und Akio werden sechs eigene, kurze
japanische Kampfrufe in `standard/ultimate_0.ogg`, `ultimate_1.ogg`,
`ultimate_2.ogg`, `ultimate_3.ogg`, `ultimate_5.ogg` und
`ultimate_6.ogg` mitgeliefert. Sie begleiten die charakterbezogenen
Ultimate-Angriffe und nutzen dieselbe Sprachsteuerung wie die bisherigen
Reaktionen. Die Stimmen wurden eigens für KIZUNA mit sechs
individuellen japanischen Stimmprofilen von OpenAI Sound erzeugt.
Die Erstellung von Rens individuellem Profil wurde durch Sound's
Inhaltsrichtlinie verhindert. Für ihn wird statt der früheren
englischen Aufnahme der vorhandene generische japanische Spezialruf
verwendet. Herkunft, Lesungen und Zuordnung sind in
`standard/QUELLE-ULTIMATES.txt` dokumentiert. Technische Medienprüfungen
wurden durchgeführt; Aussprache und schauspielerische Wirkung müssen
noch im Spiel nach Gehör überprüft werden. Es sind keine Aufnahmen aus
kommerziellen Anime-Serien.

Für eigene lizenzierte Ultimate-Stimmen genügt eine Datei mit dem
entsprechenden Namen im Verzeichnis `medien/stimmen/` (OGG, WAV oder MP3).
Diese hat Vorrang vor der mitgelieferten Fassung. Falls beide fehlen,
verwendet das Spiel nach Möglichkeit den vorhandenen Spezialruf.

## In Version 10.6: A/B-Stimmauswahl für Aoi und Hana

In den Einstellungen stehen zusätzlich je zwei neue japanische
Ultimate-Stimmen bereit. Vorschau und Auswahl sind getrennt: Beim Anhören
bleibt die bisherige Spielauswahl unverändert. Standard behält die
individuelle bevorzugte Datei aus dem übergeordneten Stimmenverzeichnis
oder die gebündelte Standarddatei. Eine ausdrücklich gewählte A/B-Variante
wird für die Ultimate dieser Figur verwendet. Fehlt die gewählte Variante,
fällt die Spielwiedergabe auf Standard oder den generischen Spezialruf
zurück. Die vier A/B-Dateien befinden sich in `varianten/`. Herkunft und
Regievorgaben stehen in `varianten/QUELLE.txt`. Die vorhandenen Musikstücke,
alle sieben Ultimate-Effektklänge und die Kombostimmen bleiben unverändert.

Der gewünschte neue Yuki-Ruf aus Hanas vorherigem Profil konnte nicht
erzeugt werden, weil Sound diesen Auftrag blockiert hat. Yuki behält seine
vorhandene Aufnahme.

## Bestätigte japanische Besetzung: Aoi, Hana, Ren

In der persönlichen Testausgabe sind 14 Ausschnitte der drei zuvor
bestätigten HeyGen-Hörproben unter `heygen/` verfügbar. Sie übernehmen die
Standard-Ultimate-Stimme der drei Figuren und weitere passende
Spielereignisse. Ausdrücklich gewählte A/B-Varianten und eigene Dateien
haben weiterhin Vorrang; die alten Standardaufnahmen bleiben unverändert
als Rückfall. Die individuellen Ultimate-Effektklänge und die Musik
wurden nicht geändert. Die drei Standardrufe sprechen jetzt die
bestätigten japanischen Handlungsrufe, nicht die Namen der Ultimates.
Die weiteren geplanten Aufnahmen konnten wegen des ausgeschöpften
HeyGen-Freikontingents nicht erzeugt werden. Details, genaue Herkunft,
Skript, Clipgrenzen und die Grenze der persönlichen Nutzung stehen in
[`heygen/QUELLE.md`](heygen/QUELLE.md).

**Keine Veröffentlichung dieser optionalen Testaudio-Dateien ohne
geklärte Lizenz.** Die entsprechenden MP3- und OGG-Dateien sind über
eine lokale Git-Ausschlussdatei von der normalen Aufnahme in ein
öffentliches Repository ausgeschlossen. Ohne diese Dateien arbeitet KIZUNA
weiterhin mit den bisherigen gebündelten Stimmen.

## Finale bestätigte Besetzung (alle sieben Figuren)

Die 21 Original-WAVs des vom Projektinhaber gelieferten Pakets
`KIZUNA_Final_Voice_Pack_ARCHIVE(1).zip` liegen byteidentisch unter
`final/assets/audio/voices/<figur>/`. Die Stimmen sind verbindliche
Klangreferenzen; kein Neu-Syntheseschritt, keine Normalisierung,
kein Kürzen, Resampling der Dateien oder Tempoänderung. Der Mixer
wandelt das Ausgabeformat nur zur Wiedergabe um.

- `greeting.wav`: Begrüßung, Begegnung, Charakterauswahl.
- `battle_cry.wav`: Spezialkraft, Kombowelle und Bossauftritt.
- `ultimate.wav`: individueller finaler Ultimate-Ruf.
- Sieg: passender generischer Bestätigungsruf. Niederlage: nur bei passender
  zusätzlicher Nutzermedie, sonst ohne Charakterstimme. Kein finaler Take
  dafür mitgeliefert; historisches Material bleibt separat erhalten.

Alle Ultimates verwenden die finalen Rufe, auch wenn alte Profile früher
A/B-Testvarianten gewählt hatten. Eigene ausdrücklich im Stimmen-Hauptordner
abgelegte Dateien behalten ihren Vorrang; ältere A/B-Proben sind weiterhin
separat anhörbar, aber ersetzen die finale Besetzung nicht automatisch.
Fehlende einzelne Dateien führen zu einem sicheren Rückfall.

Der 3,60-s-Film plant den Sprachstart nach Länge des jeweiligen WAVs,
mit Dateiende etwa 0,15 s vor dem echten Treffer. Die hörbare letzte Silbe
endet damit (kanonische Takes) etwa 0,41–0,49 s vor dem Bretttreffer im
Übergang; kurze Kinofassung beginnt bei 0,15 s und lässt die Aufnahme
bei Bedarf über den Treffer hinaus ausklingen. Sofort-/klassischer Modus
spricht zum Treffer. Der separate Sprachkanal priorisiert diese zeitkritischen
Rufe und pausiert normale Komborufe bis zum Ende. Pause, Stummschaltung
und Kontextwechsel werden berücksichtigt.

`final/voice_manifest.json`, `final/audio_verification.json`,
`final/KIZUNA_VOICE_PROFILES.md` und `final/voice_profiles.json`
stammen unverändert aus dem bereitgestellten Archiv; die separat
beigefügte Markdown-Voice-Bible ist byteidentisch mit der darin enthaltenen.
Alle 21 WAV-SHA256 stimmen mit der archivierten Prüfliste überein.
Generator- und Backup-Archive wurden nicht in die Spielversion kopiert.
Die Voice-Bible dokumentiert auch unbestätigte Style-Zuordnungen und
fehlende Engine-Metadaten. Vor einer öffentlichen Veröffentlichung
müssen die jeweiligen VOICEVOX-Sprecher-/Modellbedingungen geprüft werden.

### Credits und Veröffentlichung

Die offiziellen VOICEVOX-Modelltabellen bestätigen die Zuordnung aller
archivierten Style-IDs zu den sieben Sprecherbibliotheken. Die vollständigen
japanischen Credit-Zeilen, romanisierten Namen, offiziellen Quellen, jeweiligen
Bedingungen und Grenzen der Weitergabe stehen in [`CREDITS.md`](../../CREDITS.md).
Die ursprüngliche lokale Engine-/Modellversion und Speaker-UUID bleiben
unbelegt. Die enthaltenen Original-WAVs sind keine pauschal frei
weiterverteilbaren Open-Source-Audiodateien. Vor öffentlicher Weitergabe
müssen die jeweiligen Bedingungen und erforderlichen Genehmigungen geklärt
sein; für das Ren-Modell 青山龍星 gelten zusätzliche Anforderungen bei
geschäftlicher Nutzung bzw. Unternehmensbeauftragung.

## Version 10.9 – Lautheitskorrekturen der finalen Besetzung

Die 21 Original-WAV-Dateien und die beigefügten SHA-256-Prüfsummen wurden
nicht verändert. Lunas Begrüßung und Kampfruf waren im gelieferten Material
deutlich leiser als die übrigen Stimmen. Beim Laden in den signed-16-Bit-
Mixer erhält **nur** dieses Material einen linearen Gain von 10 dB, begrenzt
durch eine Spitzenpegelreserve von 1,51 dBFS. Die Abspielzeit, Dynamik und
Klangfarbe bleiben erhalten; die WAV-Dateien selbst bleiben unverändert.

Rens finaler Ultimate-Ruf besitzt bereits einen hohen Spitzenpegel. Statt
ihn in den Originaldaten weiter zu verstärken, erhält seine synchron zum
Film bzw. sofort zum Bretttreffer wiedergegebene Sprachspur einen eigenen
Lautstärkefaktor von 1,35 (maximal 0,92). Während genau dieses Rufs sinkt
der Blitz-Kinoton auf 32 % und der eigene Trefferklang auf 40 % des
bisherigen Pegels. Nach dem Ruf kehren die Effekte zum eingestellten
Pegel zurück. Pause/Fortsetzen, Skip, Stummschaltung, Abschalten der
Stimmen und Kontextwechsel behalten ihre bisherigen Regeln.
Die übrigen finalen Stimmdaten, insbesondere Akios, bleiben unverändert.


## Version 11.0 – Rens Ultimate

Rens genehmigter WAV bleibt unverändert. Laufzeitverstärkung 1,62 statt 1,35; gleicher Spitzenpegel .92. Während des tatsächlichen Rufs werden ausschließlich Rens Kinoton (.28) und Treffer (.34) abgesenkt; Rücksetzung nach dem Ruf. Bei Standardlautstärke rund 1,6 dB mehr Sprachpegel und 2,7–3 dB mehr relativer Abstand zu den konkurrierenden Effekten. Tests Full/Quick/Instant ohne Musikphase; physischer Hörtest offen.
