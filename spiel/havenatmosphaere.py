"""Deterministische, rein visuelle Tageszeit und Witterung für Astral Haven.

Die Zeit kommt aus dem nicht blockierenden Hauptloop, nicht aus der Systemuhr.
Das Rendern belässt den Spielstand unverändert; Wetter und Licht wirken sich
nicht auf Kampagne, Stadtressourcen oder die Verfügbarkeit von Aktionen aus.
"""

from dataclasses import dataclass
from functools import lru_cache
import math

import pygame


@dataclass(frozen=True)
class HavenAtmosphaere:
    zeit: float
    phase: str
    wetter: str
    ton: tuple[int, int, int]
    nacht: float
    daemmerung: float
    regen: float
    wind: float
    bewegung: bool


def _mischung(a, b, zeit, beginn, ende):
    """Weicher Verlauf ohne Sprung an der Periodengrenze (smoothstep)."""
    anteil = min(1., max(0., (zeit-beginn)/(ende-beginn)))
    anteil = anteil*anteil*(3-2*anteil)
    if isinstance(a, tuple):
        return tuple(x+(y-x)*anteil for x,y in zip(a,b))
    return a+(b-a)*anteil


_TAG = (255, 255, 255, 0., 0.)
_ABEND = (247, 171, 153, .22, 1.)
_NACHT = (89, 113, 170, 1., 0.)
_MORGEN = (221, 193, 223, .18, .72)


def havenatmosphaere(zeit: float, reduziert: bool = False, tageszeit: str | None = None) -> HavenAtmosphaere:
    """Vier Tagesphasen in 128 s; Wetter folgt einem unabhängigen 107-s-Zyklus.

    Bei reduzierter Bewegung bleibt die helle Tagesszene vollständig statisch.
    Die Bewölkung färbt nur die Spielwelt, nicht die Navigationsoberflächen.
    """
    # Bei einer bewusst gewählten Phase bleibt die Tagesbeleuchtung stabil;
    # Wetter und lokale Aktivitäten laufen unabhängig weiter. Reduzierte
    # Bewegung friert alle Effekte ein, respektiert aber die gewählte Farbe.
    gewaehlt = {"tag": _TAG, "abend": _ABEND, "nacht": _NACHT, "morgen": _MORGEN}.get(tageszeit)
    if reduziert:
        licht = gewaehlt or _TAG
        return HavenAtmosphaere(0., tageszeit if gewaehlt else "tag", "klar",
                                licht[:3], licht[3], licht[4], 0., 0., False)
    zeit = max(0., float(zeit))
    t = zeit % 128
    if t < 33 or t >= 121:
        licht,phase = _TAG,"tag"
    elif t < 46:
        licht,phase = _mischung(_TAG,_ABEND,t,33,46), "tag" if t<39.5 else "abend"
    elif t < 60:
        licht,phase = _mischung(_ABEND,_NACHT,t,46,60), "abend" if t<53 else "nacht"
    elif t < 87:
        licht,phase = _NACHT,"nacht"
    elif t < 101:
        licht,phase = _mischung(_NACHT,_MORGEN,t,87,101), "nacht" if t<94 else "morgen"
    else:
        licht,phase = _mischung(_MORGEN,_TAG,t,101,121), "morgen" if t<111 else "tag"
    if gewaehlt is not None:
        licht,phase = gewaehlt,tageszeit
    w = zeit % 107
    if w < 24 or w >= 87:
        regen,wind = 0.,0.
    elif w < 30:
        regen,wind = 0.,_mischung(0.,1.,w,24,30)
    elif w < 47:
        regen,wind = 0.,1.
    elif w < 54:
        regen,wind = _mischung(0.,1.,w,47,54),_mischung(1.,.34,w,47,54)
    elif w < 79:
        regen,wind = 1.,.34
    else:
        regen,wind = _mischung(1.,0.,w,79,87),_mischung(.34,0.,w,79,87)
    wetter = "regen" if regen >= .5 else "wind" if wind >= .5 else "klar"
    ton=tuple(round(c*(1-regen*dim)) for c,dim in zip(licht[:3],(.08,.07,.035)))
    return HavenAtmosphaere(zeit,phase,wetter,ton,licht[3],licht[4],regen,wind,True)


@lru_cache(maxsize=64)
def _gluehen(farbe, radius_x, radius_y):
    """Kleiner wiederverwendeter weicher Lichtschein ohne Vollbildfilter."""
    bild=pygame.Surface((2*radius_x+1, 2*radius_y+1),pygame.SRCALPHA)
    for i in range(12,0,-1):
        t=i/12
        rx=max(1,round(radius_x*t)); ry=max(1,round(radius_y*t))
        alpha=round(120*(1-t)**1.8)
        pygame.draw.ellipse(bild,(*farbe,alpha),(radius_x-rx,radius_y-ry,2*rx+1,2*ry+1))
    return bild


