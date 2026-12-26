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

# Die 12 Indizes bleiben gegenüber dem bisherigen Hauptmenü unverändert.
MENUE_TASTEN = (
    pygame.Rect(898, 622, 366, 82),  # Abenteuer fortsetzen
    pygame.Rect(16, 119, 165, 54),   # Weltenkarte
    pygame.Rect(16, 180, 165, 54),   # Helden und Talente
    pygame.Rect(1099, 119, 165, 54), # Missionen
    pygame.Rect(16, 302, 165, 54),   # Shop
    pygame.Rect(1099, 241, 165, 54), # Bestenliste
    pygame.Rect(1099, 302, 165, 54), # Einstellungen
    pygame.Rect(1099, 180, 165, 54), # Spielmodi
    pygame.Rect(1099, 363, 165, 54), # Beenden
    pygame.Rect(550, 622, 330, 82),  # Stadt verwalten
    pygame.Rect(16, 241, 165, 54),   # Astral-Akademie (Unterricht)
    pygame.Rect(16, 363, 165, 54),   # Archiv
)
MENUE_SCHLUESSEL = (
    "menue.start", "menue.weltkarte", "menue.sammlung", "menue.missionen_kurz",
    "menue.shop", "menue.bestliste", "menue.einstellungen", "modus.titel",
    "menue.beenden", "menue.stadt", "menue.akademie", "menue.archiv",
)
HAVEN_PROFIL_TASTE = pygame.Rect(16, 12, 322, 76)
HAVEN_SPRACHE_TASTE = pygame.Rect(1110, 30, 124, 42)
# Anker in der bestehenden Reihenfolge: Rathaus, Heiligtum, Schmiede,
# Bibliothek, Markt, Akademie. Die Stadtansicht erhält denselben Index.
HAVEN_ANKER = ((642, 236), (642, 530), (1010, 236),
              (1010, 530), (302, 530), (302, 236))
HAVEN_GEBAEUDE_TASTEN = tuple(pygame.Rect(x-88, y-144, 176, 179)
                             for x,y in HAVEN_ANKER)
# Jeder Gefährte bleibt mit seinem Bild auch beim sanften Umherwandern in
# seiner festen Klickzone; die UI braucht keine nachlaufende Kollisionslogik.
HAVEN_HELDEN_TASTEN = tuple((pygame.Rect(x-43, y-80, 86, 104), typ)
                           for typ,(x,y) in enumerate(((435,480),(445,223),(507,362),
                                                       (635,362),(781,362),(824,225),(840,482))))
HAVEN_EXTRA = ()
_SZENE = pygame.Rect(0, 70, BREITE, HOEHE-70)
_DIALOG = pygame.Rect(16, 598, 516, 106)

_NACHT = (12, 33, 65)
_LEISE = (183, 216, 233)
_GRUEN = (129, 244, 191)
_RAND = (118, 189, 215)


def _lokal(a, deutsch, englisch):
    return deutsch if a.sprache.sprache == "de" else englisch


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
    d.text(b,t("profil.rang",stufe=stufe),(r.x+82,r.y+35),14,GOLD)
    d.fortschrittsbalken(b,pygame.Rect(r.x+82,r.y+58,150,7),stand/ziel,farbe)
    _fit(d,b,f"{stand}/{ziel} XP",(r.x+242,r.y+51),12,_LEISE,72)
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


def _stadtlicht(a):
    """Schwebende Pollen und ein atmender Brunnen, ohne Blitzlicht oder Zufall."""
    if a.reduziert:
        return
    b=a.zeichenflaeche; t=a.zeit
    schicht=pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA)
    for j in range(3):
        phase=(t*.36+j/3)%1
        rx=round(34+77*phase); ry=round(10+19*phase)
        pygame.draw.ellipse(schicht,(139,246,255,round(95*(1-phase))),
                            (640-rx,356-ry,rx*2,ry*2),2)
    for j in range(17):
        phase=(t*(.22+.04*(j%3))+j*.131)%1
        x=round(640+math.sin(j*2.7+t*.65)*46*phase)
        y=round(352-88*phase)
        alpha=round(150*math.sin(phase*math.pi))
        pygame.draw.circle(schicht,(178,252,255,alpha),(x,y),1+j%2)
    for j in range(34):
        x=round((j*193+t*(12+j%6))%BREITE)
        y=round(89+(j*127+t*(9+j%5))%(HOEHE-90))
        r=2+j%3
        pygame.draw.ellipse(schicht,(255,202,230,110+j%3*35),(x,y,r*2,r))
    b.blit(schicht,(0,0))


