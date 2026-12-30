# KIZUNA – Voice Bible / Stimmprofile

Stand: 30.12.2026 · Freigegebene Sammlung (21 Aufnahmen).

## Verbindliche Regeln

Die finalen WAVs sind die klangliche Referenz. Niemals überschreiben. Neue Dialoge separat erzeugen, gegen Begrüßung und Kampfruf abhören und erst nach Freigabe übernehmen. Japanisch als Originalsprache. Keine pauschale Übertragung von Akios Intensität auf andere Figuren.

## Herkunft und Grenzen

Die Parameter stammen aus den archivierten Python-Generatoren und den akzeptierten Varianten. Für die Grundstimmen ist V5 bzw. Ren V6 C anhand der Dateinamen und bisherigen Entscheidungen rekonstruiert; die tatsächlichen lokalen CLI-Argumente sind nicht belegt. Sprechername, UUID, Engine-/Modellversion, lokale Wörterbücher und originale audio_query-Antworten fehlen. Style-IDs sind daher die dokumentierten Codewerte, keine unabhängig bestätigte Sprecheridentität. Identische Neusynthese ist nicht garantiert. Die vorhandenen WAVs sind verbindlich.

## Technische Grundlage

VOICEVOX lokal: http://localhost:50021; POST /audio_query und /synthesis mit derselben Style-ID. WAV PCM 16 Bit, mono, 24 kHz. V5 normale Stimmen: pre .035, post .06 Sekunden; Luna ohne Mastering außer Peak-Schutz. V6 Ren: pre .04, post .25. V8–V12: pre .04, post .25, volumeScale 1. Die vollständigen Mora- und Dynamikalgorithmen stehen in den jeweiligen Originalskripten.

PitchScale ist der VOICEVOX-Parameter, nicht eine Angabe in Halbtönen. Mora-Anstieg und Hüllkurvenparameter sind die Werte der Skripte. Gain-Werte sind Faktoren, nicht dB.

## Akio

Feurig, impulsiv, entschlossen. Kräftiger Kampfschrei; Phönix-Cinematic.

### greeting

Referenz: `assets/audio/voices/akio/greeting.wav`

| Parameter | Wert |

|---|---|

| source_version | 5 |

| text | よっ、元気か？ |

| style_id | 40 |

| speedScale | 0.96 |

| pitchScale | 0.015 |

| intonationScale | 1.25 |

| volumeScale | 1 |

| pause_after_ms | 0 |

| provenance | Rekonstruiert aus Generator und Dateiname; lokaler Aufruf nicht protokolliert |

### battle_cry

Referenz: `assets/audio/voices/akio/battle_cry.wav`

| Parameter | Wert |

|---|---|

| source_version | 5 |

| text | 燃え上がれ！ |

| style_id | 40 |

| speedScale | 1.18 |

| pitchScale | 0.025 |

| intonationScale | 1.7 |

| volumeScale | 1.1 |

| pause_after_ms | 0 |

| provenance | Rekonstruiert aus Generator und Dateiname; lokaler Aufruf nicht protokolliert |

### ultimate

Referenz: `assets/audio/voices/akio/ultimate.wav`

| Parameter | Wert |

|---|---|

| source_version | 8 |

| variant | C4_3_final |

| text | 紅蓮の鳳凰よ、燃え上がれ！ |

| style_id | 40 |

| pitchScale | 0.015 |

| volumeScale | 1 |

| speedScale | 0.9 |

| intonationScale | 1.75 |

| mora_pitch_rise | 0.4 |

| vowel_stretch | 0.48 |

| start_gain | 0.7 |

| end_gain | 1.5 |

| pitch_build_start | 0.08 |

| pitch_build_span | 0.87 |

| final_vowel_stretch | 0.12 |

| gain_build_start | 0.04 |

| gain_build_span | 0.91 |

## Aoi

Emotional, hoffnungsvoll, entschlossen. Natürlich bleiben, keine künstliche Vokaldehnung oder ziegenartige Tonhöhen.

### greeting

Referenz: `assets/audio/voices/aoi/greeting.wav`

| Parameter | Wert |

|---|---|

| source_version | 5 |

| text | 待ってたよ！ |

| style_id | 108 |

| speedScale | 0.96 |

