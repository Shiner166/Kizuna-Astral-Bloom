"""Unabhängige Regressionen für Staffel 1 und die Astral Academy.

Die Trainingstests verändern keine Kampagnenregeln. Jede vorgefertigte Lektion
wird zehnmal in einem frischen, echten Spielzustand ausgewertet und die
entstehenden Ereignisse sowie Endzustände werden vollständig verglichen.
"""
from collections import Counter
from copy import deepcopy
from dataclasses import asdict
from itertools import combinations_with_replacement
import json
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from spiel.anwendung import Anwendung
from spiel.figur import SPEZIALFAEHIGKEITEN
from spiel.kombinationen import finde_treffer
from spiel.speicherung import Speicherung, standard_spielstand
from spiel.spielmodi import TEAMS


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    anwendung = Anwendung()
    try:
        anwendung.name_eingabe = "Daniel"
        anwendung._profil_bestaetigen()
        anwendung.speicherung.einstieg_abschliessen()
        assert anwendung.screen == "menue"
        yield anwendung
    finally:
        pygame.quit()


def _zustandssignatur(z):
    """Vergleicht nur reale Modellausgaben, nicht von der UI gemeldete Labels."""
    return {
        "figuren": [
            [None if f is None else (f.typ, f.spezial) for f in reihe]
            for reihe in z.feld.figuren
        ],
        "hindernisse": deepcopy(z.feld.hindernisse),
        "punkte": z.punkte,
        "zuege": z.zuege,
        "kaskaden": z.kaskaden,
        "gesammelt": deepcopy(z.gesammelt),
        "entfernte_hindernisse": z.entfernte_hindernisse,
        "figuren_treffer": deepcopy(z.figuren_treffer),
        "kraefte_aktiviert": z.kraefte_aktiviert,
        "ziel_erreicht": z.ziel_erreicht,
        "beendet": z.beendet,
        "gewonnen": z.gewonnen,
        "hueter_lp": z.hueter_lp,
        "bindung_lp": z.bindung_lp,
        "hueter_schild": z.hueter_schild,
        "hueter_felder": set(z.hueter_felder),
        "hueter_angriff_zaehler": z.hueter_angriff_zaehler,
        "hueter_angriffe": z.hueter_angriffe,
        "hueter_blockiert": z.hueter_blockiert,
        "teams_aktiviert": z.teams_aktiviert,
        "animationsschritte": [asdict(s) for s in z.animationsschritte],
    }


def _lektionen():
    from spiel.akademie import lektionen
    return tuple(lektionen())


def _lernschritte(lekt, z):
    """Prüft echte Teilziele und die konkrete überlebende Spezialfigur."""
    snapshots = []
    alte_figuren = [f for r in z.feld.figuren for f in r if f is not None and f.spezial]
    spezialfigur = None
    assert lekt.aktueller_schritt(z) == 0
    for i in range(lekt.anzahl_schritte):
        aktion = lekt.lektion_aktion(z)
        assert aktion is not None, (lekt.id, i)
        if i:
            assert spezialfigur is not None
            f, g = [z.feld.figuren[y][x] for y,x in aktion]
            assert (f is spezialfigur and g.spezial is None) or (g is spezialfigur and f.spezial is None)
        gueltig = lekt.ausfuehren(z, aktion)
        assert gueltig and lekt.schritt_erfolg(z), (lekt.id, i)
        assert lekt.aktueller_schritt(z) == i+1
        assert lekt.erfolg(z) == (i+1 == lekt.anzahl_schritte)
        if lekt.anzahl_schritte == 2 and i == 0:
            assert any(lekt.kraft in wave.spezial_neu.values() for wave in z.animationsschritte)
            spezialfigur = z._akademie_spezialfigur
            assert spezialfigur is not None and spezialfigur.spezial == lekt.kraft
            assert all(f is not spezialfigur for f in alte_figuren)
            assert any(f is spezialfigur for r in z.feld.figuren for f in r)
        if i:
            assert any(lekt.kraft in wave.spezial_aktiv.values() for wave in z.animationsschritte)
            assert not any(f is spezialfigur for r in z.feld.figuren for f in r)
        snapshots.append((aktion, _zustandssignatur(z)))
    assert lekt.lektion_aktion(z) is None
    return snapshots


def test_akademie_alle_lektionen_zehnmal_reproduzierbar():
    lektionen = _lektionen()
    assert len(lektionen) == 55
    assert sum(l.anzahl_schritte == 2 for l in lektionen) == 7
    assert sum(l.anzahl_schritte == 1 for l in lektionen) == 48
    assert len({l.id for l in lektionen}) == len(lektionen)
    assert all(l.id and l.titel_de.strip() and l.titel_en.strip()
               and l.aufgabe_de.strip() and l.aufgabe_en.strip()
               for l in lektionen)
    for lekt in lektionen:
        erste_startlage = erste_endlage = None
        for wiederholung in range(10):
            z = lekt.neu()
            kontext = f"{lekt.id}, Durchlauf {wiederholung + 1}/10"
            assert len(z.feld.figuren) == 8 and all(len(r) == 8 for r in z.feld.figuren), kontext
            assert len(z.feld.hindernisse) == 8, kontext
            assert not finde_treffer(z.feld.figuren, z.feld.hindernisse), kontext
            assert not z.animationsschritte, kontext
            start = _zustandssignatur(z)
            assert not lekt.erfolg(z), f"Erfolg vor der eigenen Aktion: {kontext}"
            ende = _lernschritte(lekt, z)
            if erste_startlage is None:
                erste_startlage, erste_endlage = start, ende
            else:
                assert start == erste_startlage, f"Startbrett nicht reproduzierbar: {kontext}"
                assert ende == erste_endlage, f"Regelausgaben nicht reproduzierbar: {kontext}"
            z.feld.figuren[0][0] = None