@lru_cache(maxsize=32)
def _gebaeudebild(d, index, stufe):
    original=d._originalbild(f"gebaeude_{index}.png")
    if original is None:
        return None
    max_w,max_h=((138,126),(146,132),(156,139),(172,144))[stufe]
    w,h=original.get_size();mass=min(max_w/w,max_h/h)
    bild=pygame.transform.smoothscale(original,(max(1,round(w*mass)),max(1,round(h*mass))))
    if not stufe:
        # Planungsprojektion statt vorgetäuschtem fertig gebautem Gebäude.
        bild=bild.copy()
        bild.fill((165,219,255,190),special_flags=pygame.BLEND_RGBA_MULT)
        bild.set_alpha(156)
    return bild


def _gebaeude(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    stadt=a.speicherung.daten["stadt"]
    for i,(k,(x,y),klick) in enumerate(zip(GEBAEUDE,HAVEN_ANKER,HAVEN_GEBAEUDE_TASTEN)):
        stufe=stadt["gebaeude"][k];aktiv=a._hover(klick)
        bereit=bau_status(stadt,k) in ("stadt.bauen","stadt.ausbauen")
        farbe=GOLD if aktiv or bereit else CYAN if stufe else _RAND
        sockel=pygame.Surface((172,46),pygame.SRCALPHA)
        pygame.draw.ellipse(sockel,(4,34,61,106 if stufe else 39),(4,7,164,34))
        pygame.draw.ellipse(sockel,(*farbe,185 if aktiv or bereit else 100),(4,7,164,34),2 if aktiv else 1)
        b.blit(sockel,(x-86,y-28))
        bild=_gebaeudebild(d,i,stufe)
        if bild is not None:
            b.blit(bild,(x-bild.get_width()//2,y-bild.get_height()))
        else:
            # Robust bei fehlenden Medien: ein deutliches Baulotsymbol bleibt.
            _diamant(b,x,y-54,24,farbe,False)
            pygame.draw.line(b,farbe,(x-10,y-54),(x+10,y-54),3)
            pygame.draw.line(b,farbe,(x,y-64),(x,y-44),3)
        if stufe and not a.reduziert:
            for j in range(stufe*3):
                phase=(a.zeit*.24+j*.119)%1
                px=x-54+(j*37)%109;py=round(y-13-102*phase)
                pygame.draw.circle(b,(255,228,159),(px,py),1 if j%3 else 2)
        r=pygame.Rect(x-86,y+1,172,33);_panel(b,r,farbe,aktiv)
        _fit(d,b,t("stadt.name."+k),(x,y+11),14,WEISS,156,True)
        if not stufe:
            _fit(d,b,_lokal(a,"Bauplatz","Building plot"),(x,y+25),11,_LEISE,148,True)
            # Nur wenn genau dieser Bau möglich ist, erscheint ein Plus.
            if bereit:
                _diamant(b,r.right-13,r.y+10,7,GOLD)
                d.text(b,"+",(r.right-13,r.y+10),12,_NACHT,True)
        else:
            for j in range(3):
                _diamant(b,x-11+j*11,y+25,4,GOLD if j<stufe else (89,113,139),j<stufe)
            _fit(d,b,str(stufe)+"/3",(r.right-21,r.y+24),11,GOLD,37,True)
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
    max_w,max_h=(59,66) if typ in (1,5) else (73,80)
    mass=min(max_w/w,max_h/h)
    return pygame.transform.smoothscale(bild,(max(1,round(w*mass)),max(1,round(h*mass))))


def _gefaehrten(a):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    avatar=a.speicherung.daten["avatar"]
    for r,typ in HAVEN_HELDEN_TASTEN:
        aktiv=a._hover(r);farbe=FARBEN_FIGUREN[typ]
        # Kleine, flüssige individuelle Versätze innerhalb derselben Klickzone.
        zeit=0 if a.reduziert else a.zeit
        dx=0 if a.reduziert else round(math.sin(zeit*.72+typ*1.7)*5)
        dy=0 if a.reduziert else round(math.sin(zeit*3.1+typ*.85)*2)
        x=r.centerx+dx;fuss=r.y+80+dy
        schatten=pygame.Surface((66,18),pygame.SRCALPHA)
        pygame.draw.ellipse(schatten,(5,25,48,105),(3,3,60,12))
        if aktiv or typ==avatar:
            pygame.draw.ellipse(schatten,(*farbe,225),(0,0,66,18),2)
        b.blit(schatten,(x-33,fuss-8))
        bild=_chibi(d,typ)
        if bild is not None:
            b.blit(bild,(x-bild.get_width()//2,fuss-bild.get_height()))
        else:
            # Ein tatsächlich vorhandenes Originalportrait ist der sichere Rückfall.
            br=pygame.Rect(x-29,fuss-66,58,58)
            _panel(b,br.inflate(6,6),farbe,aktiv)
            d.portraet(b,br,typ,a.zeit,reduziert=a.reduziert)
        if aktiv or typ==avatar:
            nr=pygame.Rect(r.x+3,r.bottom-23,r.w-6,21)
            _panel(b,nr,farbe,aktiv)
            _fit(d,b,t("figur."+str(typ)),nr.center,13,WEISS,nr.w-8,True)


def _navigation(a):
    # Lokaler Import vermeidet eine Import-Schleife durch den Kompatibilitäts-Export.
    from spiel.weltoberflaeche import _menue_icon
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    titel=pygame.Rect(16,93,165,21)
    _panel(b,titel,GOLD)
    _fit(d,b,t("stadt.titel").upper(),titel.center,13,GOLD,titel.w-14,True)
    for i in (1,2,10,4,11,3,7,5,6,8):
        r=MENUE_TASTEN[i];aktiv=(i==a.fokus or a._hover(r))
        akzent=GOLD if aktiv or i in (1,10) else _RAND
        _panel(b,r,akzent,aktiv)
        pygame.draw.circle(b,(14,48,84),(r.x+25,r.centery),18)
        pygame.draw.circle(b,akzent,(r.x+25,r.centery),18,1)
        _menue_icon(b,i,r.x+25,r.centery,akzent)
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
    typ=next((k for r,k in HAVEN_HELDEN_TASTEN if a._hover(r)),typ)
    farbe=FARBEN_FIGUREN[typ];r=_DIALOG
    _panel(b,r,farbe)
    pr=pygame.Rect(r.x+8,r.y+8,90,90)
    d.portraet(b,pr,typ,a.zeit,reduziert=a.reduziert)
    _fit(d,b,t("figur."+str(typ)),(r.x+109,r.y+8),19,farbe,133)
    _fit(d,b,t("figur.rolle."+str(typ)),(r.x+255,r.y+12),13,_LEISE,251)
    zeile=a.narrativ.menuezeile(typ)
    d.text_umgebrochen(b,zeile,(r.x+110,r.y+37),r.w-122,15,WEISS)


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


def zeichne_hauptmenue(a):
    """Zeichnet die spielbare Stadt ohne Änderungen an Spielzustand oder Save."""
    d,b=a.darstellung,a.zeichenflaeche
    d.zeit=a.zeit;d.reduziert=a.reduziert
    b.fill(_NACHT)
    if not d.bild(b,"stadt.jpg",_SZENE):
        d.hintergrund(b,a.zeit,a.reduziert,"himmel")
    # Gedämpfte obere und untere Kante lassen die Szene zwischen den HUDs frei.
    b.blit(_randverlauf(BREITE,114,True),(0,0))
    b.blit(_randverlauf(BREITE,145,False),(0,HOEHE-145))
    _stadtlicht(a)
    _gebaeude(a)
    _gefaehrten(a)
    _navigation(a)
    _kopf(a)
    _dialog(a)
    _untere_tasten(a)
