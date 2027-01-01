# Living Companions · 11.3

Die bestehenden sieben Gefährten, Kostüme, ihre drei Bindungsbegegnungen pro Figur, Stadtökonomie und Kampagnenregeln bleiben erhalten. Die Erweiterungen lesen Fortschrittsdaten des aktiven Profils und ergänzen die Stadtpräsentation. Neue Stadtgespräche sind optional, bevor sie ein bestehendes Menü verlassen, müssen sie geschlossen werden. Sie verleihen keine Kampagnensiege, XP oder Ressourcen.

- Morgens, tagsüber, abends und nachts unterschiedliche sichtbare, charakterbezogene Tätigkeiten; die bisherigen Tagposen bleiben.
- Persönliche Stadtmomente mit Antwortmöglichkeiten ergänzen den bestehenden Bindungsdialog, keine automatischen romantischen Entscheidungen.
- Ausbauabhängige lokale Aktivitäten bei den sechs Bauwerken, wechselnde Besucher sowie Storyentwicklung abhängig von tatsächlich abgeschlossenen Levels.
- Begrüßungstexte werden pro Figur aus den drei abgearbeiteten Bindungsbegegnungen abgeleitet: Stufe 0–3, zwei Varianten; explizite Beziehungspfadwahl wird respektiert. Wiederholungen und Charakter-EP erzeugen keinen zusätzlichen Bindungsrang.
- Sprach-/Textwahl Deutsch oder Englisch, bestehende japanische Sprachaufnahmen unverändert.
- Pro Profil werden flüchtige Stadtinteraktionen zurückgesetzt. Speicherformat unverändert. Reduzierte Bewegung wird berücksichtigt.

Technische Module: `spiel/haven_tagesablauf.py`, `spiel/haven_gruesse.py`, `spiel/haven_begegnungen.py`, `spiel/haven_entwicklung.py`. Integration in Haven-HUD, Heldensicht, direkten Gesprächen und gemeinsamen Haven-Weltrenderer. Modale Fenster konsumieren Tastatur und Maus, damit keine anderen Menüaktionen ausgelöst werden. Die drei Ereignisleisten zeigen nur gerade verfügbare optionale Interaktionen.

