"""Akios Phönix: zeitgesteuerter Anflug und Flügelanimation in der 2,5D-Bühne.

Die vier illustrierten Flugposen bilden einen kleinen, gebundenen
Animationsatlas. Brustanker und weiche Flügelverformung verhindern das
Springen der Körperposition beim Wechsel der Zeichnungen. Alle Positionen
werden ausschließlich aus der Filmzeit berechnet; auch nach Pause oder
Sprung zu einem beliebigen Bild entsteht derselbe Zustand.
"""
from dataclasses import dataclass
from functools import lru_cache
import math
import pygame

try:
    import numpy as np
except ImportError:
    np = None

PHOENIX_DATEIEN = tuple(f"kino_akio_phoenix_{i}.png" for i in range(4))
# Gemessene Brustanker in den vier gleichen, freigestellten Quellbildern.
_ANKER = ((.516,.445),(.527,.461),(.524,.343),(.524,.375))
# Negative Werte = Tiefschlag; Null = volle Weite; positive = Hochschlag.
_POSEN = ((-1.,2),(-.46,3),(0.,1),(1.,0))
# Relative Flügelspitzen zum Brustanker (horizontale Ausladung / vertikale
# Auslenkung). Zwischen den Originalzeichnungen werden nur die Außenflügel
# leicht versetzt, nicht der Hals, die Brust oder der Kopf.
_SPITZEN = ((.31,-.42),(.47,-.28),(.38,.57),(.48,.27))
_QUELLE = (444,222)
_LEINWAND = (480,276)
_BRUST = (240,138)


def _clamp(t):
    return min(1., max(0., t))


def _smooth(t):
    t = _clamp(t)
    return t*t*(3.-2.*t)


def _ramp(t, a, b):
    return _smooth((t-a)/(b-a))


@dataclass(frozen=True)
class Flugzustand:
    ort: tuple[float,float,float]
    fluegel: float
    rollwinkel: float
    breite: float
    alpha: int


def flugzustand(t):
    """Kurviger Flug aus der Ferne, Abfangen und Aufstieg zum Feuerstoß."""
    t = _clamp(t)
    u = _clamp(t/.66)
    anflug = 1.-(1.-u)**1.85
    abfangen = _ramp(t,.56,.77)
    aufstieg = _ramp(t,.81,1.)
    # Die Figur bleibt nahe am Ursprung. Der Vogel beginnt außerhalb des
    # linken Bildrands und fliegt sowohl nach rechts als auch zur Kamera.
    x = -12.8+11.35*anflug+.18*abfangen+.22*aufstieg
    y = 3.45-.96*anflug+.18*math.sin(math.pi*u)+.07*abfangen+.19*aufstieg
    z = -6.4+4.78*anflug+.12*aufstieg
    # Zweieinviertel Flügelschläge vom Anflug bis zur Gleitpose. Das
    # Ausschlagen endet weich im Abfangbogen, danach breiten sich die
    # Flügel für den eigentlichen Phönixaufstieg weithin sichtbar aus.
    flugphase = min(1.,t/.66)
    schlag = math.cos(math.tau*2.25*flugphase)*(1.-_ramp(t,.55,.69))
    y += .065*math.sin(math.tau*2.25*flugphase)*(1.-abfangen)
    roll = -18.*(1.-anflug)+7.*math.sin(math.pi*u)-7.*aufstieg
    breite = 4.95+.60*abfangen+.13*aufstieg
    return Flugzustand((x,y,z),schlag,roll,breite,
                       round(255*(.72+.28*_ramp(t,0,.13))))


def flugbilder(darstellung):
    """Fehlt eine Illustration, bleibt der bisherige Phönix verfügbar."""
    bilder = tuple(darstellung._originalbild(name) for name in PHOENIX_DATEIEN)
    return bilder if all(b is not None for b in bilder) else None


@lru_cache(maxsize=8)
def _quelle(bild):
    return pygame.transform.smoothscale(bild,_QUELLE)


def _posenpaar(schlag):
    schlag = max(-1.,min(1.,schlag))
    for (a,i),(b,j) in zip(_POSEN,_POSEN[1:]):
        if schlag <= b:
            return i,j,(schlag-a)/(b-a)
    return 0,0,0.


