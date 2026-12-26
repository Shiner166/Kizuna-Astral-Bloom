"""Abnahme der gemeinsamen Navigation, neuen Medien und Startsequenz."""
from copy import deepcopy
from hashlib import sha256
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest
from spiel.anwendung import Anwendung, SPRACHE_TASTE


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Anwendung()
    try:
        a.name_eingabe = "Daniel"
        a._startbild_aktualisieren(2.0)
        a._profil_bestaetigen()
        assert a.screen == "menue"
        yield a
    finally:
        pygame.quit()


def test_bindung_einstieg_haven_taste_und_heldenportal(app):
    from spiel.havenoberflaeche import HAVEN_BEGEGNUNG_TASTE, begegnung_typ, MENUE_TASTEN
    from spiel.heldenoberflaeche import HELDEN_BINDUNG, SAMMEL_TASTEN
    vorher = deepcopy(app.speicherung.daten)
    app._rendern()
    typ = begegnung_typ(app)
    app._mausklick(HAVEN_BEGEGNUNG_TASTE.center)
    assert app.screen == "bindung" and app.sammlung_fokus == typ
    app._rendern()
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "menue"
    app._tastendruck(pygame.K_b)
    assert app.screen == "bindung"
    app._tastendruck(pygame.K_ESCAPE)
    app._mausklick(MENUE_TASTEN[2].center)
    for i, rechteck in enumerate(SAMMEL_TASTEN):
        app._mausklick(rechteck.center)
        app._mausklick(HELDEN_BINDUNG.center)
        assert app.screen == "bindung" and app.sammlung_fokus == i
        app._rendern()
        app._tastendruck(pygame.K_ESCAPE)
        assert app.screen == "sammlung"
    app._tastendruck(pygame.K_b)
    assert app.screen == "bindung"
    # Ohne eine bestätigte Wahl wird kein Fortschritt verändert.
    assert app.speicherung.daten == vorher


def test_bindungszugriffe_ueberlappungsfrei():
    from spiel.havenoberflaeche import (HAVEN_BEGEGNUNG_TASTE, HAVEN_PROFIL_TASTE,
         HAVEN_HELDEN_TASTEN, HAVEN_GEBAEUDE_TASTEN, MENUE_TASTEN)
    from spiel.heldenoberflaeche import (HELDEN_BINDUNG, HELDEN_TALENT, HELDEN_STORY,
         HELDEN_KOSTUEM, HELDEN_ZURUECK, HELDEN_EXTRA, SAMMEL_TASTEN, SAMMLUNG_AVATAR)
    for rechteck, andere in ((HAVEN_BEGEGNUNG_TASTE, (*MENUE_TASTEN, HAVEN_PROFIL_TASTE,
             SPRACHE_TASTE, *HAVEN_GEBAEUDE_TASTEN, *(r for r,_ in HAVEN_HELDEN_TASTEN))),
         (HELDEN_BINDUNG, (HELDEN_TALENT, HELDEN_STORY, HELDEN_KOSTUEM, HELDEN_ZURUECK,
             *(r for r,_ in HELDEN_EXTRA), *SAMMEL_TASTEN, SAMMLUNG_AVATAR, SPRACHE_TASTE))):
        assert pygame.Rect(0,0,1280,720).contains(rechteck)
        assert not any(rechteck.colliderect(r) for r in andere)


@pytest.mark.parametrize("sprache", ["de", "en"])
@pytest.mark.parametrize("reduziert", [False, True])
def test_neue_ansichten_ohne_spielstandmutation(app, sprache, reduziert):
    app._sprache_wechseln(sprache)
    app.speicherung.daten["einstellungen"]["reduzierte_bewegung"] = reduziert
    app.speicherung.daten["freigeschaltet"] = 20
    vorher = deepcopy(app.speicherung.daten)
    for t in (0., 40., 65., 96.):
        app.zeit=t
        app.screen="menue"
        app._rendern()
        assert app.zeichenflaeche.get_size()==(1280,720)
    for i in range(7):
        app._bindung_oeffnen(i)
        app._rendern()
        assert app.zeichenflaeche.get_size()==(1280,720)
        app._tastendruck(pygame.K_ESCAPE)
        assert app.screen == "sammlung"
        app._rendern()
    assert app.speicherung.daten == vorher


def test_alle_neuen_individuellen_illustrationen(app):
    grafikordner = Path(__file__).resolve().parents[1] / "medien" / "grafiken"
    namen = [f"bindung_{typ}.jpg" for typ in range(7)]
    namen.extend(f"bindung_ausdruck_{typ}_{variante}.jpg" for typ in range(7) for variante in range(2))
    hashes = set()
    for name in namen:
        datei = grafikordner / name
        assert datei.is_file(), name
        hashes.add(sha256(datei.read_bytes()).digest())
        bild = app.darstellung._originalbild(name)
        assert bild is not None and min(bild.get_size()) >= 256, name
    assert len(hashes) == len(namen)


def test_dialogregie_alle_drei_motive_pro_figur():
    from spiel.bindungsoberflaeche import ausdruck_datei
    for typ in range(7):
        auswahl = {ausdruck_datei(typ, szene, abschnitt, antwort)
                   for szene in range(3) for abschnitt in range(3)
                   for antwort in (0,1)}
        assert auswahl == {f"bindung_{typ}.jpg", f"bindung_ausdruck_{typ}_0.jpg",
                           f"bindung_ausdruck_{typ}_1.jpg"}
    # Szenen und Entscheidungen wählen charakterbezogen unterschiedliche Mimik.
    assert ausdruck_datei(0,0,2,0) != ausdruck_datei(0,1,2,0)
    assert ausdruck_datei(3,2,2,0) != ausdruck_datei(3,2,2,1)
