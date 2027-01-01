"""Gezielte Abnahme der Lautheitskorrekturen ohne Änderung der WAV-Quellen."""
from array import array
import math
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest
import numpy as np
from spiel.audio import (
    Audio, FINALE_FIGUREN, KINO_AOI_KANAL, ULTIMATE_STIMMKANAL,
    LUNA_SPITZENPEGEL, REN_KINO_DUCK, REN_TREFFER_DUCK, REN_STIMME_GAIN,
    REN_STIMME_MAX,
)
from spiel.ressourcen import pfad_zu_ressource


@pytest.fixture(scope="module")
def audio():
    pygame.init()
    try:
        yield Audio()
    finally:
        pygame.quit()


def pegel(ton):
    daten = array("h")
    daten.frombytes(ton.get_raw())
    return max(abs(wert) for wert in daten), math.sqrt(sum(wert*wert for wert in daten)/len(daten))


def lade_original(typ, ereignis):
    return pygame.mixer.Sound(str(pfad_zu_ressource(
        "medien","stimmen","final","assets","audio","voices",
        FINALE_FIGUREN[typ], ereignis+".wav")))


@pytest.mark.parametrize("ereignis",["greeting","battle_cry"])
def test_luna_10_db_lauter_ohne_clipping_oder_zeitveraenderung(audio,ereignis):
    original=lade_original(3,ereignis)
    neu=audio.finale_stimmen[3,ereignis]
    peak,rms=pegel(neu)
    _,rms_alt=pegel(original)
    assert 20.*math.log10(rms/rms_alt)==pytest.approx(10.,abs=.05)
    assert peak <= round(32767*LUNA_SPITZENPEGEL)+1
    assert len(neu.get_raw())==len(original.get_raw())
    assert neu.get_length()==original.get_length()


def test_alle_anderen_clips_sind_auch_im_mixer_unveraendert(audio):
    for typ in range(7):
        for ereignis in ("greeting","battle_cry","ultimate"):
            if typ==3 and ereignis!="ultimate": continue
            assert audio.finale_stimmen[typ,ereignis].get_raw()==lade_original(typ,ereignis).get_raw()


@pytest.mark.parametrize("dauer",[3.6,.92,0.])
def test_ren_stimme_duckt_blitz_und_treffer_bis_rufende(audio,dauer):
    audio.setze_lautstaerken(.38,.55,False)
    audio.stimmen_kontext("spiel")
    audio.stimmen_zuruecksetzen()
    audio.kino_aoi_stop()
    kino=pygame.mixer.Channel(KINO_AOI_KANAL)
    treffer=pygame.mixer.Channel(4)
    sprache=pygame.mixer.Channel(ULTIMATE_STIMMKANAL)
    if dauer:
        audio.kino_held_start(4,dauer)
        assert kino.get_volume()==pytest.approx(.55*.95,abs=.01)
    else:
        audio.spiele("ultimate_4")  # Instant: Treffer startet vor Stimme.
        assert treffer.get_volume()==pytest.approx(.55,abs=.01)
    audio.stimme("ultimate_4",synchron=True)
    assert audio._ren_ultimate_stimme
    assert sprache.get_sound() is audio.finale_stimmen[4,"ultimate"]
    assert sprache.get_volume()==pytest.approx(.55*REN_STIMME_GAIN,abs=.01)
    if dauer:
        assert kino.get_volume()==pytest.approx(.55*.95*REN_KINO_DUCK,abs=.01)
        audio.kino_aoi_stop()
        audio.spiele("ultimate_4")  # Quick-Ruf kann beim Treffer noch laufen.
    assert treffer.get_volume()==pytest.approx(.55*REN_TREFFER_DUCK,abs=.01)
    audio.stimmen_kontext("spiel",pausiert=True)
    assert audio._ren_ultimate_stimme
    audio.stimmen_kontext("spiel",pausiert=False)
    audio.setze_lautstaerken(.38,.70,False)
    assert treffer.get_volume()==pytest.approx(.70*REN_TREFFER_DUCK,abs=.01)
    sprache.stop()
    audio.update(.01)
    assert not audio._ren_ultimate_stimme
    assert treffer.get_volume()==pytest.approx(.70,abs=.01)
    audio.stimme("ultimate_4",synchron=True)
    audio.stimmen_kontext("aus")
    assert not sprache.get_busy() and not audio._ren_ultimate_stimme
    assert treffer.get_volume()==pytest.approx(.70,abs=.01)
    audio.setze_lautstaerken(.38,.55,False)


