"""Verbindliches 2,5D, Profilmigration und unveränderte Ultimate-Regeln."""
from copy import deepcopy
import json
from types import SimpleNamespace
import pygame
import pytest

from test_cinematic_aoi_v106 import app, _kampf, _aufnahme
from spiel.anwendung import EINSTELLUNG_ZEILEN, EINSTELLUNG_REGLER
from spiel.aoikinematik import AOI_KINO_VOLL, AOI_KINO_KURZ, zeichne_aoi_kino
from spiel.speicherung import Speicherung, standard_spielstand
from spiel.ultimates import ultimate_felder


def test_stil_altstand_und_profilauswahl(tmp_path):
    p = tmp_path / "spielstand.json"
    alt = standard_spielstand()
    alt["spielername"] = "Daniel"
    alt["muenzen"] = 42
    alt["einstellungen"].pop("aoi_kino_stil")
    p.write_text(json.dumps(alt), encoding="utf-8")
    s = Speicherung(p)
    assert s.daten["einstellungen"]["aoi_kino_stil"] == "2_5d"
    assert s.daten["muenzen"] == 42
    with pytest.raises(ValueError):
        s.speichere_einstellung("aoi_kino_stil", "2d")
    with pytest.raises(ValueError):
        s.speichere_einstellung("aoi_kino_stil", "ungueltig")
    # Ein alter Datenträgerwert wird unabhängig von der Wahl des Spielers
    # ohne Fortschrittsänderung migriert.
    alt["einstellungen"]["aoi_kino_stil"] = "2d"
    p.write_text(json.dumps(alt), encoding="utf-8")
    s = Speicherung(p)
    assert s.daten["einstellungen"]["aoi_kino_stil"] == "2_5d"
    assert not s.profil_laden("Neues Profil")
    assert s.daten["einstellungen"]["aoi_kino_stil"] == "2_5d"
    assert s.profil_laden("Daniel")
    assert s.daten["einstellungen"]["aoi_kino_stil"] == "2_5d"
    assert s.daten["muenzen"] == 42
    korrupt = deepcopy(s.daten)
    korrupt["einstellungen"]["aoi_kino_stil"] = []
    assert Speicherung._validiere(korrupt)["einstellungen"]["aoi_kino_stil"] == "2_5d"


@pytest.mark.parametrize("sprache", ["en", "de"])
def test_stil_einstellungen_bedienbar(app, sprache):
    app._sprache_wechseln(sprache)
    app.screen = "einstellungen"
    assert app.speicherung.daten["einstellungen"]["aoi_kino_stil"] == "2_5d"
    assert len(EINSTELLUNG_ZEILEN) == 8
    assert EINSTELLUNG_ZEILEN[1].contains(EINSTELLUNG_REGLER["musik"])
    assert EINSTELLUNG_ZEILEN[2].contains(EINSTELLUNG_REGLER["effekte"])
    assert all(not a.colliderect(b) for a,b in zip(EINSTELLUNG_ZEILEN,EINSTELLUNG_ZEILEN[1:]))
    app._mausklick(EINSTELLUNG_ZEILEN[7].center)
    assert app.speicherung.daten["einstellungen"]["cinematic_ultimate"] != "voll"
    assert Speicherung(app.speicherung.pfad).daten["einstellungen"]["aoi_kino_stil"] == "2_5d"
    app._rendern()
    app._tastendruck(pygame.K_LEFT)
    assert app.speicherung.daten["einstellungen"]["aoi_kino_stil"] == "2_5d"


def test_labor_deterministischer_raeumlicher_film(app, monkeypatch):
    app._ultimate_training_oeffnen()
    u = app.ultimate_training
    vorher = deepcopy(app.speicherung.daten)
    felder = ultimate_felder(u.modell.feld,0)
    stimmen,klaenge = _aufnahme(app,monkeypatch)
    assert not hasattr(u,"kino_stil_waehlen")
    u.starten()
    assert u.cutin_dauer == AOI_KINO_VOLL
    u.update(2.0)
    u.zeichnen()
    b1 = pygame.image.tobytes(app.zeichenflaeche,"RGB")
    u.update(u.cutin_zeit)
    assert set(u.schritt.ultimate_felder) == felder
    punkte = u.modell.punkte
    u.update(10.)
    assert not u.effekte.aktiv
    u.taste(pygame.K_v)
    assert u.fertig
    u.starten()  # Reset, dann dieselbe Übung erneut starten.
    assert not u.fertig
    u.starten()
    u.update(2.0)
    u.zeichnen()
    assert pygame.image.tobytes(app.zeichenflaeche,"RGB") == b1
    u.update(u.cutin_zeit)
    assert set(u.schritt.ultimate_felder) == felder and u.modell.punkte == punkte
    assert stimmen.count("ultimate_0") == klaenge.count("ultimate_0") == 2
    assert app.speicherung.daten == vorher


