"""Regressionstests für die zeitlich getrennten Spezialkraft-Szenen.

Die Spiellogik wird weiterhin synchron ausgewertet. Für die Anzeige müssen
Cut-in, Treffer, Partikeleffekte und Folgekaskaden jedoch in der richtigen
Reihenfolge stattfinden, unabhängig von der Anzahl gerenderter Bilder.
"""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from spiel.animationen import Animationsschritt, stand, hindernisse_kopieren
from spiel.anwendung import Anwendung, TILE


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    anwendung = Anwendung()
    try:
        anwendung.name_eingabe = "Daniel"
        anwendung._profil_bestaetigen()
        anwendung.speicherung.einstieg_abschliessen()
        anwendung._starte_level(1)
        if anwendung.screen == "narrativ":
            anwendung._tastendruck(pygame.K_ESCAPE)
        assert anwendung.screen == "spiel"
        anwendung.tutorial_sichtbar = False
        # Aufrufprotokoll statt eines erfahrungsabhängigen Audio-Zeitvergleichs.
        tonaufrufe = []
        monkeypatch.setattr(anwendung.audio, "spiele", tonaufrufe.append)
        monkeypatch.setattr(anwendung.audio, "stimme", lambda *args, **kwargs: None)
        yield anwendung, tonaufrufe
    finally:
        pygame.quit()


def _tick(anwendung, sekunden):
    anwendung.delta = sekunden
    anwendung._update()


def _treffer(anwendung, art="linie_h", *, erzeugt=False, kaskade=1, wandel=False):
    """Einen reproduzierbaren Spielzustand mit ausgelöster Spezialkraft bauen."""
    feld = anwendung.spiel.feld
    pos = (3, 3)
    return Animationsschritt(
        "treffer",
        .34,
        stand(feld),
        treffer={pos},
        hindernisse=hindernisse_kopieren(feld),
        kaskade=kaskade,
        spezial_neu={pos: art} if erzeugt else {},
        spezial_aktiv={} if erzeugt else {pos: art},
        punkte=80,
        boss_wandel=wandel,
    )


def _fall(anwendung, kaskade=1):
    feld = anwendung.spiel.feld
    return Animationsschritt(
        "fall", .30, stand(feld),
        hindernisse=hindernisse_kopieren(feld), kaskade=kaskade,
    )


def _start(anwendung, *schritte):
    anwendung.spiel.animationsschritte = list(schritte)
    anwendung._start_animation()


@pytest.mark.parametrize("erzeugt", [False, True])
def test_cutin_beginnt_vor_aktivierung_oder_erzeugung(app, erzeugt):
    a, tonaufrufe = app
    schritt = _treffer(a, erzeugt=erzeugt)
    _start(a, schritt, _fall(a))
    dauer = a.cutin_zeit

    assert .65 <= dauer <= .85
    assert a.animationszeit == 0
    assert not a.bildschirmeffekte.aktiv
    assert not a.popup_zeit
    assert "magie_linie_h" not in tonaufrufe

    # Kurz vor dem Ausblenden dürfen Treffer und Bildschirmeffekt noch nicht laufen.
    _tick(a, dauer - .04)
    assert a.cutin_zeit == pytest.approx(.04)
    assert a.animationsschritte[0] is schritt
    assert a.animationszeit == 0
    assert not a.bildschirmeffekte.aktiv
    assert "magie_linie_h" not in tonaufrufe

    # Das Delta, das über das Szenenende hinausgeht, gehört dem Treffer.
    _tick(a, .07)
    assert a.cutin_zeit == 0
    assert a.animationsschritte[0] is schritt
    assert a.animationszeit == pytest.approx(.03)
    assert a.bildschirmeffekte.ereignis.art == "linie_h"
    assert a.bildschirmeffekte.ereignis.zeit == pytest.approx(.03)
    assert a.popup_zeit > 0
    assert tonaufrufe.count("magie_linie_h") == 1


