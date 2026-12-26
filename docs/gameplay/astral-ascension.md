# Astral Ascension – Ultimates und Jahreszeitenfeste

**Referenzstand: Version 10.4 · Astral Ascension**

Diese Erweiterung verbindet charakterbezogene Angriffe mit zwölf optionalen
Festherausforderungen. Der bestehende Kanon, die 20 Kampagnenlevel und die
55 Lektionen mit Meisterschaftsspeicherung bleiben bestehen.

## Ultimates

| Figur | Fähigkeit | Trefferbild | Taste |
| --- | --- | --- | --- |
| Aoi | Gezeitenkrone / Tidal Crown | Zwei benachbarte Zeilen | F1 |
| Yuki | Kristallwalzer / Crystal Waltz | Bis zu 16 Figuren bei Kristallen, sonst Ecken | F2 |
| Hana | Blütenheiligtum / Blossom Sanctuary | Raute mit bis zu 13 Figuren | F3 |
| Luna | Mondfinsternis / Lunar Eclipse | Beide Hauptdiagonalen | F4 |
| Ren | Dämmerungsklinge / Duskblade | Vollständiges Zeilen-/Spaltenkreuz | F5 |
| Kai | Smaragdhain / Emerald Grove | Kai und nächstgelegene Figuren bis zum Limit 16 | F6 |
| Akio | Phönixaufstieg / Phoenix Ascension | 4 × 4 Quadrat | F7 |

### Spielregeln

- Ladung beginnt pro Partie bei null und wird nach Figur getrennt erfasst.
  Zwölf Figuren desselben Typs, die aufgrund gültiger Spielertauschzüge
  einschließlich Kaskaden entfernt werden, laden eine Kunst vollständig auf.
  Keine Ladung durch ungültige Tausche, Ultimate-Angriffe oder einzelne
  Power-ups. Mit Erreichen des Limits von zwei Ultimate-Angriffen wird
  keine weitere einsetzbare Ladung benötigt.
- Pro Partie sind zwei Ultimates und je Figur höchstens eines möglich.
  Eine Aktivierung kostet keinen Zug, ist aber nur bei einer spielbaren,
  nicht beendeten Partie mit vorhandenen Zügen und Bindungs-LP erlaubt.
  Der echte Spielzustand bestimmt das Trefferbild; bei mehreren passenden
  Formen werden Figuren, Kristallnachbarschaft und Spezialfiguren gewichtet.
- Das Auflösen nutzt die regulären Kombinationen und Wertung. Eine reine
  Vorschau ändert weder Brett noch Zufallsgenerator.
- Nur Kampagne und Festival erlauben diese Angriffe. Endlos- und
  Ateliermodus behalten ihre vorherigen Regeln; das Trainingslabor verwendet
  eine isolierte Modellinstanz, keine Kampagnenbelohnungen.
- Die Oberfläche zeigt Ladung, Verfügbarkeit, Restbudget und beim Überfahren
  die betreffenden Felder. Nach Auswahl per Maus oder F1–F7 erfolgt die
  0,68-Sekunden-Einblendung mit eigenem Bild; erst dann werden die
  Trefferanimation und der Klang abgespielt. Reduzierte Bewegung lässt die
  Einblendung aus; tatsächliche Ziel- und Ergebnisdaten bleiben sichtbar.

### Üben im Ultimate-Labor

Astral-Akademie → Ultimate-Labor (U). Die sieben vorgeladenen Übungsbretter
haben echte, deterministische Spielfeldzustände. Figur per Maus, Pfeiltaste
oder F1–F7 wählen, mit Enter/Leertaste aktivieren. Nach abgeschlossener
Animation lässt sich die Übung jederzeit zurücksetzen oder wechseln.
Escape führt zur Akademie zurück. Es werden weder Münzen, Ressourcen,
Inventar, Kampagnen-EP noch Meisterschaftsfelder verändert.

## Festivals

Jahreszeitenfeste sind unabhängig vom aktuellen Datum permanent verfügbar.
Die vier separaten Geschichten begleiten jeweils eine bekannte Figur;
sie enthalten keine vorweggenommenen Enthüllungen des Kampagnenstrangs.
Jede Episode besitzt drei Etappen. Die ursprüngliche saisonale Ebene
ist Etappe 1; spätere Stufen erhöhen Punktziele und Kristallaufgaben und
führen Sammlungsvorgaben für die jeweilige Begleitfigur ein.

