"""Regressionen für die interaktiven Kampfdesigns und das Startbild.

Geprüft werden die echten Modellzustände, alte und neue Klickzonen sowie
tatsächlich gezeichnete Werte. Die Konzeptgrafiken dienen nicht als Tests.
"""
import os
import re
from copy import deepcopy
from itertools import combinations

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from spiel.anwendung import Anwendung, TILE
from spiel.spielmodi import zusatzlevel
from spiel.spielzustand import Spielzustand

BILDSCHIRM = (0, 0, 1280, 720)


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Anwendung()
    try:
        # Der echte Startbild-Takt wird separat über die Ereignisschleife getestet.
        a.startbild_zeit = 0.0
        a.name_eingabe = "Daniel"
        a._profil_bestaetigen()
        a.speicherung.einstieg_abschliessen()
        assert a.screen == "menue"
        a.speicherung.daten["freigeschaltet"] = 20
        yield a
    finally:
        pygame.quit()


def _kampf(a, nummer=2, level=None):
    if level is None:
        a._starte_level(nummer)
    else:
        a._starte_konfiguration(level)
    if a.screen == "narrativ":
        a._tastendruck(pygame.K_ESCAPE)
    assert a.screen == "spiel"
    if a.boss_tutorial_sichtbar:
        a._tastendruck(pygame.K_ESCAPE)
    a.tutorial_sichtbar = False
    a.kapitel_intro = False
    # Eintrittseffekt ist ein reiner Präsentationszustand; Tests zur Bedienung
    # beginnen nach seinem Auslaufen. Der Präsentationsablauf wird separat geprüft.
    a.boss_auftritt_zeit = 0.0
    a.boss_sieg_zeit = 0.0
    a.uebergangszeit = 0.0
    a.status_zeit = 0.0
    return a.spiel


def _feldmitte(a, p):
    z, s = p
    return a.brett_x + s*TILE + TILE//2, a.brett_y + z*TILE + TILE//2


def _fensterpunkt(a, punkt):
    """Inverse der produktiven Letterbox-/Skalierungsberechnung."""
    w, h = a.fenster.get_size()
    f = min(w/1280, h/720)
    return (round((w-1280*f)/2 + punkt[0]*f), round((h-720*f)/2 + punkt[1]*f))


def _maus(a, typ, punkt):
    pygame.event.post(pygame.event.Event(typ, button=1, pos=_fensterpunkt(a, punkt)))


def _sichtbare_frame(a):
    a._rendern()
    assert a.zeichenflaeche.get_size() == (1280, 720)


def _modellbild(s):
    return (
        tuple(tuple(None if f is None else (f.typ, f.spezial) for f in r)
              for r in s.feld.figuren),
        deepcopy(s.feld.hindernisse),
        s.punkte, s.zuege, deepcopy(s.gesammelt), s.entfernte_hindernisse,
        s.hueter_lp, s.bindung_lp, s.hueter_angriff_zaehler,
        s.hueter_schild, set(s.hueter_felder), s.ziel_erreicht,
        s.beendet, s.gewonnen,
    )


def _getrennte_flaechen(*rechtecke):
    bild = pygame.Rect(BILDSCHIRM)
    for r in rechtecke:
        assert bild.contains(r) and r.w > 0 and r.h > 0, r
    for a, b in combinations(rechtecke, 2):
        assert not a.colliderect(b), (a, b, a.clip(b))


def _protokoll_text(a, monkeypatch):
    """Behält echtes Rendering bei und prüft die finalen Textbegrenzungen."""
    texte = []
    rects = []
    d = a.darstellung
    orig_text = d.text
    orig_umbruch = d.text_umgebrochen

    def text(flaeche, inhalt, *args, **kwargs):
        rect = orig_text(flaeche, inhalt, *args, **kwargs)
        if flaeche is a.zeichenflaeche:
            texte.append(str(inhalt))
            rects.append((str(inhalt), rect.copy()))
        return rect

    def umbruch(flaeche, inhalt, *args, **kwargs):
        re = orig_umbruch(flaeche, inhalt, *args, **kwargs)
        if flaeche is a.zeichenflaeche:
            texte.append(str(inhalt))
            rects.extend((str(inhalt), r.copy()) for r in re)
        return re

    monkeypatch.setattr(d, "text", text)
    monkeypatch.setattr(d, "text_umgebrochen", umbruch)
    return texte, rects


