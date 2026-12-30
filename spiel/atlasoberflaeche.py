"""Astraler Weltatlas: die fünf echten Kampagnenwelten auf einer Reise-Karte.

Die Darstellung liest den Spielstand und die Leveldefinitionen ausschließlich.
Stabile Ankerpunkte halten Maus- und Tastaturauswahl unabhängig von den
visuellen Sternspuren. Erst die separate Starttaste eröffnet ein Level.
"""

import math
from functools import lru_cache

import pygame

from spiel.ausbau import kampagnenboni
from spiel.darstellung import BREITE, HOEHE, CYAN, GOLD, WEISS
from spiel.fortschritt import rang, spieler_xp, statis

# Gemeinsame Schnittstelle für die Eingabesteuerung. Die Kartenansicht zeigt
# das Originalgemälde vollständig; Positionen entsprechen seinen Inseln.
KARTEN_FLAECHE = pygame.Rect(18, 96, 905, 510)
DETAIL_FLAECHE = pygame.Rect(939, 96, 323, 510)
WELTFARBEN = ((255, 163, 205), (146, 242, 165), (110, 229, 255),
              (255, 218, 147), (198, 155, 255))


def _kartenpunkt(x, y):
    return (KARTEN_FLAECHE.x + round(x * KARTEN_FLAECHE.w / 1000),
            KARTEN_FLAECHE.y + round(y * KARTEN_FLAECHE.h / 563))


# Auf den begehbaren Plateaus statt vor dem gemalten Fels oder im Wasser.
KARTEN_PUNKTE = tuple(_kartenpunkt(x, y) for x, y in (
    (67, 343), (131, 317), (195, 341), (258, 307),
    (223, 165), (286, 145), (350, 166), (416, 139),
    (401, 364), (472, 387), (543, 401), (614, 355),
    (550, 158), (615, 132), (680, 160), (745, 137),
    (778, 276), (842, 298), (904, 270), (967, 233),
))
LEVEL_TASTEN = tuple(pygame.Rect(x-26, y-27, 52, 59) for x, y in KARTEN_PUNKTE)
WELT_TITEL = tuple(_kartenpunkt(x, y) for x, y in (
    (156, 412), (323, 217), (520, 465), (655, 219), (885, 365),
))
ATLAS_SPIEL = pygame.Rect(950, 548, 298, 48)
MUSIK_TASTE = pygame.Rect(790, 635, 155, 48)
ATLAS_SHOP = pygame.Rect(955, 635, 115, 48)
ATLAS_ZURUECK = pygame.Rect(1080, 635, 155, 48)
ATLAS_EXTRA = ((pygame.Rect(26, 635, 176, 48), 9),
               (pygame.Rect(210, 635, 176, 48), 2),
               (pygame.Rect(394, 635, 176, 48), 10),
               (pygame.Rect(578, 635, 192, 48), 11))
_ATLAS_EXTRA_SCHLUESSEL = ("menue.stadt", "menue.sammlung", "menue.akademie", "menue.archiv")
_DUNKEL = (7, 19, 42)
_GOLD_DUNKEL = (148, 106, 52)
_HELLGOLD = (255, 235, 181)
_AUSGRAU = (153, 182, 203)


def _titelschrift(d, groesse):
    # Schriftobjekte gehören wie Darstellung._schriften genau einer Sitzung.
    # Ein Modulcache kann nach pygame.quit/init ungültige C-Objekte halten.
    cache = getattr(d, "_atlas_titelschriften", None)
    if cache is None:
        cache = d._atlas_titelschriften = {}
    if groesse not in cache:
        cache[groesse] = pygame.font.SysFont("georgia,dejavuserif,timesnewroman", groesse, bold=True)
    return cache[groesse]


@lru_cache(maxsize=96)
def _titelbild(d, text, groesse, farbe):
    return _titelschrift(d, groesse).render(text, True, farbe)


def _titel(d, b, text, rect, groesse, farbe=_HELLGOLD, mitte=False):
    """Ornamentale Titelschrift mit echter Breitenmessung in DE und EN."""
    while groesse > 12 and _titelschrift(d, groesse).size(text)[0] > rect.w:
        groesse -= 1
    bild = _titelbild(d, text, groesse, farbe)
    ziel = bild.get_rect(midleft=(rect.x, rect.centery))
    if mitte:
        ziel.center = rect.center
    b.blit(bild, ziel)


