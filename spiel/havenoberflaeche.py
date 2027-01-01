"""Astral Haven: lebendiges Hauptmenü mit echter Stadt, Gefährten und Spielprofil.

Die begehbaren Ziele haben feste, nicht überlappende Klickflächen. Animationen
verändern nur die Darstellung; Gebäude, Ressourcen und Fortschritt kommen
unverändert aus dem bereits vorhandenen Spielstand.
"""
from functools import lru_cache
import math

import pygame

from spiel.ausbau import GEBAEUDE, RESSOURCEN, bau_status
from spiel.darstellung import BREITE, HOEHE, CYAN, GOLD, WEISS, FARBEN_FIGUREN
from spiel.fortschritt import rang, spieler_xp, statis, rahmen_stufe
from spiel.havenatmosphaere import havenatmosphaere, himmel_zeichnen, wetter_zeichnen, lichtschein
from spiel.haven_25d import (zeichne_tiefenbuehne, wasser_zeichnen, astrallicht_zeichnen,
    insel_punkt, insel_rechteck, INSEL_X, INSEL_Y, INSEL_BEREICH)
from spiel.havenleben import (gebaeude_leben_zeichnen, gefaehrten_pose,
    gefaehrten_aktivitaet_zeichnen, gefaehrten_aktionsbild)
from spiel.bindungen import begegnung_level, begegnung_verfuegbar, bindung_stufe, GEFAEHRTEN

# Die bisherigen zwölf Indizes bleiben unverändert; neue Bereiche folgen.
MENUE_TASTEN = (
    pygame.Rect(898, 622, 366, 82),  # Abenteuer fortsetzen
    pygame.Rect(16, 119, 165, 54),   # Weltenkarte
    pygame.Rect(16, 180, 165, 54),   # Helden und Talente
    pygame.Rect(1099, 119, 165, 54), # Missionen
    pygame.Rect(16, 302, 165, 54),   # Shop
    pygame.Rect(1099, 241, 165, 54), # Bestenliste
    pygame.Rect(1099, 302, 165, 54), # Einstellungen
    pygame.Rect(1099, 180, 165, 54), # Spielmodi
    pygame.Rect(1099, 548, 165, 54), # Beenden (unterster Menüpunkt)
    pygame.Rect(550, 622, 330, 82),  # Stadt verwalten
    pygame.Rect(16, 241, 165, 54),   # Astral-Akademie (Unterricht)
    pygame.Rect(16, 363, 165, 54),   # Archiv
    pygame.Rect(1099, 363, 165, 54), # Expeditionen
    pygame.Rect(1099, 424, 165, 54), # Erinnerungsalbum
    pygame.Rect(1099, 485, 165, 54), # Stadtrundgang
)
MENUE_SCHLUESSEL = (
    "menue.start", "menue.weltkarte", "menue.sammlung", "menue.missionen_kurz",
    "menue.shop", "menue.bestliste", "menue.einstellungen", "modus.titel",
    "menue.beenden", "menue.stadt", "menue.akademie", "menue.archiv",
    "menue.expeditionen", "menue.album", "menue.rundgang",
)
HAVEN_PROFIL_TASTE = pygame.Rect(16, 12, 322, 76)
HAVEN_SPRACHE_TASTE = pygame.Rect(1110, 30, 124, 42)
# Anker in der bestehenden Reihenfolge: Rathaus, Heiligtum, Schmiede,
# Bibliothek, Markt, Akademie. Die Stadtansicht erhält denselben Index.
_HAVEN_ANKER_ORIGINAL = ((642, 236), (642, 530), (1010, 236),
                         (1010, 530), (302, 530), (302, 236))
HAVEN_ANKER = tuple(insel_punkt(x,y) for x,y in _HAVEN_ANKER_ORIGINAL)
HAVEN_GEBAEUDE_TASTEN = tuple(insel_rechteck(pygame.Rect(x-88, y-144, 176, 179))
                             for x,y in _HAVEN_ANKER_ORIGINAL)
# Jeder Gefährte bleibt mit seinem Bild auch beim sanften Umherwandern in
# seiner festen Klickzone; die UI braucht keine nachlaufende Kollisionslogik.
HAVEN_HELDEN_TASTEN = tuple((insel_rechteck(pygame.Rect(x-43, y-80, 86, 104)), typ)
                           for typ,(x,y) in enumerate(((435,480),(445,223),(507,362),
                                                       (635,362),(781,362),(824,225),(840,482))))
HAVEN_EXTRA = ()
HAVEN_BEGEGNUNG_TASTE = pygame.Rect(16, 432, 165, 150)
_SZENE = pygame.Rect(0, 70, BREITE, HOEHE-70)
_DIALOG = pygame.Rect(16, 598, 516, 106)
_WETTER_TAFEL = pygame.Rect(550, 574, 330, 36)

_NACHT = (12, 33, 65)
_LEISE = (183, 216, 233)
_GRUEN = (129, 244, 191)
_RAND = (118, 189, 215)


def _lokal(a, deutsch, englisch):
    return deutsch if a.sprache.sprache == "de" else englisch


