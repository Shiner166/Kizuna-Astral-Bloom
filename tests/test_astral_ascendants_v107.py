"""Filmsteuerung aller sieben Figuren und echter Kampftreffer in 10.7."""
from copy import deepcopy
import pygame
import pytest
from test_cinematic_aoi_v106 import app, _kampf, _aufnahme
from spiel.ultimates import ULTIMATE_MAX_LADUNG, ultimate_felder
from spiel.ultimateoberflaeche import (
    UltimateTraining, ultimate_cutin_dauer, ultimate_cutin_sprachzeit,
    KINOSKIP_TASTE, ULTIMATE_CUTIN_DAUER,
)
from spiel.aoikinematik import AOI_KINO_VOLL, AOI_KINO_KURZ
from spiel.audio import KINO_HELD_DATEIEN, KINO_AOI_KANAL, Audio


@pytest.mark.parametrize("modus,dauer", [("voll",AOI_KINO_VOLL),("kurz",AOI_KINO_KURZ)])
def test_sechs_kinos_treffer_ton_pausen_und_skip(app, monkeypatch, modus, dauer):
    stimmen,klaenge = _aufnahme(app,monkeypatch)
    ton=[]
    monkeypatch.setattr(app.audio,"kino_held_start",lambda typ,dauer:ton.append(("start",typ,dauer)))
    monkeypatch.setattr(app.audio,"kino_aoi_stop",lambda:ton.append(("stop",)))
    monkeypatch.setattr(app.audio,"kino_aoi_sync",lambda pausiert=False:ton.append(("pause",pausiert)))
    for typ in range(1,7):
        s=_kampf(app)
        app.speicherung.daten["einstellungen"].update(cinematic_ultimate=modus,aoi_kino_stil="2_5d")
        s.ultimate_ladung[typ] = ULTIMATE_MAX_LADUNG
        erwartete = ultimate_felder(s.feld,typ)
        zuege=s.zuege; vorher=s.ultimate_rest
        stimmen.clear();klaenge.clear();ton.clear()
        assert app._ultimate_aktivieren(typ)
        assert app.cutin_zeit==dauer and app.cutin_ultimate_typ==typ
        assert ton[-1]==("start",typ,dauer)
        assert not app.bildschirmeffekte.aktiv and not stimmen
        # Erste Phase ist ein eingefrorener Schnappschuss.
        assert app.animationszeit==0
        app._verarbeite_animationen(dauer*.12)
        app._rendern()
        rest=app.cutin_zeit
        app._tastendruck(pygame.K_ESCAPE)
        assert app.screen=="pause"
        assert app._kino_delta(.5) is None
        app._update()
        assert app.cutin_zeit==rest and ("pause",True) in ton
        app._tastendruck(pygame.K_ESCAPE)
        assert app.screen=="spiel"
        # Echter Zeitmodus auch bei >50ms Renderzeit.
        rest=app.cutin_zeit;app.delta=.05
        app._update(app._kino_delta(.15))
        assert app.cutin_zeit==pytest.approx(rest-.15)
        assert ("pause",False) in ton
        assert not app.bildschirmeffekte.aktiv
        rest=app.cutin_zeit
        dt=max(0.,ultimate_cutin_sprachzeit(typ,dauer,app.audio)+.015-(dauer-rest))
        app._verarbeite_animationen(dt)
        assert stimmen==[f"ultimate_{typ}"] and not klaenge
        app._rendern()
        if typ%2:
            app._tastendruck(pygame.K_SPACE)
        else:
            app._mausklick(KINOSKIP_TASTE.center)
        assert app.cutin_zeit==0 and app.bildschirmeffekte.aktiv
        assert set(app.bildschirmeffekte.ereignis.ultimate_felder)==erwartete
        assert stimmen==klaenge==[f"ultimate_{typ}"]
        assert ton[-1]==("stop",)
        assert s.ultimate_verbraucht=={typ} and s.ultimate_rest==vorher-1 and s.zuege==zuege
        app._rendern()