def test_akademie_deckt_sieben_kraefte_alle_paare_und_teams_ab():
    erzeugt = set()
    aktiviert = set()
    paare = set()
    teams = set()
    powerups = set()
    gruppen = Counter(l.gruppe for l in _lektionen())
    assert all(gruppen[k] for k in ("grundlagen", "erzeugung", "aktivierung",
                                    "kombinationen", "teams", "powerups", "boss"))
    for l in _lektionen():
        z = l.neu()
        # Paar/Team-Klassen aus den tatsächlich zu tauschenden Figuren ablesen.
        if l.gruppe in ("kombinationen", "teams"):
            p, q = l.aktion
            f, g = z.feld.figuren[p[0]][p[1]], z.feld.figuren[q[0]][q[1]]
            assert f.spezial in SPEZIALFAEHIGKEITEN and g.spezial in SPEZIALFAEHIGKEITEN, l.id
            if l.gruppe == "kombinationen":
                paare.add(tuple(sorted((f.spezial, g.spezial))))
            else:
                teams.add(tuple(sorted((f.typ, g.typ))))
        assert l.ausfuehren(z, l.lektion_aktion(z))
        if l.gruppe == "erzeugung":
            assert l.anzahl_schritte == 2 and not l.erfolg(z)
            erzeugt.update(a for s in z.animationsschritte for a in s.spezial_neu.values())
            assert l.ausfuehren(z, l.lektion_aktion(z))
            aktiviert.update(a for s in z.animationsschritte for a in s.spezial_aktiv.values())
        elif l.gruppe == "aktivierung":
            aktiviert.update(a for s in z.animationsschritte for a in s.spezial_aktiv.values())
        assert l.erfolg(z), l.id
        if l.gruppe == "erzeugung":
            assert l.aktueller_schritt(z) == 2
        elif l.gruppe == "teams":
            assert any(s.team for s in z.animationsschritte), l.id
        elif l.gruppe == "powerups":
            a = l.aktion
            if isinstance(a, str):
                powerups.add(a)
            elif isinstance(a, tuple) and a and isinstance(a[0], str):
                powerups.add(a[0])
    assert erzeugt == SPEZIALFAEHIGKEITEN
    assert aktiviert == SPEZIALFAEHIGKEITEN
    assert paare == set(combinations_with_replacement(sorted(SPEZIALFAEHIGKEITEN), 2))
    assert teams == set(TEAMS)
    assert {"hammer", "zeitkristall", "sternenwirbel"} <= powerups


def _szenen():
    from spiel.narrativ import lade_szenen
    return lade_szenen()["szenen"]


def test_story_daten_decken_alle_level_waechter_und_sprachen_ab():
    from spiel.narrativ import lade_szenen
    from spiel.ressourcen import pfad_zu_ressource

    daten = lade_szenen()
    szenen = daten["szenen"]
    # Freigegebener Umfang: fünf Weltstarts inkl. Opening, fünf Boss-
    # Intros/-Ausgänge und sieben optionale Stadtbegegnungen. Die übrigen
    # Kampagnenbeats kommen ohne zusätzliche verpflichtende Unterbrechung aus.
    assert {s["level"] for s in szenen if s["zeitpunkt"] == "vor"} == {1, 4, 5, 8, 9, 12, 13, 16, 17, 20}
    assert {s["level"] for s in szenen if s["zeitpunkt"] == "nach"} == {4, 8, 12, 16, 20}
    assert sum(s["zeitpunkt"] == "stadt" for s in szenen) == 7
    assert len({s["id"] for s in szenen}) == len(szenen)
    # Die vertiefte Handlung bietet mindestens acht Dialogzeilen je Szene
    # und mehr als 200 Dialogzeilen insgesamt, ohne neue Story-Save-IDs.
    assert all(len(s["zeilen"]) >= 8 for s in szenen)
    assert sum(len(s["zeilen"]) for s in szenen) >= 200
    assert set(daten["menue"]) == set(map(str, range(7)))
    assert all(v["de"] and v["en"] for v in daten["menue"].values())
    assert {z["typ"] for s in szenen for z in s["zeilen"] if z.get("typ") is not None} == set(range(7))
    assert {z["boss"] for s in szenen for z in s["zeilen"] if z.get("boss") is not None} == set(range(5))
    for s in szenen:
        assert pfad_zu_ressource("medien", "grafiken", s["hintergrund"]).is_file(), s["id"]
        assert s["titel"]["en"].strip() and s["titel"]["de"].strip(), s["id"]
        assert all(z["text"]["de"].strip() and z["text"]["en"].strip() for z in s["zeilen"]), s["id"]


@pytest.mark.parametrize("fehler", ["doppelte_id", "fehlerhafte_sprache", "fehlerhaftes_portraet"])
def test_story_lader_lehnt_defekte_daten_ab(tmp_path, fehler):
    from spiel.narrativ import lade_szenen
    daten = lade_szenen()
    if fehler == "doppelte_id":
        daten["szenen"].append(deepcopy(daten["szenen"][0]))
    elif fehler == "fehlerhafte_sprache":
        daten["szenen"][0]["zeilen"][0]["text"].pop("en")
    else:
        z = daten["szenen"][0]["zeilen"][0]
        z["typ"], z["boss"] = 99, None
    datei = tmp_path / "szenen.json"
    datei.write_text(json.dumps(daten), encoding="utf-8")
    with pytest.raises(ValueError):
        lade_szenen(datei)