def test_brettstrahl_wird_erst_nach_cutin_gezeichnet(app):
    a, _ = app
    _start(a, _treffer(a), _fall(a))
    x = a.brett_x + TILE
    y = a.brett_y + TILE * 3 + TILE // 2

    # Feldgrenze statt Porträt: vor dem Angriff darf dort noch kein Strahl sein.
    # Direkt das Brett prüfen, damit die Deckkraft des Cut-ins keinen Fehler verdeckt.
    a._zeichne_brett()
    assert a.zeichenflaeche.get_at((x, y))[:3] != (120, 244, 255)
    _tick(a, a.cutin_zeit + .05)
    a._zeichne_brett()
    assert a.zeichenflaeche.get_at((x, y))[:3] == (120, 244, 255)


def test_pausieren_haelt_cutin_und_treffer_an(app):
    a, tonaufrufe = app
    _start(a, _treffer(a), _fall(a))
    _tick(a, .2)
    rest = a.cutin_zeit
    a._tastendruck(pygame.K_ESCAPE)
    assert a.screen == "pause"
    _tick(a, 2.0)
    assert a.cutin_zeit == rest and a.animationszeit == 0
    assert not a.bildschirmeffekte.aktiv
    assert not tonaufrufe

    a._tastendruck(pygame.K_ESCAPE)
    _tick(a, rest + .1)
    assert a.cutin_zeit == 0
    a._tastendruck(pygame.K_ESCAPE)
    vorher = a.animationszeit
    effektzeit = a.bildschirmeffekte.ereignis.zeit
    _tick(a, 2.0)
    assert a.animationszeit == vorher
    assert a.bildschirmeffekte.ereignis.zeit == effektzeit


def test_mehrere_spezialkraefte_bleiben_sichtbar(app):
    a, tonaufrufe = app
    _start(a, _treffer(a), _fall(a), _treffer(a, "nova", kaskade=2), _fall(a, 2))
    besuchte_szenen = []
    effektzeiten = {}
    fall_gesehen = False
    for _ in range(500):
        if a.cutin_zeit > 0:
            assert a.animationszeit == 0
            assert not a.bildschirmeffekte.aktiv
            if not besuchte_szenen or a.cutin_art != besuchte_szenen[-1]:
                besuchte_szenen.append(a.cutin_art)
        effekt = a.bildschirmeffekte.ereignis
        if effekt:
            assert a.cutin_zeit == 0
            effektzeiten[effekt.art] = max(effektzeiten.get(effekt.art, 0), effekt.zeit)
        if a.animationsschritte and a.animationsschritte[0].art == "fall":
            fall_gesehen = True
        if not a.animationsschritte and not a.cutin_zeit and not a.bildschirmeffekte.aktiv:
            break
        _tick(a, .025)
    else:
        pytest.fail("Animationsfolge wurde nicht beendet")

    assert fall_gesehen
    assert besuchte_szenen == ["linie_h", "nova"]
    # Beide bildschirmweiten Effekte sollen fast ihre volle Soll-Laufzeit sichtbar sein.
    assert effektzeiten["linie_h"] >= .95
    assert effektzeiten["nova"] >= 1.08
    assert tonaufrufe.count("magie_linie_h") == tonaufrufe.count("magie_nova") == 1


def test_grosses_delta_startet_jede_phase_nur_einmal(app):
    a, tonaufrufe = app
    _start(a, _treffer(a), _fall(a), _treffer(a, "kreuz", kaskade=2), _fall(a, 2))
    dauer = a.cutin_zeit
    _tick(a, dauer + .12)
    assert not a.cutin_zeit
    assert a.animationszeit == pytest.approx(.12)
    assert a.bildschirmeffekte.ereignis.zeit == pytest.approx(.12)

    # Selbst ein langer Frame darf die Phasen nicht doppelt starten oder hängenlassen.
    _tick(a, 20.0)
    for _ in range(300):
        if not a.animationsschritte and not a.cutin_zeit and not a.bildschirmeffekte.aktiv:
            break
        _tick(a, .05)
    else:
        pytest.fail("Animation hängt nach großem Delta")
    assert tonaufrufe.count("magie_linie_h") == 1
    assert tonaufrufe.count("magie_kreuz") == 1


