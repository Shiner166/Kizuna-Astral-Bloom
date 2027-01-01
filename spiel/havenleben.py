"""Lokale Materialanimation und Stadtleben der Astral-Haven-Insel.

Die original illustrierte Insel bleibt die feste räumliche Referenz.
Blütenkronen, Banner und Wasser werden *im Renderer* jeweils lokal verformt;
nur deren Pixel bewegen sich, nicht die Geometrie der sechs Bauplätze.
Alle Requisiten und Tätigkeiten sind zeitabhängig und rein dekorativ.
"""
from collections import OrderedDict
from functools import lru_cache
import math

import numpy as np
import pygame

from spiel.haven_25d import INSEL_BEREICH
from spiel.havenatmosphaere import lichtschein

REQUISITEN_DATEI = "haven_aktivitaeten.png"
AKTIONS_DATEI = "haven_aktionsposen.png"
# Die Quellkoordinaten entsprechen der bestätigten Originalillustration.
_QUELLE_W, _QUELLE_H = 1671, 941

AKTIVITAETEN = (
    ("Gezeitenmagie üben", "Practicing tide magic"),
    ("Kristallchroniken studieren", "Studying crystal chronicles"),
    ("Die Blumen gießen", "Watering the flowers"),
    ("Sternbilder lesen", "Reading the constellations"),
    ("Mit der Dämmerungsklinge trainieren", "Practicing with the twilight blade"),
    ("Einen jungen Baum pflegen", "Tending a young tree"),
    ("Den kleinen Phönix trainieren", "Training the little phoenix"),
)


def aktivitaet_text(typ, sprache, phase=None):
    """Bilinguale Beschreibung der jeweils sichtbaren Alltagstätigkeit."""
    return AKTIVITAETEN[typ][0 if sprache == "de" else 1]


def _ort(x, y):
    return (INSEL_BEREICH.x + round(x*INSEL_BEREICH.w/_QUELLE_W),
            INSEL_BEREICH.y + round(y*INSEL_BEREICH.h/_QUELLE_H))


def _rechteck(x, y, w, h):
    p = _ort(x,y)
    q = _ort(x+w,y+h)
    return pygame.Rect(p[0],p[1],q[0]-p[0],q[1]-p[1])


# Die Kronen und die herabhängenden Banner sind verschiedene Materialien.
# Rahmenbereiche liegen ausschließlich an den bereits vorhandenen Motiven.
_BLUETEN = ((0,0,500,165),(54,338,325,129),(1380,457,285,142),
           (1472,240,142,100))
_BANNER = ((270,289,34,72),(552,270,32,83),(1100,271,37,80),
           (1383,309,39,66))
_WASSER = ((112,263,58,139),(76,459,59,132),(479,781,88,152),
           (913,792,81,141),(1111,749,99,184),(1530,334,69,137),
           (1005,125,47,80))
# Die hellen Turbulenzen in den beiden Brückenbecken sowie dem Brunnen.
_TEICHE = ((290,458,253,43),(1063,510,163,45),(764,422,161,49))


@lru_cache(maxsize=64)
def _raster(breite, hoehe, material):
    x,y = np.meshgrid(np.arange(breite,dtype=np.float32),
                     np.arange(hoehe,dtype=np.float32), indexing="ij")
    u=x/max(1,breite-1); v=y/max(1,hoehe-1)
    # Nahtloser Übergang in die unveränderte Umgebung; kein bewegter
    # rechteckiger Bildausschnitt. Stoff ist zusätzlich oben fest vernäht.
    if material == "stoff":
        gewicht = np.maximum(0.,np.sin(np.pi*u))**.7 * np.sin(np.pi*v/2)**1.4
        gewicht *= np.minimum(1., (1.-v)*8.)
    else:
        gewicht = np.maximum(0.,np.sin(np.pi*u))**.67 * np.maximum(0.,np.sin(np.pi*v))**.7
    return x,y,gewicht.astype(np.float32),x.astype(np.intp),y.astype(np.intp)


