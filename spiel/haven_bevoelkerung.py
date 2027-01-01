"""Lebendiger Stadtverkehr für Astral Haven, ohne Spielregeln und Kollisionszonen.

Die Laufpfade sind an den bemalten Steinwegen kalibriert. Die Bewohner tragen
keine schwebenden Requisiten: Im originalen Laufatlas liegen Hände und Gepäck
auf derselben Silhouette. Bewegungen folgen absoluten Spielsekunden und
unterschiedlichen Weglängen, statt abhängig von der Bildrate zu springen.
"""
from dataclasses import dataclass
from functools import lru_cache
import math

import numpy as np
import pygame

from spiel.haven_25d import INSEL_BEREICH

BEWOHNER_DATEI = "haven_bewohner_lauf.png"
VERKEHR_DATEI = "haven_verkehr.png"

# Logische Bildpunkte in der bestätigten 1280 × 720 Ansicht. Alle Pfade sind
# im Gegensatz zu den permanenten Helden-Klickflächen rein dekorativ.
@dataclass(frozen=True)
class Laufweg:
    typ: int
    punkte: tuple[tuple[int, int], ...]
    hoehe: int
    tempo: float
    versatz: float
    pause: float


LAUFWEGE = (
    # Kurier: die lange, vordere Promenade rund um den zentralen Brunnen.
    Laufweg(0, ((515, 357), (531, 357), (556, 357), (581, 365),
                (609, 370), (639, 372), (670, 370), (702, 364),
                (731, 357), (758, 356)), 36, 19.0, 3.8, 1.6),
    # Marktbesucherin: tatsächlicher linker Brückenbogen.
    Laufweg(1, ((416, 337), (432, 330), (448, 325), (465, 325),
                (482, 331), (502, 344)), 34, 13.4, 1.3, 1.5),
    # Gelehrte: die Brücke auf dem Weg zum Bibliotheksviertel.
    Laufweg(2, ((782, 353), (805, 350), (824, 342), (841, 343),
                (859, 349), (877, 360), (884, 363)), 34, 12.1, 6.1, 2.0),
    # Ein zweiter Bote im südlichen Gartenweg, tiefer/vorderer Maßstab.
    Laufweg(0, ((506, 470), (515, 457), (518, 444), (520, 430),
                (529, 416), (538, 405), (552, 394)), 38, 14.2, 8.6, 2.3),
)


@dataclass(frozen=True)
class Laufpose:
    x: float
    y: float
    links: bool
    bild: int
    laeuft: bool


def _buehnenpunkt(x, y):
    """Der feste Inselmaßstab, auch während einer späteren Kamerafahrt."""
    return (INSEL_BEREICH.x + (x-160)*INSEL_BEREICH.w/960,
            INSEL_BEREICH.y + (y-90)*INSEL_BEREICH.h/540)


@lru_cache(maxsize=12)
def _weglaengen(punkte):
    abschnitte = tuple(math.hypot(x2-x1, y2-y1)
                      for (x1,y1),(x2,y2) in zip(punkte,punkte[1:]))
    return abschnitte, sum(abschnitte)


def _schritt(entfernung, punkte, laengen, zurueck):
    verbleibt = max(0., entfernung)
    for i, laenge in enumerate(laengen):
        if verbleibt <= laenge or i == len(laengen)-1:
            (x,y),(xx,yy) = punkte[i],punkte[i+1]
            p = min(1.,verbleibt/max(.01,laenge))
            return x+(xx-x)*p, y+(yy-y)*p, (xx-x < 0) != zurueck
        verbleibt -= laenge
    return *punkte[-1], zurueck


def laufpose(weg, zeit, bewegt=True):
    """Schrittphase aus gelaufener Distanz, mit echten Halte- und Wendepausen."""
    laengen, gesamt = _weglaengen(weg.punkte)
    if not bewegt:
        # Reduzierte Bewegung behält bewohnte, aber völlig ruhige Wege.
        x,y,links = _schritt(gesamt*.37,weg.punkte,laengen,False)
        return Laufpose(x,y,links,1,False)
    laufzeit = gesamt / weg.tempo
    halb = laufzeit + weg.pause
    phase = (max(0.,zeit)+weg.versatz) % (2*halb)
    zurueck = phase >= halb
    p = phase - halb*int(zurueck)
    laeuft = p < laufzeit
    strecke = min(gesamt,p*weg.tempo)
    distanz = gesamt-strecke if zurueck else strecke
    x,y,links = _schritt(distanz,weg.punkte,laengen,zurueck)
    # Passende Standpose bei beiden Wendepausen; die Füße werden nicht
    # länger bewegt, sobald der Bewohner tatsächlich anhält.
    bild = int(strecke*4/12.) % 4 if laeuft else 1
    return Laufpose(x,y,links,bild,laeuft)