def _textgrenzen(rects, nummer, sprache):
    frame = pygame.Rect(BILDSCHIRM)
    for text, rect in rects:
        assert frame.contains(rect), (nummer, sprache, text, rect)


def _zahl(texte, wert):
    # Keine versehentlichen Teilstring-Erfolge, etwa "45" in "450".
    return any(re.search(rf"(?<!\d){wert}(?!\d)", t) for t in texte)


@pytest.mark.parametrize("nummer", [2, 4], ids=["normal", "boss"])
def test_kampfflaechen_alle_64_felder_und_hud_disjunkt(app, nummer):
    from spiel.kampfoberflaeche import NORMAL_POWERUP_TASTEN, NORMAL_ABSCHLUSS, NORMAL_PAUSE
    from spiel.bossarena import BOSS_POWERUP_TASTEN, BOSS_PAUSE, BOSS_BRETT

    s = _kampf(app, nummer)
    if nummer == 2:
        assert (app.brett_x, app.brett_y) == (363,108)
        powerups, pause = NORMAL_POWERUP_TASTEN, NORMAL_PAUSE
        assert app.abschluss_rechteck == NORMAL_ABSCHLUSS
    else:
        assert pygame.Rect(app.brett_x, app.brett_y, 8*TILE, 8*TILE) == BOSS_BRETT
        powerups, pause = BOSS_POWERUP_TASTEN, BOSS_PAUSE
    brett = pygame.Rect(app.brett_x, app.brett_y, 8*TILE, 8*TILE)
    _getrennte_flaechen(brett, pause, app.abschluss_rechteck, *powerups)
    # Insbesondere die rechte untere Brettkante der normalen Ansicht: Dort lag
    # früher eine Power-up-Klickfläche. Keine alte Fläche darf Eingaben verschlucken.
    vorher = _modellbild(s)
    for z in range(8):
        for sp in range(8):
            assert not s.feld.hindernisse[z][sp]
            p = (z,sp)
            app._mausklick(_feldmitte(app, p))
            assert app.auswahl == p, (nummer,p,app.auswahl)
            app._mausklick(_feldmitte(app, p))
            assert app.auswahl is None
    assert _modellbild(s) == vorher
    app._mausklick((brett.right, brett.centery))
    assert app.auswahl is None
    app._mausklick(pause.center)
    assert app.screen == "pause"
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen == "spiel"


@pytest.mark.parametrize("nummer", [2, 4], ids=["normal", "boss"])
def test_echter_ereignispfad_klick_und_wischzug(app, nummer):
    for wischen in (False, True):
        s = _kampf(app, nummer)
        vorher = s.zuege
        p, q = s.legale_zuege()[0]
        pygame.event.clear()
        _maus(app, pygame.MOUSEBUTTONDOWN, _feldmitte(app, p))
        if wischen:
            _maus(app, pygame.MOUSEBUTTONUP, _feldmitte(app, q))
        else:
            _maus(app, pygame.MOUSEBUTTONUP, _feldmitte(app, p))
            _maus(app, pygame.MOUSEBUTTONDOWN, _feldmitte(app, q))
            _maus(app, pygame.MOUSEBUTTONUP, _feldmitte(app, q))
        app._ereignisse_verarbeiten()
        assert s.anzahl_zuege == 1
        assert s.zuege == vorher-1
        assert app.auswahl is None
        assert app.animationsschritte
        _sichtbare_frame(app)


