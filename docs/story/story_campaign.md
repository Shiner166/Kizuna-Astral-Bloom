# Staffel 1 – Die zweite Laterne

**Version:** 9.1  
**Autoritativer Dialogtext (DE und EN):** `daten/story/szenen.json`.  
**Umfang:** 15 Kampagnenszenen, 7 freiwillige Stadtgespräche, 216 vollständige zweisprachige Dialogzeilen (8–12 Sprecherwechsel je Szene) und 7 neue Menütexte. Identische 22 Szenen-IDs und Auslöser wie v9.0; keine zusätzlichen Pflichtszenen bei normalen Zwischenleveln.

**Prüfstatus der Inhalte:** Originaler Story-Loader akzeptiert die Datei. JSON-Struktur, ID-/Trigger-Vertrieb, gültige Bildnamen, Sprecher-IDs und beide Sprachen geprüft. Die längste einzelne Textzeile umfasst 155 Zeichen; die Darstellung einzelner Zeilen, Save-Migration und vollständige Ingame-Abläufe werden getrennt abgenommen.

Die Hauptdialoge und freiwilligen Begegnungen erklären jetzt Zusammenhang, Vorgeschichte, Einstieg der Gefährten, konkrete Gründe für die Reisen, emotionale Entwicklung und wiederkehrende Mystery-Hinweise. Die Geschichte ist in klickbare Sprecherwechsel unterteilt, nicht in lange ungeteilte Textwände. Es bleibt möglich, Szenen zu überspringen und im Archiv nachzulesen.

## Level-Beats

Szenen-IDs verweisen auf tatsächlich vorhandene Daten. Beschreibungen ohne eigene Szenen-ID sind dramaturgische Leitideen beim Spielen, keine zusätzlich implementierten Dialoge, Spielobjekte oder Gebiete.

| Level | Handlung und Zweck | Szene / Bezug |
| --- | --- | --- |
| 1 | Der Riss lässt Weltenwege zerbrechen. Luna gesteht die Öffnung des Mondtors und ihren Ruf, Yuki entdeckt absichtlich beschädigtes Sechsstrahlensiegel, vier Freunde beginnen die Reise. | `story.l01.vor` |
| 2 | Erste Splitterspuren und Reise zwischen gefährdeten Inseln. | Puzzle |
| 3 | Ren und Akio helfen den Reisenden und bereiten sich auf die Prüfung vor. | Puzzle; Stadtgespräch Ren ab Abschluss |
| 4 | Ren und Akio schließen sich der Reise an. Sakura will ihren Garten nicht erneut auf Kosten eines Übergangs verlieren. Die Gruppe zeigt, dass Schutz und Öffnung zugleich möglich sind. Sakura gibt erstes Ankerlicht und Hinweis auf Thorn. | `story.l04.vor`, `story.l04.nach` |
| 5 | Kai führt durch seinen Wald und schließt sich dem Weg an. Die Namen der Bäume verstummen. Ein altes Grenzsiegel bestätigt die frühere Manipulation des sechsten Strahls. | `story.l05.vor` |
| 6–7 | Suche nach dem Kristall und dem verbotenen Schwur-Archiv. | Puzzle |
| 8 | Thorn fürchtet, denselben Verlust noch einmal erleben zu müssen. Nach der Prüfung teilt er die Abschrift des alten Befehls; ein äußerer Weg war Teil des ursprünglichen Stroms. Das Tonsignal erklingt aus den Tiefen. | `story.l08.vor`, `story.l08.nach` |
| 9 | Aoi kehrt zum gläsernen Meer zurück; eine Erinnerung an das heilende Eis beleuchtet ihre Vorgeschichte mit Yuki. Abyss' Halle bewahrt die Stimmen, der Strom versiegt. | `story.l09.vor` |
| 10–11 | Suche nach der Halle, Erinnerung und Loslassen werden persönliche Fragen. | Puzzle; Stadtgespräch Yuki ab Abschluss L10 |
| 12 | Abyss hält Stimmen fest, um nicht erneut zu verlieren. Die Gruppe belebt den Strom, ohne das Echo zu zerstören. Die Botschaft der Zurückgelassenen wird hörbar. Der dritte Splitter führt zum Himmel. | `story.l12.vor`, `story.l12.nach` |
| 13 | Ren kehrt in seine alte Ausbildungsstätte zurück. Die gesperrten Übergänge verletzen seinen heutigen Schutzbegriff; Aureon besitzt das Befehlbuch. | `story.l13.vor` |
| 14–15 | Sturm und Brücken, Fragen von Pflicht und Verantwortung. | Puzzle |
| 16 | Aureon vertraute auf Befehle, weil er durch einen Zusammenbruch Gefährten verlor. Nach einem erneuten Beweis geteilter Verantwortung zeigt er die letzte Seite: Eclipse ist gezwungenermaßen oder aus schwerem altem Eid der lebende Spiegel des Rituals. | `story.l16.vor`, `story.l16.nach` |
| 17 | Luna kehrt zum Mondtor zurück; vier Anker zeigen, dass die Last verteilt werden kann. Sie benennt ihren Fehler, findet Vertrauen zurück und übernimmt freiwillig die Führung. | `story.l17.vor` |
| 18–19 | Vorbereitung auf die letzte Prüfung, Zusammenführung der Anker. | Puzzle |
| 20 | Eclipse fürchtet die erneute Katastrophe. Die Gruppe zeigt ihr einen Weg ohne erneute Opferung; alle Heimwege leuchten. Yuki und Aoi sprechen die gewünschte persönliche Nähe aus. Ein Signal von der noch versiegelten Außentür antwortet auf die vereinten Anker. | `story.l20.vor`, `story.l20.nach` |

