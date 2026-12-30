"""Echtzeit-Choreografie der Gezeitenkrone, getrennt vom Spielbrett.

Die Bühne ist ein eigener Bildraum. Charakter-Posen, Lotusblätter, Krone,
Wasserbänder und Licht werden unabhängig voneinander transformiert.
Ein Zeitparameter steuert die Kamera und alle Bewegungen; kein Frame hängt
vom vorherigen ab. Das ist insbesondere beim Pausieren und Überspringen
wichtig. Die Renderer verändern weder Spielzustand noch Zufallsgenerator.
"""
from functools import lru_cache
import math
import pygame

from spiel.darstellung import BREITE, HOEHE, GOLD

BUEHNE = "kino_aoi_v3_buehne.jpg"
POSEN = tuple(f"kino_aoi_v3_pose_{i}.png" for i in range(3))
BLUETE = "kino_aoi_v3_bluete.png"
KRONE = "kino_aoi_v3_krone.png"
WELLE = "kino_aoi_v3_welle.png"
# Die Bildmitte der durchscheinenden VFX liegt auf einem halben Bildschirm:
# weiche Energiekanten bleiben glatt und die Anzahl Alpha-Operationen sinkt.
_W, _H = BREITE//2, HOEHE//2
_TUERKIS = (76, 222, 255)
_ROSA = (255, 164, 203)


def _clamp(p):
    return max(0., min(1., p))


def _smooth(p):
    p = _clamp(p)
    return p*p*(3.-2.*p)


def _ramp(zeit,a,b):
    return _smooth((zeit-a)/(b-a))


def _lerp(a,b,p):
    return a+(b-a)*p


def _punkt(x,y):
    return round(x),round(y)


def _fx():
    return pygame.Surface((_W,_H),pygame.SRCALPHA)


def _auftragen(ziel,ebene):
    ziel.blit(pygame.transform.smoothscale(ebene,ziel.get_size()),(0,0))


@lru_cache(maxsize=12)
def _leuchten(farbe, radius):
    """Weicher, vorberechneter Lichtschein ohne teures Pixel-Rechnen je Frame."""
    groesse=radius*2
    surf=pygame.Surface((groesse,groesse),pygame.SRCALPHA)
    for r in range(radius,0,-1):
        alpha=round(184*(1-(r/radius)**.62)**2.1)
        pygame.draw.circle(surf,(*farbe,alpha),(radius,radius),r)
    return surf


def _licht(ebene,x,y,radius,farbe,staerke):
    if staerke<=.01:
        return
    radius=max(8,round(radius/12)*12)
    l=_leuchten(farbe,radius)
    l.set_alpha(round(255*_clamp(staerke)))
    ebene.blit(l,(round(x-radius),round(y-radius)))


@lru_cache(maxsize=8)
def _gebundene_sprite(d,name):
    """Schneidet lediglich transparente Außenfläche für den Renderer ab."""
    bild=d._originalbild(name)
    if bild is None:
        return None
    r=bild.get_bounding_rect()
    if r.w<5 or r.h<5:
        return None
    sprite=bild.subsurface(r).copy()
    # Krone und Petal treten auf der halbaufgelösten Effektebene auf.
    # Einmalig filtern statt pro Frame die 1000px-Quelldateien zu falten.
    max_kante=330 if name==BLUETE else 340 if name==KRONE else 0
    if max_kante and max(sprite.get_size())>max_kante:
        f=max_kante/max(sprite.get_size())
        sprite=pygame.transform.smoothscale(sprite,
                (max(1,round(sprite.get_width()*f)),max(1,round(sprite.get_height()*f))))
    return sprite


def _pose(d,nummer):
    # Die drei transparenten Pose-Dateien teilen ein normiertes Szenenraster.
    # Nicht automatisch auf nicht-transparenten Inhalt croppen: dies würde
    # Arme und Gesicht bei unterschiedlichen Handhaltungen falsch skalieren.
    return d._originalbild(POSEN[nummer])


def choreografie_verfuegbar(d):
    return d._originalbild(BUEHNE) is not None and all(_pose(d,i) is not None for i in range(3))


