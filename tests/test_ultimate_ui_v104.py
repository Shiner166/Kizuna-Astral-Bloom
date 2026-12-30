"""Interaktion und Abspielreihenfolge der Ultimate-Oberflächen im echten Hauptloop."""
import os
from copy import deepcopy
from dataclasses import replace
from itertools import combinations

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from spiel.anwendung import Anwendung
from spiel.bossarena import BOSS_BRETT, BOSS_PAUSE, BOSS_POWERUP_TASTEN, _anzeige_lp
from spiel.kampfoberflaeche import NORMAL_ABSCHLUSS, NORMAL_PAUSE, NORMAL_POWERUP_TASTEN
from spiel.spielmodi import zusatzlevel
from spiel.spielzustand import Spielzustand
from spiel.ultimateoberflaeche import (
    BOSS_TASTEN, NORMAL_TASTEN, ULTIMATE_AKADEMIE, ULTIMATE_CUTIN_DAUER,
    ULTIMATE_TASTATUR, ultimate_tasten,
)
from spiel.ultimates import ULTIMATE_MAX_LADUNG, ULTIMATES


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Anwendung()
    try:
        a.startbild_zeit = 0.0
        a.name_eingabe = "Daniel"
        a._profil_bestaetigen()
        assert a.screen == "menue"
        a.speicherung.daten["einstellungen"]["reduzierte_bewegung"] = False
        a.speicherung.daten["freigeschaltet"] = 20
        yield a
    finally:
        pygame.quit()


def _kampf(a, nummer=2, seed=2, level=None):
    if level is None:
        level = replace(a.level_liste[nummer-1], punkteziel=100000,
                        sterne=(100000, 110000, 120000))
    a._starte_konfiguration(level)
    if a.screen == "narrativ":
        a.narrativ.schliessen()
    assert a.screen == "spiel"
    a.tutorial_sichtbar = a.boss_tutorial_sichtbar = a.kapitel_intro = False
    a._bosskino_zuruecksetzen()
    a.uebergangszeit = a.status_zeit = 0.0
    a.spiel = Spielzustand(level, zufallswert=seed)
    return a.spiel


def _aufnahme(a, monkeypatch):
    """Protokolliert logische Klang-/Stimmenanforderung, unabhängig vom SDL-Mixer."""
    stimmen, klaenge = [], []
    monkeypatch.setattr(a.audio, "stimme", lambda name, *args, **kwargs: stimmen.append(name))
    monkeypatch.setattr(a.audio, "spiele", lambda name, *args, **kwargs: klaenge.append(name))
    return stimmen, klaenge


def _pruefe_frame(a):
    a._rendern()
    assert a.zeichenflaeche.get_size() == (1280, 720)


