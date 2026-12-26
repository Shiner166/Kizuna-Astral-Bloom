# KIZUNA: Astral Bloom – zentrale Projektdokumentation

**Referenzstand: Version 10.0 · Living Haven, Atlas & Heroes**

Dieses Verzeichnis ist die gemeinsame Arbeitsgrundlage für Daniel (Project Owner), ChatGPT (Lead Developer), Gemini (Narrative & Tutorial Design) und GitHub Copilot (Implementierung). Die Dokumentation ersetzt weder den Quellcode noch die vorhandene Projekt-README.

## Orientierung

| Bereich | Datei | Status |
| --- | --- | --- |
| Spielwelt und Charaktere | [Kanon-Referenz](story/kanon.md) | Bestehende Lore, offene Entscheidungen gekennzeichnet |
| Staffel 1 und Fortsetzungen | [Story-Arbeitsplan](story/story-arbeitsplan.md) | Erzählkonzept und Integrationsstand |
| Regeln und technische Quellen | [Spielmechaniken](gameplay/mechaniken.md) | Unveränderte Basis v9.1 |
| Oberflächen und Navigation | [Living Haven, Atlas & Heroes](ui/oberflaechen.md) | Integration läuft |
| Akademie und Nachmach-Übungen | [Tutorial-Anforderungen](tutorial/anforderungen.md) | 55 Lektionen; Zweischrittkurse automatisiert geprüft |
| Abnahme und Verifikation | [QA und Integration](qa/integration.md) | 108 Tests bestanden; native Windows-Prüfung offen |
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

**Version 10.0:** Die freigegebenen Designkonzepte für Stadt-Hub, Weltatlas
und Heldendashboard sind funktional verbunden. Spielstände, Level und
Regeln der Version 9.1 bleiben erhalten. Die automatisierte Abnahme mit
108 bestandenen Tests ist abgeschlossen. Eine native Windows-Prüfung
bleibt offen.