def test_ren_abbruch_stumm_andere_helden_kein_duck(audio):
    audio.stimmen_kontext("spiel")
    audio.kino_held_start(4,3.6)
    audio.stimme("ultimate_4",synchron=True)
    audio.setze_lautstaerken(.38,.55,True)
    assert not audio._ren_ultimate_stimme
    assert not pygame.mixer.Channel(ULTIMATE_STIMMKANAL).get_busy()
    assert not pygame.mixer.Channel(KINO_AOI_KANAL).get_busy()
    audio.setze_lautstaerken(.38,.55,False)
    audio.kino_held_start(6,.92)
    audio.stimme("ultimate_6",synchron=True)
    audio.spiele("ultimate_6")
    assert not audio._ren_ultimate_stimme
    assert pygame.mixer.Channel(KINO_AOI_KANAL).get_volume()==pytest.approx(.55*.95,abs=.01)
    assert pygame.mixer.Channel(4).get_volume()==pytest.approx(.55,abs=.01)
    assert pygame.mixer.Channel(ULTIMATE_STIMMKANAL).get_volume()==pytest.approx(.55*1.12,abs=.01)
    audio.stimmen_zuruecksetzen()
    audio.kino_aoi_stop()


def test_ren_stimmen_aus_stellt_kinoton_und_treffer_wieder_her(audio):
    """Stimmenschalter darf weder laufenden Film stoppen noch Dauerdämpfung erzeugen."""
    audio.setze_lautstaerken(.38,.60,False)
    audio.stimmen_kontext("spiel")
    audio.kino_held_start(4,3.6)
    audio.stimme("ultimate_4",synchron=True)
    kino=pygame.mixer.Channel(KINO_AOI_KANAL)
    assert kino.get_busy() and audio._ren_ultimate_stimme
    assert kino.get_volume()==pytest.approx(.60*.95*REN_KINO_DUCK,abs=.01)
    audio.setze_lautstaerken(.38,.60,False,stimmen=False)
    assert kino.get_busy() and not audio._ren_ultimate_stimme
    assert kino.get_volume()==pytest.approx(.60*.95,abs=.01)
    assert not pygame.mixer.Channel(ULTIMATE_STIMMKANAL).get_busy()
    audio.setze_lautstaerken(.38,.60,False)
    audio.update(.01)
    assert not pygame.mixer.Channel(ULTIMATE_STIMMKANAL).get_busy()
    audio.stimmen_zuruecksetzen()
    audio.kino_aoi_stop()


from spiel.ultimateoberflaeche import ultimate_cutin_sprachzeit


def test_ren_v110_gezielt_lauter_mit_bisheriger_spitzenreserve(audio):
    """Die vorhandene Aufnahme bleibt identisch, aber Ren hebt sich noch besser ab."""
    audio.stimmen_kontext("spiel")
    audio.stimmen_zuruecksetzen()
    audio.kino_aoi_stop()
    audio.setze_lautstaerken(.38,.55,False)
    audio.kino_held_start(4,3.6)
    audio.stimme("ultimate_4",synchron=True)
    stimme=pygame.mixer.Channel(ULTIMATE_STIMMKANAL)
    kino=pygame.mixer.Channel(KINO_AOI_KANAL)
    # 10.9 nutzte 1,35 / 0,32 / 0,40; hier tatsächliche SDL-Pegel mit
    # alter Mischung vergleichen, einschließlich der 128 Lautstärkestufen.
    lt=lambda wert: int(wert*128)/128
    plus=20*math.log10(stimme.get_volume()/lt(.55*1.35))
    vorsprung=plus+20*math.log10(lt(.55*.95*.32)/kino.get_volume())
    assert 1.4<=plus<=2.
    assert 2.4<=vorsprung<=3.3
    audio.spiele("ultimate_4")
    treffer=pygame.mixer.Channel(4)
    vorsprung=plus+20*math.log10(lt(.55*.40)/treffer.get_volume())
    assert 2.6<=vorsprung<=3.6
    audio.setze_lautstaerken(.38,1.,False)
    assert stimme.get_volume()<=REN_STIMME_MAX
    assert pegel(stimme.get_sound())[0]/32768*stimme.get_volume()<.92
    audio.stimmen_zuruecksetzen()
    audio.kino_aoi_stop()
    audio.setze_lautstaerken(.38,.55,False)