# 25 lokale Material-Keyframes pro Sekunde, unabhängig vom Hauptloop.
# Der Cache speichert pro Gebiet nur den letzten Originalausschnitt und
# das zugehörige Ergebnis. Ein transparenter Rand über neuem Himmel,
# ein Beleuchtungswechsel oder eine andere Bebauung erzwingt Neuberechnung.
# Die Renderfolge bleibt daher deterministisch, auch nach einem Profilwechsel.
_MATERIAL_CACHE = OrderedDict()


def _verformen(pix, r, zeit, wind, material, serienindex):
    """Bilineare Texturabtastung in einer kleinen, begrenzten Stadtregion."""
    if r.w < 3 or r.h < 3:
        return
    ausschnitt = pix[r.x:r.right,r.y:r.bottom]
    zeit=math.floor(zeit*25)/25
    wind=round(wind*16)/16
    schluessel=(r.x,r.y,r.w,r.h,material,serienindex)
    alt=_MATERIAL_CACHE.get(schluessel)
    if alt is not None and alt[0]==zeit and alt[1]==wind and np.array_equal(ausschnitt,alt[2]):
        ausschnitt[:]=alt[3]
        _MATERIAL_CACHE.move_to_end(schluessel)
        return
    quelle = ausschnitt.copy()
    x,y,gewicht,xi,yi = _raster(r.w,r.h,material)
    phase=serienindex*1.63
    if material == "wasser":
        # Wandernde Wellenberge folgen dem tatsächlichen Gefälle statt
        # das ganze Wasserbecken oder den Felsen zu verschieben.
        delta=(3.9*np.sin(y*.19-zeit*7.9+phase+x*.14)
               +1.4*np.sin(y*.39-zeit*10.6+x*.23))*gewicht
        pos=np.clip(y+delta,0,r.h-1)
        # Fallendes Wasser enthält schon sehr feine turbulente Körnung;
        # eine scharf abgetastete Verschiebung erhält dessen Glitzern.
        # Seide und Blüten bekommen dagegen weiterhin Subpixelinterpolation.
        neu=quelle[xi,np.rint(pos).astype(np.intp)]
    else:
        if material=="stoff":
            delta=(2.7+3.0*wind)*np.sin(zeit*3.1+y*.18+phase)*gewicht
        elif material=="teich":
            delta=2.8*np.sin(zeit*5.7-y*.31+x*.072+phase)*gewicht
        else:
            delta=((4.5+3.7*wind)*np.sin(zeit*1.4+y*.075+phase)
                   +.9*np.sin(zeit*2.7+x*.07))*gewicht
        pos=np.clip(x+delta,0,r.w-1)
        links=pos.astype(np.intp)
        anteil=((pos-links)*256).astype(np.uint16)[...,None]
        neu=(quelle[links,yi].astype(np.uint16)*(256-anteil)
             +quelle[np.minimum(links+1,r.w-1),yi].astype(np.uint16)*anteil)>>8
    ergebnis=neu.astype(np.uint8)
    ausschnitt[:]=ergebnis
    _MATERIAL_CACHE[schluessel]=(zeit,wind,quelle,ergebnis)
    _MATERIAL_CACHE.move_to_end(schluessel)
    if len(_MATERIAL_CACHE)>96:
        _MATERIAL_CACHE.popitem(last=False)