def test_bosswandel_kollidiert_nicht_mit_spezialkraft(app):
    a, tonaufrufe = app
    a.speicherung.daten["freigeschaltet"] = 4
    a._starte_level(4)
    if a.screen == "narrativ":
        a._tastendruck(pygame.K_ESCAPE)
    assert a.screen == "spiel"
    a.kapitel_intro = False
    a.boss_tutorial_sichtbar = False
    _start(a, _treffer(a, "nova", wandel=True), _fall(a))

    gesehen = []
    for _ in range(500):
        aktuelle_phase = None
        if a.cutin_zeit > 0:
            assert not a.wandel_zeit and not a.bildschirmeffekte.aktiv
            aktuelle_phase = "cutin"
        elif a.bildschirmeffekte.aktiv:
            assert not a.wandel_zeit
            aktuelle_phase = "effekt"
        elif a.wandel_zeit > 0:
            aktuelle_phase = "wandel"
        if aktuelle_phase and (not gesehen or gesehen[-1] != aktuelle_phase):
            gesehen.append(aktuelle_phase)
        if not a.animationsschritte and not a.cutin_zeit and not a.wandel_zeit and not a.bildschirmeffekte.aktiv:
            break
        _tick(a, .025)
    else:
        pytest.fail("Bossverwandlung wurde nicht abgeschlossen")
    assert gesehen == ["cutin", "effekt", "wandel"]
    assert tonaufrufe.count("magie_nova") == 1
    assert tonaufrufe.count("boss_angriff") == 1


def test_reduzierte_bewegung_ueberspringt_cutin(app):
    a, tonaufrufe = app
    a.speicherung.daten["einstellungen"]["reduzierte_bewegung"] = True
    _start(a, _treffer(a), _fall(a))
    assert not a.animationsschritte
    assert a.cutin_zeit == 0
    assert not a.bildschirmeffekte.aktiv
    assert tonaufrufe.count("magie_linie_h") == 1


def test_reduzierte_bewegung_waehrend_cutin_beendet_warteschlange(app):
    a, _ = app
    _start(a, _treffer(a), _fall(a))
    _tick(a, .2)
    a.speicherung.daten["einstellungen"]["reduzierte_bewegung"] = True
    _tick(a, .01)
    assert not a.animationsschritte
    assert a.cutin_zeit == 0
    assert not a.bildschirmeffekte.aktiv


def test_echter_spielzug_bleibt_gesperrt_und_spielt_animation(app):
    a, tonaufrufe = app
    # Spezialfigur direkt vorbereiten, dann einen normalen realen Tausch auslösen.
    a.spiel.feld.figuren[3][3].spezial = "linie_h"
    vorher = a.spiel.zuege
    a._spielzug((3, 3), (3, 4))
    assert a.spiel.zuege == vorher - 1
    assert a.spiel.kraefte_aktiviert >= 1
    assert a.animationsschritte[0].art == "tausch"
    assert not a.cutin_zeit

    _tick(a, a.animationsschritte[0].dauer + .05)
    assert a.cutin_zeit > 0
    assert a.animationszeit == 0
    assert not a.bildschirmeffekte.aktiv
    punkte = a.spiel.punkte
    a._spielzug(*a.spiel.legale_zuege()[0])
    assert a.spiel.zuege == vorher - 1
    assert a.spiel.punkte == punkte
    _tick(a, a.cutin_zeit + .05)
    assert a.bildschirmeffekte.aktiv
    assert "magie_linie_h" in tonaufrufe
    assert a.spiel.punkte == punkte


def test_levelabschluss_wartet_bis_nach_animation(app):
    a, _ = app
    a.spiel.beendet = True
    a.spiel.gewonnen = True
    a.spiel.punkte = a.spiel.level.sterne[-1]
    _start(a, _treffer(a), _fall(a))
    a._verarbeite_abschluss()
    assert a.screen == "spiel"
    assert not a.abschluss_verarbeitet
    _tick(a, a.cutin_zeit + .1)
    assert a.screen == "spiel"
    assert a.bildschirmeffekte.aktiv
    for _ in range(300):
        _tick(a, .025)
        if a.screen == "ergebnis":
            break
    assert a.screen == "ergebnis"
    assert a.abschluss_verarbeitet and not a.bildschirmeffekte.aktiv
    assert a.speicherung.daten["abgeschlossen"] == [1]