@lru_cache(maxsize=16)
def _petal_ersatz():
    """Stilisiertes, gefülltes einzelnes Lotusblatt für fehlende Bildmedien."""
    bild=pygame.Surface((120,190),pygame.SRCALPHA)
    umriss=[(60,4),(83,34),(108,73),(115,113),(103,147),
            (85,172),(60,186),(35,172),(17,147),(5,113),(12,73),(37,34)]
    pygame.draw.polygon(bild,(210,110,171,245),umriss)
    for i in range(10,0,-1):
        p=i/11
        pol=[_punkt(60+(x-60)*p,95+(y-95)*p) for x,y in umriss]
        pygame.draw.polygon(bild,(255,round(210-75*p),round(235-27*p),245),pol)
    pygame.draw.aalines(bild,(255,231,173,255),True,umriss)
    pygame.draw.aalines(bild,(255,239,213,200),False,[(60,15),(60,88),(59,176)])
    return bild


@lru_cache(maxsize=120)
def _gedrehtes_blatt(bild,breite,hoehe,winkel):
    # Cache-Schritte sind klein, damit die Blattposition nicht springt. Der
    # Cache fasst bewusst nur wenige zuletzt verwendete Transformationen.
    res=pygame.transform.smoothscale(bild,(max(1,breite),max(1,hoehe)))
    return pygame.transform.rotate(res,-winkel)


def _lotus(ebene,d,cx,cy,phase,groesse,vorne):
    """Einzelne Blätter öffnen sich pro Ring gestaffelt und mit eigenem Angelpunkt."""
    bild=_gebundene_sprite(d,BLUETE)
    if bild is None:
        bild=_petal_ersatz()
    # Zufällig verteilte Blätter werden bewusst vermieden. Erst öffnet sich
    # der innere Ring Mitte, dann die seitlichen, dann der äußere Ring.
    if vorne:
        winkel_ziele=[(-108,0), (108,0),(-78,1),(78,1),(-44,2),(44,2),(0,3)]
    else:
        winkel_ziele=[(-57,2),(57,2),(-34,1),(34,1),(0,0),(-87,3),(87,3)]
    for index,(winkel,ring) in enumerate(winkel_ziele):
        start=.012+ring*.055 + (.12 if vorne else 0)
        offen=_ramp(phase,start,start+.39)
        sichtbar=_ramp(phase,start,start+.12)
        if sichtbar<=.005:
            continue
        # Rotation schließt sich am Boden, nicht um die Bildmitte; die
        # Basis des Blattes bleibt auf dem Lotuszentrum verankert.
        schlag=math.sin(phase*13+index*.47)*1.6*offen
        if vorne:
            waagerecht=abs(winkel)/110
            laenge=groesse*_lerp(.34,.79+waagerecht*.23,offen)*sichtbar
            # Vorderer Blütenkranz liegt waagerechter; tiefster Petal vor
            # den Füßen. Die Foreshortening-Skalierung betont Perspektive.
            blatt_w=laenge*.68
            anker_y=cy+groesse*.10
            zielwinkel=winkel if winkel else 175
            w=_lerp(0,zielwinkel,offen)+schlag
        else:
            laenge=groesse*_lerp(.28,.92,offen)*sichtbar
            blatt_w=laenge*.50
            anker_y=cy-groesse*.03
            w=_lerp(winkel*.13,winkel,offen)+schlag
        # Umkehrung des Referenzwinkels passend zur Bildschirm-Y-Achse.
        rad=math.radians(w)
        x=cx+math.sin(rad)*laenge*.46
        y=anker_y-math.cos(rad)*laenge*.46
        # Quantisierung um zwei Pixel und zwei Grad hält den Cache klein,
        # ohne bei der 2D-Kamera sichtbare Stufensprünge zu verursachen.
        breit=max(2,round(blatt_w/2)*2)
        hoch=max(2,round(laenge/2)*2)
        im=_gedrehtes_blatt(bild,breit,hoch,round(w/2)*2)
        # Alle Pose-Layer bleiben silhouettenrein. Die Blätter behalten
        # ihre echte Deckkraft und verstecken nicht künstlich den Charakter.
        im.set_alpha(round((235 if vorne else 249)*sichtbar))
        ebene.blit(im,im.get_rect(center=_punkt(x,y)))