def _wasserfauna(b, atmos):
    """Winzige, im Becken verbleibende Koi mit bewegtem Schwanz und Bugwelle."""
    t=atmos.zeit
    # Ellipsen liegen innerhalb der bemalten Wasserflächen, nie auf der Brücke.
    for i,(qx,qy,rx,ry) in enumerate(((370,482,62,11),(438,479,44,12),(1146,537,42,12),(1197,528,34,8))):
        phase=t*(.65+i*.07)+i*2.19
        x,y=_ort(qx+math.cos(phase)*rx,qy+math.sin(phase)*ry)
        richt=1 if -math.sin(phase)>0 else -1
        tail=round(math.sin(t*11+i)*1.8)
        farbe=((255,211,134),(242,246,223),(255,167,119),(197,247,233))[i]
        farbe=tuple(round(c*(.65+.35*(1-atmos.nacht))) for c in farbe)
        pygame.draw.ellipse(b,farbe,(x-3,y-1,7,3))
        pygame.draw.polygon(b,farbe,[(x-richt*2,y),(x-richt*5,y-2+tail),(x-richt*5,y+2+tail)])
        pygame.draw.line(b,(170,231,236),(x+3*richt,y),(x+6*richt,y-1),1)
    # Die Goldreflexe der Laternen wandern mit der Oberflächenströmung.
    for i,(qx,qy,rx,ry) in enumerate(((410,480,88,11),(1145,536,60,8),(832,452,70,6))):
        for j in range(5):
            p=(t*.36+j*.2+i*.19)%1
            x,y=_ort(qx+(p-.5)*rx*2,qy+math.sin(p*math.tau+i)*ry)
            strecke=2+round(5*math.sin(math.pi*p))
            c=(151+round(62*math.sin(math.pi*p)),218,230)
            pygame.draw.aaline(b,c,(x-strecke,y),(x+strecke,y))


def _schmetterlinge(b, atmos):
    """Schmetterlinge an Blütengruppen; einzelne Flügel schlagen unabhängig."""
    t=atmos.zeit
    for i,(cx,cy) in enumerate(((358,526),(1055,485),(1345,651),(645,648))):
        phase=t*(.83+i*.10)+i*1.91
        x,y=_ort(cx+math.sin(phase)*34,cy+math.cos(phase*.82)*19)
        spann=1+round(3*abs(math.sin(t*8.6+i)))
        f=((255,179,207),(245,227,155),(155,228,247),(255,202,233))[i]
        pygame.draw.ellipse(b,f,(x-spann,y-2,spann,3))
        pygame.draw.ellipse(b,f,(x+1,y-2,spann,3))
        pygame.draw.line(b,(39,82,96),(x,y-1),(x,y+2))
        if atmos.nacht>.15:
            lichtschein(b,f,(x,y),(8,8),atmos.nacht*.42)


@lru_cache(maxsize=1)
def _brunnen_schicht():
    return pygame.Surface((150,72),pygame.SRCALPHA)


def _brunnen_zeichnen(b,atmos):
    # Die sechs Wasserbögen entspringen dem realen Fontänensockel und
    # treffen in das bemalte untere Becken. Ein eigener lokaler Layer hält
    # die Wasserreflexe auch vor dem hellen Stein weich und transparent.
    cx,cy=_ort(835,421)
    schicht=_brunnen_schicht();schicht.fill((0,0,0,0))
    t=atmos.zeit
    for j in range(6):
        seite=1 if j<3 else -1
        radius=(22,36,49)[j%3]
        for i in range(6):
            p=(t*1.12+i/6+j*.11)%1
            q=max(0.,p-.11)
            def punkt(f):
                return (round(75+seite*(7+radius*f)),
                        round(27-15*math.sin(math.pi*f)+14*f))
            a,z=punkt(q),punkt(p)
            alpha=round((.68+.32*(1-atmos.nacht))*150*math.sin(math.pi*p))
            pygame.draw.aaline(schicht,(161,239,255,alpha),a,z)
            pygame.draw.circle(schicht,(215,250,255,alpha),(z[0],z[1]),1)
        p=(t*.92+j*.14)%1
        x=75+seite*(7+radius); y=42
        rx=2+round(p*7)
        pygame.draw.ellipse(schicht,(159,239,249,round(90*(1-p))),(x-rx,y-2,rx*2,4),1)
    b.blit(schicht,(cx-75,cy-27))