def test_neuer_spielzug_wartet_auch_auf_auslaufenden_spezialeffekt(app):
    a, _ = app
    _start(a, _treffer(a, "nova"), _fall(a))
    _tick(a, a.cutin_zeit + .34 + .30 + .05)
    assert a.cutin_zeit == 0
    assert a.bildschirmeffekte.aktiv
    assert a.bildschirmeffekte.ereignis.art == "nova"
    assert not a.animationsschritte
    zug = a.spiel.legale_zuege()[0]
    zuege = a.spiel.zuege
    a._spielzug(*zug)
    assert a.spiel.zuege == zuege

    # Nach dem Partikeleffekt muss die Steuerung ohne zusätzliche Wartezeit frei sein.
    _tick(a, 1.0)
    assert not a.bildschirmeffekte.aktiv
    a._spielzug(*zug)
    assert a.spiel.zuege == zuege - 1


def test_jede_kaskade_waehlt_genau_einen_stimmruf(app, monkeypatch):
    a, _ = app
    rufe = []
    monkeypatch.setattr(a.audio, "stimme", lambda name, *args, **kwargs: rufe.append(name))
    for kaskade in (2, 3, 4):
        # Eine Kaskade mit einer Spezialkraft soll ihren Combo-Ruf behalten.
        schritt = _treffer(a, kaskade=kaskade)
        a._treffer_feedback(schritt)
    team = _treffer(a, kaskade=2)
    team.team = "teamtest"
    a._treffer_feedback(team)
    a._treffer_feedback(_treffer(a))
    assert rufe == ["combo2", "combo3", "combo4", "combo4", "spezial"]


class _TestKanal:
    """Ein deterministischer Mixerkanal; Wiedergabe endet nur auf Test-Anweisung."""

    def __init__(self):
        self.aktuell = None
        self.gespielt = []
        self.abgeschnitten = []
        self.pausiert = False
        self.lautstaerke = None

    def get_busy(self):
        return self.aktuell is not None

    def play(self, ton, loops=0):
        # Die neue Haven-Atmo verwendet wie pygame.Channel.play Endlosschleifen.
        # Test-Wiedergabe bleibt deterministisch bis zur expliziten Anweisung.
        self.loops = loops
        if self.aktuell is not None:
            self.abgeschnitten.append(self.aktuell)
        self.aktuell = ton
        self.gespielt.append(ton)
        self.pausiert = False

    def set_volume(self, lautstaerke):
        self.lautstaerke = lautstaerke

    def stop(self):
        self.aktuell = None
        self.pausiert = False

    def pause(self):
        self.pausiert = True

    def unpause(self):
        self.pausiert = False

    def ende(self):
        if not self.pausiert:
            self.aktuell = None


@pytest.fixture
def stimmkanal(app, monkeypatch):
    from spiel.audio import Audio

    a, _ = app
    # Mixerkanäle des bereits initialisierten Audiomoduls simulieren.
    # Die geladenen Audiodateien sind echte pygame-Sound-Objekte.
    monkeypatch.setattr(a.audio, "stimme", Audio.stimme.__get__(a.audio))
    kanaele = [_TestKanal() for _ in range(12)]
    monkeypatch.setattr(pygame.mixer, "Channel", lambda nummer: kanaele[nummer])
    a.audio.stimmen_kontext("spiel")
    return a, kanaele[2]


def test_schnelle_kaskaden_sprechen_alle_rufe_fifo(stimmkanal):
    a, kanal = stimmkanal
    namen = ["combo2", "combo3", "combo4", "combo4", "sieg"]
    toene = [a.audio.stimmen[name] for name in namen]
    for name in namen:
        a.audio.stimme(name)
    assert kanal.gespielt == toene[:1]

    # Der erste Ruf bleibt auch bei weiteren Update-Aufrufen unangetastet.
    for _ in range(10):
        a.audio.update(.01)
    assert kanal.gespielt == toene[:1]
    assert not kanal.abgeschnitten
    for ende in range(1, len(toene)):
        kanal.ende()
        a.audio.update(.01)
        assert kanal.gespielt == toene[:ende+1]
    kanal.ende()
    a.audio.update(.01)
    assert kanal.gespielt == toene
    assert not kanal.get_busy()
    assert not kanal.abgeschnitten