def test_v81_save_migration_story_und_academy(tmp_path):
    pfad = tmp_path / "spielstand.json"
    alt = standard_spielstand()
    alt.pop("story_gesehen", None)
    alt.pop("akademie_abgeschlossen", None)
    alt.pop("akademie_version", None)
    alt.update(spielername="Daniel", sprache="de", muenzen=137, freigeschaltet=5,
               abgeschlossen=[1, 2, 3, 4], sterne={"1": 3, "4": 2},
               bestwerte={"1": 720, "4": 1100})
    alt["inventar"]["hammer"] = 2
    alt["figuren_xp"]["0"] = 160
    pfad.write_text(json.dumps(alt), encoding="utf-8")
    s = Speicherung(pfad)
    assert s.warnung is None
    assert s.daten["story_gesehen"] == []
    assert s.daten["akademie_abgeschlossen"] == []
    assert s.daten["akademie_version"] == 2
    # Alle bisherigen Werte, Ressourcen und Konten bleiben exakt erhalten.
    assert {k: s.daten[k] for k in alt} == alt

    szene = _szenen()[0]["id"]
    lektion = _lektionen()[0].id
    s.story_abschliessen(szene)
    s.akademie_abschliessen(lektion)
    s.story_abschliessen(szene)
    s.akademie_abschliessen(lektion)
    geladen = Speicherung(pfad)
    assert geladen.daten["story_gesehen"] == [szene]
    assert geladen.daten["akademie_abgeschlossen"] == [lektion]
    assert {k: geladen.daten[k] for k in alt} == alt


def test_story_vorlevel_skip_persistenz_und_spoilerarmes_archiv(app):
    from spiel.narrativ import KARTEN, WEITER, UEBERSPRINGEN
    # Einstieg durch dieselbe Menu-Taste wie der Spieler, nicht über einen
    # künstlich gesetzten Screen. Diese Szene darf nicht bei laufendem Zug sein.
    from spiel.weltoberflaeche import MENUE_TASTEN
    app._mausklick(MENUE_TASTEN[0].center)
    assert app.screen == "narrativ"
    szene = app.narrativ.szene
    assert szene["level"] == 1 and szene["zeitpunkt"] == "vor"
    assert szene["id"] not in app.speicherung.daten["story_gesehen"]
    assert not app.animation_laeuft
    app._rendern()
    if len(szene["zeilen"]) > 1:
        app._mausklick(WEITER.center)
        assert app.narrativ.zeile == 1
        app._tastendruck(pygame.K_LEFT)
        assert app.narrativ.zeile == 0
    app._tastendruck(pygame.K_TAB)
    assert app.sprache.sprache == "de"
    app._rendern()
    app._mausklick(UEBERSPRINGEN.center)
    assert app.screen == "spiel" and app.spiel.level.nummer == 1
    assert szene["id"] in Speicherung(app.speicherung.pfad).daten["story_gesehen"]
    app._starte_level(1)
    assert app.screen == "spiel"  # Bereits gelesene/übersprungene Szene nicht erzwingen.
    app._menue_aktion(11)
    assert app.screen == "storyarchiv"
    assert [s["id"] for s in app.narrativ.liste] == [szene["id"]]
    app._rendern()
    app._mausklick(KARTEN[0].center)
    assert app.screen == "narrativ"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "storyarchiv"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "menue"


def test_story_nachboss_nur_nach_sieg_und_einmaliges_speichern(app):
    app.speicherung.daten["freigeschaltet"] = 4
    app.speicherung.daten["abgeschlossen"] = [1, 2, 3]
    app._starte_level(4)
    assert app.screen == "narrativ"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "spiel"
    # Die Regelmechanik des echten Bosskampfs wird separat in den
    # Kampagnenregressionen sowie Academy-Fixtures geprüft. Hier nur dessen
    # erfolgreiche Endbedingung erzeugen, damit die ZUSTANDS-Grenze prüfbar ist.
    app.boss_tutorial_sichtbar = False
    app.spiel.punkte = app.spiel.level.sterne[-1]
    app.spiel.hueter_lp = 0
    app.spiel.gewonnen = app.spiel.beendet = True
    app._verarbeite_abschluss()
    assert app.screen == "narrativ"
    szene = app.narrativ.szene
    assert (szene["level"], szene["zeitpunkt"]) == (4, "nach")
    assert app.abschluss_verarbeitet
    assert 4 in app.speicherung.daten["abgeschlossen"]
    stand = deepcopy(app.speicherung.daten)
    app._verarbeite_abschluss()
    assert app.speicherung.daten == stand
    app._rendern()
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "ergebnis"
    assert szene["id"] in app.speicherung.daten["story_gesehen"]
    assert app.speicherung.daten["muenzen"] == stand["muenzen"]
    app._starte_level(4)
    assert app.screen == "spiel"

    # Eine Niederlage darf dieselbe Ausgangsszene nicht auslösen.
    app.spiel.beendet, app.spiel.gewonnen = True, False
    app._verarbeite_abschluss()
    assert app.screen == "ergebnis"


def test_story_stadtbegegnungen_nicht_vor_freischaltung(app):
    from spiel.narrativ import KARTEN
    stadt = [s for s in _szenen() if s["zeitpunkt"] == "stadt"]
    assert stadt
    frueheste = min(s["level"] for s in stadt)
    app._menue_aktion(9)
    app.narrativ.begegnungen_oeffnen()
    assert app.screen == "begegnungen"
    assert not app.narrativ.liste
    app._rendern()
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "stadt"
    app.speicherung.daten["abgeschlossen"] = list(range(1, frueheste+1))
    app.narrativ.begegnungen_oeffnen()
    assert {s["id"] for s in app.narrativ.liste} == {s["id"] for s in stadt if s["level"] <= frueheste}
    app._rendern()
    app._mausklick(KARTEN[0].center)
    assert app.screen == "narrativ"
    app._rendern()
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "begegnungen"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "stadt"


def test_story_dokumentiert_alle_zwanzig_levelbeats():
    import re
    from spiel.ressourcen import pfad_zu_ressource
    text = pfad_zu_ressource("docs", "story", "story_campaign.md").read_text(encoding="utf-8")
    # Das überarbeitete Dokument nutzt für Puzzle-Folgen Levelbereiche
    # (6–7, 10–11 usw.). Entfalte diese statt auf alte Tabellenköpfe zu vertrauen.
    abschnitt = re.search(r"^#{2,3} Level-Beats[^\n]*\n(.*?)(?=^#{2,3} |\Z)", text, re.M | re.S)
    assert abschnitt is not None
    levels = []
    for anfang, ende in re.findall(r"^\|\s*(\d{1,2})(?:\s*[-–]\s*(\d{1,2}))?\s*\|", abschnitt.group(1), re.M):
        levels.extend(range(int(anfang), int(ende or anfang)+1))
    assert levels == list(range(1, 21))