| Festival | Begleitung | Belohnung nach Etappe 3 | Musik |
| --- | --- | --- | --- |
| Sakura | Hana | Kirschblütenpoesie | Lanterns in Bloom |
| Sommer | Kai | Sonnenküste | Sunlit Shores |
| Halloween | Luna | Mondmaskerade | Moonlit Masquerade |
| Winter | Akio | Winterglut | Snowlight Promise |

Beim ersten erfolgreichen Abschluss einer Etappe werden **75, 100 bzw.
125 Münzen** gutgeschrieben. Ein abgeschlossenes Kapitel öffnet die
folgende Etappe; Wiederholungen können Bestwerte verbessern, aber keine
einmalige Prämie erneut auszahlen. Das Finale schaltet das passende
individuelle Kostüm frei. Die Auswahl erfolgt freiwillig in der Garderobe,
mit unveränderten Freischaltbedingungen für die früheren Fest- und
Bindungskostüme. Story-Szenen der Kampagne nutzen weiterhin ihre fest
definierten Standardkleidungs-Ausdrucksvarianten.

Die Festübersicht ist über Spielmodi → Festivals erreichbar. Links/rechts
oder 1–4 wählen das Fest; auf der Detailansicht wählen 1–3 bzw. die Pfeile
die Etappe. Eingabe/Leertaste startet eine freigeschaltete Etappe.
K öffnet die Garderobe der zugehörigen Figur, Escape schließt die Ansicht.
Sieg und Wiederholung verwenden den tatsächlich gespielten Festivalabschnitt.
Alle neue UI-Texte und kurzen Geschichten werden in Deutsch und Englisch
bereitgestellt; die Sound-Rufe sind bewusst Englisch in beiden Sprachen.

## Speichern und Migration

- Etappenmarker `festival_belohnt` und Schlüssel `zusatzrekorde` behalten
  die alten Kennungen der ersten Etappe. Neue Etappen ergänzen je einen
  Suffix `.2` oder `.3`. Dadurch gilt bereits abgeschlossene ursprüngliche
  Festprogression weiter und verhindert wiederholte Einmalprämien.
- Das optionale Wörterbuch `festival_kostueme` speichert je Figur eine
  rechtmäßig freigeschaltete, ausgewählte Saisonvariante. Die alten
  Standard-, Festtags- und Bindungsoutfits bleiben eigenständige
  Garderobenoptionen.
- Ultimate-Ladung und verbrauchte Künste sind vorübergehende Partie-Zustände;
  kein permanenter Talent- oder Ressourcenwert.
- Kapitel der Kampagne, Story-IDs und bisherige Spielstände bleiben erhalten;
  die neue Persistenz verwendet die vorhandenen Speichertransaktionen.

## Technische Quellen und Medien

- `spiel/ultimates.py`: Metadaten, Limits und deterministische Trefferwahl.
- `spiel/spielzustand.py`: Ladung, Aktivierung und Auflösung mit tatsächlichen
  Spielfeldregeln.
- `spiel/ultimateoberflaeche.py`: Ultimates-HUD, Vorschau, Cut-in und Labor.
- `spiel/spielmodi.py`, `spiel/festivaloberflaeche.py`: Jahreszeitenfeste,
  Etappen, Geschichte, Karte und Navigation.
- `spiel/bindungen.py`, `spiel/speicherung.py`: Garderobenvariante,
  Fortschritt, Einmalbelohnung und Bestwerte.
- `spiel/audio.py`: vier zusätzliche Weltmusikschlüssel, sieben
  Ultimate-Spezialklänge, Sprachwarteschlange und Ersatzruf.

[Grafikherkunft](../../medien/GRAFIKEN.md) ·
[Festival-Musik](../../medien/musik/QUELLE-FESTIVAL.txt) ·
[Ultimate-Stimmen](../../medien/stimmen/standard/QUELLE-ULTIMATES.txt).

Die neuen Musik- und Sprachdateien wurden unabhängig dekodiert und auf Pegel,
Dauer und Unterschiede geprüft; SDL-Dummy-Audio-Tests sind vorhanden.
Die subjektive Hörprüfung der Instrumentierung, Aussprache und Übergänge
sowie native Windows-Ausführung und physische Audioausgabe stehen noch aus.