@pytest.mark.parametrize("stumm,stimmen,effekte", [
    (True, True, .55), (False, False, .55), (False, True, 0.),
])
def test_deaktivierte_stimmen_verwerfen_altlasten(stimmkanal, stumm, stimmen, effekte):
    a, kanal = stimmkanal
    a.audio.stimme("combo2")
    a.audio.stimme("combo3")
    assert kanal.get_busy()

    a.audio.setze_lautstaerken(.3, effekte, stumm, stimmen)
    assert not kanal.get_busy()
    a.audio.stimme("combo4")
    a.audio.update(.01)
    a.audio.setze_lautstaerken(.3, .55, False, True)
    a.audio.update(.01)
    assert not kanal.get_busy()
    assert kanal.gespielt == [a.audio.stimmen["combo2"]]
    a.audio.stimme("spezial")
    assert kanal.gespielt[-1] is a.audio.stimmen["spezial"]


def test_stimmen_pause_neustart_und_hauptmenue(stimmkanal):
    a, kanal = stimmkanal
    a.audio.stimme("combo2")
    a.audio.stimme("combo3")

    # Die echten UI-Pfade verwenden, nicht nur den Audio-Kontext isoliert.
    a._tastendruck(pygame.K_ESCAPE)
    assert a.screen == "pause"
    _tick(a, .01)
    assert kanal.pausiert
    kanal.ende()
    _tick(a, .01)
    assert kanal.gespielt == [a.audio.stimmen["combo2"]]

    a._tastendruck(pygame.K_ESCAPE)
    _tick(a, .01)
    assert not kanal.pausiert
    kanal.ende()
    _tick(a, .01)
    assert kanal.gespielt == [a.audio.stimmen["combo2"], a.audio.stimmen["combo3"]]

    # Neustart beendet laufende Stimmen ebenso wie eine noch wartende alte Combo.
    a.audio.stimme("combo4")
    a._tastendruck(pygame.K_ESCAPE)
    a._pausen_aktion(2)
    _tick(a, .01)
    assert a.screen == "spiel"
    assert not kanal.get_busy()
    assert kanal.gespielt[-1] is a.audio.stimmen["combo3"]

    a.audio.stimme("spezial")
    a.audio.stimme("sieg")
    a._tastendruck(pygame.K_ESCAPE)
    # Beim Neustart von Level 1 wird das Tutorial erneut angezeigt.
    if a.screen == "spiel":
        a._tastendruck(pygame.K_ESCAPE)
    a._pausen_aktion(4)
    a._tastendruck(pygame.K_RETURN)
    _tick(a, .01)
    assert a.screen == "menue"
    assert not kanal.get_busy()
    assert kanal.gespielt[-1] is a.audio.stimmen["spezial"]


def test_reduzierte_bewegung_behaelt_alle_kaskadenrufe(stimmkanal):
    a, kanal = stimmkanal
    a.speicherung.daten["einstellungen"]["reduzierte_bewegung"] = True
    schritte = []
    for zahl in (2, 3, 4):
        schritte.extend((_treffer(a, kaskade=zahl), _fall(a, zahl)))
    _start(a, *schritte)
    assert not a.animationsschritte and not a.cutin_zeit
    assert not a.bildschirmeffekte.aktiv
    # Der finale Cast spielt pro Kaskade den individuellen Kampfruf.
    erwartungen = [a.audio.figurenstimmen[a._spezialmotiv(s)[1], "combo"]
                   for s in schritte if s.art == "treffer"]
    assert kanal.gespielt == erwartungen[:1]
    for index in range(1, len(erwartungen)):
        kanal.ende()
        _tick(a, .01)
        assert kanal.gespielt == erwartungen[:index+1]
    assert not kanal.abgeschnitten


def test_stimmenvorschau_haelt_nur_die_letzte_wartende_auswahl(stimmkanal):
    a, kanal = stimmkanal
    a.audio.stimmen_kontext("vorschau")
    a.audio.stimme("combo2", vorschau=True)
    a.audio.stimme("combo3", vorschau=True)
    a.audio.stimme("combo4", vorschau=True)
    assert kanal.gespielt == [a.audio.stimmen["combo2"]]
    kanal.ende()
    a.audio.update(.01)
    assert kanal.gespielt == [a.audio.stimmen["combo2"], a.audio.stimmen["combo4"]]
    kanal.ende()
    a.audio.update(.01)
    assert not kanal.get_busy()
    assert not kanal.abgeschnitten