## Optionale Stadtgespräche

Die bestehenden Freischaltschwellen bleiben unverändert. Jedes Gespräch vertieft einen bestimmten persönlichen Konflikt oder eine Beziehung. Kein Gespräch ist für das Verständnis der Haupthandlung zwingend, und alle freigeschalteten Gespräche können wieder gelesen werden.

| Level abgeschlossen | ID | Emotionaler Beat |
| --- | --- | --- |
| 1 | `story.stadt.hana` | Hana und Kai erinnern sich an ihren ersten Garten und versprechen, einen gemeinsamen Samen zu pflanzen und später Tee unter der ersten Blüte zu trinken. |
| 3 | `story.stadt.ren` | Ren erzählt vom Druck seiner Ausbildung; Akio zeigt, dass freiwillige Freundschaft nicht dieselbe Sache wie Dienstpflicht ist. |
| 8 | `story.stadt.kai` | Kai fragt sich, wer er ohne unveränderlichen Eid sein darf. Hana erinnert ihn an seine eigenständigen Eigenschaften; ein offenes Gartenschild wird zum Gegenentwurf. |
| 10 | `story.stadt.yuki` | Yuki vertraut Aoi ein Glas mit einer Stimme an und offenbart, dass sie schon ihre erste Begegnung im Eis bewahren wollte. Aoi respektiert die Grenze und bietet gemeinsame Gegenwart an. |
| 12 | `story.stadt.aoi` | Aoi kann Überforderung erstmals ausgesprochen zugeben; Yuki bietet ihr freiwillig Nähe statt Lösungen an. |
| 16 | `story.stadt.akio` | Akio erklärt, warum er seine alte Heimat verlassen hat; Ren erkennt seine Stärke ohne Zerstörung an. Die Szene zeigt gewählte Kameradschaft. |
| 17 | `story.stadt.luna` | Luna beginnt eine neue Karte: nicht für ihre Schuld, sondern für den gemeinsamen Heimweg. Ren vertraut ihr Führung zu und unterstützt sie. |

## Datenschnittstelle v9.1

```json
{
  "szenen": [
    {
      "id": "story.l01.vor",
      "level": 1,
      "zeitpunkt": "vor",
      "hintergrund": "kirschblueten.jpg",
      "titel": {"de": "I · Als die Sterne verstummten", "en": "I · When the Stars Fell Silent"},
      "zeilen": [
        {
          "sprecher": "Hana",
          "typ": 2,
          "boss": null,
          "stimmung": "freudig",
          "text": {
            "de": "Willkommen zurück in Astral Haven! Ich wollte euch die erste Astralblüte zeigen. Aber ... warum treiben ihre Blütenblätter zum Himmel?",
            "en": "Welcome back to Astral Haven! I wanted to show you the first astral blossom. But... why are its petals drifting into the sky?"
          }
        }
      ]
    }
  ],
  "menue": {
    "0": {"de": "...", "en": "..."}
  }
}
```

Gekürzter Schemaausschnitt; vollständige Daten siehe `daten/story/szenen.json`. `zeitpunkt` ist `vor`, `nach` oder `stadt`; `vor` vor Levelbeginn, `nach` nach erfolgreichem Levelabschluss, `stadt` Level-Schwelle. Bildnamen sind bereits vorhandene Dateinamen in `medien/grafiken/`. Jede Sprecherzeile nutzt entweder den Gefährtenindex `typ` (0–6) oder den Wächterindex `boss` (0–4), die andere Angabe bleibt null.

Neues optionales Regiemerkmal `stimmung`: `ruhig`, `freudig`, `besorgt`, `traurig`, `erstaunt`, `nachdenklich`, `entschlossen`, `zaertlich`, `humor`, `zornig`. Die Werte beschreiben eine beabsichtigte Darstellungsrichtung. Sie sind keine Garantie für zehn eigene Bildvarianten. Bei fehlender grafischer Unterstützung bleibt der Dialog normal darstellbar.

## Redaktionelle Kontinuität

- Die `id`-Werte bleiben absichtlich identisch. Vorher gelesene Szenen bleiben mit ihrem bisherigen Schlüssel gespeichert und können in überarbeiteter Form aus dem Archiv aufgerufen werden; keine erzwungene Wiederholung aller Texte.
- Begrenzung auf 8–12 Zeilen pro Szene, kurze einzelne Textpassagen in beiden Sprachen, natürliche Sprecherstimmen statt ausufernder Erklärungstexte. Die Gesamtwortzahl beträgt ca. 4000 Wörter je Sprache verteilt über alle Szenen.
- Storyhinweise müssen in der Kampagnenfolge aufeinander aufbauen. Keine Erkenntnis aus einem freiwilligen Stadtgespräch als Voraussetzung.
- Keine neuen Level, neue spielmechanische Freischaltung von Figurentypen, neue Inventarwährung, erzwungene romantische Auswahl oder weiteren Bosskämpfe. [Story Bible](story_bible.md) beschreibt den beabsichtigten Kanon und klar getrennte Zukunftsvorschläge.