def lichtschein(b, farbe, mitte, radius, staerke):
    if staerke <= .01:
        return
    rx,ry=radius
    bild=_gluehen(farbe,rx,ry)
    bild.set_alpha(round(255*min(1.,staerke)))
    b.blit(bild,(mitte[0]-rx,mitte[1]-ry))


@lru_cache(maxsize=2)
def _mondbild():
    bild=pygame.Surface((48,48),pygame.SRCALPHA)
    pygame.draw.circle(bild,(228,242,255,240),(24,24),19)
    pygame.draw.circle(bild,(255,255,255,0),(32,16),17)
    return bild


@lru_cache(maxsize=2)
def _regenwand(breite, hoehe):
    return pygame.Surface((breite,hoehe),pygame.SRCALPHA)


def himmel_zeichnen(b, atmos: HavenAtmosphaere, *, faerben=True):
    """Farblicht über der gemalten Stadt; Sterne nur im sichtbaren Himmelsbogen."""
    # Die 2,5D-Bühne verwendet bereits getönte, zwischengespeicherte
    # Himmelsbilder. Nur der alte Mediennotbehelf benötigt den Vollbildfilter.
    if faerben and atmos.ton != (255,255,255):
        b.fill(atmos.ton, special_flags=pygame.BLEND_RGB_MULT)
    # Warmer Horizont bei Sonnenuntergang/Anbruch. Licht hinter Gebäuden.
    if atmos.daemmerung > .01:
        lichtschein(b,(255,193,136),(870,121),(230,73),.68*atmos.daemmerung)
    if atmos.nacht <= .01:
        return
    n=atmos.nacht
    lichtschein(b,(142,193,255),(901,115),(69,49),.8*n)
    mond=_mondbild(); mond.set_alpha(round(238*n*(1-.66*atmos.regen)))
    b.blit(mond,(877,91))
    # Sternenglanz benötigt nur seinen lokalen Himmelsbogen. Das spart
    # eine Vollbild-Alphaüberblendung, besonders in der Nachtansicht.
    rahmen=pygame.Rect(762,80,335,80)
    schicht=_regenwand(*rahmen.size); schicht.fill((0,0,0,0))
    for i in range(36):
        x=765+(i*83+21)%329; y=83+(i*47)%74
        tw=1. if not atmos.bewegung else .83+.17*math.sin(atmos.zeit*.85+i*1.9)
        alpha=round(220*n*tw*(1-.9*atmos.regen))
        pygame.draw.circle(schicht,(219,238,255,alpha),(x-rahmen.x,y-rahmen.y),1+(i%7==0))
    b.blit(schicht,rahmen.topleft)


def wetter_zeichnen(b, atmos: HavenAtmosphaere):
    """Deterministisch treibende Blüten oder Regen mit kleinen Beckenringen.

    Eine transparente Ebene pro Frame; kein Zufallszustand und kein Timer,
    der im Renderpfad geändert wird. Nichts über den HUD-Flächen.
    """
    if not atmos.bewegung or max(atmos.regen,atmos.wind) <= .01:
        return
    t=atmos.zeit
    s=_regenwand(*b.get_size()); s.fill((0,0,0,0))
    if atmos.wind > .01:
        for i in range(42):
            x=(i*187+t*(40+i%5*7))%1312-16
            y=92+(i*123+t*(15+i%4*3))%482+12*math.sin(t*1.6+i)
            if not 89<=y<=591: continue
            r=2+i%3
            c=(255,190+i%5*9,217,round((85+i%4*21)*atmos.wind))
            pygame.draw.ellipse(s,c,(round(x),round(y),r*2+2,r))
    if atmos.regen > .01:
        for i in range(126):
            x=round((i*137-t*(60+i%5*8))%1302-10)
            y=round(92+(i*113+t*(200+i%7*22))%504)
            alpha=round((112+i%5*17)*atmos.regen)
            pygame.draw.aaline(s,(190,222,247,alpha),(x,y),(x-6-i%4,y+15+i%7))
        # Flache Wasserkringel nur über den sichtbaren Becken/Wasserläufen.
        from spiel.haven_25d import insel_punkt
        for i,(x,y) in enumerate(((598,355),(627,365),(665,355),(314,392),(352,390),(884,392),(913,386))):
            x,y=insel_punkt(x,y)
            phase=(t*.78+i*.177)%1; rx=round(4+16*phase)
            pygame.draw.ellipse(s,(196,233,251,round(138*atmos.regen*(1-phase))),
                                (x-rx,y-rx//3,2*rx, max(2,2*rx//3)),1)
    b.blit(s,(0,0))
