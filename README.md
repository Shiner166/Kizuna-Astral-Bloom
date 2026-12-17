# KIZUNA: Astral Bloom
**Connect. Awaken. Shine.**

Ein eigenständiges, offline spielbares Anime-Match-3-Spiel in Python und Pygame. Die überarbeitete Fassung verwendet den ursprünglichen KIZUNA-Titelentwurf, sieben eigene Anime-Porträts, fünf Kapitel-Hintergründe und einen illustrierten magischen Shop.

## Start unter Windows / VS Code

Entpacke das ZIP-Archiv in einen neuen Ordner und öffne den Ordner `Kizuna-Astral-Bloom` in VS Code. Voraussetzung: Python 3.12.

Im VS-Code-Terminal:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Alternativ bei bereits eingerichtetem Pygame: `python main.py`.

**Hinweise:** Die erste Sprache ist Englisch. Oben rechts im Hauptmenü oder in den Einstellungen lässt sich jederzeit auf Deutsch wechseln. Eine bereits gespeicherte Sprachwahl bleibt erhalten. Spielstände werden wie zuvor im benutzerspezifischen Ordner `KizunaAstralBloom` gespeichert. Der neue Projektordner enthält keine Spielstände. Sicherung deines bisherigen Git-Projekts vor einer Übernahme empfohlen; die vorhandene `.github/copilot-instructions.md` behalten.

## Bedienung

- Zwei benachbarte Porträts anklicken oder per Pfeiltasten und Enter auswählen.
- Drei oder mehr gleiche Porträts in einer Reihe kombinieren. Spezialfiguren und Kaskaden erhöhen die Chancen auf hohe Punktzahlen.
- Goldene Rahmen markieren einen gültigen Zug. Ungültige Tausche werden animiert zurückgenommen.
- Esc: Pause / zurück; F11: Vollbild; 1, 2, 3: vorhandene Power-ups benutzen.
- In den Einstellungen können Musik, Effekte und reduzierte Bewegung eingestellt werden.

## Version 4 – Astral Impact

- **Bildschirmweite Spezialeffekte:** neue Astral-Ebene mit farbigen Lichtstrahlen, Ringen, Blüten, Funkeln, Lichtbändern, Supernova-Schockwellen und Anime-Titelleisten inklusive Charakterportrait. Die Effekte entstehen beim Erzeugen UND beim Auslösen einer Kraft. Mehrfachkombinationen und Kaskaden erhalten eigene Einblendungen. Die Effekt-Ebene ist zeitbasiert, pausiert im Pausenmenü, verändert die Spielregeln nicht und lässt sich mit „Reduzierte Bewegung“ deaktivieren. Sie kann mehrere gleichzeitige Spezialauslöser darstellen (maximal vier, um die Grafiklast zu begrenzen).
- **Sound:** sieben eigene Astralklangfarben, die unabhängig von der Hintergrundmusik abgespielt werden. Japanische Combo-Reaktionsnamen: Sugoi!, Wa, sugoi!, Saikou!. Sprache lässt sich separat abschalten.
- **Optionale Anime-Stimmen:** das passende kostenlose OYU KAWAII VOICE SAMPLE PACK VOL.1 ist dokumentiert, aber wegen nicht zugänglicher externer Downloads nicht enthalten. Lade das Originalpaket unter https://oyu-bgm.booth.pm/items/6322979 herunter; führe `python werkzeuge/stimmen_importieren.py` aus und wähle die ZIP-Datei. Danach das Spiel neu starten. Die Einstellungen zeigen, ob Stimmen geladen sind, und bieten eine Hörprobe. Details und Lizenz: `medien/stimmen/README.md`. Keine Open-Source/CC0-Audios behauptet.
- **Größeres Fenster:** Standard 1536 × 864 statt 1280 × 720, mit automatischer Größenanpassung an kleinere Monitore; die interne 16:9-Auflösung bleibt erhalten. F11 schaltet in den Vollbildmodus.
- **Standardsprache:** Englisch ist für neue Spielstände und als Fallback gesetzt. Eine bewusst gespeicherte Sprachwahl bleibt erhalten.
- **Tests:** 13 automatisierte Regressionstests, zusätzlich visuelle Kontrolle der gerenderten Spezialeffekte. Die importierten Sprachdateien wurden mit synthetischen Testdateien geprüft; die echten Sprecher-Samples und Windows-Audioausgabe konnten hier nicht gehört werden.

## Version 3 – Astral Awakening

- **Sterne:** echte gezeichnete Sternsymbole statt fehlender Unicode-Zeichen, animierte Vergabe mit Klang. Im Level und im Levelmenü sind die Punkteschwellen sichtbar. Für jeden Stern müssen sämtliche Levelziele erfüllt sein. Nach Erreichen des Minimalziels kann man weiterspielen oder das Level mit der Bildschirmtaste / F abschließen; beim dritten Stern oder bei Zugende endet es automatisch. Beispiel Level 1: 300, 345 und 405 Punkte.
- **Musik:** das eigene ruhige, 160 Sekunden lange Instrumentalstück *Azure Reverie* liegt als OGG vor und läuft als Endlosschleife unabhängig von den Spieleffekten. Lautstärke und Stummschaltung bleiben einstellbar. Falls beim Update keine Musik zu hören ist, bestehende Lautstärke- und Stummschaltungseinstellungen prüfen.
- **Kombos:** animierte Meldungen, aufsteigende Punkte, verschiedene Klangfolgen, Lichtstrahlen, Partikel, Explosionen und besondere Markierungen. Eine neue Spezialfigur kann in jeder Kaskade entstehen und bleibt während ihrer Erzeugungswelle erhalten.
- **Hauptmenü / Pause:** individuelle, lokalisierte Charakterdialoge, Länderflaggen für Deutsch und Englisch und Rückkehr ins Hauptmenü mit Sicherheitsabfrage.
- **Spielername:** bei jedem Start bestätigen oder ändern (1–20 Zeichen). Lokale Bestenliste speichert den besten abgeschlossenen Levelversuch je Name und Level. Der vorhandene Fortschritt, Münzen und Shop-Inventar bleiben auf diesem Computer gemeinsam nutzbar; kein Online-Konto. Alte, namenlose Bestwerte bleiben erhalten, werden aber keinem Spieler automatisch zugeschrieben.
- **Stimmen:** optional vorbereitet; es werden keine externen Sprachdateien mitgeliefert. Siehe `medien/stimmen/README.md`. Dort ist eine CC0-Quelle für englischsprachige weibliche Anime-inspirierte Stimmen verlinkt; Dateien einfach entsprechend benennen und ablegen.