@pytest.mark.parametrize("dauer",[3.6,.92,0.])
@pytest.mark.parametrize("effekt",[.25,.55,.70,1.])
def test_ren_v110_sprach_und_effektmix_hat_pcm_spitzenreserve(audio,dauer,effekt):
    """Prüft PCM-Summe der tatsächlichen Ren-Medien, nicht die unbekannte Musikphase.

    Kleine Frameverzögerungen beim Start des Rufs werden ebenfalls berücksichtigt.
    """
    rate,_,kanaele=pygame.mixer.get_init()
    def samples(ton):
        return np.frombuffer(ton.get_raw(),dtype=np.int16).reshape(-1,kanaele).astype(float)/32768
    def volume(wert):
        return int(wert*128)/128
    sprache=samples(audio.finale_stimmen[4,"ultimate"])
    treffer=samples(audio.toene["ultimate_4"])
    kino=samples(audio.kino_held_toene[4,dauer]) if dauer else None
    treffer_start=round(dauer*rate)
    soll_start=ultimate_cutin_sprachzeit(4,dauer,audio) if dauer else 0.
    for verzoegerung in (0.,.016,.033,.10):
        start=round((soll_start+verzoegerung)*rate)
        ende=start+len(sprache)
        mischung=np.zeros((max(ende,treffer_start+len(treffer)),kanaele))
        # Jeder konkurrierende Effekt wird nur im tatsächlich überlappten
        # Teil abgesenkt, danach wieder mit seinem normalen Pegel gespielt.
        def effekt_einmischen(daten,position,normal,duck):
            mischung[position:position+len(daten)] += daten*volume(normal)
            anfang=max(position,start)
            ausklang=min(position+len(daten),ende)
            if ausklang>anfang:
                mischung[anfang:ausklang] -= daten[anfang-position:ausklang-position]*(volume(normal)-volume(normal*duck))
        if kino is not None:
            effekt_einmischen(kino,0,effekt*.95,REN_KINO_DUCK)
        effekt_einmischen(treffer,treffer_start,effekt,REN_TREFFER_DUCK)
        mischung[start:ende] += sprache*volume(min(REN_STIMME_MAX,effekt*REN_STIMME_GAIN))
        assert np.max(np.abs(mischung))<1., (dauer,effekt,verzoegerung)


from test_cinematic_aoi_v106 import app, _kampf
from spiel.ultimates import ULTIMATE_MAX_LADUNG


@pytest.mark.parametrize("vor_sprachstart", [True, False])
def test_ren_spielsequenz_pause_und_skip_mit_mischung(app, monkeypatch, vor_sprachstart):
    """Echte Kampfsequenz: genau ein Ruf und korrekt gedämpfter Blitz nach Skip."""
    s = _kampf(app)
    s.ultimate_ladung[4] = ULTIMATE_MAX_LADUNG
    audio=app.audio
    audio.setze_lautstaerken(.38,.55,False)
    audio.stimmen_kontext("spiel")
    audio.stimmen_zuruecksetzen()
    app.speicherung.daten["einstellungen"]["cinematic_ultimate"]="voll"
    gestartet=[]
    original=audio._synchroner_ultimate_ruf
    def protokoll(ton):
        gestartet.append(ton)
        original(ton)
    monkeypatch.setattr(audio,"_synchroner_ultimate_ruf",protokoll)
    assert app._ultimate_aktivieren(4)
    start=ultimate_cutin_sprachzeit(4,app.cutin_dauer,audio)
    app._verarbeite_animationen(start+(.03 if not vor_sprachstart else -.03))
    assert audio._ren_ultimate_stimme is not vor_sprachstart
    kino=pygame.mixer.Channel(KINO_AOI_KANAL)
    sprache=pygame.mixer.Channel(ULTIMATE_STIMMKANAL)
    pegel=.55*.95*(REN_KINO_DUCK if not vor_sprachstart else 1.)
    assert kino.get_volume()==pytest.approx(pegel,abs=.01)
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen=="pause"
    rest=app.cutin_zeit
    app._update()
    assert app.cutin_zeit==rest and audio._stimmen_pausiert and audio._kino_aoi_pausiert
    app._tastendruck(pygame.K_ESCAPE)
    app._update()
    assert app.screen=="spiel" and not audio._stimmen_pausiert and not audio._kino_aoi_pausiert
    app._tastendruck(pygame.K_SPACE)
    assert app.cutin_zeit==0 and app.bildschirmeffekte.aktiv
    assert gestartet==[audio.finale_stimmen[4,"ultimate"]]
    assert sprache.get_busy() and not kino.get_busy()
    assert pygame.mixer.Channel(4).get_volume()==pytest.approx(.55*REN_TREFFER_DUCK,abs=.01)
    sprache.stop()
    audio.update(.01)
    assert not audio._ren_ultimate_stimme
    assert pygame.mixer.Channel(4).get_volume()==pytest.approx(.55,abs=.01)