@pytest.mark.parametrize("nummer", [2, 4], ids=["normal", "boss"])
def test_werkzeugtasten_verbrauchen_echten_bestand(app, nummer):
    from spiel.kampfoberflaeche import NORMAL_POWERUP_TASTEN
    from spiel.bossarena import BOSS_POWERUP_TASTEN
    r = NORMAL_POWERUP_TASTEN if nummer == 2 else BOSS_POWERUP_TASTEN
    for produkt, rect in zip(("hammer","zeitkristall","sternenwirbel"),r):
        s = _kampf(app, nummer)
        app.speicherung.daten["inventar"][produkt] = 1
        zuege = s.zuege
        app._mausklick(rect.center)
        if produkt == "hammer":
            assert app.hammer_zielauswahl
            assert app.speicherung.daten["inventar"][produkt] == 1
            app._mausklick(_feldmitte(app,(7,7)))
            assert not app.hammer_zielauswahl
        elif produkt == "zeitkristall":
            assert s.zuege > zuege
        else:
            assert app.animationsschritte and app.animationsschritte[0].art == "mischen"
            assert app.hinweis_zug is None
        assert app.speicherung.daten["inventar"][produkt] == 0
        _sichtbare_frame(app)


def test_abschluss_neue_klickzone_bleibt_an_reale_ziele_gebunden(app):
    s = _kampf(app, 2)
    app._mausklick(app.abschluss_rechteck.center)
    assert not s.beendet and app.screen == "spiel"
    s.punkte = s.level.punkteziel
    s._pruefe_abschluss()
    assert s.ziel_erreicht and not s.beendet
    app._mausklick(app.abschluss_rechteck.center)
    assert s.beendet and s.gewonnen
    assert app.screen in ("ergebnis", "narrativ")


@pytest.mark.parametrize("modus", ["endlos","atelier"])
def test_zusatzmodi_haben_keine_verbrauchbaren_powerups(app, modus):
    from spiel.kampfoberflaeche import NORMAL_POWERUP_TASTEN
    s = _kampf(app, level=zusatzlevel(modus))
    a_vorher = deepcopy(app.speicherung.daten)
    vorher = _modellbild(s)
    # Auch Tastatureingaben dürfen kein Power-up auslösen, wenn die Schaltfläche
    # in diesen Modi aus gutem Grund ausgeblendet ist.
    for rect, taste in zip(NORMAL_POWERUP_TASTEN,(pygame.K_1,pygame.K_2,pygame.K_3)):
        app._mausklick(rect.center)
        app._tastendruck(taste)
    assert app.speicherung.daten == a_vorher
    assert _modellbild(s) == vorher
    assert not app.hammer_zielauswahl
    _sichtbare_frame(app)


@pytest.mark.parametrize("sprache", ["en","de"])
def test_alle_20_level_und_zusatzwelten_zeigen_reale_ziele(app, monkeypatch, sprache):
    app.sprache.setze(sprache)
    texte, rects = _protokoll_text(app, monkeypatch)
    # Alle 20 Kampagnenlevel, fünf Endloswelten, vier Festivals und Atelier.
    levels = app.level_liste + [zusatzlevel("endlos",welt=i) for i in range(5)]
    levels += [zusatzlevel("festival",saison=i) for i in range(4)]
    levels += [zusatzlevel("atelier",atelier={"welt":4,"zuege":12,"ziel":6000,
               "kristalle":[[0,0,1],[7,7,2]]})]
    for level in levels:
        s = _kampf(app, level=level)
        s.punkte = level.punkteziel//3 + 17
        app.punkte_von = app.punkte_bis = s.punkte
        app.punkte_animation = 1.0
        if s.hueter_max:
            s.hueter_lp = s.hueter_max//2
            s.bindung_lp = 86
            s.hueter_angriff_zaehler = 1
            s.hueter_schild = True
        texte.clear()
        rects.clear()
        vorher = _modellbild(s)
        a_vorher = deepcopy(app.speicherung.daten)
        _sichtbare_frame(app)
        _textgrenzen(rects,(level.modus,level.nummer),sprache)
        if level.modus != "endlos":
            assert _zahl(texte,s.zuege), (level.nummer,level.modus,sprache,texte)
        assert _zahl(texte,s.punkte)
        for schwelle in level.sterne:
            assert _zahl(texte,schwelle), (level.nummer,level.modus,sprache,schwelle,texte)
        for typ,menge in level.sammelziele.items():
            name=app.uebersetzung(f"figur.{typ}")
            assert any(name in t and str(menge) in t for t in texte), (name,menge,texte)
        if level.hindernisziel:
            assert any(f"0/{level.hindernisziel}" in t.replace(" ","") for t in texte)
        if s.hueter_max:
            assert _zahl(texte,s.hueter_lp)
            assert _zahl(texte,s.bindung_lp)
            assert _zahl(texte,s.hueter_angriffsschaden)
            assert any(app.uebersetzung(f"figur.{s.hueter_typ}") in t for t in texte)
        assert _modellbild(s)==vorher
        assert app.speicherung.daten==a_vorher


