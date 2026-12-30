"""Expeditionszentrale und Fundalbum von Astral Haven (1280 × 720)."""

import pygame

from spiel.darstellung import CYAN, GOLD, WEISS, FARBEN_FIGUREN
from spiel.heldenoberflaeche import _fit, _rahmen, _hintergrundschatten, _funkeln
from spiel.expeditionen import (ROUTEN, ROUTEN_NACH_ID, ANDENKEN, AFFINITAETEN,
    MAX_EXPEDITIONEN, HELDEN_AB_LEVEL, held_freigeschaltet, aktive_expeditionen,
    andenken_fortschritt, expedition_andenken,
    expedition_belohnung, expedition_bereit, expedition_finden, expedition_status)

EXP_HELDEN = tuple(pygame.Rect(30+i*175, 111, 165, 121) for i in range(7))
EXP_ROUTEN = tuple(pygame.Rect(30+i*151, 265, 143, 143) for i in range(5))
EXP_SLOTS = (pygame.Rect(30, 442, 368, 165), pygame.Rect(410, 442, 368, 165))
EXP_ABHOLEN = tuple(pygame.Rect(r.x+10, r.bottom-47, 208, 37) for r in EXP_SLOTS)
EXP_ABBRECHEN = tuple(pygame.Rect(r.x+226, r.bottom-47, 132, 37) for r in EXP_SLOTS)
EXP_DETAIL = pygame.Rect(794, 265, 455, 342)
EXP_START = pygame.Rect(812, 552, 419, 43)
EXP_ALBUM = pygame.Rect(842, 30, 247, 43)
EXP_SPRACHE = pygame.Rect(1110, 30, 124, 42)
EXP_ZURUECK = pygame.Rect(1080, 635, 155, 48)
EXP_DIALOG_OK = pygame.Rect(654, 548, 298, 49)
EXP_DIALOG_NEIN = pygame.Rect(325, 548, 298, 49)
EXP_ALBUM_BILD = pygame.Rect(40, 260, 506, 343)
EXP_ALBUM_DETAIL = pygame.Rect(560, 260, 680, 343)
# Der einmalige Einführungsdialog fängt alle Eingaben ab. Die Planung darunter
# bleibt unangetastet, bis die Erklärung gelesen und bestätigt wurde.
EXP_TUTORIAL_BEREICH = pygame.Rect(82,91,1116,552)
EXP_TUTORIAL_KARTEN = tuple(pygame.Rect(104+i*365,190,342,350) for i in range(3))
EXP_TUTORIAL_OK = pygame.Rect(826,574,345,48)
EXP_TUTORIAL_ZURUECK = pygame.Rect(109,574,250,48)
GRUEN = (120, 238, 181)
GRAU = (151, 188, 205)
ROUTEN_FARBEN = ((255, 164, 208), (142, 240, 178), (92, 228, 255), (255, 213, 147), (198, 155, 255))
RESSOURCEN_FARBEN = ((219, 164, 99), (100, 222, 255), (212, 151, 255))
RESSOURCEN_NAMEN = (("Holz", "Timber"), ("Kristall", "Crystal"), ("Essenz", "Essence"))


def _sp(a, de, en):
    return de if a.sprache.sprache == "de" else en


def _lokal(a, text):
    return _sp(a, *text)


def expedition_oeffnen(a, rueckkehr="menue"):
    a.expedition_rueckkehr = rueckkehr
    a.expedition_held = max(0, min(6, a.speicherung.daten["avatar"]))
    a.expedition_route = 0
    a.expedition_album = False
    a.expedition_dialog = None
    a.expedition_fund = None
    a.expedition_hinweis = None
    a.expedition_tutorial = not a.speicherung.daten.get("expedition_tutorial_gesehen",False)
    a.expedition_tutorial_fehler = False
    a.screen = "expeditionen"


def _auswahl(a, held):
    a.expedition_held = held
    a.expedition_hinweis = None
    aktiv = expedition_finden(a.speicherung.daten, held)
    if aktiv is not None:
        a.expedition_route = next(i for i, r in enumerate(ROUTEN) if r.id == aktiv["route"])