def _stadtlaternen(b,atmos):
    # Warmes Licht beleuchtet die echte Umgebung der gemalten Laterne.
    if atmos.nacht < .1 and atmos.daemmerung < .15:
        return
    for i,(qx,qy) in enumerate(((455,151),(677,347),(992,347),(292,495),
                              (625,665),(1105,656),(1360,460),(170,627))):
        x,y=_ort(qx,qy)
        leuchten=(.13+.66*atmos.nacht+.20*atmos.daemmerung)*(.9+.1*math.sin(atmos.zeit*2.1+i*2.1))
        lichtschein(b,(255,202,116),(x,y),(13,17),leuchten)


def insel_leben_zeichnen(b, atmos):
    """Animiert die bemalte Insel selbst; kein Vollbild-Zoom und kein RNG."""
    if not atmos.bewegung:
        return
    # Die lockbare Bildschirmfläche ist pro Material nur wenige tausend
    # Pixel groß; der originale PNG-Datensatz wird niemals verändert.
    pix=pygame.surfarray.pixels3d(b)
    try:
        for i,region in enumerate(_BLUETEN):
            _verformen(pix,_rechteck(*region),atmos.zeit,atmos.wind,"bluete",i)
        for i,region in enumerate(_BANNER):
            _verformen(pix,_rechteck(*region),atmos.zeit,atmos.wind,"stoff",i)
        for i,region in enumerate(_WASSER):
            _verformen(pix,_rechteck(*region),atmos.zeit,atmos.wind,"wasser",i)
        for i,region in enumerate(_TEICHE):
            _verformen(pix,_rechteck(*region),atmos.zeit,atmos.wind,"teich",i)
    finally:
        del pix
    _wasserfauna(b,atmos)
    _brunnen_zeichnen(b,atmos)
    _stadtlaternen(b,atmos)
    _schmetterlinge(b,atmos)