def _band_abschnitt(ebene,punkte,farbe,staerke):
    """Gefülltes Wasserband mit weicher Außenkante, reflektierendem Saum und Schaum."""
    if len(punkte)<3 or staerke<=.005:
        return
    oben=[];unten=[];kern=[]
    for j,(x,y,breite) in enumerate(punkte):
        pa=punkte[max(0,j-1)];pb=punkte[min(len(punkte)-1,j+1)]
        dx=pb[0]-pa[0];dy=pb[1]-pa[1]
        l=math.hypot(dx,dy) or 1
        nx,ny=-dy/l,dx/l
        b=max(.8,breite)
        oben.append(_punkt(x+nx*b,y+ny*b))
        unten.append(_punkt(x-nx*b,y-ny*b))
        kern.append(_punkt(x+nx*b*.39,y+ny*b*.39))
    al=_clamp(staerke)
    pygame.draw.polygon(ebene,(*farbe,round(133*al)),oben+unten[::-1])
    pygame.draw.lines(ebene,(151,242,255,round(141*al)),False,oben,2)
    pygame.draw.aalines(ebene,(241,255,255,round(225*al)),False,kern)
    pygame.draw.aalines(ebene,(103,200,248,round(200*al)),False,unten)
    for i in range(3,len(punkte)-2,4):
        x,y,b=punkte[i]
        p=punkte[i+1]
        pygame.draw.line(ebene,(203,249,255,round(125*al)),
                         _punkt(x,y),_punkt(_lerp(x,p[0],.72),_lerp(y,p[1],.72)),1)
        if i%7==3:
            pygame.draw.circle(ebene,(230,255,255,round(175*al)),
                               _punkt(x+b*1.25,y-b*.9),max(1,round(b*.17)))


def _wasserbaender(ebene,cx,cy,t,staerke,breite,vorne):
    """Drei räumliche Wasserhelices, Tiefensortierung vor/hinter dem Körper.

    Jeder Bandabschnitt ist ein Wasserpolygon, keine neonfarbene Einzellinie.
    Rotierende Phase verschiebt den hellen vorderen Teil, während der hintere
    Teil an der eigenen Tiefengrenze endet.
    """
    if staerke<=.005:
        return
    for i in range(3):
        farbe=((33,159,230),(56,210,239),(125,174,241))[i]
        punkte=[]
        radius=breite*(.68+i*.22)*(1+.11*math.sin(t*7+i))
        hoehe=84+i*19
        basis=cy-13-i*44
        # Umlaufende, aufsteigende und gewellte Bänder mit Tiefenwechseln.
        for j in range(63):
            p=j/62.
            a=t*(3.25+ i*.11) + p*math.tau*1.24 + i*2.08
            tiefe=math.sin(a)
            if (tiefe>=0) != vorne:
                _band_abschnitt(ebene,punkte,farbe,staerke*(.90 if vorne else .52))
                punkte=[]
                continue
            r=radius*(.78+.22*math.sin(math.pi*p))
            x=cx+math.cos(a)*r
            y=basis - hoehe*(p-.5) + tiefe*(22+i*5)
            y+=math.sin(a*2.6+t*3.1)*(6+i*2)
            bandbreite=(4+i*1.4)*(1+.45*tiefe)*(.20+.80*math.sin(math.pi*p)**.4)
            punkte.append((x,y,bandbreite))
        _band_abschnitt(ebene,punkte,farbe,staerke*(.90 if vorne else .52))


def _orbit(ebene,x,y,t,staerke,radius):
    """Drehendes goldenes und türkisfarbenes Siegel mit Partikeln im Raum."""
    if staerke<=.005:
        return
    rad=radius*staerke
    for i in range(2):
        r=pygame.Rect(round(x-rad-i*7), round(y-rad*.29-i*4),
                      max(1,round(rad*2+i*14)),max(1,round(rad*.58+i*8)))
        start=t*(.9+i*.2)+i*math.pi
        pygame.draw.arc(ebene,(67,202,255,round(140*staerke)),r,start,start+4.0,4)
        pygame.draw.arc(ebene,(255,228,162,round(220*staerke)),r,start,start+2.6,1)
    for i in range(14):
        a=t*1.7+i*math.tau/14
        sx=x+math.cos(a)*rad
        sy=y+math.sin(a)*rad*.29
        l=2+2*(i%3)
        pygame.draw.polygon(ebene,(255,220,172,round(220*staerke)),
                            [_punkt(sx,sy-l),_punkt(sx+l*.55,sy),
                             _punkt(sx,sy+l),_punkt(sx-l*.55,sy)])