def test_neue_save_listen_filtern_defekte_identifikatoren(tmp_path):
    pfad = tmp_path / "spielstand.json"
    alt = standard_spielstand()
    alt["story_gesehen"] = ["story.l01.vor", "story.l01.vor", None, [], {}, 22, "keine id"]
    alt["akademie_abgeschlossen"] = [12, None, False, {}, "!"*120]
    pfad.write_text(json.dumps(alt), encoding="utf-8")
    s = Speicherung(pfad)
    assert s.warnung is None
    assert s.daten["story_gesehen"] == ["story.l01.vor"]
    assert s.daten["akademie_abgeschlossen"] == []
    vor = pfad.read_bytes()
    with pytest.raises(ValueError):
        s.akademie_abschliessen("keine id")
    assert pfad.read_bytes() == vor


def test_story_alle_dialogzeilen_rendern_ohne_abschneiden(app, monkeypatch):
    from spiel.narrativ import story_portraet_dateien
    # Text-Rechtecke stammen aus der tatsächlichen Pygame-Zeichnung. Das
    # prüft die längste Übersetzung am selben HUD, nicht eine abstrakte Schätzung.
    zeichne_text = app.darstellung.text_umgebrochen
    box = pygame.Rect(40, 470, 1200, 144)
    gezeichnet = []
    def pruefe_text(*args, **kwargs):
        rechtecke = zeichne_text(*args, **kwargs)
        if app.screen == "narrativ":
            assert all(box.contains(r) for r in rechtecke), (app.narrativ.szene["id"], app.narrativ.zeile, app.sprache.sprache, rechtecke)
            gezeichnet.append((app.narrativ.szene["id"], app.narrativ.zeile, app.sprache.sprache))
        return rechtecke
    monkeypatch.setattr(app.darstellung, "text_umgebrochen", pruefe_text)
    zeichne_ausschnitt = app.darstellung.ausschnitt
    portrat_stimmungen = set()
    portrat_zeilen = []
    def pruefe_portraet(flaeche, name, rect):
        gezeichnet = zeichne_ausschnitt(flaeche, name, rect)
        if app.screen == "narrativ" and rect.width == rect.height == 350:
            assert gezeichnet, name
            zeile = app.narrativ.szene["zeilen"][app.narrativ.zeile]
            typ, boss = zeile.get("typ"), zeile.get("boss")
            if typ is not None:
                assert name == story_portraet_dateien(zeile)[0]
                portrat_stimmungen.add((typ, name))
            else:
                assert name == f"boss_{boss}.jpg"
            portrat_zeilen.append((app.narrativ.szene["id"], app.narrativ.zeile, app.sprache.sprache))
        return gezeichnet
    monkeypatch.setattr(app.darstellung, "ausschnitt", pruefe_portraet)
    vorher = list(app.speicherung.daten["story_gesehen"])
    szenen = _szenen()
    for sprache in ("en", "de"):
        app.sprache.setze(sprache)
        for szene in szenen:
            app.narrativ.zeige(szene, "storyarchiv")
            for zeile in range(len(szene["zeilen"])):
                app.narrativ.zeile = zeile
                app._rendern()
    assert len(set(gezeichnet)) == 2*sum(len(szene["zeilen"]) for szene in szenen)
    assert set(portrat_zeilen) == set(gezeichnet)
    assert portrat_stimmungen == {(typ, name) for typ in range(7) for name in (
        f"figur_{typ}.jpg", f"story_signatur_{typ}.jpg", *(f"story_ausdruck_{typ}_{stimmung}.jpg" for stimmung in (
            "sanft", "besorgt", "erstaunt", "entschlossen")))}
    assert app.speicherung.daten["story_gesehen"] == vorher


def _akademie_auswarten(app, *phasen):
    """Echte Frame-Update-Schleife ohne Wartezeit auf die Wanduhr."""
    for _ in range(600):
        if app.akademie.phase in phasen:
            return
        app.delta = .12
        app._update()
    pytest.fail(f"{app.akademie.lektion.id}: Phase {app.akademie.phase!r} blieb hängen")


