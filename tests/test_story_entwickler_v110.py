"""V11.0: Story-Testfreigaben und profilgebundene Haven-Einstellungen."""
from copy import deepcopy
import json

import pytest

from spiel.speicherung import Speicherung, standard_spielstand


def test_story_testflag_migration_und_strikte_validierung(tmp_path):
    pfad = tmp_path / "spielstand.json"
    alt = standard_spielstand()
    alt.pop("entwickler_story")
    alt.update(spielername="Dev alt", entwicklerprofil=True, freigeschaltet=20,
               abgeschlossen=[1], sterne={"1": 2}, bestwerte={"1": 1234},
               story_gesehen=["story.l01.vor"], muenzen=50)
    pfad.write_text(json.dumps(alt), encoding="utf-8")
    speicher = Speicherung(pfad)
    assert speicher.daten["entwickler_story"] is False
    vorher = deepcopy(speicher.daten)
    # Bereits in V10.9 entsperrte Testprofile können die neue Funktion
    # wiederholen, ohne vorhandene Daten oder Belohnungen zu verändern.
    assert speicher.entwickler_aktion("level")
    vorher["entwickler_story"] = True
    assert speicher.daten == vorher
    assert speicher.entwickler_aktion("level")
    assert Speicherung(pfad).daten == vorher
    for dev, story in ((False, True), (True, "true"), ("true", True),
                       (True, 1), (False, False), (True, None)):
        roh = dict(alt, entwicklerprofil=dev, entwickler_story=story)
        assert Speicherung._validiere(roh)["entwickler_story"] is False


def test_story_level_aktion_erhaelt_alle_echten_fortschritte(tmp_path):
    pfad = tmp_path / "spielstand.json"
    speicher = Speicherung(pfad)
    assert not speicher.entwickler_aktion("level")
    speicher.profil_laden("Normal")
    speicher.level_abgeschlossen(1, 950, 3)
    speicher.story_abschliessen("story.l01.vor")
    normal = deepcopy(speicher.daten)
    speicher.profil_laden("Test")
    # Andere Entwicklerfreigaben geben NICHT automatisch die Story frei.
    assert speicher.entwickler_aktion("designs")
    assert not speicher.daten["entwickler_story"]
    assert speicher.entwickler_aktion("material")
    assert not speicher.daten["entwickler_story"]
    vorher = deepcopy(speicher.daten)
    assert speicher.entwickler_aktion("level")
    vorher.update(freigeschaltet=20, entwickler_story=True)
    assert speicher.daten == vorher
    speicher.profil_laden("NORMAL")
    assert not speicher.daten["entwickler_story"]
    normal["spielername"] = "NORMAL"
    normal["rangliste"][0]["name"] = "NORMAL"
    assert speicher.daten == normal
    speicher = Speicherung(pfad)
    speicher.profil_laden("Test")
    vorher["rangliste"][0]["name"] = "NORMAL"
    assert speicher.daten == vorher
    # Ein vollständig gespieltes Profil behält den Kampagnenabschluss 21.
    speicher.transaktion(lambda d: d.update(freigeschaltet=21))
    assert speicher.entwickler_aktion("level")
    assert speicher.daten["freigeschaltet"] == 21


def test_story_testfreigabe_schreibfehler_atomar(tmp_path, monkeypatch):
    pfad = tmp_path / "spielstand.json"
    speicher = Speicherung(pfad)
    speicher.profil_laden("Test")
    vorher = deepcopy(speicher.daten)
    bytes_vorher = pfad.read_bytes()
    def schreibfehler(*args, **kwargs):
        raise OSError("Test-Schreibfehler")
    monkeypatch.setattr(speicher, "_schreibe", schreibfehler)
    with pytest.raises(OSError):
        speicher.entwickler_aktion("level")
    assert speicher.daten == vorher
    assert pfad.read_bytes() == bytes_vorher