def _spruehregen(ebene,cx,cy,t,s,front):
    if s<=.005:
        return
    menge=39 if front else 25
    for i in range(menge):
        theta=i*2.399+t*(1.9+(i%3)*.29)
        f=(i*.618+t*(.4+i%4*.09))%1
        radius=18+f*(180 if front else 128)
        x=cx+math.cos(theta)*radius
        y=cy+math.sin(theta)*radius*.55 - f*95
        alpha=round((.39 if front else .22)*255*s*math.sin(math.pi*f))
        r=1+(i%4)
        # Schmale Tropfen mit Lichtreflex an der Kante.
        pygame.draw.ellipse(ebene,(85,206,255,alpha),pygame.Rect(round(x), round(y),r+1,r*2+2))
        pygame.draw.circle(ebene,(226,250,255,alpha),_punkt(x,y),max(1,r//2))
        if i%7==0:
            pygame.draw.line(ebene,(255,234,167,alpha),_punkt(x-2,y),_punkt(x+4,y-8),1)


def _krone(ebene,d,cx,cy,t,staerke):
    """Die eigentliche Krone wächst aus den Wasserlinien, nicht nur aus einem Text."""
    if staerke<=.005:
        return
    _licht(ebene,cx,cy,110,_TUERKIS,.70*staerke)
    bild=_gebundene_sprite(d,KRONE)
    w=round(_lerp(34,166,staerke)*(1+.025*math.sin(t*13)))
    if bild is not None:
        h=max(1,round(bild.get_height()/bild.get_width()*w))
        # Die Krone bleibt über Aois Kopf; proportional Höhenbegrenzung,
        # damit Haare und Gesicht nicht vom Krone-Sprite verdeckt werden.
        if h>92:
            w=max(1,round(w*92/h));h=92
        im=pygame.transform.smoothscale(bild,(max(1,w),max(1,h)))
        im.set_alpha(round(240*staerke))
        ebene.blit(im,im.get_rect(center=_punkt(cx,cy)))
    else:
        hw=w*.48
        gezackt=[(cx-hw,cy+18),(cx-hw*.82,cy-13),
                 (cx-hw*.47,cy+2),(cx-hw*.28,cy-21),
                 (cx,cy-4),(cx+hw*.28,cy-21),
                 (cx+hw*.47,cy+2),(cx+hw*.82,cy-13),(cx+hw,cy+18)]
        pygame.draw.lines(ebene,(102,221,255,round(176*staerke)),False,
                          [_punkt(x,y) for x,y in gezackt],7)
        pygame.draw.aalines(ebene,(255,236,180,round(255*staerke)),False,
                            [_punkt(x,y) for x,y in gezackt])
        pygame.draw.ellipse(ebene,(222,249,255,round(230*staerke)),
                            pygame.Rect(round(cx-hw),round(cy+12),max(1,round(hw*2)),8),2)
    _orbit(ebene,cx,cy+13,t,staerke,w*.64)


def _hintergrund(ziel,d,zoom,tx,ty,licht):
    """Hintergrund folgt der Kamera langsamer als Charakter und Lotus."""
    bg=d._originalbild(BUEHNE)
    w,h=bg.get_size()
    f=max(BREITE/w,HOEHE/h)*zoom
    cw=min(w,max(1,round(BREITE/f)));ch=min(h,max(1,round(HOEHE/f)))
    x=round((w-cw)*(.5+tx));y=round((h-ch)*(.5+ty))
    r=pygame.Rect(max(0,min(w-cw,x)),max(0,min(h-ch,y)),cw,ch)
    # Der Hintergrund ist hochaufgelöst und wird nur moderat reprojiziert.
    ziel.blit(pygame.transform.scale(bg.subsurface(r),ziel.get_size()),(0,0))
    tint=pygame.Surface(ziel.get_size(),pygame.SRCALPHA)
    tint.fill((3,19,49,round(90-45*_clamp(licht))))
    ziel.blit(tint,(0,0))


@lru_cache(maxsize=24)
def _posengroesse(im,w,h):
    return pygame.transform.smoothscale(im,(w,h))


def _figur_abbilden(ziel,d,pose,cx,fuss,hoehe,winkel,verwindung):
    """Pose-Schlüsselbilder mit eigenem Körperpivot, leichtem Feder-/Drehimpuls.

    Die eigentliche Arm-Choreografie liegt in drei unterschiedlich gezeichneten
    Schlüsselposen; die Laufzeit bewegt die Figur zusätzlich unabhängig von
    Kamera und Lotus. Tiefe Kleidersäume folgen einem kleinen Windversatz.
    """
    im=_pose(d,pose)
    ow,oh=im.get_size()
    h=max(4,round(hoehe/4)*4);w=max(1,round(ow/oh*h))
    bild=_posengroesse(im,w,h)
    if abs(winkel)>.01:
        # Eine leicht pendelnde Körperachse vermittelt den Rückstoß beim
        # Abstoß. Der untere Pivot bleibt dabei an derselben Stelle.
        bild=pygame.transform.rotate(bild,winkel)
    r=bild.get_rect(midbottom=_punkt(cx,fuss))
    if abs(verwindung)<.6:
        ziel.blit(bild,r)
    else:
        # Der Wind zieht verstärkt am unteren Kleidsaum. Überlappungsfreie
        # dünne horizontale Zonen vermeiden ein springendes Gesamtbild.
        # Das Gesicht bleibt dabei unberührt (oberes Drittel fest).
        oben=round(bild.get_height()*.63)
        ziel.blit(bild,(r.x,r.y),(0,0,bild.get_width(),oben))
        schritt=12
        for y in range(oben,bild.get_height(),schritt):
            p=(y-oben)/max(1,bild.get_height()-oben)
            versatz=round(verwindung*p*p)
            h=min(schritt,bild.get_height()-y)
            ziel.blit(bild,(r.x+versatz,r.y+y),(0,y,bild.get_width(),h))
    return r


def _strahlen(ebene,cx,cy,p,s):
    if s<=.005:
        return
    for i in range(17):
        a=i*math.tau/17+.16
        inner=40+110*p+(i%4)*8
        outer=inner+(100+37*(i%5))*p
        dx,dy=math.cos(a),math.sin(a)*.67
        start=_punkt(cx+dx*inner,cy+dy*inner)
        ende=_punkt(cx+dx*outer,cy+dy*outer)
        farbe=(220,250,255) if i%3 else (255,211,144)
        pygame.draw.line(ebene,(*farbe,round(156*s)),start,ende,2)


def zeichne_buehne(ziel,d,phase):
    """Zeigt eine vollständige choreografierte Sicht zwischen Auge und Abstoß."""
    t=_clamp((phase-1.15)/1.73)
    erscheinen=_ramp(t,0,.24)
    aufstieg=_ramp(t,.03,.44)
    krone=_ramp(t,.24,.68)
    abgabe=_ramp(t,.73,.96)
    noch=1-_ramp(t,.85,1.0)*.32
    # Zoom zieht von einer großen Figur zu ihrer sich öffnenden Bühne;
    # anschließend schwenkt die Kamera Richtung Angriffshand. Die Bühne
    # wirkt dabei träger als der nähere Charakter (Parallaxe).
    kamera=1.20-.15*_ramp(t,0,.48)+.24*abgabe
    cx=_lerp(752,813,aufstieg)-87*abgabe
    # Die Krone bleibt im Bild, dann schiebt sich Aoi beim Stoß förmlich
    # zur Kamera. Der Boden läuft in der Nahaufnahme aus dem Bild.
    basis=598-12*aufstieg+8*math.sin(t*3.2)+160*abgabe
    fuss=670-78*aufstieg+260*abgabe
    hoehe=600-108*aufstieg+322*abgabe
    _hintergrund(ziel,d,kamera,.18*(1-aufstieg)-.07*abgabe,.14*(1-aufstieg),krone)

    hx,hy=cx/2,basis/2
    licht=_fx()
    _licht(licht,hx,hy-100,170,_TUERKIS,(.35+.65*krone)*noch)
    _licht(licht,hx,hy-5,145,_ROSA,.86*erscheinen)
    _licht(licht,hx,hy,105,GOLD,.66*krone)
    _spruehregen(licht,hx,hy-20,t,.6*erscheinen,False)
    _orbit(licht,hx,hy+4,t,.94*erscheinen,147)
    _wasserbaender(licht,hx,hy-57-45*abgabe,t,.96*krone*noch,142+40*abgabe,False)
    _lotus(licht,d,hx,hy,t,154+30*abgabe,False)
    # Krone steht als übernatürliche Erscheinung im Raum hinter Aois
    # Silhouette; ihr innerer Wasserkranz soll die Augen nicht verdecken.
    _krone(licht,d,hx,84-7*abgabe,t,krone*noch*(1-.5*abgabe))
    _auftragen(ziel,licht)

    # Die drei Attackenzeichnungen drehen sich sichtbar durch unterschiedliche
    # Hand-/Armhaltungen statt nur eine statische Illustration zu zoomen.
    pose=0 if t<.34 else 1 if t<.73 else 2
    wind=10*math.sin(t*11.)+18*abgabe
    neigung=2.3*math.sin(t*9.)-3.1*abgabe
    r=_figur_abbilden(ziel,d,pose,cx,fuss,hoehe,neigung,wind)

    front=_fx()
    _lotus(front,d,hx,hy,t,154+30*abgabe,True)
    _wasserbaender(front,hx,hy-57-45*abgabe,t,krone*noch,142+40*abgabe,True)
    _spruehregen(front,hx,hy-105,t,krone,True)
    if t<.73:
        # Der anwachsende Energieball hängt zwischen vorgestreckter Hand
        # und der Bahn der Krone. Bewegte Lichtreflexe folgen der Figur.
        anker=((.52,.38),) if pose==0 else ((.17,.09),(.88,.25))
        for u,v in anker:
            sx=(r.x+r.w*u)/2;sy=(r.y+r.h*v)/2
            _licht(front,sx,sy,62,_TUERKIS,.87*krone)
            rad=round(3+krone*13)
            if krone>.12:
                pygame.draw.circle(front,(177,246,255,round(175*krone)),_punkt(sx,sy),rad,2)
                pygame.draw.circle(front,(255,242,199,round(205*krone)),_punkt(sx,sy),max(2,rad//3))
    else:
        # Der hohe Druck zieht die Kraft in den deutlich nach vorn
        # gestellten Arm. Kamera- und Figurenbewegung laufen gemeinsam auf.
        # Vordere Attackenhand der dritten Illustration (normierte
        # Posekoordinaten). Kameratransformation bestimmt den Lichtursprung.
        sx=(r.x+r.w*.42)/2;sy=(r.y+r.h*.285)/2
        _licht(front,sx,sy,70+65*abgabe,_TUERKIS,.87)
        _licht(front,sx,sy,46+31*abgabe,GOLD,.9)
        _strahlen(front,sx,sy,abgabe,.88*abgabe)
        rad=round(10+25*abgabe)
        pygame.draw.circle(front,(203,249,255,220),_punkt(sx,sy),rad,3)
        pygame.draw.circle(front,(255,245,219,232),_punkt(sx,sy),max(2,rad//3))
    _auftragen(ziel,front)
    # Kurzer weicher Kantenreflex jeweils beim Posenschnitt, keine Stroboskope.
    # Er verbindet die getrennten Zeichnungen ohne geisterhafte Doppelbilder.
    impuls=max(0.,1-abs(t-.34)/.037,1-abs(t-.73)/.037)
    if impuls>.005:
        fx=_fx()
        _strahlen(fx,hx,hy-90,.4,impuls*.56)
        _auftragen(ziel,fx)


@lru_cache(maxsize=6)
def _wellenersatz():
    """Mehrschichtiger, weich geschwungener Ozeankamm als Offline-Rückfall."""
    surf=pygame.Surface((600,210),pygame.SRCALPHA)
    for schicht in range(4):
        pts=[]
        for i in range(80):
            x=i*600/79
            t=i/79
            y=60+math.sin(t*math.tau*1.45+schicht*.7)*22
            y-=35*math.exp(-((t-.52)/.17)**2)
            y+=schicht*18
            pts.append(_punkt(x,y))
        farben=((31,115,207,194),(45,169,231,186),(107,224,255,201),(212,252,255,220))
        pygame.draw.polygon(surf,farben[schicht],pts+[(599,209),(0,209)])
        pygame.draw.aalines(surf,(243,255,255,210),False,pts)
    return surf


def zeichne_wasserstoss(ziel,d,phase):
    """Perspektivisch anschwellender Vordergrund-Wasserstoß, dann Brett-Reveal.

    Er beginnt auf der separaten Angriffsebene, wächst zur Kamera und zieht
    als schäumende Welle quer über das bereits korrekt gezeichnete Brett.
    Bei 3,60 s ist die optische Ebene vollständig verschwunden.
    """
    p=_clamp((phase-2.88)/.72)
    s=_ramp(p,0,.15)*(1-_ramp(p,.67,.99))
    if s<=.005:
        return
    fx=_fx()
    druck=_ramp(p,0,.55)
    x=_lerp(330,320,druck);y=_lerp(132,188,druck)
    _licht(fx,x,y,round(65+155*druck),_TUERKIS,s*.95)
    _strahlen(fx,x,y,druck,s*.84)
    # Ring mit körperlicher Wasserbreite statt vieler zufälliger Lichtlinien.
    r=22+druck*340
    for j in range(3):
        rw=r*(1+j*.14);rh=rw*(.56+.25*druck)
        rect=pygame.Rect(round(x-rw),round(y-rh),max(2,round(rw*2)),max(2,round(rh*2)))
        al=round(190*s*(1-j*.19))
        pygame.draw.ellipse(fx,(33,162,235,round(al*.72)),rect,max(2,round(10+13*druck)))
        pygame.draw.ellipse(fx,(211,251,255,al),rect.inflate(-4,-4),max(1,round(2+3*druck)))
        pygame.draw.arc(fx,(255,222,175,round(al*.8)),rect.inflate(5,5),.35+j,2.4+j,2)
    _auftragen(ziel,fx)
    wave=_gebundene_sprite(d,WELLE)
    if wave is None:
        wave=_wellenersatz()
    # Der tatsächliche Wellenkamm expandiert schräg und passiert die Kamera,
    # wobei er erst den unteren und dann den gesamten sichtbaren Raum füllt.
    f=_ramp(p,.04,.62)
    breite=round(300+BREITE*1.43*f)
    hoehe=max(2,round(breite*wave.get_height()/wave.get_width()))
    hoehe=min(round(HOEHE*1.5),hoehe)
    im=pygame.transform.smoothscale(wave,(breite,hoehe))
    im=pygame.transform.rotate(im,round(5+11*f))
    im.set_alpha(round(243*s))
    xy=_punkt(_lerp(660,392,f),_lerp(264,320,f)+400*_ramp(p,.58,1.))
    ziel.blit(im,im.get_rect(center=xy))
    vorn=_fx()
    _spruehregen(vorn,x,y,p*1.8,s,True)
    # Richtungsgebundene kurze Schaumreflexe. Vorderste Spritzer bewegen
    # sich schneller und verlassen zum Ende ohne harten Weißblitz das Bild.
    for i in range(36):
        f=(p*1.9+i*.173)%1
        a=i*2.399
        r=(16+f*330)*druck
        dx=math.cos(a);dy=math.sin(a)*.74
        qx=x+dx*r;qy=y+dy*r
        al=round(190*s*math.sin(math.pi*f))
        pygame.draw.line(vorn,(232,255,255,al),_punkt(qx,qy),
                         _punkt(qx+dx*(8+13*druck),qy+dy*(8+13*druck)),max(1,round(1+2*druck)))
    _auftragen(ziel,vorn)