| pitchScale | 0.01 |

| intonationScale | 1.35 |

| volumeScale | 0.9 |

| pause_after_ms | 0 |

| provenance | Rekonstruiert aus Generator und Dateiname; lokaler Aufruf nicht protokolliert |

### battle_cry

Referenz: `assets/audio/voices/aoi/battle_cry.wav`

| Parameter | Wert |

|---|---|

| source_version | 5 |

| text | 負けないよ！ |

| style_id | 108 |

| speedScale | 1.04 |

| pitchScale | 0.02 |

| intonationScale | 1.4 |

| volumeScale | 1 |

| pause_after_ms | 0 |

| provenance | Rekonstruiert aus Generator und Dateiname; lokaler Aufruf nicht protokolliert |

### ultimate

Referenz: `assets/audio/voices/aoi/ultimate.wav`

| Parameter | Wert |

|---|---|

| source_version | 11 |

| variant | C_determined_burst |

| text | 天の花よ、咲き誇れ！ |

| style_id | 108 |

| pitchScale | 0.025 |

| volumeScale | 1 |

| speedScale | 0.96 |

| intonationScale | 1.78 |

| mora_pitch_rise | 0.12 |

| vowel_stretch | 0 |

| start_gain | 0.6 |

| end_gain | 1.85 |

| pitch_build_start | 0.2 |

| pitch_build_span | 0.7 |

| final_vowel_stretch | 0 |

| gain_build_start | 0.18 |

| gain_build_span | 0.72 |

## Hana

Liebevoll, niedlich und energiegeladen. Soft-Charakter erhalten; im Kampf begeistert und kraftvoll.

### greeting

Referenz: `assets/audio/voices/hana/greeting.wav`

| Parameter | Wert |

|---|---|

| source_version | 5 |

| text | えへへ、会えてうれしいな。 |

| style_id | 10 |

| speedScale | 0.8929999999999999 |

| pitchScale | 0.045 |

| intonationScale | 1.1520000000000001 |

| volumeScale | 1 |

| pause_after_ms | 0 |

| provenance | Rekonstruiert aus Generator und Dateiname; lokaler Aufruf nicht protokolliert |

### battle_cry

Referenz: `assets/audio/voices/hana/battle_cry.wav`

| Parameter | Wert |

|---|---|

| source_version | 5 |

| text | いくよっ！ |

| style_id | 10 |

| speedScale | 1.026 |

| pitchScale | 0.05 |

| intonationScale | 1.305 |

| volumeScale | 1 |

| pause_after_ms | 0 |

| provenance | Rekonstruiert aus Generator und Dateiname; lokaler Aufruf nicht protokolliert |

### ultimate

Referenz: `assets/audio/voices/hana/ultimate.wav`

| Parameter | Wert |

|---|---|

| source_version | 10 |

| variant | B_magical_burst |

| text | みんな、舞い上がれ！ |

| style_id | 10 |

| pitchScale | 0.05 |

| volumeScale | 1 |

| speedScale | 1.0 |

| intonationScale | 1.65 |

| mora_pitch_rise | 0.14 |

| vowel_stretch | 0.025 |

| start_gain | 0.68 |

| end_gain | 1.6 |

| pitch_build_start | 0.12 |

| pitch_build_span | 0.78 |

| final_vowel_stretch | 0.02 |

| gain_build_start | 0.08 |

| gain_build_span | 0.82 |

## Kai

Tief, ruhig, kontrolliert und autoritativ. Kein aggressives Schreien, aber klarer Unterschied zum Dialog.

### greeting

Referenz: `assets/audio/voices/kai/greeting.wav`

| Parameter | Wert |

|---|---|

| source_version | 5 |

| text | やあ、今日もいい風だね。 |

| style_id | 12 |

| speedScale | 0.98 |

| pitchScale | -0.105 |

| intonationScale | 1.22 |

| volumeScale | 0.92 |

| pause_after_ms | 0 |

| provenance | Rekonstruiert aus Generator und Dateiname; lokaler Aufruf nicht protokolliert |

### battle_cry

Referenz: `assets/audio/voices/kai/battle_cry.wav`

| Parameter | Wert |

|---|---|

| source_version | 5 |

| text | 大地よ、目覚めろ！ |