def test_haven_einstellungen_migration_und_profilisolierung(tmp_path):
    pfad = tmp_path / "spielstand.json"
    alt = standard_spielstand()
    alt["spielername"] = "Dev"
    for key in ("haven_tageszeit", "haven_atmosphaere"):
        alt["einstellungen"].pop(key)
    pfad.write_text(json.dumps(alt), encoding="utf-8")
    speicher = Speicherung(pfad)
    assert speicher.daten["einstellungen"]["haven_tageszeit"] == "auto"
    assert speicher.daten["einstellungen"]["haven_atmosphaere"] is True
    for phase in ("tag", "abend", "morgen", "auto", "nacht"):
        speicher.speichere_einstellung("haven_tageszeit", phase)
        assert Speicherung(pfad).daten["einstellungen"]["haven_tageszeit"] == phase
    speicher.speichere_einstellung("haven_atmosphaere", False)
    assert Speicherung(pfad).daten["einstellungen"]["haven_atmosphaere"] is False
    vorher = deepcopy(speicher.daten)
    for key, wert in (("haven_tageszeit", "mittags"), ("haven_tageszeit", None),
                      ("haven_tageszeit", {}), ("haven_atmosphaere", 1),
                      ("haven_atmosphaere", "false")):
        with pytest.raises(ValueError):
            speicher.speichere_einstellung(key, wert)
        kaputt = deepcopy(vorher)
        kaputt["einstellungen"][key] = wert
        validiert = Speicherung._validiere(kaputt)
        assert validiert["einstellungen"][key] == standard_spielstand()["einstellungen"][key]
    assert speicher.daten == vorher == Speicherung(pfad).daten
    speicher.profil_laden("Anderer")
    assert speicher.daten["einstellungen"]["haven_tageszeit"] == "auto"
    assert speicher.daten["einstellungen"]["haven_atmosphaere"] is True
    speicher = Speicherung(pfad)
    speicher.profil_laden("Dev")
    assert speicher.daten == vorher


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    import pygame
    from spiel.anwendung import Anwendung
    a = Anwendung()
    try:
        a._startbild_aktualisieren(2.0)
        a.name_eingabe = "Story Test"
        a._profil_bestaetigen()
        yield a
    finally:
        pygame.quit()


