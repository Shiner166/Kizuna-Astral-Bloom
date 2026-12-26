"""Regressionen für Stadt, Talentbaum, Bossflüche und Tutorial."""
import pygame
import json
from spiel.ausbau import *
from spiel.speicherung import Speicherung,standard_spielstand
from spiel.spielzustand import Spielzustand
from spiel.level import lade_kampagne
from spiel.ressourcen import pfad_zu_ressource

def test_stadt_progression(tmp_path,monkeypatch):
    monkeypatch.setenv('LOCALAPPDATA',str(tmp_path))
    s=Speicherung()
    assert s.daten['stadt']==standard_stadt()
    assert not s.baue_gebaeude('rathaus')
    s.level_abgeschlossen(1,500,3,{0:240},1)
    assert s.daten['stadt']['ressourcen']==ressourcen_belohnung(1,3)
    assert not s.baue_gebaeude('schmiede')
    assert s.baue_gebaeude('rathaus')
    assert kampagnenboni(s.daten)['ressourcen']==10
    s.level_abgeschlossen(2,500,3)
    assert s.baue_gebaeude('heiligtum')
    assert kampagnenboni(s.daten)['lp']==8
    assert not s.baue_gebaeude('heiligtum')
    assert Speicherung().daten['stadt']==s.daten['stadt']

def test_legacy_migration(tmp_path,monkeypatch):
    monkeypatch.setenv('LOCALAPPDATA',str(tmp_path));s=Speicherung()
    alt=standard_spielstand()
    for k in ('stadt','talente','boss_tutorial_gesehen'):alt.pop(k)
    alt.update(abgeschlossen=[1,2],sterne={'1':3,'2':2},muenzen=77,freigeschaltet=3)
    s.pfad.parent.mkdir(parents=True,exist_ok=True);s.pfad.write_text(json.dumps(alt))
    neu=Speicherung(); assert neu.daten['muenzen']==77
    assert neu.daten['stadt']['ressourcen']['holz']==120
    assert neu.baue_gebaeude('rathaus')
    assert Speicherung().daten['stadt']==neu.daten['stadt']

def test_talente(tmp_path,monkeypatch):
    monkeypatch.setenv('LOCALAPPDATA',str(tmp_path));s=Speicherung()
    s.level_abgeschlossen(1,500,3,{2:320})
    assert talentpunkte(s.daten,2)==4
    assert not s.lerne_talent(2,'sigill')
    for k in ('bindung','sigill','meister','bindung'):assert s.lerne_talent(2,k)
    assert not s.lerne_talent(2,'meister')
    s.avatar_waehlen(2)
    assert kampagnenboni(s.daten)['match']==7
    assert Speicherung().daten['talente']==s.daten['talente']

def test_alle_boss_flueche():
    levels=lade_kampagne(pfad_zu_ressource('daten','level','level.json'))
    for i in (3,7,11,15,19):
        s=Spielzustand(levels[i],i)
        s.hueter_angriff_zaehler=1;s._boss_gegenschlag(False)
        assert s.hueter_felder and s.legale_zuege()
        pos=next(iter(s.hueter_felder));z,x=pos
        ziel=(z,x+1 if x<7 else x-1)
        zuege=s.zuege;lp=s.bindung_lp
        assert not s.zug(pos,ziel)
        assert s.zuege==zuege and s.bindung_lp==lp
        assert s.zug(*s.legale_zuege()[0])
        assert not s.hueter_felder

def test_v8_oberflaechen(tmp_path,monkeypatch):
    from spiel.anwendung import Anwendung
    from spiel.weltoberflaeche import MENUE_TASTEN,INTRO_OK
    from spiel.ausbauoberflaeche import BT_NEXT,BT_WAHL,TALENT_TASTE
    monkeypatch.setenv('LOCALAPPDATA',str(tmp_path));a=Anwendung()
    try:
        a.name_eingabe='Daniel';a._profil_bestaetigen()
        for sprache in ('en','de'):
            a._sprache_wechseln(sprache);a.screen='menue';a._mausklick(MENUE_TASTEN[9].center)
            assert a.screen=='stadt';a._rendern()
            a._tastendruck(pygame.K_ESCAPE);a._menue_aktion(2)
            a._mausklick(TALENT_TASTE.center);assert a.screen=='talente';a._rendern()
        a.speicherung.daten['freigeschaltet']=4;a._starte_level(4)
        if a.screen == "narrativ":
            a._tastendruck(pygame.K_ESCAPE)
        assert a.screen == "spiel"
        if a.kapitel_intro:
            a._mausklick(INTRO_OK.center)
        assert a.boss_tutorial_sichtbar;a._rendern();a._mausklick(BT_NEXT.center);a._rendern()
        a._mausklick(BT_WAHL[1].center);a._mausklick(BT_NEXT.center)
        assert a.boss_tutorial_seite==1
        a._mausklick(BT_WAHL[0].center);a._mausklick(BT_NEXT.center)
        assert a.boss_tutorial_seite==2;a._rendern();a._mausklick(BT_NEXT.center)
        assert not a.boss_tutorial_sichtbar and Speicherung().daten['boss_tutorial_gesehen']
        a.spiel.hueter_lp=a.spiel.hueter_max//2;a.wandel_zeit=.7;a._rendern()
        a.wandel_zeit=0;a.cutin_zeit=.6;a.cutin_art='linie_h';a._rendern()
        for i in range(7):
            assert a.darstellung._originalbild(f'aktion_{i}.jpg')
            assert a.darstellung._originalbild(f'blinzeln_{i}.jpg')
        for i in range(6):assert a.darstellung._originalbild(f'gebaeude_{i}.png')
        for i in range(5):assert a.darstellung._originalbild(f'boss_wandel_{i}.jpg')
    finally:pygame.quit()