@pytest.mark.parametrize("stil", ["2d", "2_5d"])
@pytest.mark.parametrize("modus,dauer", [("voll", AOI_KINO_VOLL), ("kurz", AOI_KINO_KURZ)])
def test_altstil_ignoriert_identische_zeit_und_treffer(app, monkeypatch, stil, modus, dauer):
    s = _kampf(app)
    app.speicherung.daten["einstellungen"].update(aoi_kino_stil=stil,cinematic_ultimate=modus)
    stimmen,klaenge = _aufnahme(app,monkeypatch)
    vorher = ultimate_felder(s.feld,0)
    zuege = s.zuege
    assert app._ultimate_aktivieren(0)
    app._verarbeite_animationen(dauer*.6)
    assert app.cutin_zeit > 0 and not app.bildschirmeffekte.aktiv
    assert not klaenge
    app._rendern()
    app._tastendruck(pygame.K_SPACE)
    assert app.cutin_zeit == 0 and app.bildschirmeffekte.aktiv
    assert set(app.bildschirmeffekte.ereignis.ultimate_felder) == vorher
    assert s.zuege == zuege and s.ultimate_verbraucht == {0}
    assert stimmen.count("ultimate_0") == klaenge.count("ultimate_0") == 1


def test_altstil_parameter_ignoriert_pixelgleich_in_jeder_phase(app):
    d = app.darstellung
    b = app.zeichenflaeche
    a = SimpleNamespace(darstellung=d,zeichenflaeche=b,sprache=app.sprache)
    def frame(stil,zeit):
        b.fill((24,36,55))
        a.kino_stil = stil
        zeichne_aoi_kino(a,AOI_KINO_VOLL-zeit,AOI_KINO_VOLL)
        return pygame.image.tobytes(b,"RGB")
    assert frame("2d",.9) == frame("2_5d",.9)
    assert frame("2d",2.0) == frame("2_5d",2.0)
    b25 = frame("2_5d",2.6)
    frame("2_5d",1.3)
    assert frame("2_5d",2.6) == b25


def test_reale_kinozeit_bei_langsamen_frames_und_pause(app):
    _kampf(app)
    assert app._kino_delta(.7) is None
    assert app._ultimate_aktivieren(0)
    # Der alte allgemeine Frame-Cap würde einen langsamen Film asynchron
    # zum real laufenden Mixer verlängern. Nur dieser Film nutzt Echtzeit.
    vorher = app.cutin_zeit
    app.delta = .05
    assert app._kino_delta(.18) == .18
    app._update(app._kino_delta(.18))
    assert app.cutin_zeit == pytest.approx(vorher-.18)
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "pause"
    vorher = app.cutin_zeit
    assert app._kino_delta(1.0) is None
    app._update()
    assert app.cutin_zeit == vorher
    app._tastendruck(pygame.K_ESCAPE)
    # Bei einer sehr langen Verzögerung ist maximal 50 ms Überhang
    # erlaubt; der echte Treffer bleibt sichtbar und wird nicht übersprungen.
    assert app._kino_delta(999.) == pytest.approx(app.cutin_zeit+.05)
    app._update(app._kino_delta(999.))
    assert app.cutin_zeit == 0 and app.bildschirmeffekte.aktiv


def test_reale_kinozeit_auch_im_labor(app):
    app._ultimate_training_oeffnen()
    u = app.ultimate_training
    u.starten()
    app.delta = .05
    app._update(app._kino_delta(.15))
    assert u.cutin_zeit == pytest.approx(AOI_KINO_VOLL-.15)
    app.abbruch_bestaetigen = True
    assert app._kino_delta(.3) is None
    vorher = u.cutin_zeit
    app._update()
    assert u.cutin_zeit == vorher