@lru_cache(maxsize=16)
def _requisite(d, typ):
    """Transparenter 4×2-Atlas, sauber ausgeschnitten *beim Laden*."""
    atlas=d._originalbild(REQUISITEN_DATEI)
    if atlas is None:
        return None
    w,h=atlas.get_size()
    sp,ze=typ%4,typ//4
    x1,x2=round(w*sp/4),round(w*(sp+1)/4)
    y1,y2=round(h*ze/2),round(h*(ze+1)/2)
    s=atlas.subsurface((x1,y1,x2-x1,y2-y1))
    r=s.get_bounding_rect(min_alpha=96)
    if not r.w or not r.h:
        return None
    r=r.inflate(6,6).clip(s.get_rect())
    s=s.subsurface(r).copy()
    # Beim Spriteimport unterdrückt der Renderer fast durchsichtige
    # Hintergrundreste. Das Originalbild bleibt vollständig erhalten.
    alpha=pygame.surfarray.pixels_alpha(s)
    alpha[:]=np.clip((alpha.astype(np.int32)-64)*255//191,0,255).astype(np.uint8)
    del alpha
    mass=(78 if typ==7 else 44)/max(s.get_size())
    return pygame.transform.smoothscale(s,(max(1,round(s.get_width()*mass)),max(1,round(s.get_height()*mass))))


@lru_cache(maxsize=12)
def _aktionsbilder(d, typ):
    """Lädt die echten jeweils zwei gezeichneten Aktionsposen.

    Buchhaltung und Geste gehören zu den Figuren selbst. Beide Posen einer
    Figur besitzen einen gemeinsamen Maßstab und einen identischen Canvas
    mit Fußanker; so ändert der Posenwechsel keine Klick- oder Bodengeometrie.
    """
    if typ not in (1, 5):
        return None
    atlas = d._originalbild(AKTIONS_DATEI)
    if atlas is None or atlas.get_width() < 160 or atlas.get_height() < 160:
        return None
    zellzeile = 0 if typ == 1 else 1
    w, h = atlas.get_size()
    y1, y2 = round(h * zellzeile / 2), round(h * (zellzeile + 1) / 2)
    quellbilder = []
    for zellspalte in range(2):
        x1, x2 = round(w * zellspalte / 2), round(w * (zellspalte + 1) / 2)
        zelle = atlas.subsurface((x1, y1, x2 - x1, y2 - y1))
        rahmen = zelle.get_bounding_rect(min_alpha=96)
        if rahmen.w < 8 or rahmen.h < 8:
            return None
        bild = zelle.subsurface(rahmen.inflate(6, 6).clip(zelle.get_rect())).copy()
        # Denselben Alphafarben-Import wie bei den bisherigen Requisiten
        # verwenden, damit die kleine Anime-Figur keine hellen Ränder erhält.
        alpha = pygame.surfarray.pixels_alpha(bild)
        alpha[:] = np.clip((alpha.astype(np.int32) - 48) * 255 // 207, 0, 255).astype(np.uint8)
        del alpha
        quellbilder.append(bild)
    # Beide Posen teilen die bisherige kleine Alltagssilhouette (42x54).
    # Kais Figuranker sitzt leicht links neben dem ortsfesten Topf.
    breite, hoehe = (42, 54)
    faktor = min((breite - 2) / max(b.get_width() for b in quellbilder),
                 (hoehe - 2) / max(b.get_height() for b in quellbilder))
    ergebnis = []
    for bild in quellbilder:
        mass = max(1, round(bild.get_width() * faktor)), max(1, round(bild.get_height() * faktor))
        pose = pygame.transform.smoothscale(bild, mass)
        ziel = pygame.Surface((breite, hoehe), pygame.SRCALPHA)
        ziel.blit(pose, pose.get_rect(midbottom=(breite // 2, hoehe)))
        ergebnis.append(ziel)
    return tuple(ergebnis)


def gefaehrten_aktionsbild(d, typ, zeit, bewegt):
    """Diskrete, langsame Keyposes mit ruhiger Lese- bzw. Pflanzenphase."""
    bilder = _aktionsbilder(d, typ)
    if bilder is None:
        return None
    if not bewegt:
        return bilder[0]
    phase = (max(0., zeit) + (0.9 if typ == 5 else 0.)) % (4.8 if typ == 1 else 4.2)
    # Kein permanentes Flackern: Umblättern ist kurz, Kais Prüfgeste
    # bleibt dagegen länger sichtbar. Kein Ghosting durch Überblendung.
    zweite = 3.6 <= phase < 4.35 if typ == 1 else 2.45 <= phase < 3.8
    return bilder[int(zweite)]


def kai_topf_rechteck(klick, bild):
    """Bezug zum Stadtboden, NICHT zur animierten Figur oder ihren Füßen."""
    boden = klick.y + round(klick.h * 79 / 104)
    x = klick.right - 17
    return bild.get_rect(midbottom=(x, boden + 2))


@lru_cache(maxsize=96)
def _pflanzenbild(bild, farbe, blattschwung):
    """Der feste Topf bleibt pixelgenau am Boden; nur obere Blätter wippen."""
    mass = 32 / max(bild.get_size())
    s = pygame.transform.smoothscale(bild, (max(1, round(bild.get_width() * mass)),
                                            max(1, round(bild.get_height() * mass))))
    s.fill(farbe, special_flags=pygame.BLEND_RGB_MULT)
    breite, hoehe = s.get_size()
    ergebnis = pygame.Surface((breite+4, hoehe), pygame.SRCALPHA)
    # Nur die oberste Hälfte wird lokal zeilenweise leicht geneigt. Der
    # Stamm endet in der unveränderten Erde, die Keramik bewegt sich nie.
    grenze = round(hoehe*.43)
    for y in range(grenze):
        versatz = round(blattschwung * (1.-y/max(1,grenze))**1.4)
        ergebnis.blit(s, (2+versatz, y), (0,y,breite,1))
    ergebnis.blit(s, (2,grenze), (0,grenze,breite,hoehe-grenze))
    return ergebnis


@lru_cache(maxsize=1)
def _topf_schatten():
    s = pygame.Surface((24, 8), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (7, 24, 40, 110), (1, 1, 22, 6))
    return s


def _kai_pflanze(d, b, klick, atmos):
    bild = _requisite(d, 5)
    if bild is None or _aktionsbilder(d, 5) is None:
        return
    tint = tuple(min(255, round((c + (255-c)*.52*atmos.nacht)/16)*16) for c in atmos.ton)
    blattschwung = round(1.7 * math.sin(atmos.zeit*2.2)) if atmos.bewegung else 0
    s = _pflanzenbild(bild, tint, blattschwung)
    r = kai_topf_rechteck(klick, s)
    # Kleiner ortsfester Kontaktschatten gegen den Eindruck eines fliegenden
    # Gefäßes. Die Krone überlappt den Pflegebereich knapp sichtbar.
    schatten = _topf_schatten()
    b.blit(schatten, schatten.get_rect(midbottom=(r.centerx, r.bottom+3)))
    b.blit(s, r)


@lru_cache(maxsize=180)
def _pose(bild,winkel,mass,tint):
    s=pygame.transform.rotozoom(bild,winkel,mass)
    if tint!=(255,255,255):
        s.fill(tint,special_flags=pygame.BLEND_RGB_MULT)
    return s


def _objekt(d,b,typ,xy,atmos,winkel=0.,mass=1.):
    s=_requisite(d,typ)
    if s is None:
        return False
    # Ganzzahlige Winkel und begrenzte Farb-/Größenstufen sparen auf
    # gewöhnlichen PCs Transformationszeit und halten den Cache beschränkt.
    tint=tuple(min(255,round((c+(255-c)*.52*atmos.nacht)/16)*16) for c in atmos.ton)
    s=_pose(s,round(winkel/2)*2,round(mass*20)/20,tint)
    b.blit(s,s.get_rect(center=(round(xy[0]),round(xy[1]))))
    return True


def himmelschiff_zeichnen(d,b,atmos):
    """Ein tatsächlich weiterziehendes Luftschiff hinter der Vorderinsel."""
    if not atmos.bewegung:
        return
    p=((atmos.zeit+8.8)%37)/37
    # Eintritt und Austritt außerhalb der sichtbaren Szene; nie Teleport
    # im Ausschnitt, der aufgebrochene Himmel verdeckt das Schiff plausibel.
    x=-85+p*1450
    y=153-39*math.sin(math.pi*p)+6*math.sin(p*math.tau*2)
    _objekt(d,b,7,(x,y),atmos,3*math.sin(p*math.tau),1.0)


def stadtluftschiff_zeichnen(d,b,atmos):
    """Nahes Kurier-Luftschiff zieht um den unteren Inselrand herum."""
    if not atmos.bewegung:
        return
    p=((atmos.zeit+2.6)%29)/29
    # Die vordere Fahrt erstreckt sich über den kühlen Klippen.
    # Abseits der Insel verschwindet das Schiff hinter den Menüseiten.
    x=-85+p*1450
    y=553-22*math.sin(p*math.pi)+7*math.sin(p*math.tau*2)
    _objekt(d,b,7,(x,y),atmos,3*math.sin(p*math.tau),.84)


@lru_cache(maxsize=160)
def _koerperpose(bild,winkel):
    s=_pose(bild,winkel,1.,(255,255,255))
    z=pygame.Surface(bild.get_size(),pygame.SRCALPHA)
    z.blit(s,s.get_rect(midbottom=(bild.get_width()//2,bild.get_height())))
    return z


def gefaehrten_pose(bild,typ,zeit,bewegt):
    """Kleine eigene Körperbewegungen innerhalb der vorhandenen Klickzone."""
    if not bewegt or typ in (1, 5):
        return bild
    winkel=(3.0*math.sin(zeit*1.6), 1.5*math.sin(zeit*1.1),
            -4.*math.sin(zeit*2.4), 2.*math.cos(zeit*1.6),
            5.*math.sin(zeit*2.7), -3.*math.sin(zeit*1.3),
            4.*math.cos(zeit*2.8))[typ]
    # Außenmaße bleiben exakt erhalten, der Füßepunkt und alte Hitbox
    # bewegen sich nicht. Rotation findet nur im transparenten Rand statt.
    return _koerperpose(bild,round(winkel/2)*2)


def _bogen(b, farbe, x,y,rx,ry,phase,laenge=1.15):
    pts=[(round(x+rx*math.cos(phase+i*laenge/12)),round(y+ry*math.sin(phase+i*laenge/12)))
         for i in range(13)]
    pygame.draw.aalines(b,farbe,False,pts)


def gefaehrten_aktivitaet_zeichnen(d,b,typ,x,fuss,klick,atmos,drehen):
    """Sieben verschiedene Aktivitäten mit Körperposen und Requisiten.

    Yuki und Kai haben eigene gezeichnete Aktionsposen. Gesten, Requisiten,
    Bodenbezug und elementtypische Effekte ergeben jeweils ein anderes
    Bewegungsmuster. Keine Ressource und keine Interaktion wird ausgeführt.
    """
    t=atmos.zeit if atmos.bewegung else 0.
    m=1. if atmos.bewegung else 0.
    seite=-1 if drehen else 1
    # Objekte bleiben an den Füßen/Schultern, niemals in den UI-Leisten.
    if typ==0:
        xx=x+seite*27; yy=fuss-28+8*math.sin(t*2.2)*m
        _objekt(d,b,typ,(xx,yy),atmos,4*math.sin(t*1.9),.90)
        if atmos.bewegung:
            _bogen(b,(125,238,255),xx,yy,21,10,t*2.6)
            lichtschein(b,(90,223,255),(xx,yy),(23,19),.5)
            for i in range(3):
                p=t*3+i*math.tau/3
                pygame.draw.circle(b,(180,245,255),(round(xx+math.cos(p)*17),round(yy+math.sin(p)*10)),2)
    elif typ==1:
        # Buch und Umblättergeste befinden sich im Körper-Atlas. Ein zweites
        # externes Buch würde erneut wie ein schwebender Gegenstand aussehen.
        return
    elif typ==2:
        xx=x+seite*22; yy=fuss-18
        giessen=.5+.5*math.sin(t*2.4)
        _objekt(d,b,typ,(xx,yy-5),atmos,-18*giessen*seite,.80)
        if atmos.bewegung and giessen>.38:
            for i in range(5):
                p=(t*2.4+i*.19)%1
                px=round(xx+seite*(8+p*12)); py=round(yy-8+p*p*15)
                pygame.draw.circle(b,(162,238,255),(px,py),1)
            for i in range(3):
                pygame.draw.circle(b,(255,183,213),(round(xx+seite*(17+i*3)),yy+9),2)
    elif typ==3:
        p=t*.94
        xx=x+math.cos(p)*29; yy=fuss-40+math.sin(p)*10
        _objekt(d,b,typ,(xx,yy),atmos,8*math.sin(p),.81)
        if atmos.bewegung:
            _bogen(b,(231,190,255),x,fuss-37,34,16,p,2.4)
            for i in range(3):
                q=p+i*2.09
                xp=round(x+math.cos(q)*35); yp=round(fuss-37+math.sin(q)*16)
                pygame.draw.line(b,(255,235,173),(xp-2,yp),(xp+2,yp))
                pygame.draw.line(b,(255,235,173),(xp,yp-2),(xp,yp+2))
    elif typ==4:
        p=t*2.3
        xx=x+seite*(24+5*math.sin(p)); yy=fuss-23-8*math.cos(p)
        _objekt(d,b,typ,(xx,yy),atmos,32*math.sin(p)+12,.98)
        if atmos.bewegung and math.sin(p)>.38:
            _bogen(b,(255,222,141),x+seite*9,fuss-30,34,25,p,1.3)
    elif typ==5:
        # Ortsfest am Stadtboden, auch wenn Kai eine andere Pose einnimmt.
        _kai_pflanze(d,b,klick,atmos)
    else:
        p=t*1.4
        xx=x+flugversatz(p); yy=fuss-39+12*math.sin(p)
        # Schneller Flügelschlag durch alternierende Flugwinkel; der
        # kleine Gefährte umläuft Akio unabhängig von dessen Standpose.
        _objekt(d,b,typ,(xx,yy),atmos,12*math.sin(t*10.3),.87+.07*math.sin(t*10.3))
        if atmos.bewegung:
            _bogen(b,(255,167,95),x,fuss-39,32,16,p+.7,1.4)
            lichtschein(b,(255,140,75),(round(xx),round(yy)),(22,18),.45)


def flugversatz(p):
    return 32*math.cos(p)


def gebaeude_leben_zeichnen(b,index,stufe,rect,atmos):
    """Jedes errichtete Haus erhält bewegte Details seines eigenen Gewerks.

    Stoff und Kamin sind keine schwebenden Overlays: die vorhandenen
    bemalten Banner, Markisen, Feuer und das Wasser erhalten eine lokal
    bewegte Textur. Leuchtende Umläufe ergänzen die magischen Bauwerke.
    Ein bloßer Bauplatz bleibt dagegen eine ruhige Planungsprojektion.
    """
    if not stufe or not atmos.bewegung:
        return
    regionen=(
        ((.40,.45,.12,.19,"stoff"),(.77,.45,.12,.19,"stoff")), # Rathaus
        ((.43,.57,.17,.19,"wasser"),(.28,.44,.49,.10,"stoff")), # Heiligtum
        ((.59,.01,.23,.20,"bluete"),(.46,.61,.20,.14,"bluete")), # Schmiede
        ((.26,.52,.11,.26,"stoff"),(.81,.55,.09,.22,"stoff")), # Bibliothek
        ((.05,.48,.42,.15,"stoff"),(.58,.47,.40,.16,"stoff")), # Markt
        ((.20,.40,.10,.26,"stoff"),(.78,.40,.11,.26,"stoff")), # Akademie
    )[index]
    pix=pygame.surfarray.pixels3d(b)
    try:
        for i,(bx,by,bw,bh,art) in enumerate(regionen):
            r=pygame.Rect(rect.x+round(rect.w*bx),rect.y+round(rect.h*by),
                          max(3,round(rect.w*bw)),max(3,round(rect.h*bh))).clip(b.get_rect())
            _verformen(pix,r,atmos.zeit,atmos.wind,art,i+index*2)
    finally:
        del pix
    if index in (1,3,5):
        # Auf dem vorhandenen Lotussockel / Buch / Himmelsmodell kreisen
        # Lichtpunkte entlang der tatsächlich bemalten goldenen Umlaufbahn.
        cx,cy=rect.x+rect.w*.53,rect.y+rect.h*(.62 if index==1 else .45 if index==3 else .20)
        rx,ry=rect.w*(.14 if index==1 else .22),rect.h*.045
        p=atmos.zeit*(1.9 if index==1 else 1.15 if index==3 else 1.5)
        for i in range(3 if index==5 else 2):
            phi=p+i*math.tau/(3 if index==5 else 2)
            x,y=round(cx+rx*math.cos(phi)),round(cy+ry*math.sin(phi))
            farbe=(143,235,255) if index==1 else (255,223,140)
            lichtschein(b,farbe,(x,y),(7,6),.5)
            pygame.draw.circle(b,farbe,(x,y),1+(i==0))
