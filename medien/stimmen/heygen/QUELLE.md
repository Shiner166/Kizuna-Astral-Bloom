# Bestätigte japanische Besetzung — persönliche Testausgabe

## Herkunft

Diese optionalen Medien stammen ausschließlich aus drei bereits vorhandenen,
vom Spieler bestätigten synthetischen HeyGen-Sprachaufnahmen. Die vorliegende
Referenzdatei `KIZUNA-Voice-Acting(1).md` nennt die öffentlichen Stimmen,
exakten Texte und Einstellungen. Keine Stimmklone, keine fremden Anime-Clips.

| Figur | Öffentliche Basisstimme | Voice-ID | Tonhöhe bei Aufnahme | Tempo | Sprache |
|---|---|---|---:|---:|---|
| Aoi | Tomoko – Clear & Professional | `9ffa67f077174a1d9fa51c6f41ed85af` | +1 | 0,95 | ja |
| Hana | Honoka – Vibrant & Catchy | `527ac72040f14312a5401f6289a0fa0c` | +2 | 1,08 | ja |
| Ren | Daiki – Bright & Articulate | `9440ca74611345cc9e7268d97ecd391a` | −2 | 0,93 | ja |

Die drei öffentlichen Voice-IDs wurden im aktiven Sprachkatalog bestätigt;
die alten Aufnahmen wurden über den offiziellen Dateidownload der
HeyGen-Bibliothek abgerufen, ohne erneute Synthese oder Veränderung der
MP3-Originale. Die ursprüngliche Software-Referenz nennt als automatisch
gewähltes Modell `heygen-voice-1`. Das aktuelle Dateiformat ist MP3,
44,1 kHz, Mono. Die SHA-256-Prüfsummen, Clipgrenzen und Laufzeiten stehen im
`schnittplan.json`.

| Original | Datum | Dateigröße | Unveränderter Download |
|---|---|---:|---|
| KIZUNA Aoi A | 26.12.2026 | 136384 Byte | `originale/aoi.mp3` |
| KIZUNA Hana A | 26.12.2026 | 129278 Byte | `originale/hana.mp3` |
| KIZUNA Ren A | 26.12.2026 | 169402 Byte | `originale/ren.mp3` |

Eine erneute Synthese des zunächst geplanten vollständigen Aoi-Sets mit
34 Zeilen wurde am 28.12.2026 durch HeyGen abgelehnt (HTTP 402,
unzureichendes monatliches Freikontingent). Keine weitere Aufnahme und kein
zweiter Versuch wurden gestartet. Das geplante Set wurde nicht generiert;
die 14 folgenden tatsächlichen Ausschnitte stammen aus den früheren drei
Originaldateien. Es wurde kein Ersatzanbieter für diese fehlgeschlagene
Synthese verwendet.

## Tatsächlich vorhandene Ausschnitte

Alle Clipgrenzen liegen in erkannten Sprechpausen. Kurze Randpausen wurden
bewusst erhalten; originaler Rhythmus, Tonhöhe und Geschwindigkeit wurden
nicht verändert. Vorbis-Spieleexport: Mono, 44,1 kHz. Diese Dateien sind
inhaltlich zugeordnete Abschnitte einer vom Nutzer bestätigten Hörprobe,
keine 14 neu eingesprochenen Einzelaufnahmen.

