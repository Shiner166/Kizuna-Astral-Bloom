"""Verbindliche 21 WAVs, synchroner Ultimate-Ruf und sichere Kanalsteuerung."""
import hashlib
import json
import os
import wave

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest
from spiel.audio import Audio, FINALE_FIGUREN, FINALE_ULTIMATE_DAUERN, ULTIMATE_STIMMKANAL
from spiel.ressourcen import pfad_zu_ressource
from spiel.ultimateoberflaeche import ultimate_cutin_sprachzeit, UltimateTraining
from test_cinematic_aoi_v106 import app, _kampf, _aufnahme
from spiel.ultimates import ULTIMATE_MAX_LADUNG

@pytest.fixture(scope="module")
def audio():
    pygame.init()
    try:
        instanz = Audio()
        assert instanz.aktiv
        yield instanz
    finally:
        pygame.quit()

def test_originale_21_wavs_und_bible_byteidentisch(audio):
    wurzel = pfad_zu_ressource("medien", "stimmen", "final")
    manifest = json.loads((wurzel / "voice_manifest.json").read_text())
    pruefung = json.loads((wurzel / "audio_verification.json").read_text())
    assert len(pruefung) == len(audio.finale_stimmen) == 21
    assert len(manifest) == len(FINALE_FIGUREN) == 7
    assert (wurzel / "KIZUNA_VOICE_PROFILES.md").is_file()
    assert hashlib.sha256((wurzel / "KIZUNA_VOICE_PROFILES.md").read_bytes()).hexdigest() == "8b5e4821f6ffb6330ed875817a532dc2a7c8c9e29e40209999a1efdd4d76349a"
    assert (wurzel / "voice_profiles.json").is_file()
    hashes = set()
    for eintrag in pruefung:
        pfad = wurzel / eintrag["path"]
        h = hashlib.sha256(pfad.read_bytes()).hexdigest()
        assert h == eintrag["sha256"]
        hashes.add(h)
        with wave.open(str(pfad)) as wav:
            assert wav.getframerate() == 24000 and wav.getnchannels() == 1
            assert wav.getsampwidth() == 2
            assert wav.getnframes() / wav.getframerate() == pytest.approx(eintrag["duration_seconds"], abs=.001)
    assert len(hashes) == 21

def test_besetzung_routing_alle_sieben_legacy_ist_nur_probe(audio):
    audio.setze_ultimate_varianten({"0": "a", "2": "b"})
    for typ in range(7):
        gruss = audio.finale_stimmen[typ, "greeting"]
        kampf = audio.finale_stimmen[typ, "battle_cry"]
        ultimate = audio.finale_stimmen[typ, "ultimate"]
        assert audio.figurenstimmen[typ, "gruss"] is gruss
        assert audio.figurenstimmen[typ, "begegnung"] is gruss
        assert audio.figurenstimmen[typ, "auswahl"] is gruss
        for ereignis in ("boss", "combo", "spezial"):
            assert audio.figurenstimmen[typ, ereignis] is kampf
        assert audio._ultimate_stimme(str(typ)) is ultimate
        assert (typ, "sieg") not in audio.figurenstimmen
    assert audio._ultimate_stimme("0", "a") is audio.ultimate_varianten_stimmen["0", "a"]
    assert audio._ultimate_stimme("2", "b") is audio.ultimate_varianten_stimmen["2", "b"]

def test_sprachzeiten_einzelner_finalclips(audio):
    starts = set()
    for typ, dauer in enumerate(FINALE_ULTIMATE_DAUERN):
        laenge = audio.ultimate_sprachdauer(typ)
        assert laenge == pytest.approx(dauer, abs=.003)
        start = ultimate_cutin_sprachzeit(typ, 3.6, audio)
        assert start + laenge == pytest.approx(3.45)
        starts.add(round(start, 3))
        assert ultimate_cutin_sprachzeit(typ, .92, audio) == .15
        assert ultimate_cutin_sprachzeit(typ, .68, audio) is None
        assert ultimate_cutin_sprachzeit(typ, 0., audio) is None
    assert len(starts) == 7

def test_synchrone_stimme_umgeht_fifo_pausiert_und_respektiert_stumm(audio):
    audio.stimmen_kontext("spiel")
    audio.stimmen_zuruecksetzen()
    audio.stimme("combo2", typ=1)
    normal = pygame.mixer.Channel(2)
    assert normal.get_sound() is audio.finale_stimmen[1, "battle_cry"]
    audio.stimme("combo2", typ=2)
    wartend = list(audio._stimmen_warteschlange)
    assert len(wartend) == 1
    audio.stimme("ultimate_6", synchron=True)
    kanal = pygame.mixer.Channel(ULTIMATE_STIMMKANAL)
    assert kanal.get_busy() and kanal.get_sound() is audio.finale_stimmen[6, "ultimate"]
    assert list(audio._stimmen_warteschlange) == wartend
    audio.stimmen_kontext("spiel", pausiert=True)
    assert audio._stimmen_pausiert and audio._ultimate_stimme_aktiv
    audio.stimmen_kontext("spiel", pausiert=False)
    assert kanal.get_sound() is audio.finale_stimmen[6, "ultimate"]
    # Film-SFX stoppen (Bretttreffer), nicht den länger laufenden Quick-Ruf.
    audio.kino_aoi_stop()
    assert kanal.get_busy()
    kanal.stop()
    normal.stop()
    audio.update(.01)
    assert normal.get_sound() is wartend[0]
    audio.stimme("ultimate_1", synchron=True)
    audio.setze_lautstaerken(.38, .55, False, stimmen=False)
    assert not kanal.get_busy() and not normal.get_busy()
    assert not audio._stimmen_warteschlange and not audio._ultimate_stimme_aktiv
    audio.setze_lautstaerken(.38, .55, False)
    audio.stimme("ultimate_5", synchron=True)
    audio.stimmen_kontext("aus")
    assert not kanal.get_busy() and not audio._ultimate_stimme_aktiv
    audio.stimmen_kontext("spiel")