| style_id | 12 |

| speedScale | 1.06 |

| pitchScale | -0.095 |

| intonationScale | 1.45 |

| volumeScale | 1.05 |

| pause_after_ms | 0 |

| provenance | Rekonstruiert aus Generator und Dateiname; lokaler Aufruf nicht protokolliert |

### ultimate

Referenz: `assets/audio/voices/kai/ultimate.wav`

| Parameter | Wert |

|---|---|

| source_version | 12 |

| variant | B_rising_authority |

| text | 大地よ、轟け！ |

| style_id | 12 |

| pitchScale | -0.085 |

| volumeScale | 1 |

| speedScale | 0.92 |

| intonationScale | 2.05 |

| mora_pitch_rise | 0.23 |

| vowel_stretch | 0 |

| start_gain | 0.55 |

| end_gain | 2.15 |

| pitch_build_start | 0.32 |

| pitch_build_span | 0.62 |

| final_vowel_stretch | 0 |

| gain_build_start | 0.35 |

| gain_build_span | 0.6 |

## Luna

Ruhig, mystisch, würdevoll. Kontrollierte Kraft statt Aggression.

### greeting

Referenz: `assets/audio/voices/luna/greeting.wav`

| Parameter | Wert |

|---|---|

| source_version | 5 |

| text | 月があなたを導いたのね。 |

| style_id | 14 |

| speedScale | 0.88 |

| pitchScale | -0.03 |

| intonationScale | 1.05 |

| volumeScale | 0.88 |

| pause_after_ms | 0 |

| provenance | Rekonstruiert aus Generator und Dateiname; lokaler Aufruf nicht protokolliert |

### battle_cry

Referenz: `assets/audio/voices/luna/battle_cry.wav`

| Parameter | Wert |

|---|---|

| source_version | 5 |

| text | 月の光よ…… |

| style_id | 14 |

| speedScale | 0.96 |

| pitchScale | -0.03 |

| intonationScale | 1.4 |

| volumeScale | 1.0 |

| pause_after_ms | 0 |

| provenance | Rekonstruiert aus Generator und Dateiname; lokaler Aufruf nicht protokolliert |

### ultimate

Referenz: `assets/audio/voices/luna/ultimate.wav`

| Parameter | Wert |

|---|---|

| source_version | 5 |

| variant | 03_ultimate_A_power |

| text | 月よ、闇を解き放て！ |

| style_id | 14 |

| speedScale | 0.96 |

| pitchScale | -0.03 |

| intonationScale | 1.65 |

| volumeScale | 1 |

| processing | V5 synthesize(call=A), master, crescendo |

## Ren

Jung, männlich, heldenhaft und selbstbewusst. Nicht alt oder gehetzt klingen; kurze Texte, klarer Höhepunkt.

### greeting

Referenz: `assets/audio/voices/ren/greeting.wav`

| Parameter | Wert |

|---|---|

| source_version | 6 |

| text | よう、準備はいいか？ |

| style_id | 81 |

| speedScale | 1.04 |

| pitchScale | 0.09 |

| intonationScale | 1.782 |

| volumeScale | 1 |

| pause_after_ms | 0 |

| provenance | Rekonstruiert aus Generator und Dateiname; lokaler Aufruf nicht protokolliert |

### battle_cry

Referenz: `assets/audio/voices/ren/battle_cry.wav`

| Parameter | Wert |

|---|---|

| source_version | 6 |

| text | 道を切り開く！ |

| style_id | 81 |

| speedScale | 1.12 |

| pitchScale | 0.09 |

| intonationScale | 1.782 |

| volumeScale | 1 |

| pause_after_ms | 0 |

| provenance | Rekonstruiert aus Generator und Dateiname; lokaler Aufruf nicht protokolliert |

### ultimate

Referenz: `assets/audio/voices/ren/ultimate.wav`

| Parameter | Wert |

|---|---|

| source_version | 12 |

| variant | A_steady_oath |

| text | 絶対に守る！ |

| style_id | 81 |

| pitchScale | 0.09 |

| volumeScale | 1 |

| speedScale | 0.78 |

| intonationScale | 1.85 |

| mora_pitch_rise | 0.22 |

| vowel_stretch | 0 |

| start_gain | 0.48 |

