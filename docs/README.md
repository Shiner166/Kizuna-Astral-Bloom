# KIZUNA: Astral Bloom – zentrale Projektdokumentation

**Referenzstand: Version 11.3 · Living Astral World: Living Companions**

Dieses Verzeichnis ist die gemeinsame Arbeitsgrundlage für Daniel (Project Owner), ChatGPT (Lead Developer), Gemini (Narrative & Tutorial Design) und GitHub Copilot (Implementierung). Die Dokumentation ersetzt weder den Quellcode noch die vorhandene Projekt-README.

## Orientierung

| Bereich | Datei | Status |
| --- | --- | --- |
| Spielwelt und Charaktere | [Kanon-Referenz](story/kanon.md) | Bestehende Lore, offene Entscheidungen gekennzeichnet |
| Staffel 1 und Fortsetzungen | [Story-Arbeitsplan](story/story-arbeitsplan.md) | Erzählkonzept und Integrationsstand |
| Regeln und technische Quellen | [Spielmechaniken](gameplay/mechaniken.md) | Unveränderte Basis v9.1 |
| Expeditionen und Erinnerungsalbum | [Echoes of Adventure](gameplay/echoes-of-adventure.md) | 5 Routen, 7 Andenken und 6 Galeriekategorien |
| Charakter-Ultimates und Festepisoden | [Astral Ascension](gameplay/astral-ascension.md) | 7 Ultimates, 4 Festivals mit 12 Etappen, Garderobenfreischaltungen v10.4 |
| Filmische Spezialangriffe | [Astral Ascendants](gameplay/cinematic-ultimates.md) | Alle sieben Kinosequenzen im Tiefenmodus; alter 2D-Vergleich nur historisch |
| Individueller Tagesablauf, Stadtleben und Begrüßungen | [Living Companions](ui/living-companions.md) | Neue Begleiter- und Stadtpräsentation v11.3 |
| Stadtereignisse und Vordergrundverkehr | [Haven Moments](ui/haven-moments.md) | Ereignisse, Dialoge, Einstellungen v11.2 |
| Stadtleben und Rundgang | [Haven Streets](ui/haven-streets.md) | Aktionsposen, Bewohner und Rundgang v11.1 |
| Lebendige 2,5D-Hauptmenü-Bühne | [Astral Haven Alive](ui/living-astral-world.md) | Aktivitäten, Kamera, Zeit, Interaktion und Klang v11.0 |
| Oberflächen und Navigation | [Living Haven, Atlas & Heroes](ui/oberflaechen.md) | Bestand v10.0 |
| Bindungen und lebendige Stadt | [Living Bonds](ui/living-bonds.md) | Neue Bindungspfade und dynamischer Haven v10.2 |
| Kampf und Start | [Astral Awakening](ui/kampf-und-start.md) | Neue Kampflayouts, Wächterarena und Startbild v10.1 |
| Akademie und Nachmach-Übungen | [Tutorial-Anforderungen](tutorial/anforderungen.md) | Bisherige 55 Lektionen; neues Ultimate-Labor separat in Astral Ascension |
| Abnahme und Verifikation | [QA und Integration](qa/integration.md) | Aktuelle Regression und native Windows-Prüfung im QA-Bericht |
| Gemini | [Vollständiger Arbeitsauftrag](ai/gemini-instructions.md) | Unverändertes Briefing v8.1 |

## Arbeitsweise

1. **Daniel** entscheidet über neue Handlungsbögen, Mechaniken und Änderungen der Spielvision.
2. **Gemini** liest Briefing, Kanon, aktuelle Regeln und technische Quellen. Story-/Tutorial-Pakete zunächst als Entwurf ablegen, keine Produktionsdateien ändern.
3. **ChatGPT** prüft Vorschläge, aktualisiert den Kanon nach Freigabe und koordiniert Umsetzung, Tests und Release gemäß [AGENTS.md](../AGENTS.md).
4. **Copilot** implementiert ausschließlich vereinbarte Aufgaben, orientiert sich an vorhandenen Projekt- und Copilot-Anweisungen und beachtet die bestehende deutsche Codekonvention.
5. **QA** verifiziert jede neue Mechanik und Übungsfixture im echten Modell. Übernimmt ein Agent mehrere Rollen, bleibt die technische Freigabe nachvollziehbar getrennt.