def begegnung_typ(a):
    """Die Einladung bleibt ein 24-s-Fenster lang klickbar, auch beim Hover.

    Kein RNG im Renderer, keine Fortschrittsänderung und bei reduzierter
    Bewegung eine feste Einladung der aktiven Spielfigur.
    """
    daten=a.speicherung.daten; avatar=daten["avatar"]
    # Erst echte freigeschaltete neue Szenen vorschlagen. Sind alle gesehen
    # beziehungsweise momentan gesperrt, dürfen bereits bekannte Gefährten
    # weiterhin ihr Bindungsportal öffnen (z.B. zum Erinnerungen ansehen).
    verfuegbar=[i for i in range(7) if begegnung_verfuegbar(daten,i)]
    bekannt=[i for i in range(7) if begegnung_level(i,0)<=daten["freigeschaltet"]]
    liste=verfuegbar or bekannt or [0]
    start=liste.index(avatar) if avatar in liste else 0
    return liste[start] if a.reduziert else liste[(start+int(max(0.,a.zeit)//24))%len(liste)]


def _fit(d, b, text, ort, groesse, farbe, breite, zentriert=False):
    """Hält deutsche und englische Texte in exakt derselben Klickfläche."""
    while groesse > 11 and d.schrift(groesse).size(text)[0] > breite:
        groesse -= 1
    return d.text(b, text, ort, groesse, farbe, zentriert)


@lru_cache(maxsize=64)
def _panelbild(breite, hoehe, akzent, aktiv=False, glaenzend=False):
    """Statischer, abgerundeter Verlauf; keine großen pro-Frame-Allokationen."""
    bild = pygame.Surface((breite, hoehe), pygame.SRCALPHA)
    oben = (23, 71, 108) if aktiv else (12, 42, 75)
    unten = (22, 111, 137) if aktiv else (8, 24, 49)
    if glaenzend:
        oben, unten = ((34, 111, 165), (8, 61, 110)) if not aktiv else ((48, 158, 194), (17, 81, 137))
    for y in range(hoehe):
        anteil = y/max(1,hoehe-1)
        farbe = tuple(round(v+(w-v)*anteil) for v,w in zip(oben,unten))
        pygame.draw.line(bild, (*farbe, 246 if glaenzend else 235), (0,y), (breite,y))
    maske = pygame.Surface((breite,hoehe),pygame.SRCALPHA)
    pygame.draw.rect(maske,(255,255,255,255),maske.get_rect(),border_radius=12)
    bild.blit(maske,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
    pygame.draw.rect(bild, (*akzent, 250), bild.get_rect(), 2 if aktiv or glaenzend else 1, border_radius=12)
    pygame.draw.line(bild, (*akzent,150), (13,3),(breite-14,3),1)
    return bild


def _panel(b, r, akzent=_RAND, aktiv=False, glaenzend=False):
    b.blit(_panelbild(r.w,r.h,akzent,aktiv,glaenzend),r)


@lru_cache(maxsize=3)
def _randverlauf(breite, hoehe, oben):
    bild = pygame.Surface((breite,hoehe),pygame.SRCALPHA)
    for y in range(hoehe):
        anteil = (1-y/max(1,hoehe-1)) if oben else y/max(1,hoehe-1)
        pygame.draw.line(bild, (6,22,45,round(227*anteil**1.5)), (0,y),(breite,y))
    return bild


def _diamant(b, x, y, radius, farbe, gefuellt=True):
    pygame.draw.polygon(b,farbe,[(x,y-radius),(x+radius,y),(x,y+radius),(x-radius,y)],0 if gefuellt else 1)


def _ressourcensymbol(d,b,typ,mitte,farbe):
    """Alle fünf Werte sind durch eindeutige grafische Piktogramme erkennbar."""
    x,y=mitte
    if typ==0:  # Münze
        pygame.draw.circle(b,(142,85,40),(x,y),13)
        pygame.draw.circle(b,farbe,(x,y),11)
        pygame.draw.circle(b,(255,241,165),(x,y),8,2)
        _diamant(b,x,y,4,(159,104,47))
    elif typ==1:  # Holzstapel
        for dx,dy in ((-7,1),(3,-5)):
            r=pygame.Rect(x+dx-5,y+dy-5,20,10)
            pygame.draw.rect(b,farbe,r,border_radius=4)
            pygame.draw.circle(b,(118,72,48),(r.right-5,r.centery),4,1)
            pygame.draw.line(b,(241,195,126),r.midleft,(r.right-6,r.y+2),1)
    elif typ==2:
        pygame.draw.polygon(b,(41,129,182),[(x,y-14),(x+11,y-2),(x,y+14),(x-11,y-2)])
        pygame.draw.polygon(b,farbe,[(x,y-14),(x+7,y-2),(x,y+10),(x-4,y-2)])
        pygame.draw.line(b,WEISS,(x,y-12),(x,y+9),1)
    elif typ==3:  # Essenz
        pygame.draw.circle(b,(129,91,178),(x,y),12)
        pygame.draw.circle(b,farbe,(x,y),10)
        _diamant(b,x,y,6,WEISS)
    else:
        d.stern(b,(x,y),13,True)


def _kopf(a):
    d,b,t = a.darstellung,a.zeichenflaeche,a.uebersetzung
    daten=a.speicherung.daten; typ=daten["avatar"]
    r=HAVEN_PROFIL_TASTE
    aktiv=a._hover(r); _panel(b,r,GOLD if aktiv else _RAND,aktiv)
    portr=pygame.Rect(r.x+8,r.y+8,60,60)
    d.portraet(b,portr,typ,a.zeit,reduziert=a.reduziert)
    farbe=(FARBEN_FIGUREN[typ],CYAN,GOLD)[rahmen_stufe(daten["figuren_xp"][str(typ)])]
    pygame.draw.rect(b,farbe,portr.inflate(4,4),2,border_radius=7)
    xp=spieler_xp(daten); stufe,stand,ziel=rang(xp)
    name=daten.get("spielername") or _lokal(a,"Abenteurer","Adventurer")
    _fit(d,b,name,(r.x+82,r.y+7),21,WEISS,r.w-109)
    d.text(b,t("profil.spielerrang",stufe=stufe),(r.x+82,r.y+35),14,GOLD)
    d.fortschrittsbalken(b,pygame.Rect(r.x+82,r.y+58,150,7),stand/ziel,farbe)
    _fit(d,b,f"{stand}/{ziel} "+_lokal(a,"EP","XP"),(r.x+242,r.y+51),12,_LEISE,72)
    # Ein kleines Stiftsymbol signalisiert das vorhandene Profilmenü.
    pygame.draw.line(b,GOLD,(r.right-24,r.y+18),(r.right-14,r.y+8),3)
    pygame.draw.line(b,GOLD,(r.right-24,r.y+18),(r.right-27,r.y+21),1)
    stadt=daten["stadt"]["ressourcen"]
    werte=(daten["muenzen"],*(stadt[k] for k in RESSOURCEN),f"{statis(daten)['sterne']}/60")
    namen=(_lokal(a,"Münzen","Coins"),*(t("stadt.res."+k) for k in RESSOURCEN),_lokal(a,"Sterne","Stars"))
    farben=(GOLD,(217,170,107),(108,229,255),(223,159,255),GOLD)
    for i,(wert,name,c) in enumerate(zip(werte,namen,farben)):
        r=pygame.Rect(350+148*i,16,136,68)
        _panel(b,r,_RAND)
        _ressourcensymbol(d,b,i,(r.x+22,r.y+34),c)
        _fit(d,b,name,(r.x+43,r.y+9),13,_LEISE,r.w-49)
        _fit(d,b,str(wert),(r.x+43,r.y+30),21,c,r.w-49)
    # Die Flagge bleibt an der bestehenden, globalen Sprach-Klickfläche.
    r=HAVEN_SPRACHE_TASTE;aktiv=a._hover(r);_panel(b,r,GOLD if aktiv else _RAND,aktiv)
    d.flagge(b,pygame.Rect(r.x+13,r.y+11,31,20),a.sprache.sprache)
    d.text(b,a.sprache.sprache.upper(),(r.x+83,r.centery),18,WEISS,True)


@lru_cache(maxsize=1)
def _brunnenlicht_ebene():
    return pygame.Surface((190,114),pygame.SRCALPHA)


@lru_cache(maxsize=24)
def _pollensprite(radius, alpha):
    bild=pygame.Surface((radius*2,radius),pygame.SRCALPHA)
    pygame.draw.ellipse(bild,(255,202,230,alpha),bild.get_rect())
    return bild


def _stadtlicht(a, atmos):
    """Schwebende Pollen und Brunnenlicht auf lokalen wiederverwendbaren Ebenen."""
    if a.reduziert:
        return
    b=a.zeichenflaeche; t=a.zeit
    schicht=_brunnenlicht_ebene();schicht.fill((0,0,0,0))
    rahmen=schicht.get_rect(midbottom=insel_punkt(640,393))
    for j in range(3):
        phase=(t*.36+j/3)%1
        rx=round(34+77*phase); ry=round(10+19*phase)
        r=insel_rechteck(pygame.Rect(640-rx,356-ry,rx*2,ry*2)).move(-rahmen.x,-rahmen.y)
        pygame.draw.ellipse(schicht,(139,246,255,round(95*(1-phase))),r,2)
    for j in range(17):
        phase=(t*(.22+.04*(j%3))+j*.131)%1
        x=round(640+math.sin(j*2.7+t*.65)*46*phase)
        y=round(352-88*phase)
        px,py=insel_punkt(x,y);alpha=round(150*math.sin(phase*math.pi))
        pygame.draw.circle(schicht,(178,252,255,alpha),(px-rahmen.x,py-rahmen.y),1+j%2)
    b.blit(schicht,rahmen)
    # Pollen per Sprite statt einer zusätzlichen Vollbild-Alphaebene.
    for j in range(18):
        x=round((j*193+t*(12+j%6))%BREITE)
        y=round(89+(j*127+t*(9+j%5))%(HOEHE-90))
        r=2+j%3
        alpha=round((80+j%3*30)*(1-atmos.regen*.88)/8)*8
        b.blit(_pollensprite(r,alpha),(x,y))


@lru_cache(maxsize=32)
def _gebaeudebild(d, index, stufe):
    original=d._originalbild(f"gebaeude_{index}.png")
    if original is None:
        return None
    max_w,max_h=((138,126),(146,132),(156,139),(172,144))[stufe]
    max_w,max_h=round(max_w*INSEL_X),int(max_h*INSEL_Y)
    w,h=original.get_size();mass=min(max_w/w,max_h/h)
    bild=pygame.transform.smoothscale(original,(max(1,round(w*mass)),max(1,round(h*mass))))
    if not stufe:
        # Planungsprojektion statt vorgetäuschtem fertig gebautem Gebäude.
        bild=bild.copy()
        bild.fill((165,219,255,190),special_flags=pygame.BLEND_RGBA_MULT)
        bild.set_alpha(156)
    return bild


@lru_cache(maxsize=256)
def _getoentes_bild(bild, ton, gespiegelt=False):
    """Kleine lokal getönte Spriteflächen mit ursprünglicher Transparenz."""
    if ton==(255,255,255) and not gespiegelt:
        return bild
    neu=pygame.transform.flip(bild,True,False) if gespiegelt else bild.copy()
    if ton!=(255,255,255):
        neu.fill(ton,special_flags=pygame.BLEND_RGB_MULT)
    return neu


def _spriteton(atmos):
    # Quantisierung nur bei kleinen Sprites hält den Cache bounded. Die große
    # Hintergrundfläche erhält den gleitenden RGB-Ton direkt.
    return tuple(min(255,round(x/8)*8) for x in atmos.ton)


# Positionen an den *tatsächlich gezeichneten* Fenstern und Leuchtelementen
# der sechs bestehenden Gebäudesprites; proportional zu ihrer Originalgröße.
_FENSTER = (
    (((.51,.28),(.61,.39),(.32,.54),(.60,.65),(.76,.61)),(255,187,94)),
    (((.53,.32),(.36,.43),(.69,.45),(.51,.68)),(108,210,255)),
    (((.23,.49),(.35,.52),(.53,.61),(.69,.17)),(231,126,255)),
    (((.56,.26),(.30,.47),(.77,.44),(.58,.68)),(142,195,255)),
    (((.12,.60),(.28,.62),(.72,.62),(.85,.58)),(255,207,109)),
    (((.52,.21),(.53,.60),(.34,.53),(.70,.54),(.24,.35),(.80,.35)),(166,217,255)),
)


@lru_cache(maxsize=24)
def _fenster_emission(bild, index):
    """Leuchtende Ausschnitte der bestehenden Originalfenster, weich maskiert.

    Dadurch sieht man wirklich helle Fensterstrukturen statt auf das Gebäude
    gezeichneter Punkte. Der originale Sprite-Alpha-Kanal bleibt erhalten.
    """
    w,h=bild.get_size()
    maske=pygame.Surface((w,h),pygame.SRCALPHA); maske.fill((255,255,255,0))
    for px,py in _FENSTER[index][0]:
        x,y=round(w*px),round(h*py)
        for i in range(10,0,-1):
            t=i/10
            rx=max(1,round(w*.105*t)); ry=max(1,round(h*.15*t))
            alpha=round(246*(1-t*t))
            pygame.draw.ellipse(maske,(255,255,255,alpha),(x-rx,y-ry,2*rx+1,2*ry+1))
    emission=bild.copy().convert_alpha()
    emission.blit(maske,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
    return emission


def _fensterlicht(b, index, stufe, rect, atmos, bild):
    """Nur gebaute Strukturen dürfen ihre Innenräume beleuchten."""
    staerke=min(1., atmos.nacht*1.12+atmos.daemmerung*.25)
    if not stufe or staerke <= .01:
        return
    emission=_fenster_emission(bild,index)
    emission.set_alpha(round(255*staerke))
    b.blit(emission,rect)
    fenster,farbe=_FENSTER[index]
    for j,(px,py) in enumerate(fenster):
        x=round(rect.x+rect.w*px); y=round(rect.y+rect.h*py)
        # Langsame, unmerkliche Helligkeitsvariation statt blinkender Fenster.
        puls=.94+.06*math.sin(atmos.zeit*.9+j*1.7+index) if atmos.bewegung else 1.
        lichtschein(b,farbe,(x,y),(max(9,rect.w//6),max(10,rect.h//6)),puls*staerke)


def _gebaeude_magie(b, index, stufe, rect, atmos):
    """Jedes Gebäude hat seinen eigenen ruhigen, kleinen Effekt am Motiv."""
    if not stufe or not atmos.bewegung:
        return
    t=atmos.zeit
    positionen=((.61,.28),(.51,.70),(.69,.15),(.56,.26),(.50,.26),(.52,.21))
    px,py=positionen[index]; x=round(rect.x+rect.w*px); y=round(rect.y+rect.h*py)
    farbe=_FENSTER[index][1]
    # Der Schmiedekamin schickt Funken nach oben; Heiligtum und Akademie
    # pulsieren, auf dem Markt treiben goldene Laternenlichter, die übrigen
    # magischen Bauwerke haben ein langsames Funkeln an ihrer Fassade.
    if index==2:
        for j in range(5):
            phase=(t*.42+j*.23)%1
            xp=round(x+math.sin(j+t*1.2)*7*phase);yp=round(y-phase*23)
            c=tuple(round(100+(v-100)*(1-phase)) for v in farbe)
            pygame.draw.circle(b,c,(xp,yp),1+(j==0))
    elif index in (1,5):
        puls=.28+.13*math.sin(t*(1.9 if index==1 else 1.1))
        lichtschein(b,farbe,(x,y),(16,14),puls)
    elif index==4:
        for j in range(2):
            xx=x+round((j-.5)*rect.w*.52+math.sin(t*.7+j)*2)
            yy=round(rect.y+rect.h*.61+math.cos(t*.8+j)*2)
            lichtschein(b,farbe,(xx,yy),(9,12),.36+.14*math.sin(t*.9+j))
    else:
        puls=.20+.12*math.sin(t*.95+index)
        lichtschein(b,farbe,(x,y),(12,14),puls)


@lru_cache(maxsize=12)
def _bauschatten(stufe, farbe, aktiv):
    """Weicher Bodenschatten statt einer künstlich grauen Plattform."""
    schatten=pygame.Surface((127,38),pygame.SRCALPHA)
    staerke=76 if stufe else 24
    for i in range(10,0,-1):
        mass=i/10
        w=round(124*mass); h=round(32*mass)
        alpha=round(staerke*(1-mass**2.0))
        pygame.draw.ellipse(schatten,(5,26,47,alpha),
                            (63-w//2,19-h//2,w,h))
    if aktiv:
        pygame.draw.ellipse(schatten,(*farbe,175),(3,4,121,30),1)
    return schatten


def _gebaeude(a, atmos, namensschilder=True):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    stadt=a.speicherung.daten["stadt"]
    kamerafahrt=not namensschilder or (getattr(a,"_haven_fahrt",None) is not None and atmos.bewegung)
    for i,(k,(x,y),klick) in enumerate(zip(GEBAEUDE,HAVEN_ANKER,HAVEN_GEBAEUDE_TASTEN)):
        stufe=stadt["gebaeude"][k];aktiv=not kamerafahrt and a._hover(klick)
        bereit=not kamerafahrt and bau_status(stadt,k) in ("stadt.bauen","stadt.ausbauen")
        farbe=GOLD if aktiv or bereit else CYAN if stufe else _RAND
        # Kontakt-Schatten und dezente Randmarkierung auf dem Baumotiv.
        b.blit(_bauschatten(stufe,farbe,aktiv or bereit),(x-63,y-20))
        bild=_gebaeudebild(d,i,stufe)
        if bild is not None:
            br=bild.get_rect(midbottom=(x,y))
            b.blit(_getoentes_bild(bild,_spriteton(atmos)),br)
            gebaeude_leben_zeichnen(b,i,stufe,br,atmos)
            _fensterlicht(b,i,stufe,br,atmos,bild)
            _gebaeude_magie(b,i,stufe,br,atmos)
        else:
            # Robust bei fehlenden Medien: ein deutliches Baulotsymbol bleibt.
            _diamant(b,x,y-45,19,farbe,False)
            pygame.draw.line(b,farbe,(x-8,y-45),(x+8,y-45),2)
            pygame.draw.line(b,farbe,(x,y-53),(x,y-37),2)
        # Sichtbarer Alltag ist an den tatsächlichen Ausbau gebunden.
        from spiel.haven_entwicklung import gebaeude_alltag_zeichnen
        gebaeude_alltag_zeichnen(d,b,i,stufe,x,y,atmos)
        if stufe and not a.reduziert:
            for j in range(stufe*3):
                phase=(a.zeit*.24+j*.119)%1
                px=x-40+(j*37)%81;py=round(y-11-84*phase)
                pygame.draw.circle(b,(255,228,159),(px,py),1 if j%3 else 2)
        if kamerafahrt:
            # Beschriftungen gehören zur Bedienoberfläche, nicht zu den
            # bei der Fahrt räumlich vergrößerten Fassaden.
            continue
        r=pygame.Rect(x-64,y+1,128,27);_panel(b,r,farbe,aktiv)
        _fit(d,b,t("stadt.name."+k),(x,y+9),14,WEISS,116,True)
        if not stufe:
            _fit(d,b,_lokal(a,"Bauplatz","Building plot"),(x,y+21),11,_LEISE,108,True)
            # Nur wenn genau dieser Bau möglich ist, erscheint ein Plus.
            if bereit:
                _diamant(b,r.right-13,r.y+10,7,GOLD)
                d.text(b,"+",(r.right-10,r.y+8),11,_NACHT,True)
        else:
            for j in range(3):
                _diamant(b,x-9+j*9,y+21,3,GOLD if j<stufe else (89,113,139),j<stufe)
            _fit(d,b,str(stufe)+"/3",(r.right-18,r.y+21),11,GOLD,26,True)
            if bereit:
                _diamant(b,r.x+12,r.y+25,5,_GRUEN)


@lru_cache(maxsize=8)
def _chibi(d, typ):
    """Liest sieben Personen aus einem transparenten 4×2-Spriteatlas."""
    atlas=d._originalbild("haven_chibis.png")
    if atlas is None or atlas.get_width()<240 or atlas.get_height()<120:
        return None
    w,h=atlas.get_size();spalte,reihe=typ%4,typ//4
    x1,x2=round(w*spalte/4),round(w*(spalte+1)/4)
    y1,y2=round(h*reihe/2),round(h*(reihe+1)/2)
    zelle=atlas.subsurface(pygame.Rect(x1,y1,x2-x1,y2-y1)).copy()
    rahmen=zelle.get_bounding_rect(min_alpha=128)
    if not rahmen.w or not rahmen.h:
        return None
    rahmen=rahmen.inflate(10,10).clip(zelle.get_rect())
    bild=zelle.subsurface(rahmen).copy();w,h=bild.get_size()
    # Genügend Platz für eine kurze Patrouille innerhalb der festen Klickzone.
    max_w,max_h=(42,54) if typ in (1,5) else (50,61)
    mass=min(max_w/w,max_h/h)
    return pygame.transform.smoothscale(bild,(max(1,round(w*mass)),max(1,round(h*mass))))


def _chibi_pose(typ, klick, bildgroesse, zeit, bewegt):
    """Unterschiedliche Wege, Geschwindigkeiten und Haltungen pro Gefährte.

    Die ganze Spritesilhouette bleibt in ihrem eigenen Hit-Rechteck. Die
    Bewegung wird nicht über aufeinanderfolgende Bildschirmframes integriert.
    """
    w,h=bildgroesse
    # Lesen und Pflanzenpflege sind ortsfeste Handlungen. Die Körperposen
    # bewegen Kopf/Arme; die Füße gleiten nicht über das Pflaster.
    if typ in (1,5):
        fuss=min(klick.bottom-18,max(klick.y+h+1,klick.y+round(klick.h*79/104)))
        return klick.centerx-(9 if typ==5 else 0),fuss,False
    max_dx=max(0,(klick.w-w)//2-1)
    # Aoi fließend, Yuki zurückhaltend, Hana hüpfend, Luna schwebend,
    # Ren Wache, Kai gemächlich, Akio energiegeladen. Kein gleicher Sinuslauf.
    rhythmus=(.72,.35,1.10,.42,.76,.48,1.25)[typ]
    amplitude=(1.,.51,.83,.68,1.,.83,1.)[typ]
    phase=zeit*rhythmus+typ*1.17
    if not bewegt:
        return klick.centerx, klick.y+round(klick.h*79/104), False
    dx=round(math.sin(phase)*max_dx*amplitude)
    if typ==0: dy=round(2*math.cos(phase*1.8))
    elif typ==1: dy=round(.8*math.sin(zeit*1.6))
    elif typ==2: dy=-round(4*abs(math.sin(zeit*3.1)))
    elif typ==3: dy=-round(2+2*math.cos(zeit*1.4))
    elif typ==4: dy=round(2*math.sin(zeit*3.6))
    elif typ==5: dy=round(math.sin(zeit*2.15))
    else: dy=-round(4*abs(math.sin(zeit*4.3)))
    fuss=min(klick.bottom-18,max(klick.y+h+1,klick.y+round(klick.h*79/104)+dy))
    # Ein kurzer Richtungswechsel auf dem eigenen Platz beim Umkehren.
    drehen=typ in (0,2,4,5,6) and math.cos(phase)<0
    return klick.centerx+dx,fuss,drehen


@lru_cache(maxsize=16)
def _gefaehrten_schatten(farbe=None):
    bild=pygame.Surface((50,15),pygame.SRCALPHA)
    pygame.draw.ellipse(bild,(5,25,48,105),(3,3,44,10))
    if farbe is not None:
        pygame.draw.ellipse(bild,(*farbe,225),(0,0,50,15),2)
    return bild


def aktive_ereignis_teilnehmer(a):
    """Nur sichtbare Gruppenbilder ersetzen die gewöhnlichen Alltagssprites."""
    ereignis = getattr(a, "haven_ereignisse", None)
    if ereignis is None or ereignis.aktiv is None:
        return ()
    from spiel.haven_ereignis_bilder import ereignis_verfuegbar
    if not ereignis_verfuegbar(a.darstellung, ereignis.aktiv):
        return ()
    return ereignis.teilnehmer


def _gefaehrten(a, atmos, namensschilder=True):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    avatar=a.speicherung.daten["avatar"]
    kamerafahrt=not namensschilder or (getattr(a,"_haven_fahrt",None) is not None and atmos.bewegung)
    teilnehmer = aktive_ereignis_teilnehmer(a)
    for r,typ in HAVEN_HELDEN_TASTEN:
        if typ in teilnehmer:
            continue
        aktiv=not kamerafahrt and a._hover(r);farbe=FARBEN_FIGUREN[typ]
        from spiel.haven_tagesablauf import tagesablauf_bild, tagesablauf_zeichnen
        tagesbild=tagesablauf_bild(d,typ,atmos)
        bild=tagesbild or gefaehrten_aktionsbild(d,typ,atmos.zeit,atmos.bewegung) or _chibi(d,typ)
        if tagesbild is not None:
            # Neue Tagesposen behalten den Fußanker in der ursprünglichen
            # Klickzone; Requisiten werden gemeinsam mit dem Körper gezeichnet.
            x,fuss,drehen=r.centerx,r.y+round(r.h*79/104),False
        else:
            x,fuss,drehen=_chibi_pose(typ,r,bild.get_size() if bild else (44,54),atmos.zeit,atmos.bewegung)
        schatten=_gefaehrten_schatten(farbe if not kamerafahrt and (aktiv or typ==avatar) else None)
        b.blit(schatten,(x-25,fuss-7))
        if tagesbild is not None:
            tagesablauf_zeichnen(d,b,typ,x,fuss,atmos)
        elif bild is not None:
            # Interaktive Gefährten bleiben erkennbar, auch im Nachtlicht.
            ton=tuple(min(255,round((c+(255-c)*.39*atmos.nacht)/8)*8) for c in atmos.ton)
            pose=gefaehrten_pose(_getoentes_bild(bild,ton,drehen),typ,atmos.zeit,atmos.bewegung)
            b.blit(pose,(x-pose.get_width()//2,fuss-pose.get_height()))
            gefaehrten_aktivitaet_zeichnen(d,b,typ,x,fuss,r,atmos,drehen)
        else:
            # Ein tatsächlich vorhandenes Originalportrait ist der sichere Rückfall.
            br=pygame.Rect(x-22,fuss-54,44,44)
            _panel(b,br.inflate(6,6),farbe,aktiv)
            d.portraet(b,br,typ,a.zeit,reduziert=a.reduziert)
        if not kamerafahrt and (aktiv or typ==avatar):
            nr=pygame.Rect(r.x+2,r.bottom-18,r.w-4,17)
            _panel(b,nr,farbe,aktiv)
            _fit(d,b,t("figur."+str(typ)),nr.center,12,WEISS,nr.w-8,True)


def _navigation(a):
    # Lokaler Import vermeidet eine Import-Schleife durch den Kompatibilitäts-Export.
    from spiel.weltoberflaeche import _menue_icon
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    titel=pygame.Rect(16,93,165,21)
    _panel(b,titel,GOLD)
    _fit(d,b,t("stadt.titel").upper(),titel.center,13,GOLD,titel.w-14,True)
    for i in (1,2,10,4,11,3,7,5,6,12,13,14,8):
        r=MENUE_TASTEN[i];aktiv=(i==a.fokus or a._hover(r))
        akzent=GOLD if aktiv or i in (1,10) else _RAND
        _panel(b,r,akzent,aktiv)
        pygame.draw.circle(b,(14,48,84),(r.x+25,r.centery),18)
        pygame.draw.circle(b,akzent,(r.x+25,r.centery),18,1)
        _menue_icon(b,i,r.x+25,r.centery,akzent)
        if i==12:
            # Abholbereite Expeditionen sind direkt im Haven erkennbar.
            from spiel.expeditionen import expedition_bereit
            bereit=sum(expedition_bereit(a.speicherung.daten,k) for k in range(7))
            if bereit:
                pygame.draw.circle(b,(116,231,173),(r.x+39,r.y+10),8)
                d.text(b,str(bereit),(r.x+39,r.y+10),12,(7,36,55),True)
        text=t(MENUE_SCHLUESSEL[i])
        # Längere Beschriftungen bewusst auf zwei Zeilen statt winziger Schrift.
        breite=r.w-53;groesse=16
        if d.schrift(groesse).size(text)[0] <= breite:
            d.text(b,text,(r.x+49,r.y+17),groesse,WEISS)
        else:
            woerter=text.split(); trennungen=[(" ".join(woerter[:j])," ".join(woerter[j:])) for j in range(1,len(woerter))]
            passend=min(trennungen,key=lambda p:max(d.schrift(groesse).size(z)[0] for z in p)) if trennungen else None
            if passend and max(d.schrift(groesse).size(z)[0] for z in passend)<=breite:
                d.text(b,passend[0],(r.x+49,r.y+8),groesse,WEISS)
                d.text(b,passend[1],(r.x+49,r.y+28),groesse,WEISS)
            else:
                _fit(d,b,text,(r.x+49,r.y+17),groesse,WEISS,breite)


def _dialog(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    typ=a.speicherung.daten["avatar"] if a.reduziert else int(a.zeit//9)%7
    # Beim Zeigen auf eine Person spricht diese; keinerlei Veränderung des Profils.
    typ=next((k for r,k in HAVEN_HELDEN_TASTEN if k not in aktive_ereignis_teilnehmer(a) and a._hover(r)),typ)
    farbe=FARBEN_FIGUREN[typ];r=_DIALOG
    _panel(b,r,farbe)
    pr=pygame.Rect(r.x+8,r.y+8,90,90)
    d.portraet(b,pr,typ,a.zeit,reduziert=a.reduziert)
    _fit(d,b,t("figur."+str(typ)),(r.x+109,r.y+8),19,farbe,133)
    _fit(d,b,t("figur.rolle."+str(typ)),(r.x+255,r.y+12),13,_LEISE,251)
    from spiel.haven_gruesse import begruessung
    phase=havenatmosphaere(a.zeit,a.reduziert,getattr(a,"_haven_tageszeit",None)).phase
    zeile=begruessung(a.speicherung.daten,typ,a.sprache.sprache,phase,
                      0 if a.reduziert else int(a.zeit//63)%2)
    d.text_umgebrochen(b,zeile,(r.x+110,r.y+37),r.w-122,15,WEISS)


def _begegnung(a):
    """Persönliche Einladung zum Bindungsportal, ohne automatische Belohnung."""
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    r=HAVEN_BEGEGNUNG_TASTE; typ=begegnung_typ(a); farbe=FARBEN_FIGUREN[typ]
    neu=begegnung_verfuegbar(a.speicherung.daten,typ)
    aktiv=a._hover(r); _panel(b,r,farbe,aktiv)
    titel=_lokal(a,"BEGEGNUNG","ENCOUNTER") if neu else _lokal(a,"GEFÄHRTE","COMPANION")
    _fit(d,b,titel,(r.centerx,r.y+13),12,farbe,r.w-12,True)
    pr=pygame.Rect(r.x+10,r.y+29,46,46)
    d.portraet(b,pr,typ,a.zeit,reduziert=a.reduziert)
    pygame.draw.rect(b,farbe,pr.inflate(2,2),1,border_radius=4)
    _fit(d,b,t("figur."+str(typ)),(r.x+65,r.y+43),19,WEISS,r.w-71)
    einladung=(_lokal(a,*GEFAEHRTEN[typ].begegnungen[bindung_stufe(a.speicherung.daten,typ)].titel)
               if neu else _lokal(a,"Erinnerungen ansehen","View memories"))
    # Ein langer Szenentitel kann zwei Zeilen beanspruchen, ohne die Taste
    # oder den Namen zu überdecken. Er bezeichnet immer die tatsächliche Szene.
    if d.schrift(12).size(einladung)[0] <= r.w-13:
        _fit(d,b,einladung,(r.centerx,r.y+91),13,_LEISE,r.w-13,True)
    else:
        woerter=einladung.split()
        paare=[(" ".join(woerter[:i])," ".join(woerter[i:])) for i in range(1,len(woerter))]
        paar=min(paare,key=lambda p:max(d.schrift(12).size(z)[0] for z in p)) if paare else (einladung,"")
        for i,zeile in enumerate(paar):
            _fit(d,b,zeile,(r.centerx,r.y+85+14*i),12,_LEISE,r.w-13,True)
    taste=pygame.Rect(r.x+9,r.bottom-42,r.w-18,33)
    _panel(b,taste,farbe,aktiv,True)
    aktion=_lokal(a,"Treffen · B", "Meet · B") if neu else _lokal(a,"Besuchen · B", "Visit · B")
    _fit(d,b,aktion,(taste.centerx-7,taste.centery),17,WEISS,taste.w-27,True)
    pygame.draw.lines(b,farbe,False,[(taste.right-19,taste.centery-5),(taste.right-13,taste.centery),(taste.right-19,taste.centery+5)],2)


_TAGSPHASEN={"tag":("Tag","Day"),"abend":("Abend","Dusk"),"nacht":("Nacht","Night"),"morgen":("Morgengrauen","Dawn")}
_WETTER={"klar":("Klar","Clear"),"wind":("Blütenwind","Petal breeze"),"regen":("Regenschauer","Rain shower")}


def _wetter_tafel(a, atmos):
    d,b=a.darstellung,a.zeichenflaeche;r=_WETTER_TAFEL
    farbe=(222,185,255) if atmos.nacht>.5 else GOLD
    _panel(b,r,farbe)
    x,y=r.x+21,r.centery
    if atmos.nacht>.5:
        pygame.draw.circle(b,(193,221,255),(x,y),10)
        pygame.draw.circle(b,(12,43,73),(x+5,y-4),9)
    else:
        pygame.draw.circle(b,GOLD,(x,y),6)
        for i in range(8):
            phi=i*math.tau/8
            pygame.draw.line(b,GOLD,(x+round(8*math.cos(phi)),y+round(8*math.sin(phi))),
                              (x+round(11*math.cos(phi)),y+round(11*math.sin(phi))),1)
    text=_lokal(a,*_TAGSPHASEN[atmos.phase])+"  ·  "+_lokal(a,*_WETTER[atmos.wetter])
    _fit(d,b,text,(r.centerx+2,y),15,WEISS,r.w-68,True)
    x=r.right-22
    if atmos.wetter=="regen":
        for dx,dy in ((-7,-3),(0,0),(7,-5)):
            pygame.draw.line(b,(152,219,255),(x+dx+3,y+dy-5),(x+dx-2,y+dy+6),2)
    elif atmos.wetter=="wind":
        for dx,dy in ((-7,-3),(0,4),(3,-5)):
            pygame.draw.ellipse(b,(248,174,205),(x+dx-3,y+dy-2,7,4))
    else:
        _diamant(b,x,y,6,farbe)


def _untere_tasten(a):
    from spiel.weltoberflaeche import _menue_icon
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    daten=a.speicherung.daten
    stufen=daten["stadt"]["gebaeude"]
    r=MENUE_TASTEN[9];aktiv=a.fokus==9 or a._hover(r)
    _panel(b,r,GOLD,aktiv,True)
    _menue_icon(b,9,r.x+34,r.y+41,GOLD)
    _fit(d,b,_lokal(a,"Stadt verwalten","Manage city"),(r.x+64,r.y+12),23,WEISS,r.w-78)
    gebaut=sum(stufen[k]>0 for k in GEBAEUDE)
    text=f"{gebaut}/6 "+_lokal(a,"Gebäude","buildings")
    bereit=sum(bau_status(daten["stadt"],k) in ("stadt.bauen","stadt.ausbauen") for k in GEBAEUDE)
    if bereit:
        text+=f"  ·  {bereit} "+_lokal(a,"Bau möglich","ready")
    _fit(d,b,text,(r.x+64,r.y+51),15,GOLD,r.w-78)
    r=MENUE_TASTEN[0];aktiv=a.fokus==0 or a._hover(r)
    _panel(b,r,GOLD,aktiv,True)
    # Ein Sternkompass kennzeichnet den wichtigsten Weg aus der Stadt.
    d.stern(b,(r.x+37,r.y+41),23,True,False)
    titel=_lokal(a,"Abenteuer fortsetzen","Continue adventure") if daten["abgeschlossen"] else _lokal(a,"Abenteuer starten","Start adventure")
    _fit(d,b,titel,(r.x+71,r.y+12),24,WEISS,r.w-105)
    _fit(d,b,f"Level {min(20,daten['freigeschaltet'])}  ·  "+t("menue.fortschritt",fortschritt=len(daten["abgeschlossen"])),(r.x+71,r.y+51),15,GOLD,r.w-101)
    for j in range(2):
        x=r.right-24+j*9;y=r.centery
        pygame.draw.lines(b,WEISS,False,[(x-5,y-7),(x+2,y),(x-5,y+7)],2)
    if not a.reduziert:
        # Nur ein dünner, gelegentlicher Lichtlauf an der Kante, kein Textflackern.
        x=r.x+13+int(a.zeit*48)%(r.w-39)
        pygame.draw.line(b,(255,245,197),(x,r.y+3),(x+15,r.y+3),2)


def zeichne_haven_welt(a, atmos=None, namensschilder=True):
    """Gemeinsame lebendige Stadtbühne für Hauptmenü und Nahansichten.

    Im Rundgang werden nur die Welt, keine Bedienelemente gerendert.
    Alle Daten kommen weiterhin aus dem aktiven Profil.
    """
    d,b=a.darstellung,a.zeichenflaeche
    d.zeit=a.zeit;d.reduziert=a.reduziert
    if atmos is None:
        atmos=havenatmosphaere(a.zeit,a.reduziert,getattr(a,"_haven_tageszeit",None))
    b.fill(_NACHT)
    tiefe=zeichne_tiefenbuehne(a,atmos)
    if not tiefe:
        d.hintergrund(b,a.zeit,a.reduziert,"himmel")
        d.bild(b,"stadt.jpg",INSEL_BEREICH)
        himmel_zeichnen(b,atmos)
    if tiefe:
        wasser_zeichnen(b,atmos)
        astrallicht_zeichnen(b,atmos)
    # Nur die Hauptmenü-HUDs brauchen einen gedämpften Bildrand.
    if namensschilder:
        b.blit(_randverlauf(BREITE,114,True),(0,0))
        b.blit(_randverlauf(BREITE,145,False),(0,HOEHE-145))
    _stadtlicht(a,atmos)
    # Bewohner gehen auf dem Stadtboden hinter Fassaden und interaktiven
    # Namensschildern entlang, nicht über die Gebäude hinweg.
    from spiel.haven_bevoelkerung import bevoelkerung_zeichnen, vordergrundverkehr_zeichnen
    bevoelkerung_zeichnen(d,b,atmos)
    _gebaeude(a,atmos,namensschilder)
    entwicklung=getattr(a,"haven_entwicklung",None)
    if entwicklung is not None:
        entwicklung.welt_zeichnen(d,b,atmos)
    _gefaehrten(a,atmos,namensschilder)
    if aktive_ereignis_teilnehmer(a):
        from spiel.haven_ereignis_bilder import ereignis_zeichnen
        e = a.haven_ereignisse
        ereignis_zeichnen(d,b,atmos,e.aktiv,e.zeit)
    # Gelegentliche Überflüge liegen auch vor den Inselbewohnern,
    # aber immer hinter Wetter, Namensdialogen und Navigation.
    vordergrundverkehr_zeichnen(d,b,atmos)
    wetter_zeichnen(b,atmos)
    return atmos


def zeichne_hauptmenue(a):
    """Zeichnet die spielbare Stadt ohne Änderungen an Spielzustand oder Save."""
    b=a.zeichenflaeche
    atmos=zeichne_haven_welt(a)
    # Kamerafahrten komponieren nur die sichtbare Spielwelt. Die vom
    # App-Controller während der Fahrt gesperrten Klickzonen bleiben logisch
    # unverändert; alle HUD-Elemente werden darüber statisch gezeichnet.
    fahrt=getattr(a,"_haven_fahrt",None)
    if fahrt is not None and atmos.bewegung:
        fahrt.zeichne(b,atmos.zeit)
    _navigation(a)
    _kopf(a)
    _dialog(a)
    _begegnung(a)
    _wetter_tafel(a,atmos)
    _untere_tasten(a)