def _akademie_feldklick(app, p):
    from spiel.akademieoberflaeche import AK_BRETT, AK_KACHEL
    z, s = p
    app._mausklick((AK_BRETT.x+s*AK_KACHEL+AK_KACHEL//2,
                     AK_BRETT.y+z*AK_KACHEL+AK_KACHEL//2))


def _akademie_spielerklicks(app, aktion):
    from spiel.akademieoberflaeche import AK_POWERUPS, AK_POWERUP_RECHTECKE
    if isinstance(aktion, str):
        app._mausklick(AK_POWERUP_RECHTECKE[AK_POWERUPS.index(aktion)].center)
    elif isinstance(aktion[0], str):
        app._mausklick(AK_POWERUP_RECHTECKE[AK_POWERUPS.index(aktion[0])].center)
        _akademie_feldklick(app, aktion[1])
    else:
        for p in aktion:
            _akademie_feldklick(app, p)


def test_akademie_alle_kurse_per_gui_demo_eigenversuch_und_ohne_wirtschaft(app):
    from spiel.weltoberflaeche import MENUE_TASTEN
    from spiel.akademieoberflaeche import (
        AK_GRUPPEN_RECHTECKE, AK_KARTEN, AK_SEITE_WEITER, AK_DEMO, AK_NEU,
        AKADEMIE_GRUPPEN,
    )
    app.speicherung.daten["einstellungen"]["reduzierte_bewegung"] = True
    # Nichtnull-Werte machen versehentliches Verbrauchen/Ersetzen erkennbar.
    app.speicherung.daten.update(muenzen=73, freigeschaltet=5, abgeschlossen=[1, 2, 3, 4])
    app.speicherung.daten["inventar"]["hammer"] = 2
    app.speicherung.daten["figuren_xp"]["0"] = 163
    app._mausklick(MENUE_TASTEN[10].center)
    assert app.screen == "akademie"
    assert app.spiel is None
    aka = app.akademie
    vorher = deepcopy(app.speicherung.daten)
    eigene_erfolge = []
    for gruppenindex, gruppe in enumerate(AKADEMIE_GRUPPEN):
        app._mausklick(AK_GRUPPEN_RECHTECKE[gruppenindex].center)
        assert aka.gruppe == gruppe
        gruppe_lektionen = [l for l in _lektionen() if l.gruppe == gruppe]
        assert gruppe_lektionen
        app._rendern()
        for index, l in enumerate(gruppe_lektionen):
            if index and index % len(AK_KARTEN) == 0:
                app._mausklick(AK_SEITE_WEITER.center)
            app._mausklick(AK_KARTEN[index % len(AK_KARTEN)].center)
            assert aka.ansicht == "lektion" and aka.lektion.id == l.id
            start = _zustandssignatur(l.neu())
            assert _zustandssignatur(aka.zustand) == start
            assert not l.erfolg(aka.zustand)
            # Ein Vorspielen allein darf nichts freischalten.
            app._mausklick(AK_DEMO.center)
            _akademie_auswarten(app, "bereit")
            assert aka.vorgefuehrt, l.id
            assert _zustandssignatur(aka.zustand) == start, l.id
            assert app.speicherung.daten["akademie_abgeschlossen"] == eigene_erfolge
            if index == 0:
                for sprache in ("en", "de"):
                    app.sprache.setze(sprache)
                    app._rendern()
            # Derselbe echte Regelweg wird durch die eigenen Eingaben erreicht.
            zustand = aka.zustand
            for i in range(l.anzahl_schritte):
                aktion = l.lektion_aktion(zustand)
                assert aktion is not None
                if i:
                    f, g = [zustand.feld.figuren[y][x] for y,x in aktion]
                    assert f is spezialfigur or g is spezialfigur
                    assert aka.hinweis_zug == aktion
                _akademie_spielerklicks(app, aktion)
                _akademie_auswarten(app, "erfolg", "fehlversuch", "bereit")
                assert aka.zustand is zustand
                if i+1 < l.anzahl_schritte:
                    assert aka.phase == "bereit", (l.id, aka.status)
                    assert aka.status == "schritt_weiter"
                    assert aka._sichtbare_schritte == 1
                    assert not l.erfolg(zustand)
                    assert app.speicherung.daten["akademie_abgeschlossen"] == eigene_erfolge
                    spezialfigur = zustand._akademie_spezialfigur
                    assert spezialfigur.spezial == l.kraft
                    app._tastendruck(pygame.K_n)
                    assert aka.lektion is l
                    app._rendern()
            assert aka.phase == "erfolg", (l.id, aka.status)
            assert l.erfolg(aka.zustand)
            eigene_erfolge.append(l.id)
            assert app.speicherung.daten["akademie_abgeschlossen"] == eigene_erfolge
            if index == 0:
                app._rendern()
            # Reset stellt das identische Startbrett wieder her, ohne doppelten Eintrag.
            app._mausklick(AK_NEU.center)
            assert aka.phase == "bereit"
            assert _zustandssignatur(aka.zustand) == start
            app._tastendruck(pygame.K_ESCAPE)
            assert aka.ansicht == "auswahl"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "menue" and app.spiel is None
    assert len(eigene_erfolge) == len(_lektionen()) == 55
    assert {k: v for k,v in app.speicherung.daten.items() if k != "akademie_abgeschlossen"} == {
        k: v for k,v in vorher.items() if k != "akademie_abgeschlossen"}
    geladen = Speicherung(app.speicherung.pfad)
    assert sorted(geladen.daten["akademie_abgeschlossen"]) == sorted(eigene_erfolge)
    assert {k: v for k,v in geladen.daten.items() if k != "akademie_abgeschlossen"} == {
        k: v for k,v in vorher.items() if k != "akademie_abgeschlossen"}


@pytest.mark.parametrize("level", [1, 4])
def test_akademie_zurueck_zum_selben_tutorial_ohne_kampagnenfolge(app, level):
    from spiel.anwendung import TUTORIAL_AKADEMIE
    from spiel.ausbauoberflaeche import BT_AKADEMIE
    app.speicherung.daten["freigeschaltet"] = level
    app._starte_level(level)
    assert app.screen == "narrativ"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "spiel"
    spiel = app.spiel
    start = _zustandssignatur(spiel)
    vorher = deepcopy(app.speicherung.daten)
    tutorial_attribut = "tutorial_sichtbar" if level == 1 else "boss_tutorial_sichtbar"
    assert getattr(app, tutorial_attribut)
    app._rendern()
    # Beide tatsächlich dargestellten Links sowie Tastatureinstieg.
    app._mausklick((TUTORIAL_AKADEMIE if level == 1 else BT_AKADEMIE).center)
    assert app.screen == "akademie" and app.akademie.gruppe == ("grundlagen" if level == 1 else "boss")
    app._tastendruck(pygame.K_RETURN)
    l = app.akademie.lektion
    assert app.akademie.zustand is not spiel
    app._tastendruck(pygame.K_d)
    _akademie_auswarten(app, "bereit")
    assert app.akademie.vorgefuehrt
    assert app.speicherung.daten == vorher
    # Normale Bewegung: Training benutzt die tatsächliche Spielanimation,
    # jedoch nicht die Animationswarteschlange des laufenden Kampagnenlevels.
    _akademie_spielerklicks(app, l.aktion)
    app._rendern()
    _akademie_auswarten(app, "erfolg")
    assert app.spiel is spiel
    assert _zustandssignatur(spiel) == start
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "akademie" and app.akademie.ansicht == "auswahl"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "spiel" and app.spiel is spiel and getattr(app, tutorial_attribut)
    assert _zustandssignatur(spiel) == start
    assert app.speicherung.daten == dict(vorher, akademie_abgeschlossen=[l.id])
    app._tastendruck(pygame.K_a)
    assert app.screen == "akademie"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "spiel" and app.spiel is spiel
    assert _zustandssignatur(spiel) == start
    app._rendern()


def test_akademie_falscher_versuch_neustart_und_naechste_per_tastatur(app):
    app._menue_aktion(10)
    aka = app.akademie
    app._tastendruck(pygame.K_RETURN)
    lektion = aka.lektion
    start = _zustandssignatur(aka.zustand)
    app._tastendruck(pygame.K_n)
    assert aka.lektion is lektion
    # Ein anderer gültiger Zug, der das Lernziel nicht erfüllt.
    falsch = None
    for zug in aka.zustand.legale_zuege():
        z = lektion.neu()
        if lektion.ausfuehren(z, zug) and not lektion.erfolg(z):
            falsch = zug
            break
    if falsch is None:
        # Für eine Match-Grundlage ist jeder gültige Zug ein Erfolg.
        # Dort stattdessen einen echten ungültigen Nachbarzug ausprobieren.
        for z in range(8):
            for s in range(7):
                zug = ((z,s), (z,s+1))
                if not lektion.ausfuehren(lektion.neu(), zug):
                    falsch = zug
                    break
            if falsch:
                break
    assert falsch is not None
    _akademie_spielerklicks(app, falsch)
    _akademie_auswarten(app, "fehlversuch", "bereit")
    assert not app.speicherung.daten["akademie_abgeschlossen"]
    app._tastendruck(pygame.K_r)
    assert aka.phase == "bereit" and _zustandssignatur(aka.zustand) == start
    # Lösung ausschließlich über Pfeiltasten/Enter, damit Maus- und
    # Tastaturbedienung unabhängig geprüft sind.
    for pos in lektion.aktion:
        while aka.cursor[0] != pos[0]:
            app._tastendruck(pygame.K_DOWN if aka.cursor[0] < pos[0] else pygame.K_UP)
        while aka.cursor[1] != pos[1]:
            app._tastendruck(pygame.K_RIGHT if aka.cursor[1] < pos[1] else pygame.K_LEFT)
        app._tastendruck(pygame.K_RETURN)
    _akademie_auswarten(app, "erfolg")
    assert app.speicherung.daten["akademie_abgeschlossen"] == [lektion.id]
    app._tastendruck(pygame.K_n)
    assert aka.lektion.id != lektion.id
    assert aka.phase == "bereit"


def test_akademie_verwirft_stimmwarteschlange_beim_neustart_und_rueckweg(app):
    app._starte_level(1)
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "spiel" and app.tutorial_sichtbar
    audio = app.audio

    def fuelle_stimmwarteschlange():
        # Ein pausierter Kanal sorgt ohne Wanduhr/Wartezeit für tatsächlich
        # vorgemerkte Stimmen. Der echte Audio-Reset muss diese entfernen.
        audio.stimmen_kontext("spiel", pausiert=True)
        audio.stimme("combo2")
        audio.stimme("combo3")
        assert len(audio._stimmen_warteschlange) == 2

    fuelle_stimmwarteschlange()
    app._tastendruck(pygame.K_a)
    assert app.screen == "akademie"
    assert not audio._stimmen_warteschlange
    app._tastendruck(pygame.K_RETURN)
    fuelle_stimmwarteschlange()
    app._tastendruck(pygame.K_r)
    assert not audio._stimmen_warteschlange
    fuelle_stimmwarteschlange()
    app._tastendruck(pygame.K_ESCAPE)
    assert app.akademie.ansicht == "auswahl"
    assert not audio._stimmen_warteschlange
    fuelle_stimmwarteschlange()
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "spiel" and app.tutorial_sichtbar
    assert not audio._stimmen_warteschlange


@pytest.mark.parametrize("kraft", sorted(SPEZIALFAEHIGKEITEN))
def test_akademie_zweistufen_ungueltig_falsch_neustart(kraft):
    l = next(l for l in _lektionen() if l.gruppe == "erzeugung" and l.kraft == kraft)
    z = l.neu()
    start = _zustandssignatur(z)
    assert l.ausfuehren(z, l.lektion_aktion(z))
    assert l.aktueller_schritt(z) == 1 and not l.erfolg(z)
    ziel = z._akademie_spezialfigur
    aktivierung = l.lektion_aktion(z)
    # Vertausche bewusst zwei NICHT benachbarte Felder: kein Zugverbrauch,
    # kein Verlust der überlebenden Spezialfigur, unveränderter nächster Tipp.
    zuege = z.zuege
    assert not l.ausfuehren(z, ((0,0), (7,7)))
    assert l.aktueller_schritt(z) == 1 and z.zuege == zuege
    assert z._akademie_spezialfigur is ziel
    assert l.lektion_aktion(z) == aktivierung
    assert not l.erfolg(z)
    # Eine andere gültige Aktion darf nicht als Aktivierung genau dieser
    # Spezialfigur gelten, selbst wenn eine Kaskade weitere Kräfte auslöst.
    anderer_zug = next((p,q) for p,q in z.legale_zuege()
                        if all(z.feld.figuren[y][x] is not ziel for y,x in (p,q)))
    assert l.ausfuehren(z, anderer_zug)
    assert not l.schritt_erfolg(z) and not l.erfolg(z)
    assert l.lektion_aktion(z) is None
    assert not l.ausfuehren(z, aktivierung)
    neuer_zustand = l.neu()
    assert _zustandssignatur(neuer_zustand) == start
    assert l.aktueller_schritt(neuer_zustand) == 0
    _lernschritte(l, neuer_zustand)


def test_alle_echten_direkten_kombinationen_bewahren_beide_charaktere():
    from spiel.effekte import spezialteilnehmer
    count = 0
    for l in _lektionen():
        if l.gruppe not in ("kombinationen", "teams"):
            continue
        z = l.neu()
        p, q = l.aktion
        erwartet = Counter((z.feld.figuren[y][x].typ, z.feld.figuren[y][x].spezial)
                            for y,x in (p,q))
        assert l.ausfuehren(z, l.aktion)
        treffer = next(s for s in z.animationsschritte if s.kombipartner)
        assert len(treffer.kombipartner) == 2
        assert Counter(spezialteilnehmer(treffer)) == erwartet, l.id
        count += 1
    assert count == 32


@pytest.mark.parametrize("reduziert", [False, True])
def test_doppel_cutin_und_folgeeffekt_nutzen_echte_portraets(app, monkeypatch, reduziert):
    from spiel.ausbauoberflaeche import zeichne_cutins
    from spiel.effekte import spezialteilnehmer
    app._starte_level(1)
    app._tastendruck(pygame.K_ESCAPE)
    app.tutorial_sichtbar = False
    app.speicherung.daten["einstellungen"]["reduzierte_bewegung"] = reduziert
    l = next(l for l in _lektionen() if l.gruppe == "teams")
    z = l.neu()
    assert l.ausfuehren(z, l.aktion)
    schritt = next(s for s in z.animationsschritte if s.kombipartner)
    erwartet = spezialteilnehmer(schritt)
    assert len(erwartet) == 2 and erwartet[0][0] != erwartet[1][0]
    app.spiel = z
    app._start_animation()
    if reduziert:
        assert not app.cutin_zeit and not app.bildschirmeffekte.aktiv
        assert not app.animation_laeuft
        assert app.popup_zeit > 0
        assert spezialteilnehmer(app.popup_schritt) == erwartet
        dateien = []
        ausschnitt = app.darstellung.ausschnitt
        def protokoll(flaeche, name, rect):
            dateien.append(name)
            return ausschnitt(flaeche, name, rect)
        monkeypatch.setattr(app.darstellung, "ausschnitt", protokoll)
        app._zeichne_popup()
        assert dateien == [f"aktion_{typ}.jpg" for typ,_ in erwartet]
        return
    for _ in range(120):
        if app.cutin_zeit > 0:
            break
        app.delta=.02
        app._update()
    assert app.cutin_zeit > 0
    assert app.cutin_teilnehmer == erwartet
    assert app.cutin_team == schritt.team
    assert app.animationszeit == 0 and not app.bildschirmeffekte.aktiv
    app.delta=.15
    app._update()
    assert app.cutin_zeit > 0
    dateien = []
    ausschnitt = app.darstellung.ausschnitt
    def protokoll(flaeche, name, rect):
        dateien.append(name)
        return ausschnitt(flaeche, name, rect)
    monkeypatch.setattr(app.darstellung, "ausschnitt", protokoll)
    zeichne_cutins(app)
    assert dateien == [f"aktion_{typ}.jpg" for typ,_ in erwartet]
    app.delta=app.cutin_zeit+.03
    app._update()
    assert not app.cutin_zeit
    assert app.bildschirmeffekte.aktiv
    e = app.bildschirmeffekte.ereignis
    assert e.teilnehmer == erwartet and e.team == schritt.team
    assert e.zeit == pytest.approx(.03)


def test_cutin_einzel_und_gleicher_typ_sind_korrekte_teilnehmer():
    from spiel.animationen import Animationsschritt, BewegteFigur
    from spiel.effekte import spezialteilnehmer
    p, q, r = (1,1), (1,2), (2,2)
    s = Animationsschritt("treffer", .34,
        [BewegteFigur(5,"linie_h",p,p), BewegteFigur(5,"explosion",q,q),
         BewegteFigur(2,None,r,r)],
        spezial_aktiv={p:"linie_h"}, spezial_neu={r:"nova"})
    assert spezialteilnehmer(s) == ((5,"linie_h"),)
    s.spezial_aktiv[q] = "explosion"
    s.kombipartner = (p,q)
    assert spezialteilnehmer(s) == ((5,"linie_h"),(5,"explosion"))
    # Eine dritte ausgelöste Kraft darf die beiden direkten Partner nicht
    # verdrängen, auch wenn sie vor ihnen im Snapshot Dictionary steht.
    s.spezial_aktiv = {r:"nova", p:"linie_h", q:"explosion"}
    assert spezialteilnehmer(s) == ((5,"linie_h"),(5,"explosion"))


@pytest.mark.parametrize("reduziert", [False, True])
def test_sternenwirbel_verwirft_alte_hinweise_und_markierungen(app, reduziert):
    l = next(l for l in _lektionen() if l.aktion == "sternenwirbel")
    vorher, nachher = l.neu(), l.neu()
    assert nachher.sternenwirbel()
    alte_zuege = vorher.legale_zuege()
    neue_zuege = nachher.legale_zuege()
    veraltet = next(z for z in alte_zuege if z not in neue_zuege and z[::-1] not in neue_zuege)
    app._starte_level(1)
    app._tastendruck(pygame.K_ESCAPE)
    app.tutorial_sichtbar = False
    app.speicherung.daten["einstellungen"]["reduzierte_bewegung"] = reduziert
    app.speicherung.daten["inventar"]["sternenwirbel"] = 1
    app.spiel = vorher
    app.hinweis_zug = veraltet
    app.auswahl = veraltet[0]
    app._keyboard_first = veraltet[0]
    app.inaktivitaet = 10
    app._powerup_aktivieren("sternenwirbel")
    assert app.speicherung.daten["inventar"]["sternenwirbel"] == 0
    assert app.spiel.legale_zuege() == neue_zuege
    assert app.hinweis_zug is None or app.hinweis_zug in neue_zuege
    assert app.auswahl is None
    assert not hasattr(app, "_keyboard_first")
    assert app.inaktivitaet == 0
    for _ in range(100):
        if not app.animation_laeuft:
            break
        app.delta = .05
        app._update()
    app.delta = 8.1
    app._update()
    assert app.hinweis_zug in neue_zuege


@pytest.mark.parametrize("alter_marker", [None, 1])
def test_v90_akademie_migration_nur_beide_alte_teilziele_gelten(tmp_path, alter_marker):
    pfad = tmp_path / "spielstand.json"
    alt = standard_spielstand()
    if alter_marker is None:
        alt.pop("akademie_version", None)
    else:
        alt["akademie_version"] = alter_marker
    alt["akademie_abgeschlossen"] = [
        "erzeugen_linie_h", "aktivieren_linie_h",  # beide: übernehmen
        "erzeugen_nova",                         # nur erzeugt: neu trainieren
        "aktivieren_explosion",                  # nur aktiviert: neu trainieren
        "dreier", "unbekannter_zukuenftiger_kurs",
    ]
    alt.update(muenzen=55, spielername="Daniel")
    alt["story_gesehen"] = ["story.l01.vor"]
    pfad.write_text(json.dumps(alt), encoding="utf-8")
    save = Speicherung(pfad)
    assert save.warnung is None
    assert save.daten["akademie_version"] == 2
    korrekt = {"erzeugen_linie_h", "dreier", "unbekannter_zukuenftiger_kurs"}
    assert set(save.daten["akademie_abgeschlossen"]) == korrekt
    assert {k:v for k,v in save.daten.items() if k not in ("akademie_version","akademie_abgeschlossen")} == {
        k:v for k,v in alt.items() if k not in ("akademie_version","akademie_abgeschlossen")}
    # Nach einer echten neuen Meisterschaft darf der nächste Ladevorgang
    # die einzelne zusammengefasste ID nicht als alte Teilleistung entfernen.
    save.akademie_abschliessen("erzeugen_nova")
    assert set(Speicherung(pfad).daten["akademie_abgeschlossen"]) == korrekt | {"erzeugen_nova"}


def test_onboarding_akademie_und_talente_sichtbar_zugaenglich(app, monkeypatch):
    from spiel.anwendung import TUTORIAL_AKADEMIE, TUTORIAL_OK
    from spiel.ausbauoberflaeche import TALENT_TASTE
    from spiel.weltoberflaeche import MENUE_TASTEN
    app._starte_level(1)
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "spiel" and app.tutorial_sichtbar
    zeichne_text = app.darstellung.text_umgebrochen
    schritt_5 = []
    def pruefe_text(*args, **kwargs):
        rects = zeichne_text(*args, **kwargs)
        if args[1] == app.uebersetzung("spiel.tutorial_schritt5"):
            assert rects
            assert all(pygame.Rect(296,438,720,TUTORIAL_AKADEMIE.top-438).contains(r) for r in rects)
            assert app.uebersetzung("menue.sammlung") in args[1]
            schritt_5.append(app.sprache.sprache)
        return rects
    monkeypatch.setattr(app.darstellung, "text_umgebrochen", pruefe_text)
    for sprache in ("en","de"):
        app.sprache.setze(sprache)
        app._rendern()
    assert schritt_5 == ["en","de"]
    app._mausklick(TUTORIAL_AKADEMIE.center)
    assert app.screen == "akademie"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "spiel" and app.tutorial_sichtbar
    app._mausklick(TUTORIAL_OK.center)
    assert not app.tutorial_sichtbar
    # Vom gleichen sichtbaren Menüpunkt zum Talentbaum gelangen.
    app.screen = "menue"
    app._mausklick(MENUE_TASTEN[2].center)
    assert app.screen == "sammlung"
    app._rendern()
    app._mausklick(TALENT_TASTE.center)
    assert app.screen == "talente"
    app._rendern()
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "sammlung"


def test_festkostueme_sieben_atlasposen_und_dateifallback(app, monkeypatch, tmp_path):
    from hashlib import sha256
    from spiel.darstellung import Darstellung
    from spiel.ressourcen import pfad_zu_ressource
    import spiel.darstellung as modul

    def fingerprint(surface):
        assert surface is not None and min(surface.get_size()) > 0
        return sha256(pygame.image.tobytes(surface, "RGBA")).digest()

    d = app.darstellung
    atlas = d._originalbild("kostuem_varianten.png")
    assert atlas is not None
    breite, hoehe = atlas.get_size()
    assert breite >= 400 and hoehe >= 200
    neue, alte, gerendert = set(), set(), set()
    d.kostueme = set(range(7))
    for typ in range(7):
        name = f"kostuem_{typ}.jpg"
        # Die Figur muss genau die zugeordnete Zelle des neuen Atlas nutzen.
        x, y = typ % 4, typ // 4
        left, right = round(x*breite/4), round((x+1)*breite/4)
        top, bottom = round(y*hoehe/2), round((y+1)*hoehe/2)
        auswahl = atlas.subsurface(pygame.Rect(left,top,right-left,bottom-top))
        variante = d._originalbild(name)
        assert fingerprint(variante) == fingerprint(auswahl)
        neue.add(fingerprint(variante))
        fallback = pygame.image.load(str(pfad_zu_ressource("medien","grafiken",name))).convert_alpha()
        alte.add(fingerprint(fallback))
        ziel = pygame.Surface((126,126), pygame.SRCALPHA)
        d.portraet(ziel, ziel.get_rect(), typ, reduziert=True)
        gerendert.add(fingerprint(ziel))
    assert len(neue) == len(gerendert) == 7
    assert not neue & alte

    def kein_atlas(*teile):
        if teile[-1] == "kostuem_varianten.png":
            return tmp_path / "nicht_vorhanden.png"
        return pfad_zu_ressource(*teile)
    monkeypatch.setattr(modul, "pfad_zu_ressource", kein_atlas)
    fallback_anzeige = Darstellung()
    assert fallback_anzeige._originalbild("kostuem_varianten.png") is None
    assert {fingerprint(fallback_anzeige._originalbild(f"kostuem_{typ}.jpg"))
            for typ in range(7)} == alte