| end_gain | 2.1 |

| pitch_build_start | 0.3 |

| pitch_build_span | 0.65 |

| final_vowel_stretch | 0 |

| gain_build_start | 0.3 |

| gain_build_span | 0.65 |

| final_version | 13 |

| final_variant | B_heroic_peak |

| postprocessing | {"boost_db": 3.5, "presence": 0.15, "reference": "Reference/Ren_V12_A.wav"} |

## Yuki

Kühl, elegant, präzise; höhere Grundstimme, kein Flüstern am Anfang des Ultimates.

### greeting

Referenz: `assets/audio/voices/yuki/greeting.wav`

| Parameter | Wert |

|---|---|

| source_version | 5 |

| text | あら、来たのね。 |

| style_id | 2 |

| speedScale | 0.95 |

| pitchScale | 0.01 |

| intonationScale | 1.1 |

| volumeScale | 0.88 |

| pause_after_ms | 0 |

| provenance | Rekonstruiert aus Generator und Dateiname; lokaler Aufruf nicht protokolliert |

### battle_cry

Referenz: `assets/audio/voices/yuki/battle_cry.wav`

| Parameter | Wert |

|---|---|

| source_version | 5 |

| text | 凍りつきなさい！ |

| style_id | 6 |

| speedScale | 1.04 |

| pitchScale | 0.025 |

| intonationScale | 1.45 |

| volumeScale | 1.05 |

| pause_after_ms | 0 |

| provenance | Rekonstruiert aus Generator und Dateiname; lokaler Aufruf nicht protokolliert |

### ultimate

Referenz: `assets/audio/voices/yuki/ultimate.wav`

| Parameter | Wert |

|---|---|

| source_version | 9 |

| variant | A_character |

| text | 氷華、咲き乱れろ！ |

| style_id | 6 |

| pitchScale | 0.035 |

| volumeScale | 1 |

| speedScale | 0.96 |

| intonationScale | 1.48 |

| mora_pitch_rise | 0.16 |

| vowel_stretch | 0.18 |

| start_gain | 0.9 |

| end_gain | 1.19 |

| pitch_build_start | 0.16 |

| pitch_build_span | 0.79 |

| final_vowel_stretch | 0.05 |

| gain_build_start | 0.14 |

| gain_build_span | 0.81 |

## Entwicklung und Erkenntnisse

V3–V5: Grundstimmen und Korrekturen; Aoi/Hana getauscht, männliche Stimmen für Akio/Kai/Ren, Yuki höher. V6: Ren C und Akio-Aufbau. V7–V8: Akio C4.3 mit kontinuierlichem Aufbau. V9: Yuki A freigegeben; Aoi/Ren unnatürliche Dehnung, Hana zu wenig Energie, Kai zu dialogartig. V10: Hana B freigegeben. V11: Aoi C freigegeben; V12: Kai B und Ren A als Basis. V13: Ren B durch lokale WAV-Nachbearbeitung freigegeben. Luna V5 Power bleibt unverändert.

## Weiterentwicklung und Integration

Neue Story-Sätze mit Grundstimmenparametern beginnen, nicht mit Ultimate-Parametern. Emotionen separat testen: Freude, Trauer, Wut, Überraschung, Zuneigung. Kurze Kampfrufe bevorzugen. Musik-Ducking und Cinematic-Timing im Spiel lösen, nicht in den Master-WAVs. Keine automatische Normalisierung der Masterdateien.

## Lokale Ergänzung für langfristige Reproduzierbarkeit

VOICEVOX starten und `http://localhost:50021/speakers` sowie `/version` und `/core_versions` im Browser speichern. Sprechername, Style-Name, UUID und Modellversion mit den IDs abgleichen. Lokale Wörterbücher, zusätzliche Story-Aufnahmen und ggf. abweichende Generatoren sichern. Bei neuen Synthesen die vollständige audio_query JSON und den verwendeten Engine-Stand archivieren.

## Sicherung

Die 21 Originalaufnahmen, Generatoren, Manifest, diese Dokumentation und Rens V12-Referenz sind im Paket. Alte Ordner erst löschen, nachdem lokale Zusatzprofile und nicht enthaltene Aufnahmen gesichert und das ZIP lokal getestet wurden.