def _album(a):
    a.expedition_album = not a.expedition_album
    a.expedition_hinweis = None


def _fehler(a):
    a.expedition_hinweis = ("Speichern fehlgeschlagen. Der Auftrag bleibt unverändert.",
                            "Save failed. The expedition remains unchanged.")


def _start(a):
    route = ROUTEN[a.expedition_route].id
    try:
        if a.speicherung.expedition_starten(a.expedition_held, route):
            a.expedition_hinweis = ("Aufgebrochen! Gewonnene Level bringen die Expedition voran.",
                                    "Journey started! Level victories advance the expedition.")
    except OSError:
        _fehler(a)


def _abholen(a, held):
    try:
        fund = a.speicherung.expedition_abholen(held)
        if fund is not None:
            a.expedition_fund = fund
            a.expedition_dialog = ("fund", held)
            a.expedition_hinweis = None
    except OSError:
        _fehler(a)


def _abbrechen(a, held):
    if expedition_finden(a.speicherung.daten, held) is not None:
        a.expedition_dialog = ("abbruch", held)


def _dialog_bestaetigen(a):
    art, held = a.expedition_dialog
    a.expedition_dialog = None
    if art == "abbruch":
        try:
            if a.speicherung.expedition_abbrechen(held):
                a.expedition_hinweis = ("Expedition ohne Belohnung beendet.", "Expedition cancelled without rewards.")
        except OSError:
            _fehler(a)
    a.expedition_fund = None


def _tutorial_bestaetigen(a):
    """Erst eine bestätigte Erklärung dauerhaft merken; Fehler erlauben Wiederholung."""
    try:
        a.speicherung.expedition_tutorial_abschliessen()
    except OSError:
        a.expedition_tutorial_fehler = True
        return
    a.expedition_tutorial = False
    a.expedition_tutorial_fehler = False


def expedition_taste(a, taste):
    if getattr(a,"expedition_tutorial",False):
        if taste in (pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_SPACE):
            _tutorial_bestaetigen(a)
        elif taste==pygame.K_ESCAPE:
            a.screen=a.expedition_rueckkehr
        elif taste==pygame.K_TAB:
            a._sprache_wechseln(_sp(a,"en","de"))
        return
    if a.expedition_dialog:
        if taste in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            _dialog_bestaetigen(a)
        elif taste == pygame.K_ESCAPE:
            a.expedition_dialog = None
            a.expedition_fund = None
        elif taste == pygame.K_TAB:
            a._sprache_wechseln(_sp(a, "en", "de"))
        return
    if taste == pygame.K_ESCAPE:
        if a.expedition_album:
            _album(a)
        else:
            a.screen = a.expedition_rueckkehr
    elif taste == pygame.K_TAB:
        a._sprache_wechseln(_sp(a, "en", "de"))
    elif taste in (pygame.K_LEFT, pygame.K_RIGHT):
        _auswahl(a, (a.expedition_held+(-1 if taste == pygame.K_LEFT else 1))%7)
    elif pygame.K_1 <= taste <= pygame.K_7:
        _auswahl(a, taste-pygame.K_1)
    elif taste == pygame.K_a:
        _album(a)
    elif not a.expedition_album:
        if taste in (pygame.K_UP, pygame.K_DOWN):
            a.expedition_route = (a.expedition_route+(-1 if taste == pygame.K_UP else 1))%5
            a.expedition_hinweis = None
        elif taste == pygame.K_c:
            _abbrechen(a, a.expedition_held)
        elif taste in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            if expedition_bereit(a.speicherung.daten, a.expedition_held):
                _abholen(a, a.expedition_held)
            else:
                _start(a)