def test_räumliches_labor_fuer_alle_helden_ohne_profilveraenderung(app,monkeypatch):
    app._ultimate_training_oeffnen()
    u=app.ultimate_training
    vorher=deepcopy(app.speicherung.daten)
    stimmen,klaenge=_aufnahme(app,monkeypatch)
    assert not hasattr(u,"KINO_TASTEN") and not hasattr(u,"kino_stil_waehlen")
    for typ in range(1,7):
        u.neu(typ)
        felder=ultimate_felder(u.modell.feld,typ)
        u.starten()
        assert u.cutin_dauer==AOI_KINO_VOLL
        u.update(2.1);u.zeichnen()
        u.klick(KINOSKIP_TASTE.center)
        assert set(u.schritt.ultimate_felder)==felder
        punkte=u.modell.punkte
        u.update(3.)
        u.taste(pygame.K_v)  # Kein Wechsel mehr über die alte Tastenkombination.
        assert u.fertig and u.typ==typ
        u.starten()  # "Neu versuchen" setzt die deterministische Übung zurück.
        assert not u.fertig
        u.starten()
        assert u.cutin_dauer==AOI_KINO_VOLL
        u.update(2.1);u.zeichnen()
        u.klick(KINOSKIP_TASTE.center)
        assert u.modell.punkte==punkte and set(u.schritt.ultimate_felder)==felder
        u.update(3.)
        assert stimmen.count(f"ultimate_{typ}")==klaenge.count(f"ultimate_{typ}")==2
    assert app.speicherung.daten==vorher

@pytest.mark.parametrize("modus,reduziert", [("sofort",False),("voll",True)])
def test_alle_helden_ohne_cinematic_im_sofort_oder_barrierefreien_modus(app,monkeypatch,modus,reduziert):
    app.speicherung.daten["einstellungen"].update(cinematic_ultimate=modus,reduzierte_bewegung=reduziert)
    u=UltimateTraining(app)
    stimmen,klaenge=_aufnahme(app,monkeypatch)
    ton=[]
    monkeypatch.setattr(app.audio,"kino_held_start",lambda *x:ton.append(x))
    monkeypatch.setattr(app.audio,"kino_aoi_start",lambda *x:ton.append(x))
    for typ in range(7):
        assert ultimate_cutin_dauer(app,typ)==0.
        u.neu(typ);u.starten()
        assert u.fertig and not u.cutin_zeit
        assert u.schritt.ultimate_typ==typ
        assert stimmen[-1]==klaenge[-1]==f"ultimate_{typ}"
    assert not ton


def test_neue_klaenge_alle_decodierbar_zeiten_und_ein_kanal(app):
    audio=app.audio
    assert audio.aktiv and set(audio.kino_held_toene)==set(KINO_HELD_DATEIEN)
    kanal=pygame.mixer.Channel(KINO_AOI_KANAL)
    hashes=set()
    import hashlib
    for (typ,dauer),ton in audio.kino_held_toene.items():
        assert abs(ton.get_length()-dauer)<.04
        hashes.add(hashlib.sha256(ton.get_raw()).digest())
        audio.kino_held_start(typ,dauer)
        assert kanal.get_busy() and kanal.get_sound() is ton
        audio.kino_aoi_sync(True)
        assert audio._kino_aoi_pausiert
        audio.kino_aoi_sync(False)
        assert not audio._kino_aoi_pausiert
        audio.kino_aoi_stop()
        assert not kanal.get_busy()
    assert len(hashes)==12
    audio.kino_held_start(4,AOI_KINO_VOLL)
    audio.spiele("ultimate_4")
    assert kanal.get_busy() and pygame.mixer.Channel(4).get_busy()
    audio.setze_lautstaerken(.4,.6,True)
    assert not kanal.get_busy()


def test_fehlt_ein_kinoton_ist_der_angriff_nicht_blockiert(app):
    app.audio.kino_held_toene.pop((4,AOI_KINO_VOLL),None)
    u=UltimateTraining(app)
    u.neu(4);u.starten()
    assert u.cutin_zeit==AOI_KINO_VOLL
    assert not pygame.mixer.Channel(KINO_AOI_KANAL).get_busy()
    u.update(4.)
    assert u.fertig and u.schritt.ultimate_typ==4


def test_ren_einstieg_realzeit_skip_und_abbruch(app):
    from spiel.einstiegsoberflaeche import EinstiegsOberflaeche, LEKTIONEN
    e=EinstiegsOberflaeche(app)
    app.einstieg=e
    e.stufe=len(LEKTIONEN)
    e._uebung_starten()
    e.taste(pygame.K_F5)
    u=e.ultimate
    assert u.cutin_zeit==AOI_KINO_VOLL
    app.delta=.05
    app._update(app._kino_delta(.17))
    assert u.cutin_zeit==pytest.approx(AOI_KINO_VOLL-.17)
    assert not e.uebung_fertig
    e.klick(KINOSKIP_TASTE.center)
    assert u.fertig and u.cutin_zeit==0.
    u.update(3.)
    assert e.uebung_fertig
    e._verlassen()
    assert app.screen=="menue" and app.einstieg is None
    assert not pygame.mixer.Channel(KINO_AOI_KANAL).get_busy()