@pytest.mark.parametrize("nummer", [2,4], ids=["normal","boss"])
def test_reduzierte_bewegung_haelt_brett_ruhig(app, nummer):
    _kampf(app, nummer)
    app.speicherung.daten["einstellungen"]["reduzierte_bewegung"] = True
    b = pygame.Rect(app.brett_x,app.brett_y,8*TILE,8*TILE)
    app.zeit=1.0
    _sichtbare_frame(app)
    bild=pygame.image.tobytes(app.zeichenflaeche.subsurface(b),"RGB")
    app.zeit=1.5
    _sichtbare_frame(app)
    assert pygame.image.tobytes(app.zeichenflaeche.subsurface(b),"RGB") == bild


def test_original_startbild_zwei_sekunden_und_keine_durchgereichten_eingaben(tmp_path, monkeypatch):
    from spiel.anwendung import PROFIL_OK, STARTBILD_DAUER
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a=Anwendung()
    try:
        assert STARTBILD_DAUER == 2.0
        assert a.startbild_zeit==2.0 and a.startbild_aktiv
        assert a.screen=="profil"
        assert a.darstellung._originalbild("hauptmenue.jpg") is not None
        dateien=[]
        orig=a.darstellung.ausschnitt
        def ausschnitt(flaeche, name, r):
            dateien.append(name)
            return orig(flaeche,name,r)
        monkeypatch.setattr(a.darstellung,"ausschnitt",ausschnitt)
        _sichtbare_frame(a)
        assert "hauptmenue.jpg" in dateien
        startbild=pygame.image.tobytes(a.zeichenflaeche,"RGB")
        a.name_eingabe="Daniel"
        pygame.event.clear()
        pygame.event.post(pygame.event.Event(pygame.TEXTINPUT,text="X"))
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_RETURN,mod=0))
        _maus(a,pygame.MOUSEBUTTONDOWN,PROFIL_OK.center)
        a._ereignisse_verarbeiten()
        assert a.screen=="profil" and a.name_eingabe=="Daniel"
        assert a.startbild_aktiv
        a._startbild_aktualisieren(1.4)
        assert a.startbild_zeit==pytest.approx(.6)
        a._startbild_aktualisieren(.59)
        assert a.startbild_aktiv
        a._startbild_aktualisieren(.01)
        assert a.startbild_zeit==0 and not a.startbild_aktiv
        _sichtbare_frame(a)
        assert pygame.image.tobytes(a.zeichenflaeche,"RGB") != startbild
        pygame.event.post(pygame.event.Event(pygame.TEXTINPUT,text="X"))
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_RETURN,mod=0))
        a._ereignisse_verarbeiten()
        assert a.screen=="menue"
        assert a.speicherung.daten["spielername"]=="DanielX"
        # Beim späteren Profilwechsel soll der Splash nicht erneut erscheinen.
        a._profil_oeffnen()
        assert a.screen=="profil" and not a.startbild_aktiv
    finally:
        pygame.quit()


def test_bossauftakt_sperrt_zuege_nur_waehrend_filmsequenz_und_pause_friert_ein(app):
    from spiel.anwendung import BOSS_AUFTRITT_DAUER
    s=_kampf(app,4)
    app.delta=.05
    app._update()
    assert app.boss_auftritt_zeit==pytest.approx(BOSS_AUFTRITT_DAUER)
    assert app.animation_laeuft
    _sichtbare_frame(app)
    p,q=s.legale_zuege()[0]
    vorher=_modellbild(s)
    app._mausklick(_feldmitte(app,p))
    app._mausklick(_feldmitte(app,q))
    assert _modellbild(s)==vorher and app.auswahl is None
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen=="pause"
    dauer=app.boss_auftritt_zeit
    app._update()
    assert app.boss_auftritt_zeit==dauer
    app._tastendruck(pygame.K_ESCAPE)
    assert app.screen=="spiel"
    for _ in range(25):
        app._update()
    assert app.boss_auftritt_zeit==0 and not app.animation_laeuft
    app._mausklick(_feldmitte(app,p))
    app._mausklick(_feldmitte(app,q))
    assert s.anzahl_zuege==1