@lru_cache(maxsize=24)
def _atlaszelle(d,datei,spalten,zeilen,index):
    """Originale transparente Zellen; beschädigte/fehlende Medien auslassen."""
    atlas = d._originalbild(datei)
    if atlas is None:
        return None
    w,h = atlas.get_size()
    s,z = index%spalten,index//spalten
    x1,x2 = round(w*s/spalten),round(w*(s+1)/spalten)
    y1,y2 = round(h*z/zeilen),round(h*(z+1)/zeilen)
    if x2-x1<8 or y2-y1<8:
        return None
    zelle=atlas.subsurface((x1,y1,x2-x1,y2-y1))
    grenze = 140 if datei == VERKEHR_DATEI else 96
    rahmen=zelle.get_bounding_rect(min_alpha=grenze)
    if rahmen.width < 5 or rahmen.height < 5:
        return None
    # Kleine transparente Randreserve hält die Anti-Aliasing-Kante.
    if datei==VERKEHR_DATEI and index<6:
        # Gleicher Animationsrahmen für Flügel und Segel, damit die
        # Körpermitte nicht zwischen unterschiedlich breiten Posen springt.
        bild=zelle.copy()
    else:
        bild=zelle.subsurface(rahmen.inflate(4,4).clip(zelle.get_rect())).copy()
    # Entfernt nur die halbtransparenten Generierungsreste beim Import.
    # Der Original-Atlas bleibt unverändert erhalten.
    alpha=pygame.surfarray.pixels_alpha(bild)
    schwelle=130 if datei==VERKEHR_DATEI else 60
    alpha[:]=np.clip((alpha.astype(np.int32)-schwelle)*255//(255-schwelle),0,255).astype(np.uint8)
    del alpha
    return bild


@lru_cache(maxsize=256)
def _sprite(d,datei,index,groesse,links,ton):
    zeilen = 3 if datei == BEWOHNER_DATEI else 2
    bild = _atlaszelle(d,datei,4,zeilen,index)
    if bild is None:
        return None
    mass = groesse / (bild.get_height() if datei==BEWOHNER_DATEI else max(bild.get_size()))
    ziel = (max(1,round(bild.get_width()*mass)),max(1,round(bild.get_height()*mass)))
    bild = pygame.transform.smoothscale(bild,ziel)
    if links:
        bild=pygame.transform.flip(bild,True,False)
    if ton != (255,255,255):
        bild.fill(ton,special_flags=pygame.BLEND_RGB_MULT)
    return bild


def _ton(atmos, aufhellung=.23):
    """Begrenzte Farbvarianten, damit Dämmerung keinen unendlichen Cache erzeugt."""
    return tuple(min(255,round((c+(255-c)*aufhellung*atmos.nacht)/24)*24)
                 if c<250 else 255 for c in atmos.ton)


@lru_cache(maxsize=8)
def _schatten(breite):
    b = pygame.Surface((breite+8, 10),pygame.SRCALPHA)
    pygame.draw.ellipse(b,(7,24,40,47),b.get_rect().inflate(-2,-2))
    pygame.draw.ellipse(b,(7,24,40,68),b.get_rect().inflate(-9,-5))
    return b


def bevoelkerung_zeichnen(d,b,atmos):
    """Bewohner in echter Tiefenreihenfolge; vor den interaktiven Helden."""
    ton = _ton(atmos)
    stapel = [(laufpose(weg,atmos.zeit,atmos.bewegung),weg) for weg in LAUFWEGE]
    for pose,weg in sorted(stapel,key=lambda eintrag:eintrag[0].y):
        x,y = _buehnenpunkt(pose.x,pose.y)
        bild = _sprite(d,BEWOHNER_DATEI,weg.typ*4+pose.bild,weg.hoehe,pose.links,ton)
        if bild is None:
            continue
        x,y = round(x),round(y)
        schatten = _schatten(max(10,round(bild.get_width()*.61)))
        b.blit(schatten,schatten.get_rect(center=(x,y-1)))
        b.blit(bild,bild.get_rect(midbottom=(x,y)))


def himmelsverkehr_zeichnen(d,b,atmos):
    """Zwei bewegte Vogelgruppen hinter der Insel, mit gezeichneten Flügelphasen."""
    if not atmos.bewegung:
        return
    ton = _ton(atmos,.36)
    t = atmos.zeit
    # Versetzte Schwärme, verschieden schnell und in eigener Tiefe.
    for gruppe in range(2):
        p=((t+2.6+gruppe*19.0)%(39.+gruppe*14.))/(39.+gruppe*14.)
        richtung=1 if gruppe==0 else -1
        mitte=-120+p*1520 if richtung==1 else 1400-p*1520
        y0=130+gruppe*24-23*math.sin(math.pi*p)
        for i in range(3 if gruppe==0 else 2):
            x=mitte-richtung*i*(26-gruppe*5)
            if not -32<=x<=1312:
                continue
            y=y0+abs(i%3)*8+3*math.sin(t*2.7+i*.8)
            frame=int((t*7.2+i*.82+gruppe)%4)
            bild=_sprite(d,VERKEHR_DATEI,frame,30-gruppe*7,richtung==-1,ton)
            if bild is not None:
                b.blit(bild,bild.get_rect(center=(round(x),round(y))))


def _smooth(p):
    p=max(0.,min(1.,p))
    return p*p*(3.-2.*p)


def frachtpose(zeit):
    """Anflug, sichtbarer Halt und Rückfahrt derselben kleinen Lastenfähre."""
    p=(max(0.,zeit)+6.1)%43.
    if p<12.:
        f=_smooth(p/12.)
        # Folgt der unteren Inselkontur bis zur vorhandenen Anlegestelle.
        return -70.+404.*f, 558.-38.*f+5.*math.sin(math.pi*f), False, 0.
    if p<23.:
        # Eine angeseilte Fracht wird vom Bug zur Anlegestelle abgesenkt.
        hebung=_smooth((p-13.2)/4.5)*(1.-_smooth((p-19.2)/2.8))
        return 334.,520.+.65*math.sin((p-12.)*1.6),False,hebung
    if p<35.:
        f=_smooth((p-23.)/12.)
        return 334.-404.*f,520.+43.*f+6.*math.sin(math.pi*f),True,0.
    return None


def hafenverkehr_zeichnen(d,b,atmos):
    """Ein eigenständiges, sanftes Anlegemanöver in der unteren Himmelszone.

    Die Winde bewegt die Fracht nur während des Halts, sichtbar an einem
    Seil befestigt. Keine wirtschaftliche Transaktion oder echte Belohnung.
    """
    if not atmos.bewegung:
        return
    pose=frachtpose(atmos.zeit)
    if pose is None:
        return
    x,y,links,hebung=pose
    x,y=_buehnenpunkt(x,y)
    ton=_ton(atmos,.20)
    frame=4+int(atmos.zeit*1.3)%2
    bild=_sprite(d,VERKEHR_DATEI,frame,100,links,ton)
    if bild is None:
        return
    x,y=round(x),round(y)
    b.blit(bild,bild.get_rect(center=(x,y)))
    if hebung>.01:
        start=(x+26,y-3)
        ende=(x+30+round(hebung*13),y+9+round(hebung*12))
        pygame.draw.aaline(b,(116,83,56),start,ende)
        kiste=_sprite(d,VERKEHR_DATEI,6,13,False,ton)
        if kiste is not None:
            b.blit(kiste,kiste.get_rect(midtop=ende))


@dataclass(frozen=True)
class Ueberflugpose:
    """Bildanker einer rein visuellen Flugpose im Vordergrund der Insel."""
    x: float
    y: float
    groesse: int
    links: bool
    bild: int
    neigung: int = 0


# Zwischen den Flügen bleibt der Vordergrund frei. Die Routen beginnen
# und enden außerhalb des Bildschirms, nicht mitten über der Stadt.
UEBERFLUG_SCHIFF = (2.8, 52., 14.5)
UEBERFLUG_VOEGEL = (8.5, 33., 10.7)


def _flugphase(zeit, plan):
    start, periode, flugdauer = plan
    if zeit < start:
        return None
    umdrehung, abschnitt = divmod(zeit-start, periode)
    if abschnitt >= flugdauer:
        return None
    return int(umdrehung), abschnitt/flugdauer


def ueberflug_schiff(zeit):
    """Gelegentliche Überquerung der Insel über dem mittleren Stadtplateau.

    Ein Schiff pro Durchgang, mit kleinen Perspektiv-/Kursänderungen; die
    beiden Richtungen besitzen verschiedene Routen. Es fliegt ganz aus dem
    Fenster, bevor der Ruheabschnitt beginnt, und fährt nicht durch die UI.
    """
    phase = _flugphase(zeit, UEBERFLUG_SCHIFF)
    if phase is None:
        return None
    runde, p = phase
    links = bool(runde%2)
    richtung = -1 if links else 1
    x = 640+richtung*(-800+1600*p)
    # Langsames Aufsteigen und Sinken, darüber ein kleines Schaukeln. Der
    # Tiefenmaßstab ist weich und der Renderer nutzt Sechs-Pixel-Stufen.
    y = (374+18*(runde%2)-51*math.sin(math.pi*p)
         +12*math.sin(math.tau*p)+2.4*math.sin(zeit*2.1))
    groesse = round((114+30*math.sin(math.pi*p))/6)*6
    neigung = round((richtung*3.0*math.cos(math.tau*p)
                     + 1.4*math.sin(zeit*1.6))/2)*2
    return Ueberflugpose(x, y, groesse, links, 4+int(zeit*1.3)%2, neigung)


def ueberflug_voegel(zeit):
    """Drei versetzte Vögel mit unabhängigen Flügelphasen und weichem Kurs."""
    phase = _flugphase(zeit, UEBERFLUG_VOEGEL)
    if phase is None:
        return ()
    runde, p = phase
    links = bool(runde%2)
    richtung = -1 if links else 1
    mitte = 640+richtung*(-840+1680*p)
    # Abwechselnd über die vordere Terrasse und das obere Stadtviertel.
    y0 = (395 if runde%2==0 else 201)-37*math.sin(math.pi*p)
    y0 += 14*math.sin(math.tau*p)
    voegel = []
    for i, (abstand, seitenversatz, groesse) in enumerate(((0,0,58),(58,29,50),(101,-22,46))):
        x = mitte-richtung*abstand+3*math.sin(zeit*1.7+i)
        y = y0+seitenversatz+3.5*math.sin(zeit*2.8+i*1.3)
        bild = int((zeit*7.4+i*1.1)%4)
        mass = round((groesse*(.92+.12*math.sin(math.pi*p)))/4)*4
        voegel.append(Ueberflugpose(x,y,mass,links,bild))
    return tuple(voegel)


@lru_cache(maxsize=96)
def _flugneigung(bild, neigung):
    # Einige ganze Winkel für ruhige Schiffsbewegungen statt 60 neuer
    # Bildtransformationen pro Sekunde. Niemals den Atlas in-place verändern.
    return pygame.transform.rotozoom(bild,neigung,1.) if neigung else bild


@lru_cache(maxsize=96)
def _vogelkontrast(bild):
    """Feine, weiche Tiefenkontur trennt die hellen Flügel vom Stadtmotiv."""
    kontur=bild.copy()
    kontur.fill((30,52,78,155),special_flags=pygame.BLEND_RGBA_MULT)
    rahmen=pygame.Surface((bild.get_width()+4,bild.get_height()+4),pygame.SRCALPHA)
    rahmen.blit(kontur,(2,4))
    rahmen.blit(bild,(2,2))
    return rahmen


def vordergrundverkehr_zeichnen(d,b,atmos):
    """Nahverkehr über der Stadt, nach Gebäuden und vor Wetter/Navigations-HUD.

    Die Flugsprites bleiben rein dekorativ; keine Trefferzonen, Ressourcen,
    Profiländerungen oder Audiowiedergabe. Verkehr außerhalb des Bildes wird
    übersprungen, bevor er irgendwelche Sprites aus dem Atlas anfordert.
    """
    if not atmos.bewegung:
        return
    ton = _ton(atmos,.30)
    schiff = ueberflug_schiff(atmos.zeit)
    posen = ([] if schiff is None else [schiff])+list(ueberflug_voegel(atmos.zeit))
    # Ein Schiff wird vor den kleineren Vogelsilhouetten gezeichnet.
    # Die UI wird anschließend über allen Flügen gezeichnet.
    for pose in posen:
        x,y = _buehnenpunkt(pose.x,pose.y)
        rand = pose.groesse/2+8
        if not -rand <= x <= b.get_width()+rand or not -rand <= y <= b.get_height()+rand:
            continue
        bild = _sprite(d,VERKEHR_DATEI,pose.bild,pose.groesse,pose.links,ton)
        if bild is None:
            continue
        bild = _vogelkontrast(bild) if pose.bild<4 else _flugneigung(bild,pose.neigung)
        b.blit(bild,bild.get_rect(center=(round(x),round(y))))