def _text(d, b, text, rect, groesse=16, farbe=WEISS, mitte=False):
    while groesse > 11 and d.schrift(groesse).size(text)[0] > rect.w:
        groesse -= 1
    if mitte:
        return d.text(b, text, rect.center, groesse, farbe, True)
    return d.text(b, text, (rect.x, rect.centery - d.schrift(groesse).get_height()//2), groesse, farbe)


def _diamant(b, x, y, radius, farbe, leer=False):
    pygame.draw.polygon(b, farbe, ((x, y-radius), (x+radius, y), (x, y+radius), (x-radius, y)), 1 if leer else 0)


@lru_cache(maxsize=24)
def _rahmenbild(w, h, farbe, fuellung, radius):
    """Gecachte ruhige Azure-Verläufe; kein Bildskalieren pro Frame."""
    b = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(h):
        n = y / max(1, h-1)
        oben = tuple(min(255, v+20) for v in fuellung)
        c = tuple(round(u+(v-u)*n) for u, v in zip(oben, fuellung))
        pygame.draw.line(b, (*c, 246), (0, y), (w-1, y))
    maske = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(maske, (255, 255, 255, 255), maske.get_rect(), border_radius=radius)
    b.blit(maske, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    pygame.draw.rect(b, (6, 14, 33, 255), b.get_rect(), 2, border_radius=radius)
    pygame.draw.rect(b, (*farbe, 255), b.get_rect().inflate(-4, -4), 1, border_radius=max(2, radius-2))
    return b


def _rahmen(b, rect, farbe=GOLD, fuellung=_DUNKEL, radius=14, zierde=True):
    b.blit(_rahmenbild(rect.w, rect.h, farbe, fuellung, radius), rect)
    if zierde:
        for x, richtung_x in ((rect.x+7, 1), (rect.right-8, -1)):
            for y, richtung_y in ((rect.y+7, 1), (rect.bottom-8, -1)):
                pygame.draw.lines(b, farbe, False,
                    ((x+richtung_x*21, y), (x+richtung_x*7, y),
                     (x, y+richtung_y*7), (x, y+richtung_y*21)), 2)
                _diamant(b, x+richtung_x*6, y+richtung_y*6, 3, farbe)


@lru_cache(maxsize=16)
def _bildschatten(w, h, oben=25, unten=210):
    """Schmaler dunkler Verlauf für Titel auf Gemälden ohne Textverlust."""
    flaeche = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(h):
        t = y/max(1, h-1)
        alpha = round(oben*(1-t) + unten*t)
        pygame.draw.line(flaeche, (4, 12, 31, alpha), (0, y), (w-1, y))
    return flaeche


def _schloss(b, x, y, farbe, r=8):
    pygame.draw.arc(b, farbe, (x-r*.68, y-r, r*1.36, r*1.4), 0, math.pi, 2)
    pygame.draw.rect(b, farbe, (x-r, y-r*.12, r*2, r*1.12), 2, border_radius=2)
    pygame.draw.circle(b, farbe, (x, y+r*.4), 1)


def _symbol(b, art, x, y, c):
    """Eindeutige Vektorzeichen für Navigation und echte Ressourcen."""
    if art == "stadt":
        pygame.draw.polygon(b,c,((x-13,y-4),(x,y-15),(x+13,y-4)),2)
        pygame.draw.rect(b,c,(x-10,y-4,20,16),2,border_radius=2)
        pygame.draw.rect(b,c,(x-3,y+1,6,11),2)
    elif art == "figuren":
        for dx in (-7, 7):
            pygame.draw.circle(b,c,(x+dx,y-6),5,2)
            pygame.draw.arc(b,c,(x+dx-7,y,14,13),0,math.pi,2)
    elif art in ("akademie", "archiv"):
        pygame.draw.rect(b,c,(x-12,y-11,24,22),2,border_radius=2)
        pygame.draw.line(b,c,(x,y-10),(x,y+10),2)
        if art == "akademie":
            _diamant(b,x-6,y-2,4,c)
        else:
            for dy in (-6,0,6):pygame.draw.line(b,c,(x-9,y+dy),(x-3,y+dy),1)
        for dy in (-6,0,6):pygame.draw.line(b,c,(x+3,y+dy),(x+9,y+dy),1)
    elif art == "musik":
        pygame.draw.lines(b,c,False,((x-4,y+6),(x-4,y-10),(x+9,y-14),(x+9,y+1)),3)
        pygame.draw.ellipse(b,c,(x-12,y+4,10,7));pygame.draw.ellipse(b,c,(x+1,y-1,10,7))
    elif art == "shop":
        pygame.draw.rect(b,c,(x-11,y-5,22,17),2,border_radius=3)
        pygame.draw.arc(b,c,(x-6,y-15,12,16),0,math.pi,2)
    elif art == "menue":
        pygame.draw.lines(b,c,False,((x+10,y-9),(x-4,y-9),(x-4,y+9),(x+10,y+9)),2)
        pygame.draw.lines(b,c,False,((x-6,y-5),(x-12,y),(x-6,y+5)),2)
        pygame.draw.line(b,c,(x-11,y),(x+4,y),2)
    elif art == "muenzen":
        pygame.draw.circle(b,(151,102,40),(x,y),13)
        pygame.draw.circle(b,c,(x,y),11,2);_diamant(b,x,y,6,c,True)
    elif art == "spiel":
        pygame.draw.polygon(b,c,((x-7,y-10),(x+10,y),(x-7,y+10)))


def _navigation(a):
    d,b,t = a.darstellung,a.zeichenflaeche,a.uebersetzung
    _rahmen(b, pygame.Rect(18, 621, 1244, 81), _GOLD_DUNKEL, (8,29,59), 18)
    tasten = [(r, t(key), art) for (r, _),key,art in zip(
        ATLAS_EXTRA, _ATLAS_EXTRA_SCHLUESSEL, ("stadt", "figuren", "akademie", "archiv"))]
    tasten.extend(((MUSIK_TASTE, t("musik.player"), "musik"),
                   (ATLAS_SHOP, t("menue.shop"), "shop"),
                   (ATLAS_ZURUECK, t("menue.hauptmenue"), "menue")))
    for rect, label, art in tasten:
        hover = a._hover(rect)
        farbe = _HELLGOLD if hover else (221,188,119)
        _rahmen(b,rect,farbe if hover else (76,123,150),
                (15,58,87) if hover else (10,30,57),10,False)
        _symbol(b,art,rect.x+20,rect.centery,farbe)
        _text(d,b,label,pygame.Rect(rect.x+38,rect.y+2,rect.w-43,rect.h-4),15,WEISS)
    # Ein kleines Mittelsiegel verbindet die Navigationsleiste mit dem Atlas.
    x, y = 640, 621
    _diamant(b,x,y,11,_GOLD_DUNKEL);_diamant(b,x,y,7,_HELLGOLD);_diamant(b,x,y,3,(16,69,101))


def _kopf(a, daten, stats):
    d,b,t = a.darstellung,a.zeichenflaeche,a.uebersetzung
    de = a.sprache.sprache == "de"
    _rahmen(b,pygame.Rect(18,12,1244,75),_GOLD_DUNKEL,(8,28,58),13,False)
    d.bild(b,"kizuna_cover.png",pygame.Rect(27,17,153,65))
    pygame.draw.line(b,_GOLD_DUNKEL,(195,26),(195,73),1)
    _diamant(b,195,49,5,GOLD,True)
    _titel(d,b,"Weltenatlas" if de else "World Atlas",pygame.Rect(211,16,323,39),34)
    _text(d,b,t("level.fortschritt",abgeschlossen=stats["siege"]),pygame.Rect(215,54,300,22),15,(182,216,240))
    avatar = daten["avatar"]
    portr = pygame.Rect(531,22,54,54)
    d.portraet(b,portr,avatar,reduziert=True)
    pygame.draw.rect(b,GOLD,portr,2,border_radius=9)
    stufe, xp, ziel = rang(spieler_xp(daten))
    _text(d,b,t("profil.spielerrang",stufe=stufe),pygame.Rect(596,21,174,18),14,GOLD)
    _text(d,b,daten["spielername"] or ("Spieler" if de else "Player"),pygame.Rect(596,38,190,20),16,WEISS)
    d.fortschrittsbalken(b,pygame.Rect(596,62,165,7),xp/ziel,GOLD)
    # Nur die realen Ressourcen; keine Attrappen für Energie oder Währungen.
    d.stern(b,(794,47),14,True)
    _text(d,b,f"{stats['sterne']}/60",pygame.Rect(814,28,104,37),22,_HELLGOLD)
    _symbol(b,"muenzen",935,47,GOLD)
    _text(d,b,str(daten["muenzen"]),pygame.Rect(955,28,142,37),21,WEISS)
    a._sprache_taste()


def _pfadpunkte(a, b, auslenkung):
    """Kurven in Kartenskoordinaten bleiben bei Bewegungsreduktion identisch."""
    x,y = a; u,v = b
    return tuple((round(x+(u-x)*s/40+math.sin(math.pi*s/40)*auslenkung[0]),
                  round(y+(v-y)*s/40+math.sin(math.pi*s/40)*auslenkung[1])) for s in range(41))


# Inter-Insel-Reisen folgen den Bögen zwischen den gemalten Plateaus. Die
# kleinen Wege innerhalb eines Plateaus biegen nur sanft zwischen den Knoten.
_AUSLENKUNGEN = {3:(36,-12), 7:(39,22), 11:(46,-22), 15:(34,5)}
_PFADE = tuple(_pfadpunkte(KARTEN_PUNKTE[i],KARTEN_PUNKTE[i+1],
                           _AUSLENKUNGEN.get(i,(0,-9))) for i in range(19))


@lru_cache(maxsize=32)
def _pfadgrund(freigabe):
    """Statisches Leuchten hinter den Levelknoten wird nur bei Fortschritt neu erzeugt."""
    b = pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA)
    for i, punkte in enumerate(_PFADE):
        offen = freigabe >= i+2
        farbe = WELTFARBEN[i//4]
        if offen:
            pygame.draw.lines(b,(*farbe,38),False,punkte,13)
            pygame.draw.lines(b,(*farbe,88),False,punkte,8)
            pygame.draw.lines(b,(8,31,56,185),False,punkte,5)
            pygame.draw.lines(b,(*farbe,245),False,punkte,3)
            pygame.draw.aalines(b,(245,251,255,255),False,punkte)
        else:
            for punkt in punkte[::4]:
                pygame.draw.circle(b,(6,22,46,190),punkt,4)
                pygame.draw.circle(b,(178,211,228,175),punkt,2)
    return b


@lru_cache(maxsize=12)
def _bosskreis(d, welt, radius, offen):
    groesse = radius*2
    quelle = d._ausschnitt(f"boss_{welt}.jpg",groesse,groesse)
    if quelle is None:
        return None
    figur = quelle.copy().convert_alpha()
    if not offen:
        schicht = pygame.Surface(figur.get_size(),pygame.SRCALPHA)
        schicht.fill((5,15,35,135));figur.blit(schicht,(0,0))
    maske=pygame.Surface(figur.get_size(),pygame.SRCALPHA)
    pygame.draw.circle(maske,(255,255,255,255),(radius,radius),radius)
    figur.blit(maske,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
    return figur


def _knoten(a, daten, nummer, x, y):
    d,b = a.darstellung,a.zeichenflaeche
    index=nummer-1; welt=index//4; boss=nummer%4==0
    offen=nummer<=daten["freigeschaltet"]
    ausgewaehlt=index==a.level_fokus; hover=a._hover(LEVEL_TASTEN[index])
    sterne=daten["sterne"].get(str(nummer),0)
    radius=23 if boss else 20
    c=WELTFARBEN[welt] if offen else (125,163,187)
    # Fortschrittsnimbus und Fokus sind statisch lesbar, nur der äußere Ring pulsiert.
    if ausgewaehlt or (offen and nummer==daten["freigeschaltet"]):
        p = 0 if a.reduziert else round((math.sin(a.zeit*3)+1)*2.5)
        pygame.draw.circle(b,(198,145,67),(x,y),radius+9+p,1)
        pygame.draw.circle(b,_HELLGOLD,(x,y),radius+5,2)
    pygame.draw.circle(b,(7,21,40),(x,y+3),radius+3)
    pygame.draw.circle(b,(15,47,78) if offen else (30,53,78),(x,y),radius)
    if boss:
        portr=_bosskreis(d,welt,radius-3,offen)
        if portr is not None:b.blit(portr,(x-radius+3,y-radius+3))
        pill=pygame.Rect(x-15,y+7,30,16)
        pygame.draw.rect(b,(6,22,43),pill,border_radius=6)
        _text(d,b,str(nummer),pill,13,_HELLGOLD,True)
    else:
        _text(d,b,str(nummer),pygame.Rect(x-17,y-14,34,28),19,WEISS,True)
    pygame.draw.circle(b,GOLD if boss and offen else c,(x,y),radius,2)
    if not offen:
        pygame.draw.circle(b,(8,23,43),(x+radius-3,y-radius+3),9)
        _schloss(b,x+radius-3,y-radius+2,(204,219,232),6)
    if ausgewaehlt or hover:
        pygame.draw.circle(b,WEISS if hover and not ausgewaehlt else GOLD,(x,y),radius+3,2)
    # Eigener dunkler Sternbogen: selbst auf hellem Schnee und Wasser
    # bleiben die drei möglichen Sterne und die erhaltenen Sterne lesbar.
    pygame.draw.rect(b,(9,25,48),(x-22,y+radius+1,44,13),border_radius=6)
    for j in range(3):
        d.stern(b,(x-13+13*j,y+radius+7),6,sterne>j)


def _karte(a,daten):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    _rahmen(b,KARTEN_FLAECHE.inflate(6,6),GOLD,(8,31,61),12)
    d.bild(b,"weltenkarte.jpg",KARTEN_FLAECHE)
    # Sanfte Abdunklung für Marker; die Originalillustration bleibt kräftig.
    schatten=_bildschatten(KARTEN_FLAECHE.w,KARTEN_FLAECHE.h,16,45)
    b.blit(schatten,KARTEN_FLAECHE)
    alt_clip=b.get_clip();b.set_clip(KARTEN_FLAECHE)
    b.blit(_pfadgrund(daten["freigeschaltet"]),(0,0))
    if not a.reduziert:
        # Reisende Lichtpunkte auf geöffneten Pfaden, unabhängig von Maus/Stufe.
        for i,punkte in enumerate(_PFADE):
            if i+2<=daten["freigeschaltet"]:
                pos=punkte[int((a.zeit*16+i*13)%len(punkte))]
                pygame.draw.circle(b,(244,206,117),pos,5,1)
                pygame.draw.circle(b,(255,248,207),pos,3)
        # Sternenstaub bleibt im Himmel und in den Wolken; Klickzonen bewegen sich nie.
        for i in range(28):
            x=KARTEN_FLAECHE.x+round((i*177+a.zeit*(5+i%4))%KARTEN_FLAECHE.w)
            y=KARTEN_FLAECHE.y+round((i*103+math.sin(a.zeit*.55+i)*9)%KARTEN_FLAECHE.h)
            p=(math.sin(a.zeit*1.9+i*.73)+1)/2
            if p>.64:
                c=(198+round(p*32),231+round(p*20),255)
                pygame.draw.line(b,c,(x-2,y),(x+2,y));pygame.draw.line(b,c,(x,y-2),(x,y+2))
    for welt,(x,y) in enumerate(WELT_TITEL):
        fokus=welt==a.level_fokus//4
        farbe=GOLD if fokus else WELTFARBEN[welt] if daten["freigeschaltet"]>=welt*4+1 else (138,182,203)
        r=pygame.Rect(x-96,y-14,192,29)
        _rahmen(b,r,farbe,(7,26,52),9,False)
        _diamant(b,r.x+10,r.centery,4,farbe)
        _diamant(b,r.right-10,r.centery,4,farbe)
        _titel(d,b,t(f"kapitel.{welt+1}"),r.inflate(-30,-4),16,_HELLGOLD if fokus else WEISS,True)
    for i,(x,y) in enumerate(KARTEN_PUNKTE):
        _knoten(a,daten,i+1,x,y)
    b.set_clip(alt_clip)
    pygame.draw.rect(b,(220,181,106),KARTEN_FLAECHE,1)
    for x,y in (KARTEN_FLAECHE.topleft,KARTEN_FLAECHE.topright,KARTEN_FLAECHE.bottomleft,KARTEN_FLAECHE.bottomright):
        _diamant(b,x,y,5,GOLD)


def atlas_ziele(a, level):
    """Punkte, verfügbare Züge inklusive Stadt-/Talentboni und alle Pflichtziele.

    Die Regeln werden nicht nachgebaut. Standardwerte stammen aus Level und
    die Bonus-Züge aus derselben Funktion, die Spielzustand beim Start erhält.
    """
    t=a.uebersetzung;de=a.sprache.sprache=="de"
    zusaetze=[]
    if level.nummer%4==0:
        zusaetze.append(t("boss.besiege"))
    for typ,menge in level.sammelziele.items():
        name=t(f"figur.{typ}")
        zusaetze.append(f"{menge} × {name} sammeln" if de else f"Collect {menge} × {name}")
    if level.hindernisziel:
        zusaetze.append(f"{level.hindernisziel} Kristallsiegel brechen" if de else
                        f"Break {level.hindernisziel} crystal seals")
    zuege=level.zuege+kampagnenboni(a.speicherung.daten).get("zuege",0)
    return level.punkteziel, zuege, tuple(zusaetze)


@lru_cache(maxsize=45)
def _bossmotiv(d,name,w,h):
    """Kopf und Krone bleiben in einem breiten Vorschaubild sichtbar."""
    quelle=d._originalbild(name)
    if quelle is None:return None
    ow,oh=quelle.get_size()
    faktor=max(w/ow,h/oh)
    bild=pygame.transform.smoothscale(quelle,(max(w,round(ow*faktor)),max(h,round(oh*faktor))))
    # Das quadratische Bossmotiv ist oberhalb der Bildmitte interessanter.
    x=(bild.get_width()-w)//2;y=round((bild.get_height()-h)*.20)
    return bild.subsurface(pygame.Rect(x,y,w,h)).copy()


def _detail(a,daten):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    de=a.sprache.sprache=="de"
    index=max(0,min(len(a.level_liste)-1,a.level_fokus));level=a.level_liste[index]
    nummer=level.nummer;welt=(nummer-1)//4;boss=nummer%4==0
    offen=nummer<=daten["freigeschaltet"]
    erreicht=nummer in daten["abgeschlossen"]
    sterne=daten["sterne"].get(str(nummer),0)
    c=WELTFARBEN[welt]
    punkte,zuege,zusaetze=atlas_ziele(a,level)
    _rahmen(b,DETAIL_FLAECHE,GOLD,(9,24,51),15)
    # Kleine Titelzeile, viel Bildfläche; kein Platzhalter oder erfundenes Ziel.
    kapitel=f"Kapitel {welt+1}" if de else f"Chapter {welt+1}"
    _text(d,b,kapitel.upper(),pygame.Rect(952,104,138,25),13,_HELLGOLD)
    status=t("level.gesperrt") if not offen else ("Geschafft" if de else "Completed") if erreicht else ("Bereit" if de else "Ready")
    _text(d,b,f"{t('spiel.level',nummer=nummer)} · {status}",pygame.Rect(1080,104,167,25),14,_AUSGRAU if not offen else c,True)
    # Die Bildhöhe passt sich der Zahl tatsächlich vorhandener Zusatzaufgaben an.
    art=pygame.Rect(950,132,298,228-21*len(zusaetze))
    if boss:
        motiv=_bossmotiv(d,f"boss_{welt}.jpg",art.w,art.h)
        if motiv is not None:b.blit(motiv,art)
        else:d.ausschnitt(b,level.hintergrund+".jpg",art)
    else:
        d.ausschnitt(b,level.hintergrund+".jpg",art)
    fade=pygame.Rect(art.x,art.bottom-65,art.w,65)
    b.blit(_bildschatten(fade.w,fade.h,0,246),fade)
    if not offen:
        # Gesperrte Abschnitte bleiben erkundbar, aber sind klar visuell verriegelt.
        maske=pygame.Surface(art.size,pygame.SRCALPHA);maske.fill((5,18,42,45));b.blit(maske,art)
    if boss:
        _text(d,b,t(level.kapitel),pygame.Rect(956,art.bottom-56,286,19),14,WEISS,True)
        _titel(d,b,t(f"hueter.{welt+1}"),pygame.Rect(956,art.bottom-37,286,31),21,_HELLGOLD,True)
    else:
        _titel(d,b,t(level.kapitel),pygame.Rect(956,art.bottom-46,286,37),26,_HELLGOLD,True)
    pygame.draw.rect(b,c,art,1,border_radius=2)
    y=art.bottom+6
    _text(d,b,"LEVELZIELE" if de else "LEVEL OBJECTIVES",pygame.Rect(951,y,295,18),13,_HELLGOLD)
    y+=20
    for rect, label, wert in ((pygame.Rect(950,y,146,40),"Punkte" if de else "Score target",punkte),
                              (pygame.Rect(1102,y,146,40),"Züge" if de else "Moves",zuege)):
        _rahmen(b,rect,(83,136,157),(13,36,65),8,False)
        _text(d,b,label,pygame.Rect(rect.x+8,rect.y+3,rect.w-16,16),12,(184,221,238))
        _text(d,b,str(wert),pygame.Rect(rect.x+8,rect.y+18,rect.w-16,19),19,WEISS)
    y+=42
    for ziel in zusaetze:
        _diamant(b,959,y+10,4,c)
        _text(d,b,ziel,pygame.Rect(970,y,274,20),15,WEISS)
        y+=21
    # Die Sternschwellen sind scorebasiert UND an sämtliche Ziele gekoppelt.
    _text(d,b,"Sterne (alle Ziele erfüllen)" if de else "Stars (complete all goals)",pygame.Rect(952,432,294,19),14,_HELLGOLD)
    for i,schwelle in enumerate(level.sterne):
        rr=pygame.Rect(950+i*100,454,98,51)
        _rahmen(b,rr,GOLD if sterne>i else (76,122,153),(14,37,67),9,False)
        for j in range(i+1):
            d.stern(b,(rr.centerx+(j-i/2)*15,rr.y+13),7,sterne>i)
        _text(d,b,str(schwelle),pygame.Rect(rr.x+5,rr.y+25,rr.w-10,23),19,_HELLGOLD if sterne>i else WEISS,True)
    rekord=daten["bestwerte"].get(str(nummer),0)
    _text(d,b,t("level.rekord",punkte=rekord),pygame.Rect(952,512,294,25),15,_AUSGRAU)
    if not offen:
        # Rätselansicht bei gesperrtem Level; die Eingabesteuerung prüft die Freigabe zusätzlich.
        _rahmen(b,ATLAS_SPIEL,(86,112,137),(28,41,60),10,False)
        _schloss(b,ATLAS_SPIEL.x+26,ATLAS_SPIEL.centery,_AUSGRAU,9)
        label=f"Zuerst Level {nummer-1} schaffen" if de else f"Complete level {nummer-1} first"
        _text(d,b,label,ATLAS_SPIEL.inflate(-70,-5).move(12,0),18,_AUSGRAU,True)
    else:
        hover=a._hover(ATLAS_SPIEL)
        _rahmen(b,ATLAS_SPIEL,_HELLGOLD,(139,90,31) if hover else (106,68,23),12)
        _symbol(b,"spiel",ATLAS_SPIEL.x+33,ATLAS_SPIEL.centery,_HELLGOLD)
        label=f"Level {nummer} spielen" if de else f"Play level {nummer}"
        _titel(d,b,label,ATLAS_SPIEL.inflate(-76,-5).move(12,0),22,_HELLGOLD,True)
        if not a.reduziert:
            x=ATLAS_SPIEL.x+12+int((a.zeit*55)%(ATLAS_SPIEL.w-24))
            pygame.draw.line(b,_HELLGOLD,(x,ATLAS_SPIEL.y+5),(min(x+20,ATLAS_SPIEL.right-11),ATLAS_SPIEL.y+5),2)


def zeichne_weltkarte(a):
    """Komplette 1280×720-Ansicht des Weltatlas, ohne Seiteneffekte auf Fortschritt."""
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    daten=a.speicherung.daten
    d.hintergrund(b,a.zeit,a.reduziert,"kosmos")
    b.blit(_bildschatten(BREITE,HOEHE,160,225),(0,0))
    _kopf(a,daten,statis(daten))
    _karte(a,daten)
    _detail(a,daten)
    _navigation(a)
    if a.status_zeit>0 and a.status_schluessel:
        r=pygame.Rect(275,562,390,35)
        _rahmen(b,r,GOLD,(10,30,58),11,False)
        _text(d,b,t(a.status_schluessel,**a.status_werte),r.inflate(-16,-4),14,GOLD,True)