@pytest.mark.parametrize("nummer", [2, 4], ids=["normal", "boss"])
def test_hud_und_aktivierung_cutins_vor_treffer(app, monkeypatch, nummer):
    s = _kampf(app, nummer=nummer)
    # Ein alter Profilwert ändert den verpflichtenden 2,5D-Film nicht.
    app.speicherung.daten["einstellungen"]["aoi_kino_stil"] = "2d"
    typ = 6
    s.ultimate_ladung[typ] = ULTIMATE_MAX_LADUNG
    stimmen, klaenge = _aufnahme(app, monkeypatch)
    tasten = ultimate_tasten(app)
    assert tasten == (BOSS_TASTEN if nummer == 4 else NORMAL_TASTEN)
    brett = BOSS_BRETT if nummer == 4 else pygame.Rect(app.brett_x, app.brett_y, 512, 512)
    pause = BOSS_PAUSE if nummer == 4 else NORMAL_PAUSE
    andere_tasten = BOSS_POWERUP_TASTEN if nummer == 4 else (*NORMAL_POWERUP_TASTEN, NORMAL_ABSCHLUSS)
    assert all(pygame.Rect(0, 0, 1280, 720).contains(r) for r in tasten)
    assert not any(a.colliderect(b) for a, b in combinations(tasten, 2))
    assert not any(r.colliderect(a) for r in tasten for a in (*andere_tasten, pause, brett))
    _pruefe_frame(app)

    app.auswahl = (0, 0)
    app.hinweis_zug = s.legale_zuege()[0]
    zuege, lp = s.zuege, s.hueter_lp
    # Echter Klickpfad in die normale bzw. Boss-Oberfläche.
    app._mausklick(tasten[typ].center)
    assert app.animation_laeuft and app.cutin_ultimate_typ == typ
    assert app.cutin_zeit == ULTIMATE_CUTIN_DAUER
    assert not app.bildschirmeffekte.aktiv and not stimmen
    assert not app.auswahl and not app.hinweis_zug
    assert s.zuege == zuege and s.ultimate_verbraucht == {typ}
    assert app.animationsschritte[0].ultimate_typ == typ
    if nummer == 4:
        assert _anzeige_lp(app)[1] == lp

    app._verarbeite_animationen(ULTIMATE_CUTIN_DAUER - .05)
    assert app.cutin_zeit > 0 and stimmen == [f"ultimate_{typ}"] and not app.bildschirmeffekte.aktiv
    _pruefe_frame(app)

    # Eingaben im Cut-in sind gesperrt: auch eine zweite geladene Kunst.
    s.ultimate_ladung[0] = ULTIMATE_MAX_LADUNG
    app._tastendruck(ULTIMATE_TASTATUR[0])
    assert s.ultimate_verbraucht == {typ}
    # Der Vollfilm sperrt HUD-Klicks; die echte Pause läuft über Escape.
    # Auch dabei darf kein Treffer ausgelöst werden.
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "pause"
    vorher = app.cutin_zeit
    app.delta = .2
    app._update()
    assert app.cutin_zeit == vorher and stimmen == [f"ultimate_{typ}"]
    app.screen = "spiel"

    app._verarbeite_animationen(.051)
    assert app.cutin_zeit == 0 and app.cutin_ultimate_typ == -1
    assert stimmen == [f"ultimate_{typ}"] and klaenge.count(f"ultimate_{typ}") == 1
    assert app.bildschirmeffekte.ereignis.ultimate_typ == typ
    assert app.bildschirmeffekte.ereignis.ultimate_felder == tuple(sorted(s.animationsschritte[0].ultimate_felder))
    app._verarbeite_animationen(.3)
    _pruefe_frame(app)
    if nummer == 4:
        assert _anzeige_lp(app)[1] < lp

    # Auch spätere Folgekaskaden behalten ihre akustische Reihenfolge.
    erwartete = [app._stimme_fuer_treffer(schritt) for schritt in s.animationsschritte if schritt.art == "treffer"]
    erwartete = [stimme for stimme in erwartete if stimme]
    for _ in range(600):
        app._verarbeite_animationen(.04)
        if not app.animation_laeuft:
            break
    assert not app.animation_laeuft
    assert stimmen == erwartete
    assert s.ultimate_verbraucht == {typ} and s.ultimate_rest == 1
    assert s.zuege == zuege
    _pruefe_frame(app)


def test_reduzierte_bewegung_zeigt_richtige_figur_und_alle_kaskaden(app, monkeypatch):
    s = _kampf(app, seed=2)
    s.ultimate_ladung[6] = ULTIMATE_MAX_LADUNG
    app.speicherung.daten["einstellungen"]["reduzierte_bewegung"] = True
    stimmen, klaenge = _aufnahme(app, monkeypatch)
    app._tastendruck(ULTIMATE_TASTATUR[6])
    erwartete = [app._stimme_fuer_treffer(schritt) for schritt in s.animationsschritte if schritt.art == "treffer"]
    assert len(erwartete) > 1  # Fixture mit mindestens einer echten Folgekaskade.
    assert stimmen == [stimme for stimme in erwartete if stimme]
    assert klaenge.count("ultimate_6") == 1
    assert not app.cutin_zeit and not app.animation_laeuft and not app.bildschirmeffekte.aktiv
    assert app.popup_schritt.ultimate_typ == 6 and app.reaktion_typ == 6
    assert app.popup_zeit > 0
    _pruefe_frame(app)