def test_story_testfreigabe_echte_ui_alle_22_lesend(app, monkeypatch):
    import pygame
    from spiel.erinnerungsalbum import album_eintraege, album_oeffnen, AKTION
    from spiel.entwickleroberflaeche import KARTEN, LOGIN_OK, ABBRECHEN, BESTAETIGEN

    alle = {s["id"] for s in app.narrativ.szenen}
    kampagne = {s["id"] for s in app.narrativ.szenen if s["zeitpunkt"] != "stadt"}
    stadt = alle - kampagne
    assert (len(alle), len(kampagne), len(stadt)) == (22, 15, 7)
    assert not any(e.frei for e in album_eintraege(app, 0))
    assert app.entwickler.oeffnen()
    app.entwickler.text("hallo")
    app._mausklick(LOGIN_OK.center)
    assert app.entwickler.freigabe
    vorher = deepcopy(app.speicherung.daten)
    app._mausklick(KARTEN[3].center)
    app._mausklick(ABBRECHEN.center)
    assert app.speicherung.daten == vorher
    app._mausklick(KARTEN[3].center)
    # Die echte Zeichnung beider Sprachen messen: Titel, Detail und
    # Warnung der Karte und Bestätigung dürfen sich nicht überschneiden.
    d = app.darstellung
    text_alt, block_alt = d.text, d.text_umgebrochen
    einzel, bloecke = [], []
    def text(*args, **kwargs):
        rect = text_alt(*args, **kwargs)
        einzel.append((args[1], rect))
        return rect
    def block(*args, **kwargs):
        rects = block_alt(*args, **kwargs)
        bloecke.append((args[1], rects))
        return rects
    monkeypatch.setattr(d, "text", text)
    monkeypatch.setattr(d, "text_umgebrochen", block)
    for sprache, title, preview in (("de", "Alle 20 Level & Story freischalten", "Alle Story-Szenen"),
                                    ("en", "Unlock all 20 levels & story", "All story scenes")):
        app.sprache.setze(sprache)
        einzel.clear()
        bloecke.clear()
        app._rendern()
        assert any(title == t and pygame.Rect(347, 205, 586, 373).contains(r) for t, r in einzel)
        assert any(t.startswith(preview) for t, _ in einzel)
        level_text = next(rs for t, rs in bloecke if t == app.entwickler._texte()[3][1])
        assert all(KARTEN[3].contains(r) and r.bottom <= KARTEN[3].bottom-31 for r in level_text)
        warn = next(rs for t, rs in bloecke if t.startswith(("Diese Änderung", "This change")))
        assert all(r.bottom < BESTAETIGEN.top for r in warn)
    monkeypatch.setattr(d, "text", text_alt)
    monkeypatch.setattr(d, "text_umgebrochen", block_alt)
    app._mausklick(BESTAETIGEN.center)
    assert app.entwickler.status == "ok"
    assert app.speicherung.daten["entwickler_story"]
    app.entwickler.taste(pygame.K_ESCAPE)
    nachher = deepcopy(app.speicherung.daten)
    bytes_nachher = app.speicherung.pfad.read_bytes()

    # Das Album stellt alle 22 Szenen und sämtliche fünf Illustrationen
    # bereit; Wächter, Beziehungsentscheidungen und andere Belohnungen
    # werden keinesfalls als abgeschlossen angezeigt.
    album_oeffnen(app)
    eintraege = album_eintraege(app, 0)
    assert {e.id for e in eintraege if e.frei} == alle
    assert all(e.bild.startswith("album_") for e in eintraege[:5])
    for kategorie in (2, 4, 5):
        assert not any(e.frei for e in album_eintraege(app, kategorie))
    assert sum(e.frei for e in album_eintraege(app, 3)) == 7
    for index, e in enumerate(eintraege):
        app.album_index = index
        app._mausklick(AKTION.center)
        assert app.screen == "narrativ"
        assert app.narrativ.szene["id"] == e.id
        assert app.narrativ.wiederholung
        app.narrativ.schliessen()
        assert app.screen == "album"

    for oeffnen, erwartet, screen in ((app.narrativ.archiv_oeffnen, kampagne, "storyarchiv"),
                                       (app.narrativ.begegnungen_oeffnen, stadt, "begegnungen")):
        oeffnen()
        assert app.screen == screen
        assert {s["id"] for s in app.narrativ.liste} == erwartet
        for i in range(len(app.narrativ.liste)):
            app.narrativ._auswahl(i)
            assert app.screen == "narrativ" and app.narrativ.wiederholung
            app.narrativ.schliessen()
            assert app.screen == screen
    assert app.speicherung.daten == nachher
    assert app.speicherung.pfad.read_bytes() == bytes_nachher

    # Auch ein echtes erneutes Laden und Wechseln des Profils spiegelt
    # sofort die neu freigegebenen bzw. weiterhin gesperrten Szenen wider.
    app.speicherung = Speicherung(app.speicherung.pfad)
    assert all(e.frei for e in album_eintraege(app, 0))
    app.speicherung.profil_laden("Normal")
    assert not any(e.frei for e in album_eintraege(app, 0))
    app.narrativ.archiv_oeffnen()
    assert not app.narrativ.liste
    app.narrativ.begegnungen_oeffnen()
    assert not app.narrativ.liste
    app.speicherung.profil_laden("Story Test")
    assert all(e.frei for e in album_eintraege(app, 0))
    # Freigeschaltet bedeutet nicht als gelesen markiert: reguläre
    # Kampagnenaufrufe der noch nicht gesehenen Story bleiben möglich.
    assert app.narrativ.oeffne_fuer(1, "vor", "menue")
    assert not app.narrativ.wiederholung
    app.narrativ.schliessen()
    assert app.speicherung.daten["story_gesehen"] == ["story.l01.vor"]