def expedition_klick(a, maus):
    if getattr(a,"expedition_tutorial",False):
        if EXP_TUTORIAL_OK.collidepoint(maus):
            _tutorial_bestaetigen(a)
        elif EXP_TUTORIAL_ZURUECK.collidepoint(maus):
            a.screen=a.expedition_rueckkehr
        elif EXP_SPRACHE.collidepoint(maus):
            a._sprache_wechseln(_sp(a,"en","de"))
        return
    if a.expedition_dialog:
        if EXP_DIALOG_OK.collidepoint(maus):
            _dialog_bestaetigen(a)
        elif a.expedition_dialog[0] == "abbruch" and EXP_DIALOG_NEIN.collidepoint(maus):
            a.expedition_dialog = None
            a.expedition_fund = None
        return
    if EXP_ZURUECK.collidepoint(maus):
        expedition_taste(a, pygame.K_ESCAPE)
        return
    if EXP_SPRACHE.collidepoint(maus):
        expedition_taste(a, pygame.K_TAB)
        return
    if EXP_ALBUM.collidepoint(maus):
        _album(a)
        return
    for held, rect in enumerate(EXP_HELDEN):
        if rect.collidepoint(maus):
            _auswahl(a, held)
            return
    if a.expedition_album:
        return
    for index, rect in enumerate(EXP_ROUTEN):
        if rect.collidepoint(maus):
            a.expedition_route = index
            a.expedition_hinweis = None
            return
    for index, e in enumerate(aktive_expeditionen(a.speicherung.daten)):
        if EXP_ABHOLEN[index].collidepoint(maus):
            _abholen(a, e["held"])
            return
        if EXP_ABBRECHEN[index].collidepoint(maus):
            _abbrechen(a, e["held"])
            return
        if EXP_SLOTS[index].collidepoint(maus):
            _auswahl(a, e["held"])
            return
    if EXP_START.collidepoint(maus):
        _start(a)


def _schloss(b, x, y, farbe=GRAU):
    pygame.draw.arc(b,farbe,(x-6,y-11,12,16),0,3.1416,2)
    pygame.draw.rect(b,farbe,(x-8,y-3,16,12),2,border_radius=3)
    pygame.draw.circle(b,farbe,(x,y+2),2)


def _material(b, typ, x, y):
    c=RESSOURCEN_FARBEN[typ]
    if typ == 0:
        for dx,dy in ((-6,3),(2,-5)):
            pygame.draw.rect(b,c,(x+dx-7,y+dy-5,21,10),border_radius=4)
            pygame.draw.circle(b,(114,73,43),(x+dx+9,y+dy),4,2)
    elif typ == 1:
        pygame.draw.polygon(b,c,((x,y-13),(x+10,y-2),(x,y+13),(x-10,y-2)))
        pygame.draw.line(b,WEISS,(x,y-10),(x,y+10),1)
    else:
        pygame.draw.circle(b,(101,68,153),(x,y),13)
        pygame.draw.circle(b,c,(x,y),10)
        _funkeln(b,(x,y),7,WEISS)


def _materialien(a, rect, werte):
    b,d=a.zeichenflaeche,a.darstellung
    breite=rect.w//3
    for i,(name,wert) in enumerate(werte.items()):
        r=pygame.Rect(rect.x+i*breite,rect.y,breite-4,rect.h)
        _rahmen(b,r,RESSOURCEN_FARBEN[i])
        _material(b,i,r.x+18,r.centery)
        _fit(d,b,_lokal(a,RESSOURCEN_NAMEN[i]),(r.x+34,r.y+4),r.w-39,13,WEISS)
        d.text(b,f"+{wert}",(r.x+34,r.y+20),19,RESSOURCEN_FARBEN[i])