@pytest.mark.parametrize("modus,dauer", [("voll",3.6),("kurz",.92),("sofort",0.)])
def test_labor_finale_stimme_start_treffer_und_skip(app, monkeypatch, modus, dauer):
    app.speicherung.daten["einstellungen"].update(cinematic_ultimate=modus, aoi_kino_stil="2_5d")
    app.audio.stimmen_kontext("spiel")
    u = UltimateTraining(app)
    u.neu(6)
    aufrufe = []
    echt = app.audio._synchroner_ultimate_ruf
    def mit_mitschnitt(ton):
        aufrufe.append(ton)
        echt(ton)
    monkeypatch.setattr(app.audio, "_synchroner_ultimate_ruf", mit_mitschnitt)
    u.starten()
    assert u.cutin_dauer == dauer
    if dauer:
        start = ultimate_cutin_sprachzeit(6, dauer, app.audio)
        u.update(start - .02)
        assert not aufrufe and not u.fertig
        u.update(.04)
        assert aufrufe == [app.audio.finale_stimmen[6, "ultimate"]]
        u.update(dauer)
    assert u.fertig and aufrufe == [app.audio.finale_stimmen[6, "ultimate"]]
    assert pygame.mixer.Channel(ULTIMATE_STIMMKANAL).get_busy()

def test_skip_vor_ruf_und_sofort_je_ein_ruf(app, monkeypatch):
    app.audio.stimmen_kontext("spiel")
    u = UltimateTraining(app)
    u.neu(1)
    aufrufe = []
    monkeypatch.setattr(app.audio, "_synchroner_ultimate_ruf", lambda ton: aufrufe.append(ton))
    u.starten()
    u.update(.05)
    assert not aufrufe
    u.update(u.cutin_zeit)
    assert aufrufe == [app.audio.finale_stimmen[1, "ultimate"]]
    u.neu(1)
    app.speicherung.daten["einstellungen"]["cinematic_ultimate"]="sofort"
    u.starten()
    assert u.cutin_dauer == 0.
    assert u.fertig
    assert aufrufe == [app.audio.finale_stimmen[1, "ultimate"]]*2

def test_kampagne_finalruf_mit_pause_und_skip_kein_zweiter_ruf(app, monkeypatch):
    s = _kampf(app)
    typ = 6
    s.ultimate_ladung[typ] = ULTIMATE_MAX_LADUNG
    app.speicherung.daten["einstellungen"].update(cinematic_ultimate="voll", aoi_kino_stil="2_5d")
    app.audio.stimmen_kontext("spiel")
    # Vorherige Kombostimmen dürfen den Filmruf nicht verzögern.
    app.audio.stimme("combo2", typ=1)
    aufrufe = []
    echt = app.audio._synchroner_ultimate_ruf
    def mit_mitschnitt(ton):
        aufrufe.append(ton)
        echt(ton)
    monkeypatch.setattr(app.audio, "_synchroner_ultimate_ruf", mit_mitschnitt)
    assert app._ultimate_aktivieren(typ)
    start = ultimate_cutin_sprachzeit(typ, app.cutin_dauer, app.audio)
    app._verarbeite_animationen(start-.01)
    assert not aufrufe
    app._verarbeite_animationen(.02)
    kanal = pygame.mixer.Channel(ULTIMATE_STIMMKANAL)
    assert aufrufe == [app.audio.finale_stimmen[typ, "ultimate"]]
    assert kanal.get_busy()
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "pause"
    rest = app.cutin_zeit
    app._update()
    assert app.cutin_zeit == rest and app.audio._stimmen_pausiert
    app._tastendruck(pygame.K_ESCAPE)
    app._update()
    assert app.screen == "spiel" and not app.audio._stimmen_pausiert
    app._tastendruck(pygame.K_SPACE)
    assert not app.cutin_zeit and app.bildschirmeffekte.aktiv
    assert aufrufe == [app.audio.finale_stimmen[typ, "ultimate"]]
    assert kanal.get_busy()
    app.audio.stimmen_kontext("aus")
    assert not kanal.get_busy()


def test_einzelne_fehlende_finaldatei_und_eigene_datei(audio, monkeypatch):
    # Eigene, explizite Stammordner-Datei darf weiterhin die finale Datei
    # übersteuern. Wenn eine endgültige Datei fehlt, altes Material benutzen.
    import spiel.audio as audiomodul
    from tempfile import TemporaryDirectory
    from pathlib import Path
    echt = audiomodul.pfad_zu_ressource
    with TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        benutzerdatei = echt("medien", "stimmen", "final", "assets", "audio", "voices", "kai", "ultimate.wav")
        def umgeleitet(*teile):
            if tuple(teile) == ("medien", "stimmen", "ultimate_0.wav"):
                return benutzerdatei
            if "final" in teile and "hana" in teile and "ultimate.wav" in teile:
                return tmp.joinpath(*teile)
            return echt(*teile)
        monkeypatch.setattr(audiomodul, "pfad_zu_ressource", umgeleitet)
        neu = Audio()
        assert "ultimate_0" in neu.eigene_stimmen
        assert neu._ultimate_stimme("0").get_raw() == neu.finale_stimmen[5, "ultimate"].get_raw()
        assert (2, "ultimate") not in neu.finale_stimmen
        assert neu._ultimate_stimme("2") is neu.stimmen["ultimate_2"]