@pytest.mark.parametrize("modus", ["atelier", "endlos", "festival"])
def test_nur_erlaubte_modi_zeigen_und_bedienen_ultimates(app, modus):
    s = _kampf(app, level=zusatzlevel(modus))
    s.ultimate_ladung[0] = ULTIMATE_MAX_LADUNG
    app.speicherung.daten["einstellungen"]["reduzierte_bewegung"] = True
    _pruefe_frame(app)
    app._tastendruck(ULTIMATE_TASTATUR[0])
    if modus == "festival":
        assert ultimate_tasten(app) == NORMAL_TASTEN and s.ultimate_verbraucht == {0}
    else:
        assert ultimate_tasten(app) == () and not s.ultimate_verbraucht


@pytest.mark.parametrize("sprache", ["de", "en"])
def test_akademie_alle_sieben_ultimates_rendern_und_isoliert_ausprobieren(app, monkeypatch, sprache):
    s = _kampf(app)
    spielstand = deepcopy(app.speicherung.daten)
    feld = s.feld.kopie_figuren()
    app.sprache.sprache = sprache
    app._akademie_oeffnen()
    assert app.screen == "akademie"
    _pruefe_frame(app)
    stimmen, klaenge = _aufnahme(app, monkeypatch)
    if sprache == "en":
        app._mausklick(ULTIMATE_AKADEMIE.center)
    else:
        app._tastendruck(pygame.K_u)
    assert app.screen == "ultimate_training"
    u = app.ultimate_training
    assert u.modell is not s
    for typ in range(7):
        app._tastendruck(ULTIMATE_TASTATUR[typ])
        assert u.typ == typ and u.modell.ultimate_bereit(typ)
        _pruefe_frame(app)
        app._mausklick(u.START.center)
        assert not u.fertig and u.cutin_zeit > 0
        _pruefe_frame(app)
        u.update(u.cutin_zeit + .2)
        assert u.fertig and u.schritt.ultimate_typ == typ
        assert u.effekte.ereignis.ultimate_typ == typ
        _pruefe_frame(app)
        u.update(2.)
        assert not u.effekte.aktiv and u.modell.ultimate_verbraucht == {typ}
        _pruefe_frame(app)
        app._tastendruck(pygame.K_RETURN)
        assert not u.fertig and u.modell.ultimate_bereit(typ)
    assert stimmen == [f"ultimate_{typ}" for typ in range(7)]
    assert klaenge == stimmen
    assert app.spiel is s and s.feld.figuren == feld and s.punkte == 0
    assert app.speicherung.daten == spielstand
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "akademie"


def test_reduziertes_akademie_training_ohne_effektwartezeit(app, monkeypatch):
    app._akademie_oeffnen()
    app.speicherung.daten["einstellungen"]["reduzierte_bewegung"] = True
    stimmen, klaenge = _aufnahme(app, monkeypatch)
    app._tastendruck(pygame.K_u)
    u = app.ultimate_training
    app._tastendruck(pygame.K_F5)
    app._tastendruck(pygame.K_RETURN)
    assert u.fertig and u.schritt.ultimate_typ == 4
    assert not u.cutin_zeit and not u.effekte.aktiv
    assert stimmen == ["ultimate_4"] and klaenge == stimmen
    _pruefe_frame(app)
    app._tastendruck(pygame.K_RETURN)
    assert not u.fertig and u.modell.ultimate_bereit(4)


def test_bideutsame_bilinguale_ultimate_namen(app):
    for sprache, index in (("de", 0), ("en", 1)):
        app.sprache.sprache = sprache
        for typ, kraft in enumerate(ULTIMATES):
            assert app.uebersetzung(f"ultimate.name.{typ}") == kraft.name[index]