| Datei | Skript / intendierte japanische Zeile | Deutsch | Geeignete Verwendung |
|---|---|---|---|
| `aoi_gruss.ogg` | 大丈夫、私がそばにいるよ。 | Keine Sorge, ich bin bei dir. | Begrüßung, Begegnung |
| `aoi_auswahl.ogg` | 一緒に頑張ろうね。 | Gemeinsam schaffen wir das. | Auswahl |
| `aoi_spezial.ogg` | みんなを守る！ | Ich beschütze euch alle! | Spezial, Boss, Ultimate |
| `aoi_sieg.ogg` | やったね！ | Geschafft! | Sieg, Kombo |
| `hana_combo.ogg` | わあ！すごいね！ (mit Kichern) | Wow, großartig! | Kombo |
| `hana_spezial.ogg` | いっくよー！ | Los geht's! | Spezial, Auswahl, Ultimate |
| `hana_niederlage.ogg` | うう、惜しかったね。 | Oh, das war knapp. | Niederlage |
| `hana_sieg.ogg` | やったー！ | Juhu! | Sieg |
| `ren_boss.ogg` | 俺が守る。 | Ich beschütze dich. | Boss |
| `ren_spezial.ogg` | 任せろ！ | Überlass das mir! | Spezial |
| `ren_auswahl.ogg` | いくぞ！ | Los geht's! | Auswahl |
| `ren_ultimate.ogg` | これで終わりだ！ | Damit ist Schluss! | Ultimate |
| `ren_gruss.ogg` | 大丈夫、俺がいる。 | Keine Sorge, ich bin da. | Begrüßung, Begegnung |
| `ren_sieg.ogg` | 俺たちの勝ちだ！ | Wir haben gewonnen! | Sieg |

Die drei Standard-Ultimates nutzen damit jetzt charaktereigene japanische
Handlungsrufe statt neu eingesprochener Ultimate-Namen. Die bisherigen
Namensaufnahmen, wählbaren A/B-Alternativen und anderen vier individuellen
Standard-Ultimates bleiben physisch unverändert erhalten. Eine vorhandene
eigene Nutzerdatei im Hauptordner `medien/stimmen/` hat weiter Vorrang.
Die alte Standardbesetzung springt bei fehlenden optionalen Testdateien
ein; Rens bislang verwendeter Spezialruf bleibt ebenfalls als Rückfall.
Nicht belegte Ereignisse lösen keine erfundenen neuen Aufnahmen aus.

Die japanischen Zeilen sind die gesicherten Originalskripte; der Nutzer
hat die drei langen Hörproben bereits bestätigt. Die Clipgrenzen wurden
anhand der akustischen Pausen und die Ausgaben auf Dekodierbarkeit, Dauer,
PCM-Fingerabdrücke und Warteschlangenverhalten technisch überprüft.
Unabhängige Hör- und Ausspracheprüfung der einzelnen neuen Auszüge war
in der Entwicklungsumgebung nicht möglich.

## Lizenz- und Veröffentlichungsgrenze

Kein Open-Source-Stimmenpaket und keine pauschale Weitergabefreigabe.
Die Nutzungsbedingungen des Anbieters unterscheiden nach dem Tarif bei
Erzeugung der konkreten Datei. Die vorliegenden drei Testmedien sind
für die persönliche lokale Evaluation durch den Spieler vorgesehen.
Ob sie unter einem kostenpflichtigen Tarif entstanden sind, konnte nicht
unabhängig bestätigt werden; das derzeitige Freikontingent ist erschöpft.
Bis zur Klärung nicht in ein öffentliches GitHub-Repository, öffentliches
Downloadpaket oder kommerzielles Produkt einbauen. Die lokale
`.gitignore` verhindert die versehentliche normale Git-Aufnahme der
Testaudio-Dateien. Die private Quellcode-ZIP für den Nutzer enthält die
Testmedien; vor öffentlicher Weitergabe sind `*.ogg` und `originale/`
aus diesem Unterordner zu entfernen. Das Spiel funktioniert ohne sie.

Offizielle Anbieterinformationen (Prüfung: 28.12.2026):

- [HeyGen Terms of Service, insbesondere §3](https://www.heygen.com/terms)
- [Voice Supplemental Terms](https://www.heygen.com/voice-terms)
- [HeyGen Help Center: Terms and Conditions](https://help.heygen.com/en/articles/8300187-heygen-terms-and-conditions)

Die Tarifauskunft des Help Centers stellt klar, dass ein späteres Upgrade
keine rückwirkende kommerzielle Lizenz für unter dem Free-Tarif erzeugte
Dateien erteilt. Für zukünftige öffentliche Spieleversionen muss die
Nutzungsberechtigung der konkreten Aufnahmen vorliegen. Neue Synthese
erfolgt erst nach ausdrücklicher Freigabe und geklärtem Kontingent.