def _ausgerichtet(bild,index):
    """Auch ohne NumPy besitzt jede Pose denselben Brust-Drehpunkt."""
    bild = _quelle(bild)
    ziel = pygame.Surface(_LEINWAND,pygame.SRCALPHA)
    anker = _ANKER[index]
    ziel.blit(bild,(round(_BRUST[0]-anker[0]*_QUELLE[0]),
                    round(_BRUST[1]-anker[1]*_QUELLE[1])))
    return ziel


@lru_cache(maxsize=8)
def _pixelquelle(bild):
    return np.frombuffer(pygame.image.tobytes(_quelle(bild),"RGBA"),
                         dtype=np.uint8).reshape(_QUELLE[1],_QUELLE[0],4)


@lru_cache(maxsize=1)
def _flugraster():
    y,x = np.indices((_LEINWAND[1],_LEINWAND[0]),dtype=np.float32)
    dx,dy = x-_BRUST[0],y-_BRUST[1]
    # Erst außerhalb der Brust beginnt die elastische Flügelbewegung.
    anteil = np.clip((np.abs(dx)-35.)/165.,0.,1.)
    anteil = anteil*anteil*(3.-2.*anteil)
    return dx,dy,anteil


def _verformt(bild,index,zielspitze):
    px = _pixelquelle(bild)
    dx,dy,anteil = _flugraster()
    a,b = _SPITZEN[index]
    ax,ay = _ANKER[index]
    # Inverse verzögerte Bewegung: Spitzen folgen einem stetigen Weg,
    # wobei sich der Brustanker dagegen exakt an derselben Stelle befindet.
    sx = ax*_QUELLE[0]+dx*(1.+(a/zielspitze[0]-1.)*anteil)
    sy = ay*_QUELLE[1]+dy+(b-zielspitze[1])*_QUELLE[1]*anteil
    x0 = np.floor(sx).astype(np.int32)
    y0 = np.floor(sy).astype(np.int32)
    maske = (x0>=0)&(x0<_QUELLE[0]-1)&(y0>=0)&(y0<_QUELLE[1]-1)
    fx,fy=(sx-x0)[...,None],(sy-y0)[...,None]
    x0=np.clip(x0,0,_QUELLE[0]-2)
    y0=np.clip(y0,0,_QUELLE[1]-2)
    # Bilineare Abtastung, mit echten transparenten Rändern.
    rgba = ((px[y0,x0]*(1.-fx)+px[y0,x0+1]*fx)*(1.-fy)+
            (px[y0+1,x0]*(1.-fx)+px[y0+1,x0+1]*fx)*fy)
    rgba[~maske]=0
    return rgba.astype(np.uint8)


@lru_cache(maxsize=36)
def _flugtextur(bilder,stufe):
    """Gebundener Atlas aus gezeichneten Posen und Flügel-Zwischenschritten."""
    schlag=stufe/16.
    i,j,p=_posenpaar(schlag)
    index=i if p<.5 else j
    if np is None:
        return _ausgerichtet(bilder[index],index)
    zielspitze=tuple(a+(b-a)*p for a,b in zip(_SPITZEN[i],_SPITZEN[j]))
    # Kurze Überblendung nur an der Mitte zwischen bereits verformten
    # Zeichnungen. Keine Doppelbilder zweier unpassender Flügelstellungen.
    if .40<p<.60 and i!=j:
        a=_verformt(bilder[i],i,zielspitze)
        b=_verformt(bilder[j],j,zielspitze)
        w=_smooth((p-.40)/.20)
        a=a.astype(np.float32);b=b.astype(np.float32)
        alpha=a[...,3:4]*(1.-w)+b[...,3:4]*w
        rgb=(a[...,:3]*a[...,3:4]*(1.-w)+b[...,:3]*b[...,3:4]*w)/np.maximum(1.,alpha)
        rgba=np.concatenate((rgb,alpha),axis=2).astype(np.uint8)
    else:
        rgba=_verformt(bilder[index],index,zielspitze)
    return pygame.image.frombytes(rgba.tobytes(),_LEINWAND,"RGBA")


def flugtextur(bilder,schlag):
    # 33 quantisierte Zwischenstufen. Gegenüber dem Zeichnungswechsel
    # interpolieren die Flügel somit feiner, ohne einen ungebundenen Cache.
    return _flugtextur(tuple(bilder),round(max(-1.,min(1.,schlag))*16.))