def test_bosssiegsequenz_startet_nach_effekten_einmal_und_veraendert_keine_werte(app):
    from spiel.anwendung import BOSS_SIEG_DAUER
    s=_kampf(app,4)
    # Der normale Auftakt läuft vor dem simulierten Endzustand aus.
    app._bosskino_aktualisieren(.05)
    app._bosskino_aktualisieren(1.0)
    assert app.boss_auftritt_zeit==0
    s.hueter_lp=0
    s.punkte=s.level.punkteziel
    s._pruefe_abschluss()
    assert s.ziel_erreicht and not s.beendet
    vorher=_modellbild(s)
    app._wandel_ausstehend=True
    app._bosskino_aktualisieren(.05)
    assert app.boss_sieg_zeit==0
    app._wandel_ausstehend=False
    app._bosskino_aktualisieren(.05)
    assert app.boss_sieg_zeit==pytest.approx(BOSS_SIEG_DAUER)
    assert app.animation_laeuft
    _sichtbare_frame(app)
    app._mausklick(app.abschluss_rechteck.center)
    assert not s.beendet
    assert _modellbild(s)==vorher
    app._bosskino_aktualisieren(BOSS_SIEG_DAUER)
    app._bosskino_aktualisieren(.05)
    assert app.boss_sieg_zeit==0 and not app.animation_laeuft
    assert _modellbild(s)==vorher
    app._mausklick(app.abschluss_rechteck.center)
    assert s.beendet and s.gewonnen


def test_reduzierte_bewegung_ueberspringt_beide_neuen_bossfilme(app):
    s=_kampf(app,4)
    app.speicherung.daten["einstellungen"]["reduzierte_bewegung"]=True
    app._bosskino_aktualisieren(.05)
    assert app.boss_auftritt_zeit==0
    assert not app.animation_laeuft
    s.hueter_lp=0
    vorher=_modellbild(s)
    app._bosskino_aktualisieren(.05)
    assert app.boss_sieg_zeit==0
    assert _modellbild(s)==vorher


@pytest.mark.parametrize("nummer", [2,4], ids=["normal","boss"])
def test_spezialeffekt_ursprung_folgt_dem_tatsaechlichen_brett(app, monkeypatch, nummer):
    from spiel.animationen import Animationsschritt, stand, hindernisse_kopieren
    from spiel.effekte import Bildschirmeffekte
    s=_kampf(app,nummer)
    p,q=(1,1),(6,7)
    ereignis=Animationsschritt("treffer",.34,stand(s.feld),
        hindernisse=hindernisse_kopieren(s.feld),treffer={p,q},
        spezial_aktiv={p:"linie_h",q:"nova"},punkte=40)
    app.bildschirmeffekte.starte(ereignis)
    app.bildschirmeffekte.update(.18)  # Nach dem transparenten ersten Frame.
    assert app.bildschirmeffekte.aktiv
    aufrufe=[]
    ursprung=Bildschirmeffekte._ursprung
    def protokoll(z,sp,brett=(363,108,64)):
        punkt=ursprung(z,sp,brett)
        aufrufe.append(((z,sp),brett,punkt))
        return punkt
    monkeypatch.setattr(app.bildschirmeffekte,"_ursprung",protokoll)
    _sichtbare_frame(app)
    assert aufrufe
    assert {pos for pos,_,_ in aufrufe} >= {p,q}
    for pos,brett,punkt in aufrufe:
        assert brett == (app.brett_x,app.brett_y,TILE)
        assert tuple(2*x for x in punkt) == _feldmitte(app,pos)