### Die sieben Astralkräfte

Eine markierte Spezialfigur mit einer beliebigen benachbarten freien Figur tauschen, um sie auszulösen. Spezialfiguren können sich ebenfalls gegenseitig auslösen und ihre Effekte kombinieren.

| Formation | Astralkraft | Wirkung |
|---|---|---|
| 4 gleiche horizontal | Wellenstrahl | Ganze waagerechte Reihe |
| 4 gleiche vertikal | Himmelsstrahl | Ganze senkrechte Spalte |
| 4 gleiche als 2×2 | Sternendiagonale | Beide Diagonalen |
| 5 gleiche in Reihe | Seelen-Aura | Alle Porträts des getauschten Nachbartyps |
| T- oder L-Form | Blütenexplosion | 3×3 Bereich |
| Plusform | Astralkreuz | Ganze Reihe und Spalte |
| 6+ gleiche in Reihe | Supernova | 5×5 Bereich |

Die sieben Anime-Figuren bleiben unverändert. Astralkräfte sind Markierungen auf diesen Porträts, keine zusätzlichen Figurentypen.

## Vorherige Überarbeitung (Version 2)

- Rekonstruktion des ursprünglichen KIZUNA-Titelcovers als SVG und PNG.
- Originelle KI-generierte Anime-Grafiken: sieben Porträts, fünf Kapitel-Hintergründe, ein Shop-Hintergrund und drei Power-up-Illustrationen.
- Vergrößertes Tutorial mit vier Schritten und Zeilenumbrüchen, vollständige deutsche und englische Texte mit Umlauten.
- Animierte Tausch-/Rücktauschbewegungen, Treffer-Partikel, Fallbewegungen, Kaskaden, Misch-Effekt, Punktanimation, Titelpuls, schwebende Partikel, Parallax, Charakterwechsel, Button-Reflexe und Menüübergänge.
- Ressourcen- und Text-Caching, direkte Ausgabe bei 1280 × 720, beschleunigte lokale Zugprüfung.
- Die Spiellogik bleibt von der zeitbasierten Darstellung getrennt. Eingaben werden während der Auflösung gesperrt; Pause und Beenden bleiben möglich.
- Shop, Inventar und lokaler Spielstand stammen aus der bestehenden Implementierung.
- Die 20 Level-Konfigurationen und Übersetzungsdateien fehlten in den übergebenen Python-Dateien. Sie wurden anhand des bisherigen Projektkonzepts neu erstellt; die genauen Werte der nicht mitgelieferten Originaldateien sind unbekannt. Späte Level müssen noch durch menschliche Spieltests ausbalanciert werden.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

13 automatisierte Tests bestanden mit Python 3.12.16 / Pygame 2.6.1 auf Linux und virtuellem SDL-Bildschirm und Audioausgabe (Dummy-Treiber): Leveldaten, Startfeld, Übersetzungsplatzhalter, Tausch und Rücktausch, beschleunigte Zugprüfung, Menüs, Tutorial, Umfang und Auflösung der Animationen, Eingabesperre, Pausenfunktion, Bildressourcen, sieben Spezialformationen, Vierertausch und Strahlwirkung, Sternziele, Nameneingabe, Bestenliste, Spielstandmigration und gestartete Musik parallel zu einem Combo-Sound. Windows-spezifische Darstellung, Audioausgabe und reales Spielerlebnis sind noch auf deinem Rechner zu testen. Eine garantierte Absturzfreiheit lässt sich daraus nicht ableiten.

## Ressourcen

Alle neuen Bilddateien sind im Projekt unter `medien/grafiken/` enthalten. Keine Downloads oder Internetverbindung zum Spielen notwendig. Die Bilder wurden als eigene Anime-Fantasy-Stilillustrationen erstellt, nicht aus bekannten Spielen oder Anime-Serien übernommen. Einzelne Gesichtsmimik/Blinzel-Spriteframes sind nicht enthalten. Die eigene Musikkomposition und die synthetischen Klangreaktionen werden offline abgespielt. Das optionale Werkzeug zum Erzeugen des Musikstücks liegt unter `werkzeuge/komponiere_musik.py` (benötigt NumPy und FFmpeg, für das normale Spiel nicht erforderlich). Für die spätere Veröffentlichung die Nutzungsbedingungen der Grafiken und den Spielnamen prüfen.

## Projektstruktur

```text
Kizuna-Astral-Bloom/
├── main.py
├── requirements.txt
├── requirements-dev.txt
├── spiel/
│   ├── anwendung.py
│   ├── animationen.py
│   ├── darstellung.py
│   ├── spielzustand.py
│   └── weitere Spielmodule
├── daten/
│   ├── level/level.json
│   └── sprachen/
├── medien/
│   ├── grafiken/
│   ├── musik/azure_reverie.ogg
│   └── stimmen/README.md
├── werkzeuge/
└── tests/
```