def _heldenkarten(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    daten=a.speicherung.daten
    erhalten=set(daten["expeditionen"]["andenken"])
    for i,r in enumerate(EXP_HELDEN):
        e=expedition_finden(daten,i)
        aktiv=i==a.expedition_held or a._hover(r)
        farbe=FARBEN_FIGUREN[i]
        _rahmen(b,r,GOLD if aktiv else farbe,aktiv)
        p=pygame.Rect(r.x+10,r.y+10,58,58)
        d.portraet(b,p,i,a.zeit,reduziert=a.reduziert)
        _fit(d,b,t(f"figur.{i}"),(r.x+76,r.y+16),r.w-84,20,WEISS)
        if a.expedition_album:
            frei=ANDENKEN[i].id in erhalten
            label=_sp(a,"Gefunden","Found") if frei else _sp(a,"Unentdeckt","Undiscovered")
            if frei:d.stern(b,(r.right-22,r.y+51),10,True)
            else:_schloss(b,r.right-22,r.y+51)
            _fit(d,b,label,(r.x+9,r.y+82),r.w-18,15,GRUEN if frei else GRAU)
            _fit(d,b,_lokal(a,ANDENKEN[i].titel),(r.x+9,r.y+100),r.w-18,13,WEISS)
        else:
            bereit=e is not None and expedition_bereit(daten,i)
            frei=held_freigeschaltet(daten,i)
            if e:
                label=_sp(a,"Abholbereit","Ready") if bereit else _sp(a,"Unterwegs","Away")
                statusfarbe=GRUEN if bereit else GOLD
            elif frei:
                label=_sp(a,"Verfügbar","Available");statusfarbe=GRUEN
            else:
                label=_sp(a,f"Ab Level {HELDEN_AB_LEVEL[i]}",f"Level {HELDEN_AB_LEVEL[i]}");statusfarbe=GRAU
                _schloss(b,p.right-5,p.bottom-5,WEISS)
            _fit(d,b,label,(r.x+76,r.y+43),r.w-83,13,statusfarbe)
            route=ROUTEN_NACH_ID[AFFINITAETEN[i]]
            d.text(b,_sp(a,"Affinität","Affinity"),(r.x+9,r.y+77),12,GRAU)
            _fit(d,b,_lokal(a,route.titel),(r.x+9,r.y+96),r.w-18,15,farbe)


def _routen(a):
    d,b=a.darstellung,a.zeichenflaeche
    daten=a.speicherung.daten
    for i,(r,route) in enumerate(zip(EXP_ROUTEN,ROUTEN)):
        frei=daten["freigeschaltet"]>=route.ab_level
        farbe=ROUTEN_FARBEN[i]
        aktiv=i==a.expedition_route or a._hover(r)
        _rahmen(b,r,GOLD if aktiv else farbe,aktiv,not frei)
        art=pygame.Rect(r.x+8,r.y+8,r.w-16,59)
        d.ausschnitt(b,route.bild,art)
        if not frei:
            s=pygame.Surface(art.size,pygame.SRCALPHA);s.fill((2,12,30,129));b.blit(s,art)
            _schloss(b,art.centerx,art.centery,WEISS)
        elif not a.reduziert:
            x=art.x+8+int((a.zeit*17+i*31)%(art.w-16));y=art.y+13+i*5
            _funkeln(b,(x,y),5,farbe)
        _fit(d,b,_lokal(a,route.titel),(r.centerx,r.y+81),r.w-10,15,WEISS,True)
        if frei:
            _fit(d,b,_sp(a,f"{route.siege} Siege",f"{route.siege} wins"),(r.centerx,r.y+104),r.w-8,14,GRAU,True)
            if AFFINITAETEN[a.expedition_held]==route.id:
                _fit(d,b,_sp(a,"+25 % Affinität","+25% affinity"),(r.centerx,r.y+128),r.w-8,13,GOLD,True)
        else:
            _fit(d,b,_sp(a,f"Ab Level {route.ab_level}",f"From level {route.ab_level}"),(r.centerx,r.y+110),r.w-8,13,GRAU,True)


def _auftraege(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    daten=a.speicherung.daten
    aktiv=aktive_expeditionen(daten)
    for i,r in enumerate(EXP_SLOTS):
        if i>=len(aktiv):
            _rahmen(b,r,(78,128,154))
            _funkeln(b,r.center,16,(77,132,162))
            _fit(d,b,_sp(a,"Freier Expeditionsplatz","Available expedition slot"),(r.centerx,r.y+32),r.w-16,18,GRAU,True)
            _fit(d,b,_sp(a,"Wähle Held und Route.","Choose a hero and route."),(r.centerx,r.y+120),r.w-16,15,GRAU,True)
            continue
        e=aktiv[i];held=e["held"];route=ROUTEN_NACH_ID[e["route"]]
        bereit=expedition_bereit(daten,held);farbe=GRUEN if bereit else FARBEN_FIGUREN[held]
        _rahmen(b,r,farbe,held==a.expedition_held)
        d.portraet(b,pygame.Rect(r.x+12,r.y+12,63,63),held,a.zeit,reduziert=a.reduziert)
        _fit(d,b,t(f"figur.{held}")+" · "+_lokal(a,route.titel),(r.x+87,r.y+12),r.w-100,18,WEISS)
        status=_sp(a,"Abholbereit!","Ready to claim!") if bereit else _sp(a,"Auf Expedition","On expedition")
        d.text(b,status,(r.x+87,r.y+38),15,farbe)
        d.fortschrittsbalken(b,pygame.Rect(r.x+12,r.y+87,r.w-24,9),e["siege"]/route.siege,farbe)
        _fit(d,b,_sp(a,f"{e['siege']}/{route.siege} Siege",f"{e['siege']}/{route.siege} wins"),(r.centerx,r.y+108),r.w-14,13,farbe,True)
        d.taste(b,EXP_ABHOLEN[i],_sp(a,"Fund abholen","Claim rewards"),a._hover(EXP_ABHOLEN[i]) and bereit,not bereit,groesse=15)
        d.taste(b,EXP_ABBRECHEN[i],_sp(a,"Abbrechen","Cancel"),a._hover(EXP_ABBRECHEN[i]),groesse=15)


def _detail(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    daten=a.speicherung.daten;held=a.expedition_held;route=ROUTEN[a.expedition_route]
    farbe=ROUTEN_FARBEN[a.expedition_route];r=EXP_DETAIL
    _rahmen(b,r,farbe,True)
    art=pygame.Rect(r.x+12,r.y+12,r.w-24,93)
    d.ausschnitt(b,route.bild,art)
    scheibe=pygame.Surface((art.w,35),pygame.SRCALPHA);scheibe.fill((4,16,36,209));b.blit(scheibe,(art.x,art.bottom-35))
    _fit(d,b,_lokal(a,route.ort),(art.centerx,art.bottom-18),art.w-10,23,WEISS,True)
    _fit(d,b,t(f"figur.{held}")+" · "+_lokal(a,route.titel),(r.x+18,r.y+117),r.w-35,19,farbe)
    aff=AFFINITAETEN[held]==route.id
    _fit(d,b,_sp(a,f"{route.siege} Siege · "+("Affinitätsbonus +25 %" if aff else "Standardroute"),
        f"{route.siege} wins · "+("Affinity bonus +25%" if aff else "Standard route")),(r.x+18,r.y+147),r.w-36,15,GOLD if aff else WEISS)
    _materialien(a,pygame.Rect(r.x+17,r.y+174,r.w-31,49),expedition_belohnung(held,route.id))
    neu=expedition_andenken(daten,held,route.id)
    if neu:
        _funkeln(b,(r.x+26,r.y+245),9,GOLD)
        _fit(d,b,_sp(a,"Andenken: ","Memento: ")+_lokal(a,neu.titel),(r.x+43,r.y+232),r.w-57,16,GOLD)
    else:
        _fit(d,b,_sp(a,"Andenken bereits gesammelt" if aff else "Materialien und Routenbericht",
           "Memento already collected" if aff else "Materials and journey report"),(r.x+18,r.y+232),r.w-35,15,GRAU)
    status=expedition_status(daten,held,route.id)
    etiketten={"starten":("Expedition starten","Dispatch hero"),"beschaeftigt":("Held bereits unterwegs","Hero already dispatched"),
               "voll":("Beide Plätze belegt","Both slots occupied"),"gesperrt":("Route gesperrt","Route locked"),
               "held_gesperrt":("Held noch gesperrt","Hero not recruited"),"ungueltig":("Nicht verfügbar","Unavailable")}
    if status in ("gesperrt", "held_gesperrt"):
        ab_level=HELDEN_AB_LEVEL[held] if status=="held_gesperrt" else route.ab_level
        _fit(d,b,_sp(a,f"Erreiche Level {ab_level} zum Freischalten.",f"Unlock at level {ab_level}."),(r.x+18,r.y+260),r.w-35,15,GRAU)
    else:
        _fit(d,b,_sp(a,"Keine Kosten · Helden bleiben im Kampf spielbar","No cost · heroes remain playable in battle"),(r.x+18,r.y+260),r.w-35,14,GRAU)
    d.taste(b,EXP_START,_lokal(a,etiketten[status]),status=="starten" and a._hover(EXP_START),status!="starten",groesse=19)


def _album_zeichnen(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    daten=a.speicherung.daten;held=a.expedition_held;memento=ANDENKEN[held]
    frei=memento.id in daten["expeditionen"]["andenken"]
    c=FARBEN_FIGUREN[held];_rahmen(b,EXP_ALBUM_BILD,c,True)
    art=EXP_ALBUM_BILD.inflate(-14,-14)
    # Ein quadratisches Fundstück vollständig zeigen, ohne Kompass/Linse
    # abzuschneiden. Die zugehörige Landschaft bleibt als Passepartout.
    route=ROUTEN_NACH_ID[memento.route]
    d.ausschnitt(b,route.bild,art)
    dunkel=pygame.Surface(art.size,pygame.SRCALPHA);dunkel.fill((5,15,35,147));b.blit(dunkel,art)
    objekt=pygame.Rect(0,0,art.h-14,art.h-14);objekt.center=art.center
    d.ausschnitt(b,memento.bild,objekt)
    pygame.draw.rect(b,c,objekt,2,border_radius=4)
    if not frei:
        s=pygame.Surface(art.size,pygame.SRCALPHA);s.fill((5,15,35,180));b.blit(s,art)
        _schloss(b,art.centerx,art.centery,WEISS)
    r=EXP_ALBUM_DETAIL;_rahmen(b,r,GOLD if frei else c,True)
    _fit(d,b,t(f"figur.{held}"),(r.x+23,r.y+19),r.w-46,19,c)
    _fit(d,b,_lokal(a,memento.titel),(r.x+23,r.y+52),r.w-46,30,GOLD if frei else WEISS)
    _fit(d,b,_lokal(a,route.titel)+" · "+_sp(a,"Erinnerung gefunden" if frei else "Noch unentdeckt","Memory discovered" if frei else "Not discovered"),(r.x+23,r.y+98),r.w-46,17,GRUEN if frei else GRAU)
    geschichte=_lokal(a,memento.geschichte) if frei else _sp(a,f"Sende {t(f'figur.{held}')} auf die Affinitätsroute {_lokal(a,route.titel)}. Nach {route.siege} Siegen kannst du das einmalige Andenken abholen und die Geschichte hier lesen.",f"Send {t(f'figur.{held}')} on the affinity route {_lokal(a,route.titel)}. After {route.siege} victories, claim the unique memento and read its story here.")
    d.text_umgebrochen(b,geschichte,(r.x+23,r.y+140),r.w-48,20,WEISS)


def _dialog_zeichnen(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    art,held=a.expedition_dialog
    schicht=pygame.Surface(b.get_size(),pygame.SRCALPHA);schicht.fill((1,9,26,191));b.blit(schicht,(0,0))
    r=pygame.Rect(302,119,674,498);_rahmen(b,r,GOLD,True)
    d.portraet(b,pygame.Rect(r.x+20,r.y+22,85,85),held,a.zeit,reduziert=a.reduziert)
    titel=_sp(a,"Expedition abgeschlossen!","Expedition complete!") if art=="fund" else _sp(a,"Expedition abbrechen?","Cancel expedition?")
    _fit(d,b,titel,(r.x+122,r.y+29),r.w-140,29,GOLD)
    d.text(b,t(f"figur.{held}"),(r.x+122,r.y+70),19,FARBEN_FIGUREN[held])
    if art=="fund":
        fund=a.expedition_fund
        _fit(d,b,_lokal(a,ROUTEN_NACH_ID[fund.route].titel),(r.x+24,r.y+123),r.w-48,22,WEISS)
        _materialien(a,pygame.Rect(r.x+24,r.y+157,r.w-48,47),fund.ressourcen)
        if fund.andenken is not None:
            _fit(d,b,_sp(a,"Neues Andenken: ","New memento: ")+_lokal(a,fund.andenken.titel),(r.x+26,r.y+216),r.w-52,19,GOLD)
        else:
            d.text(b,_sp(a,"Reisebericht","Journey report"),(r.x+26,r.y+216),19,GRUEN)
        d.text_umgebrochen(b,_lokal(a,fund.geschichte),(r.x+26,r.y+250),r.w-52,19,WEISS)
        d.taste(b,EXP_DIALOG_OK,_sp(a,"Wunderbar!","Wonderful!"),a._hover(EXP_DIALOG_OK),groesse=20)
    else:
        e=expedition_finden(a.speicherung.daten,held)
        if e:
            d.text(b,_lokal(a,ROUTEN_NACH_ID[e["route"]].titel),(r.x+26,r.y+137),22,GOLD)
        d.text_umgebrochen(b,_sp(a,"Der bisherige Fortschritt geht verloren. Es gibt keine Ressourcen und kein Andenken. Der Gefährte ist danach sofort wieder verfügbar.","All journey progress will be lost. No resources or memento will be awarded. The hero becomes available again immediately."),(r.x+26,r.y+184),r.w-52,22,WEISS)
        d.taste(b,EXP_DIALOG_NEIN,_sp(a,"Reise behalten","Keep journey"),a._hover(EXP_DIALOG_NEIN),groesse=18)
        d.taste(b,EXP_DIALOG_OK,_sp(a,"Ohne Fund abbrechen","Cancel without rewards"),a._hover(EXP_DIALOG_OK),groesse=18)


def _tutorial_zeichnen(a):
    d,b=a.darstellung,a.zeichenflaeche
    schicht=pygame.Surface(b.get_size(),pygame.SRCALPHA)
    schicht.fill((1,9,26,207));b.blit(schicht,(0,0))
    r=EXP_TUTORIAL_BEREICH
    _rahmen(b,r,GOLD,True)
    _fit(d,b,_sp(a,"Auf zu neuen Abenteuern!", "Set out on new adventures!"),(r.x+24,r.y+17),r.w-48,31,GOLD)
    _fit(d,b,_sp(a,"Expeditionen sammeln Baumaterialien und persönliche Erinnerungen deiner Gefährten.", "Expeditions gather building materials and personal memories from your companions."),(r.x+24,r.y+56),r.w-48,19,WEISS)
    inhalte=(
        (("1. Held und Route wählen","1. Choose a hero and route"),"kirschblueten.jpg",
         ("Wähle einen verfügbaren Gefährten und eine freigeschaltete Route. Seine Affinitätsroute bringt +25 % Materialien. Drücke anschließend Expedition starten.",
          "Choose an available hero and unlocked route. Their affinity route grants +25% materials. Then choose Dispatch hero.")),
        (("2. Siege sammeln","2. Collect victories"),"himmel.jpg",
         ("Bis zu zwei Reisen laufen gleichzeitig. Gewinne Kampagnen- oder Festivallevel (auch Wiederholungen), bis die benötigte Zahl erreicht ist. Keine Wartezeit, keine Kosten. Helden bleiben im Kampf verfügbar.",
          "Up to two journeys run at once. Win campaign or festival levels (including replays) until the target is met. No waiting, no costs. Heroes remain available in battle.")),
        (("3. Funde abholen","3. Claim discoveries"),"andenken_2.jpg",
         ("Hole die Belohnung ab, sobald die Reise abgeschlossen ist. Die erste Reise auf der Affinitätsroute bringt ein einmaliges Andenken. Alle entdeckten Erinnerungen findest du im Album.",
          "Claim the reward when the journey is complete. A first completed affinity journey grants a unique memento. Find every discovered memory in the album.")),
    )
    for i,(karte,(titel,bild,inhalt)) in enumerate(zip(EXP_TUTORIAL_KARTEN,inhalte)):
        farbe=(FARBEN_FIGUREN[2],CYAN,GOLD)[i]
        _rahmen(b,karte,farbe,True)
        ar=pygame.Rect(karte.x+10,karte.y+10,karte.w-20,110)
        d.ausschnitt(b,bild,ar)
        pygame.draw.rect(b,farbe,ar,2)
        _fit(d,b,_lokal(a,titel),(karte.centerx,karte.y+146),karte.w-20,21,farbe,True)
        d.text_umgebrochen(b,_lokal(a,inhalt),(karte.x+15,karte.y+173),karte.w-30,18,WEISS)
    d.taste(b,EXP_TUTORIAL_ZURUECK,_sp(a,"Zurück (Esc)","Back (Esc)"),a._hover(EXP_TUTORIAL_ZURUECK),groesse=18)
    d.taste(b,EXP_TUTORIAL_OK,_sp(a,"Verstanden (Enter)","Got it (Enter)"),True,groesse=20)
    if a.expedition_tutorial_fehler:
        _fit(d,b,_sp(a,"Speichern fehlgeschlagen. Bitte erneut versuchen.","Save failed. Please try again."),(599,598),448,16,(255,151,151),True)
    # Sprachwahl bleibt auch bei modaler Anleitung erreichbar.
    a._sprache_taste()


def zeichne_expeditionen(a):
    d,b=a.darstellung,a.zeichenflaeche
    daten=a.speicherung.daten
    d.hintergrund(b,a.zeit,a.reduziert,"stadt")
    b.blit(_hintergrundschatten(*b.get_size()),(0,0))
    titel=_sp(a,"Expeditionsalbum","Expedition album") if a.expedition_album else _sp(a,"Charakterexpeditionen","Character expeditions")
    untertitel=_sp(a,"Entdecke die sieben Andenken deiner Gefährten.","Discover all seven companion mementos.") if a.expedition_album else _sp(a,"Kampagnen- und Festivalsiege treiben Reisen voran. Keine Echtzeitwartezeit.","Win campaign or festival levels to advance journeys. No real-time waiting.")
    a._zeichne_kopfzeile(titel,untertitel)
    a._sprache_taste()
    count=andenken_fortschritt(daten)
    albumtext=_sp(a,"Zur Expeditionsplanung","Expedition planner") if a.expedition_album else _sp(a,f"Andenken {count}/7",f"Mementos {count}/7")
    d.taste(b,EXP_ALBUM,albumtext,a._hover(EXP_ALBUM),groesse=17)
    _heldenkarten(a)
    if a.expedition_album:
        _album_zeichnen(a)
    else:
        d.text(b,_sp(a,"Reiserouten","Journey routes"),(32,238),18,GOLD)
        d.text(b,_sp(a,f"Aufträge  {len(aktive_expeditionen(daten))}/{MAX_EXPEDITIONEN}",f"Assignments  {len(aktive_expeditionen(daten))}/{MAX_EXPEDITIONEN}"),(32,416),18,GOLD)
        _routen(a);_auftraege(a);_detail(a)
    if a.expedition_hinweis:
        _fit(d,b,_lokal(a,a.expedition_hinweis),(33,635),1020,16,GOLD)
    elif a.expedition_album:
        _fit(d,b,_sp(a,"1–7 / ← → Andenken wählen · A / Esc Zurück zur Planung","1–7 / ← → Select memento · A / Esc Return to planner"),(33,646),1020,15,WEISS)
    else:
        _fit(d,b,_sp(a,"1–7 / ← → Held · ↑ ↓ Route · Enter Start/Abholen · A Album · C Abbrechen","1–7 / ← → Hero · ↑ ↓ Route · Enter Dispatch/Claim · A Album · C Cancel"),(33,646),1020,15,WEISS)
    d.taste(b,EXP_ZURUECK,_sp(a,"Zurück","Back"),a._hover(EXP_ZURUECK),groesse=19)
    if getattr(a,"expedition_tutorial",False):
        _tutorial_zeichnen(a)
    elif a.expedition_dialog:
        _dialog_zeichnen(a)