### Status und Quellen

- **BESTAND**: nachweislich in Code, Texten oder Medien der Referenzversion vorhanden.
- **ENTWURF**: Vorschlag, noch nicht als Kanon oder Funktionsumfang freigegeben.
- **FREIGEGEBEN**: von Daniel genehmigt; kann noch unimplementiert sein.
- **VERIFIZIERT**: konkret getestet; Testdatum, Umgebung, Version und Ergebnis festgehalten.

Bei Konflikten: tatsächlicher Quellcode und Daten definieren implementierte Spielmechaniken. Freigegebener Kanon definiert die beabsichtigte Story. Widersprüche als offene Aufgabe dokumentieren; nicht stillschweigend Regeln oder Lore ändern.

### Versionierung

- Vor Änderungen Referenzversion/Commit und Bearbeiter nennen. Pro Produktionsmodul einen Verantwortlichen pro Durchlauf bestimmen.
- Entwürfe getrennt vom Bestand halten; erst nach Review und Daniels Freigabe in verbindliche Dokumente übernehmen.
- Änderungen an Regeln, Lore, Übersetzungen, Datenformaten und Tests gemeinsam dokumentieren. Im Release die englische [README](../README.md) und den [Changelog](../CHANGELOG-DE.md) aktualisieren.
- Keine doppelten Vollkopien des Produktionsquellcodes im Repository unter `docs/`. Austauschpakete für andere KI-Systeme sind versionierte, separat exportierte Momentaufnahmen.
- Keine persönlichen Spielstände, Geheimnisse, lokalen Logs, Windows-Runtimes oder Entwicklungs-Caches in die Dokumentation einchecken.
- Ab Version 10.1 exklusiv Quellcode-ZIP erstellen, ohne EXE oder mitgelieferte Windows-Laufzeit. Eine Portable-Ausgabe erst nach erneuter ausdrücklicher Freigabe durch Daniel bauen.

**Version 10.6:** Lokale Profile, drei Einstiegstrainings, neue Festival-Kostüme, Astralsegen, 21 Begegnungsmotive und Aois Cinematic. Siehe [Starlight Beginnings](gameplay/starlight-beginnings.md).

**Version 10.5:** Charakterexpeditionen, Erinnerungsalbum, längere Begegnungen, japanische Ultimate-Rufe und eindeutige Charakter-EP-Anzeige.

**Historische Version 10.4:** Sieben individuelle Ultimate-Angriffe mit getrenntem
Trainingslabor, vier permanente Festepisoden mit insgesamt zwölf
Herausforderungen, neue saisonale Kostüme und Musik. 223/223 Tests bestanden; native Windows-Ausführung und physische Audioausgabe sind offen.

**Historische Version 10.3:** Garderobe, 42 Story-Ausdrucksvarianten und
filmischer Siegesbildschirm. 188 automatisierte Tests bestanden.

**Historische Version 10.2:** Lebendige Stadt und sieben individuelle Beziehungspfade,
21 Begegnungen, sieben neue Kostüme und 14 Ausdrucksvarianten. Startbild
zwei Sekunden. 157 automatisierte Tests bestanden.

**Historische Version 10.1:** Neue interaktive Kampflayouts, filmisch inszenierte
Wächterarena und einsekündiges Original-Titelbild vor der Namenseingabe.
Spielregeln und Speicherformat unverändert. Die abschließende Abnahme
mit 127 bestandenen Tests ist abgeschlossen; native Windows-Ausführung
wurde nicht geprüft.

**Historische Version 10.0:** Die freigegebenen Designkonzepte für Stadt-Hub, Weltatlas
und Heldendashboard sind funktional verbunden. Spielstände, Level und
Regeln der Version 9.1 bleiben erhalten. Die automatisierte Abnahme mit
108 bestandenen Tests ist abgeschlossen. Eine native Windows-Prüfung
bleibt offen.
