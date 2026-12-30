"""Aois 2,5D-Gezeitenkrone: perspektivische Welt, Tiefensortierung und Filmbahn.

Die Illustrator-Sprites bleiben 2D; Bühne und magische Objekte besitzen jedoch
Weltkoordinaten X/Y/Z und werden durch eine bewegliche räumliche Kamera auf den
Bildschirm projiziert. Es gibt keine Physik- oder RNG-Änderung. Jede Sekunde
bestimmt das Filmbild vollständig (Pause, Sprung und Skip bleiben deterministisch).
"""
from dataclasses import dataclass
from functools import lru_cache
import math
import pygame
from spiel.darstellung import BREITE, HOEHE, GOLD
from spiel.aoi_choreografie import (
    BUEHNE, POSEN, BLUETE, KRONE, WELLE, _petal_ersatz, _wellenersatz,
)
# Bei einer unvollständigen Installation bleibt die 3.0-Sequenz verfügbar.
try:
    from spiel.aoi_25d_figur import zeichne_figur_25d
except ImportError:
    zeichne_figur_25d = None

FERNE = "kino_aoi_v4_fern.jpg"
MITTE = "kino_aoi_v4_mitte.png"
VORNE = "kino_aoi_v4_vorn.png"
TROPFEN = "kino_aoi_v4_tropfen.png"
_FOKAL = 1150.0
_W, _H = BREITE//2, HOEHE//2
_TUERKIS = (57, 210, 255)
_ROSA = (255, 135, 205)
_CYANLICHT = (105, 235, 255)


def _clamp(p):
    return min(1., max(0., p))


def _smooth(p):
    p = _clamp(p)
    return p*p*(3.-2.*p)


def _ramp(p,a,b):
    return _smooth((p-a)/(b-a))


def _lerp(a,b,p):
    return a+(b-a)*p


def _punkt(x,y):
    return round(x),round(y)


@dataclass(frozen=True)
class PerspektivKamera:
    """Orbit um einen Bühnenpunkt; Y zeigt nach oben, Z in Richtung Publikum.

    Die Tiefenwerte sind echte Kameraraum-Distanzen (kleiner = näher an
    der Linse). Der Projektionsfaktor hängt invers vom Tiefenwert ab.
    """
    gier: float
    neigung: float
    distanz: float
    zielhoehe: float
    bildmitte_x: float
    bildmitte_y: float

    def projiziere(self,x,y,z):
        sg,cg=math.sin(self.gier),math.cos(self.gier)
        sn,cn=math.sin(self.neigung),math.cos(self.neigung)
        yy=y-self.zielhoehe
        # Kamerabasis: rechts, oben, vorwärts. Der Orbitort liegt immer
        # distanz Einheiten auf der entgegengesetzten Vorwärtsachse.
        rechts=x*cg-z*sg
        nach_oben=-x*sg*sn+yy*cn-z*cg*sn
        tiefe=self.distanz-x*sg*cn-yy*sn-z*cg*cn
        if tiefe<.18:
            return None
        faktor=_FOKAL/tiefe
        return (self.bildmitte_x+rechts*faktor,
                self.bildmitte_y-nach_oben*faktor,
                tiefe,faktor)


def _kamera(t):
    # Der Beginn ist eine tiefe, nahe Position. Beim Aufstieg fährt die
    # Kamera zur Seite und zurück; die Angriffshand wird danach angefahren.
    entfaltung=_ramp(t,0,.49)
    stoss=_ramp(t,.70,1.0)
    gier=_lerp(-.34,.27,entfaltung)-.23*stoss
    neigung=_lerp(-.105,.075,entfaltung)-.165*stoss
    distanz=_lerp(6.7,7.45,entfaltung)-2.55*stoss
    zielhoehe=_lerp(1.45,1.67,entfaltung)+.48*stoss
    x=_lerp(760,808,entfaltung)-126*stoss
    y=340+30*entfaltung-40*stoss
    # Ein kurzer einzelner Rückstoß statt dauernden Screen-Shakes.
    impuls=math.sin(max(0.,t-.75)*46)*math.exp(-max(0.,t-.75)*13)
    if t<.75:
        impuls=0.
    return PerspektivKamera(gier,neigung,distanz,zielhoehe,
                          x+7*impuls,y-4*impuls)


def _fx():
    return pygame.Surface((_W,_H),pygame.SRCALPHA)


def _auftragen(ziel,ebene):
    ziel.blit(pygame.transform.smoothscale(ebene,ziel.get_size()),(0,0))


@lru_cache(maxsize=32)
def _leuchtsprite(farbe):
    """Weicher, vorberechneter Radialverlauf für lokales Licht."""
    s=pygame.Surface((128,128),pygame.SRCALPHA)
    for r in range(63,0,-1):
        alpha=round(180*(1-r/63.)**1.8)
        pygame.draw.circle(s,(*farbe,alpha),(64,64),r)
    return s


@lru_cache(maxsize=42)
def _leuchtskalierung(farbe,w,h):
    return pygame.transform.smoothscale(_leuchtsprite(farbe),(max(1,w),max(1,h)))


def _licht(ebene,x,y,radius,farbe,staerke,breitenfaktor=1.):
    if staerke<=.008:
        return
    r=max(4,round(radius/6)*6)
    w=max(6,round(r*2*breitenfaktor/6)*6)
    b=_leuchtskalierung(farbe,w,r*2)
    b.set_alpha(round(255*_clamp(staerke)))
    ebene.blit(b,b.get_rect(center=_punkt(x,y)))


@lru_cache(maxsize=24)
def _gebunden(d,name,maxkante=800):
    original=d._originalbild(name)
    if original is None:
        return None
    r=original.get_bounding_rect(min_alpha=32)
    if r.w<5 or r.h<5:
        return None
    bild=original.subsurface(r).copy()
    f=min(1.,maxkante/max(bild.get_size()))
    if f<1.:
        bild=pygame.transform.smoothscale(bild,
            (max(1,round(bild.get_width()*f)),max(1,round(bild.get_height()*f))))
    return bild


@lru_cache(maxsize=68)
def _sprite_drehung(bild,w,h,winkel,flip=False):
    """Originaltextur einmalig auf projizierte Bildgröße skalieren und drehen."""
    if flip:
        bild=pygame.transform.flip(bild,True,False)
    s=(pygame.transform.scale if w*h>470000 else pygame.transform.smoothscale)(bild,(max(1,w),max(1,h)))
    return pygame.transform.rotate(s,winkel) if winkel else s


def _sprite(ziel,bild,center,w,h,winkel=0.,alpha=255,flip=False):
    if bild is None or min(w,h)<2 or alpha<2:
        return
    # Quantisierte Transformationsschritte halten große Cache-Flächen
    # begrenzt; die projizierte Position selbst bleibt pixelgenau.
    w=max(2,round(w/4)*4)
    h=max(2,round(h/4)*4)
    winkel=round(winkel/2)*2
    im=(_sprite_drehung.__wrapped__ if w*h>300000 else _sprite_drehung)(bild,w,h,winkel,flip)
    im.set_alpha(min(255,max(0,round(alpha))))
    ziel.blit(im,im.get_rect(center=_punkt(*center)))


def szene_25d_verfuegbar(d):
    """Eine fehlende Tiefenlage darf nicht zum Absturz führen."""
    return (zeichne_figur_25d is not None
            and all(d._originalbild(p) is not None for p in POSEN)
            and (d._originalbild(FERNE) is not None or d._originalbild(BUEHNE) is not None))


def _panorama(ziel,d,kamera):
    """Fernfeld: fotografische Kulisse liegt weit jenseits der Wasserbühne.

    Die Mitte und Vordergrundobjekte unten haben ausdrücklich andere
    Kameratiefen. Der Panoramaausschnitt rotiert mit der Sichtachse statt
    den Nahobjekten zu folgen.
    """
    bg=d._originalbild(FERNE)
    if bg is None:
        bg=d._originalbild(BUEHNE)
    if bg is None:
        ziel.fill((9,35,69))
        return
    w,h=bg.get_size()
    # Freier Overscan für Kamerabewegungen, so dass keine Außenränder sichtbar werden.
    zoom=max(BREITE/w,HOEHE/h)*(1.28+(.15*_ramp(7.5-kamera.distanz,0,2.7)))
    cw=min(w,max(1,round(BREITE/zoom)));ch=min(h,max(1,round(HOEHE/zoom)))
    x=(w-cw)/2+(w-cw)*kamera.gier*1.1
    # Die Horizontposition reagiert auf die Kameraneigung. Ein bisschen
    # mehr Wasser nach unten lässt die schwebende Figur frei stehen.
    y=(h-ch)*(.79+kamera.neigung*.9)
    crop=pygame.Rect(round(max(0,min(w-cw,x))),round(max(0,min(h-ch,y))),cw,ch)
    ziel.blit(pygame.transform.scale(bg.subsurface(crop),ziel.get_size()),(0,0))


def _architektur(ziel,d,kamera,vorne):
    """Unabhängige bemalte Billboards an festen Weltorten, mit Parallaxe."""
    if vorne:
        bild=_gebunden(d,VORNE,720)
        if bild is None:
            return
        objekte=((-3.55,-.18,1.8,3.8,False),(2.60,-.25,1.5,4.0,True))
    else:
        bild=_gebunden(d,MITTE,820)
        if bild is None:
            return
        objekte=((-5.7,.0,-3.8,4.0,False),(5.65,.0,-5.2,3.8,True))
    for x,y,z,h,flip in objekte:
        fuss=kamera.projiziere(x,y,z)
        oben=kamera.projiziere(x,y+h,z)
        if fuss is None or oben is None:
            continue
        hoehe=math.hypot(fuss[0]-oben[0],fuss[1]-oben[1])
        w=hoehe*bild.get_width()/bild.get_height()
        mitte=((fuss[0]+oben[0])*.5,(fuss[1]+oben[1])*.5)
        if mitte[0]+w/2<0 or mitte[0]-w/2>BREITE:
            continue
        winkel=math.degrees(math.atan2(oben[0]-fuss[0],fuss[1]-oben[1]))
        _sprite(ziel,bild,mitte,w*max(.83,math.cos(kamera.gier)),hoehe,
                winkel,208 if vorne else 249,flip=flip)


@lru_cache(maxsize=1)
def _vignette():
    """Abgeblendet an den Tiefenrändern, heller im Handlungszentrum."""
    im=pygame.Surface((BREITE//8,HOEHE//8),pygame.SRCALPHA)
    w,h=im.get_size()
    for y in range(h):
        for x in range(w):
            dx=abs((x-w*.59)/(w*.68))
            dy=abs((y-h*.51)/(h*.67))
            im.set_at((x,y),(3,12,35,round(115*_clamp((dx*dx+dy*dy)*.76))))
    return pygame.transform.smoothscale(im,(BREITE,HOEHE))


def _bodenringe(ebene,kamera,t,ladung):
    """Wasserfläche mit rotierenden Glyphen und Lichtbrechung auf Y=0.

    Alle 48 Ringpunkte werden projiziert; auch perspektivische Verkürzung
    und Horizontlage ergeben sich aus der laufenden Kamera.
    """
    for i in range(5):
        phase=(t*.9+i*.21)%1.
        rad=.30+phase*2.7
        al=round((.12+.32*ladung)*255*math.sin(math.pi*phase))
        if al<=2:
            continue
        punkte=[]
        for j in range(65):
            a=math.tau*j/64
            r=rad*(1+.024*math.sin(a*7+t*16))
            p=kamera.projiziere(r*math.cos(a),.018,r*math.sin(a))
            if p is not None:
                punkte.append(_punkt(p[0]/2,p[1]/2))
        if len(punkte)>4:
            pygame.draw.lines(ebene,(38,160,230,al//2),False,punkte,4)
            pygame.draw.aalines(ebene,(162,245,255,al),False,punkte)
    for i in range(32):
        a=t*2.4+i*math.tau/32
        r=2.15+.12*math.sin(i*2.399+t*7)
        p=kamera.projiziere(r*math.cos(a),.032,r*math.sin(a))
        if p is None:
            continue
        x,y=p[0]/2,p[1]/2
        k=max(1.,p[3]*.018)
        alpha=round(160*ladung)
        pygame.draw.polygon(ebene,(*GOLD,alpha),
            [_punkt(x,y-k*.7),_punkt(x+k,y),_punkt(x,y+k*.7),_punkt(x-k,y)])


def _lotusobjekte(kamera,t):
    """Öffnende Lotusblätter sind radiale Weltachsen und nicht nur Rotationen
    um einen Punkt im fertigen Bildschirmbild. Ein Blatt hat Basis und Spitze
    sowie eine Tangentialachse; die Kameraprojektion legt Größe und Winkel fest.
    """
    objekte=[]
    for ring,n in ((0,9),(1,8)):
        for i in range(n):
            start=.025+ring*.075+(i%3)*.035
            offen=_ramp(t,start,start+.38+ring*.10)
            sichtbar=_ramp(t,start,start+.13)
            if sichtbar<.02:
                continue
            a=i*math.tau/n+ring*.21+(.13*t)
            ca,sa=math.cos(a),math.sin(a)
            br=.13+ring*.28
            # Die Blätter fächern sich, gleichzeitig steigt die Spitze bei
            # hinterer Ansicht an (die sichtbaren vorderen Spitzen bleiben
            # unterhalb von Aois Knien).
            len_rad=_lerp(.18,1.93+ring*.56,offen)*sichtbar
            y0=.055+ring*.03
            ty=_lerp(1.25+ring*.35, .50+ring*.12,offen)*sichtbar
            ty+=max(0.,-sa)*.38*offen
            ty+=.045*math.sin(t*21+i)
            a3=(ca*br,y0,sa*br)
            b3=(ca*len_rad,ty,sa*len_rad)
            p0=kamera.projiziere(*a3)
            p1=kamera.projiziere(*b3)
            if p0 is None or p1 is None:
                continue
            d=(p0[2]+p1[2])*.5
            laenge=math.hypot(p1[0]-p0[0],p1[1]-p0[1])
            winkel=math.degrees(math.atan2(p1[0]-p0[0],p0[1]-p1[1]))
            # Bei der Seitenansicht verkürzt die projizierte Tangente
            # die Breite, ohne das Motiv auf eine Linie zu reduzieren.
            tangent=.54+.30*ring
            mx=(a3[0]+b3[0])*.5
            my=(a3[1]+b3[1])*.5
            mz=(a3[2]+b3[2])*.5
            q0=kamera.projiziere(mx-sa*tangent,my,mz+ca*tangent)
            q1=kamera.projiziere(mx+sa*tangent,my,mz-ca*tangent)
            if q0 is None or q1 is None:
                continue
            tang=math.hypot(q1[0]-q0[0],q1[1]-q0[1])*.67
            breit=max(laenge*.26,min(laenge*.70,tang))
            objekte.append((d,((p0[0]+p1[0])/4,(p0[1]+p1[1])/4),
                            breit/2,laenge/2,-winkel,255*sichtbar))
    return sorted(objekte,key=lambda b:-b[0])


def _lotus(ebene,d,objekte,tiefe,vorne):
    bild=_gebunden(d,BLUETE,380)
    if bild is None:
        bild=_petal_ersatz()
    for z,mitte,w,h,winkel,alpha in objekte:
        if (z<tiefe)!=vorne:
            continue
        _sprite(ebene,bild,mitte,w,h,winkel,alpha*(.94 if vorne else .98))


def _wassersegmente(kamera,t,ladung,stoss):
    """Drei Flüssigkeitsbänder auf einer aufsteigenden ein-/mehrgängigen Helix.

    Segmente besitzen unabhängige Tiefen und perspektivische Breiten.
    Tiefensortierung trennt Vorder-/Hinterseite der tatsächlichen Figur.
    """
    segmente=[]
    if ladung<.015:
        return segmente
    for i in range(3):
        farbe=((21,124,201),(37,173,221),(74,164,235))[i]
        punkte=[]
        for j in range(76):
            u=j/75
            a=t*(6.4+.42*i)+i*2.094+u*math.tau*(1.01+i*.09)
            rad=(1.34+.31*i)*(.75+.25*math.sin(math.pi*u))
            rad*=1+.10*math.sin(a*2.1+t*10+i)
            rad*=1+.23*stoss
            y=.46+i*.34+u*(1.35+.24*i)+.1*math.sin(a*2+t*9)
            # Die nahe Hälfte der Helix fließt etwas tiefer um den
            # Körper, die hohen Kronenbahnen liegen hinter dem Kopf.
            naechste_seite=max(0.,math.sin(a+kamera.gier))
            y-=(.50+i*.10+.23*stoss)*naechste_seite**.72
            # Am Angriff zieht sich die Kraft zur Vorderhand und löst sich.
            x=rad*math.cos(a)-.12*stoss
            z=rad*math.sin(a)+.21*stoss
            q=kamera.projiziere(x,y,z)
            if q is None:
                punkte.append(None)
                continue
            breite=(.038+.011*i)*q[3]*(.25+.75*math.sin(math.pi*u)**.45)/2
            breite*=1.+.18*math.sin(u*math.tau*5+t*18+i)+.10*math.sin(u*math.tau*11-t*12+i)
            # Ein leicht breiteres Band erhöht die erkennbare Wasserfläche,
            # ohne die Figur mit undurchsichtigen Streifen zu verdecken.
            punkte.append((q[0]/2,q[1]/2,q[2],max(.8,breite*1.35)))
        for j,(a,b) in enumerate(zip(punkte,punkte[1:])):
            if a is None or b is None:
                continue
            segmente.append(((a[2]+b[2])/2,a,b,farbe,i,j))
    return sorted(segmente,key=lambda seg:-seg[0])


def _wasserrinne(ebene,punkte,farbe,f):
    """Ein tatsächlich zusammenhängendes, fließendes Wasserbandstück."""
    if len(punkte)<2 or f<=.015:
        return
    oben=[];unten=[];kern=[];glanz=[]
    kanten=[]
    for j,(x,y,_,w) in enumerate(punkte):
        pa=punkte[max(0,j-1)];pb=punkte[min(len(punkte)-1,j+1)]
        dx=pb[0]-pa[0];dy=pb[1]-pa[1]
        l=math.hypot(dx,dy) or 1
        nx,ny=-dy/l,dx/l
        b=max(.65,w)
        oben.append(_punkt(x+nx*b,y+ny*b))
        unten.append(_punkt(x-nx*b,y-ny*b))
        k=.25+.17*math.sin(j*.72)
        kern.append(_punkt(x-nx*b*.43,y-ny*b*.43))
        glanz.append(_punkt(x+nx*b*k,y+ny*b*k))
        kanten.append((x,y,nx,ny,b))
    # Volumiger, mehrstufiger Farbverlauf über der gesamten gekrümmten
    # Fläche statt einzelner überlappender Rechtecke (keine Nahtkanten).
    pygame.draw.polygon(ebene,(*farbe,round(197*f)),oben+unten[::-1])
    pygame.draw.polygon(ebene,(17,104,181,round(167*f)),glanz+unten[::-1])
    pygame.draw.polygon(ebene,(96,214,244,round(146*f)),oben+kern[::-1])
    pygame.draw.aalines(ebene,(193,245,255,round(231*f)),False,oben)
    pygame.draw.aalines(ebene,(96,192,251,round(177*f)),False,unten)
    pygame.draw.aalines(ebene,(222,251,255,round(186*f)),False,glanz)
    # Nahezu weiße, kleine Schaumreflexe liegen an der freien Kante
    # und wandern kontinuierlich mit der rotierten Weltkurve.
    for j in range(2,len(punkte)-2,4):
        x,y,nx,ny,w=kanten[j]
        p0=oben[j-1];p1=oben[j+1]
        r=round(w*.31)
        pygame.draw.aaline(ebene,(234,253,255,round(205*f)),
                          p0,_punkt(x+nx*w*1.41,y+ny*w*1.41))
        pygame.draw.aaline(ebene,(235,253,255,round(165*f)),
                          _punkt(x+nx*w*1.41,y+ny*w*1.41),p1)
        if r>=1:
            pygame.draw.circle(ebene,(245,255,255,round(162*f)),oben[j],r)


@lru_cache(maxsize=24)
def _sichtmaske(w,h,minimum):
    """Weiches Alpha-Fenster zum Schutz der Silhouette im Vorderwasser."""
    klein=pygame.Surface((72,72),pygame.SRCALPHA)
    klein.fill((255,255,255,255))
    for r in range(35,0,-1):
        alpha=round(minimum+(255-minimum)*_smooth((r/35-.22)/.78))
        pygame.draw.circle(klein,(255,255,255,alpha),(36,36),r)
    return pygame.transform.smoothscale(klein,(max(1,w),max(1,h)))


def _wasser(ebene,segmente,tiefe,vorne,staerke,anker=None):
    """Zusammenhängende Wasserflächen werden an der Tiefenebene geteilt.

    Die Projektion bleibt dreidimensional, die Malreihenfolge ergibt sich
    aus der mittleren Tiefe jedes sichtbaren Strömungsabschnitts. Mehrere
    Abschnitte einer Helix können abwechselnd vor/hinter dem Körper liegen.
    """
    if staerke<=.008:
        return
    # Die vollständige Bandkurve wird aus ihren zeitlich indizierten
    # Segmenten rekonstruiert. Tritt sie durch die Tiefenebene des
    # Figuren-Billboards, endet der hintere/vordere Strömungsabschnitt.
    baender=[]
    for i in range(3):
        geordnet=sorted((s for s in segmente if s[4]==i),key=lambda seg:seg[5])
        kurve=[];farb=None
        for z,a,b,farbe,_,j in geordnet:
            passend=(z<tiefe)==vorne
            if not passend:
                if len(kurve)>1:
                    baender.append((sum(x[2] for x in kurve)/len(kurve),kurve,farb))
                kurve=[]
                continue
            if not kurve:
                kurve=[a]
                farb=farbe
            kurve.append(b)
        if len(kurve)>1:
            baender.append((sum(x[2] for x in kurve)/len(kurve),kurve,farb))
    ziel=_fx() if vorne and anker is not None else ebene
    for z,kurve,farbe in sorted(baender,key=lambda seg:-seg[0]):
        _wasserrinne(ziel,kurve,farbe,staerke*(.80 if vorne else .69))
    if ziel is ebene:
        return
    rect=anker["rect"]
    kx,ky=(v/2 for v in anker["kopf"])
    # Noch im sichtbaren Vorderraum ist Wasser über Gesicht/Brust fast
    # glasklar; ein weiches Fenster statt eines hart abgeschnittenen
    # Wasserstrahls schützt Aois Gesichtsausdruck und ihren Hand-Angriff.
    s=_sichtmaske(max(50,round(rect.w*.28/8)*8),max(44,round(rect.h*.22/8)*8),30)
    ziel.blit(s,s.get_rect(center=_punkt(kx,ky)),special_flags=pygame.BLEND_RGBA_MULT)
    s=_sichtmaske(max(66,round(rect.w*.40/8)*8),max(70,round(rect.h*.36/8)*8),97)
    ziel.blit(s,s.get_rect(center=_punkt(kx,ky+rect.h*.105)),special_flags=pygame.BLEND_RGBA_MULT)
    ebene.blit(ziel,(0,0))

def _tropfenobjekte(kamera,t,ladung,stoss):
    ergebnis=[]
    for i in range(82):
        u=(i*.618+t*(.92+.19*(i%4)))%1.
        a=i*2.399+t*(2.5+.13*(i%6))
        radius=1.0+u*(1.45+.70*stoss)
        y=.25+u*(2.6+.5*stoss)+.16*math.sin(a*3.1)
        x=math.cos(a)*radius
        z=math.sin(a)*radius
        q=kamera.projiziere(x,y,z)
        if q is None:
            continue
        s=max(2.,q[3]*(.020+.006*(i%5))*.5)
        alpha=round(225*ladung*math.sin(math.pi*u))
        ergebnis.append((q[2],q[0]/2,q[1]/2,s,alpha,math.degrees(a)%360,i))
    return sorted(ergebnis,key=lambda b:-b[0])


def _tropfen(ebene,d,objekte,tiefe,vorne):
    bild=_gebunden(d,TROPFEN,100)
    for z,x,y,s,alpha,winkel,i in objekte:
        if (z<tiefe)!=vorne or alpha<=3:
            continue
        if bild is not None and i%3==0:
            _sprite(ebene,bild,(x,y),s*2.1,s*3.8,winkel,alpha)
        elif i%11==0:
            pygame.draw.lines(ebene,(255,231,173,alpha),False,
                              [_punkt(x-s,y),_punkt(x+s,y),_punkt(x,y-s*1.7)],1)
            pygame.draw.line(ebene,(255,248,207,alpha),_punkt(x,y-s*1.7),_punkt(x,y+s*1.7),1)
        else:
            pygame.draw.ellipse(ebene,(78,220,255,alpha//2),
                              pygame.Rect(round(x-s*.6),round(y-s),max(2,round(s*1.2)),max(2,round(s*2.))))
            pygame.draw.circle(ebene,(222,251,255,alpha),_punkt(x,y-s*.45),max(1,round(s*.38)))


def _krone(ebene,d,kamera,kopf,t,ladung,stoss):
    """Kronenmanifestation schwebt am Kopf, bleibt als Magie im Hinterraum.

    Der tatsächliche Ring um die Krone ist im Weltraum gedreht; das bemalte
    Kristallornament selbst bleibt ein Billboard, um den Illustrationsstil
    zu bewahren. Es wird nicht behauptet, dies sei ein 3D-Mesh.
    """
    if ladung<=.012:
        return
    hoch=kamera.projiziere(0.,3.45,-.58)
    if hoch is None:
        return
    hx,hy=kopf
    x=(hx*.74+hoch[0]*.26)/2
    # Sichtbarer Abstand zum Gesicht bei jeder Kameraneigung, moderater
    # Bildrandabstand bevor die Letterbox des übergeordneten Films greift.
    y=max(69,min(92.,(hy-43)/2))
    alpha=ladung*(1.-.32*stoss)
    _licht(ebene,x,y,105,_TUERKIS,.57*alpha)
    bild=_gebunden(d,KRONE,380)
    w=(76+130*ladung)*max(.86,math.cos(kamera.gier*1.5))
    h=w*.57
    if bild is not None:
        h=w*bild.get_height()/bild.get_width()
        # Bei Letterbox-Rand verkleinern, damit keine Kronenspitze
        # abgeschnitten wird. Ziel: ganz sichtbar, hinter der Figur.
        if y-h/2<30:
            h=max(24,(y-29)*2)
            w=h*bild.get_width()/bild.get_height()
        _sprite(ebene,bild,(x,y),w,h,math.sin(t*11)*4,min(255,255*alpha*1.25))
    else:
        a=[_punkt(x+w*.43*(i/4-1),y-(14 if i%2 else 4)) for i in range(9)]
        pygame.draw.lines(ebene,(114,225,255,round(225*alpha)),False,a,4)
    # Drehender perspektivischer Zierkreis um die Krone.
    punkte=[]
    for j in range(48):
        a=j*math.tau/47+t*2.
        q=kamera.projiziere(math.cos(a)*.96,3.27+.11*math.sin(a*2),-.55+math.sin(a)*.69)
        if q is not None:
            # Ringe an die tatsächlich sichtbare Krone ankoppeln.
            punkte.append(_punkt(x+(q[0]-hoch[0])/2,y+7+(q[1]-hoch[1])/2))
    if len(punkte)>3:
        pygame.draw.aalines(ebene,(*GOLD,round(175*alpha)),True,punkte)


def _reflexion(ziel,figur,anker,fuss,t,ladung):
    """Sichtbarer, in der Wasserfläche gestauchter Figurenreflex.

    Die Spiegelung ist stilisiert (kein raytracing). Sie folgt der
    bereits animierten Körperform, wird wellenförmig versetzt und blendet
    zur nahen Kamera hin ab.
    """
    y=round(fuss[1])+7
    if y>=HOEHE-15:
        return
    r=anker["rect"].clip(figur.get_rect())
    if r.w<8 or r.h<8:
        return
    teil=figur.subsurface(r)
    h=min(210,max(30,round(r.h*.32)))
    gespiegelt=pygame.transform.flip(teil,False,True)
    gespiegelt=pygame.transform.smoothscale(gespiegelt,(r.w,h))
    # Schmale horizontale Reflexionsstreifen, nie harte volle Spiegelung.
    for yy in range(0,h,8):
        sh=min(8,h-yy)
        streifen=gespiegelt.subsurface(pygame.Rect(0,yy,r.w,sh))
        streifen.set_alpha(round((44+16*ladung)*(1-yy/h)))
        dx=round((2+yy*.045)*math.sin(t*15+yy*.14))
        ziel.blit(streifen,(r.x+dx,y+yy))


def _handlicht(ebene,anker,t,ladung,stoss):
    if ladung<=.02:
        return
    haende=[anker["hand"]]
    if "hand2" in anker and t<.73:
        haende.append(anker["hand2"])
    for i,(px,py) in enumerate(haende):
        x,y=px/2,py/2
        staerke=ladung*(.92 if i==0 else .60)
        radius=(54+41*stoss)*staerke
        _licht(ebene,x,y,radius,_TUERKIS,.79*staerke)
        _licht(ebene,x,y,radius*.48,GOLD,.86*staerke)
        rr=max(2.,5+10*staerke+9*stoss)
        # Wasserwirbel direkt um die Ankerhand, mit variabler perspektivischer
        # Streckung; keine statische Kreisgrafik auf dem Körper.
        for j in range(3):
            p=[]
            for n in range(29):
                a=t*12+j*2.094+n*.15
                r=rr*(.8+.45*j)*(.45+.55*n/28)
                p.append(_punkt(x+math.cos(a)*r,y+math.sin(a)*r*.62))
            pygame.draw.aalines(ebene,(195,248,255,round((190-35*j)*staerke)),False,p)
        pygame.draw.circle(ebene,(255,245,217,round(224*staerke)),
                          _punkt(x,y),max(2,round(rr*.30)))
        if stoss>.04:
            for j in range(15):
                a=j*math.tau/15+.18
                l=(35+j%4*11)*(1+stoss*1.5)
                r=rr*1.75
                pygame.draw.aaline(ebene,(210,247,255,round(147*staerke*stoss)),
                    _punkt(x+math.cos(a)*r,y+math.sin(a)*r),
                    _punkt(x+math.cos(a)*(r+l),y+math.sin(a)*(r+l)))
                # Der leichte goldene Lichtkranz sitzt auf der Hand, nicht
                # auf der gesamten Figur oder dem Gesicht.


def zeichne_szene_25d(ziel,d,phase):
    """Bühnenbild 1,15…2,88 s. Liefert zusätzlich die projizierten Anker."""
    t=_clamp((phase-1.15)/1.73)
    ladung=_ramp(t,.07,.63)
    aufstieg=_ramp(t,.025,.42)
    stoss=_ramp(t,.73,.99)
    entspannt=1-.30*_ramp(t,.85,1.)
    kamera=_kamera(t)
    sprung=.18+.35*aufstieg+.28*stoss+.028*math.sin(t*11)
    az=.0+.36*stoss
    ax=-.13*stoss
    fuss=kamera.projiziere(ax,sprung,az)
    kopf=kamera.projiziere(ax,sprung+2.94,az)
    if fuss is None or kopf is None:
        ziel.fill((9,35,69))
        return None
    hoehe=max(80.,math.hypot(fuss[0]-kopf[0],fuss[1]-kopf[1]))
    cx=fuss[0]
    # Figur wird zuerst auf eine transparente Bildebene gezeichnet, um
    # die tatsächlichen Hand-/Kopf-Anker zu kennen. Sie verdeckt die
    # hinteren VFX erst im späteren Kompositing.
    figur=pygame.Surface(ziel.get_size(),pygame.SRCALPHA)
    if zeichne_figur_25d is None:
        return None
    anker=zeichne_figur_25d(figur,d,phase,cx,fuss[1],hoehe,
                          kamera.gier/.45,
                          max(-1.,min(1.,.51*math.sin(t*12)+.75*stoss)))
    if not anker:
        return None
    _panorama(ziel,d,kamera)
    _architektur(ziel,d,kamera,False)
    # Dynamische Beleuchtung: Der Raum wird beim Aufladen leicht dunkler.
    # Das blau-goldene Lokallicht bleibt räumlich an Figur/Wasser verankert.
    tint=pygame.Surface(ziel.get_size(),pygame.SRCALPHA)
    tint.fill((6,16,45,round(46+29*ladung-20*stoss)))
    ziel.blit(tint,(0,0))
    ziel.blit(_vignette(),(0,0))
    # Bühnenlicht auf einer weichen, lokal dynamischen Effektfläche.
    hinten=_fx()
    basis=kamera.projiziere(0.,.04,0.)
    _licht(hinten,basis[0]/2,basis[1]/2,116,_ROSA,.86*ladung,1.58)
    _licht(hinten,anker["kopf"][0]/2,anker["kopf"][1]/2+42,145,_TUERKIS,.48+.36*ladung)
    _licht(hinten,basis[0]/2,basis[1]/2,78,_CYANLICHT,.84*ladung,1.9)
    _bodenringe(hinten,kamera,t,ladung)
    _auftragen(ziel,hinten)
    _reflexion(ziel,figur,anker,fuss,t,ladung)

    # Perspektivische Tiefe des Körpers als Trennfläche. Die Geometrie
    # beweglicher Partikel und Blätter bestimmt ihre Kompositing-Reihenfolge.
    tiefe=fuss[2]
    lotus=_lotusobjekte(kamera,t)
    wasser=_wassersegmente(kamera,t,ladung,stoss)
    tropfen=_tropfenobjekte(kamera,t,ladung,stoss)
    hinten=_fx()
    _lotus(hinten,d,lotus,tiefe,False)
    _licht(hinten,basis[0]/2,basis[1]/2-14,50,GOLD,.92*ladung)
    _licht(hinten,basis[0]/2,basis[1]/2-11,28,_ROSA,.90*ladung)
    _wasser(hinten,wasser,tiefe,False,ladung*entspannt)
    _tropfen(hinten,d,tropfen,tiefe,False)
    _krone(hinten,d,kamera,anker["kopf"],t,ladung,stoss)
    _auftragen(ziel,hinten)

    ziel.blit(figur,(0,0))
    vorne=_fx()
    _lotus(vorne,d,lotus,tiefe,True)
    _licht(vorne,basis[0]/2,basis[1]/2-10,32,GOLD,.80*ladung)
    _wasser(vorne,wasser,tiefe,True,ladung*entspannt,anker)
    _tropfen(vorne,d,tropfen,tiefe,True)
    _handlicht(vorne,anker,t,ladung,stoss)
    # Ein einzelner gerichteter Glanz markiert Posewechsel ohne
    # geisterhafte Überlagerungen oder flackernden Vollbildblitz.
    impuls=max(0.,1-abs(t-.34)/.037,1-abs(t-.73)/.038)
    if impuls>0.:
        px,py=anker["hand"]
        _licht(vorne,px/2,py/2,110,_CYANLICHT,.48*impuls)
    _auftragen(ziel,vorne)
    _architektur(ziel,d,kamera,True)
    return anker


@lru_cache(maxsize=2)
def _schlussbild(d,groesse):
    s=pygame.Surface(groesse)
    a=zeichne_szene_25d(s,d,2.88)
    return s,a


def _perspektive_linse(x,y,z):
    if z<.18:
        return None
    f=_FOKAL/z
    return (BREITE*.5+x*f,HOEHE*.5-y*f,f)


def zeichne_welle_25d(ziel,d,phase):
    """2,88…3,60: die freigesetzte Wasserfront nähert sich der Linse.

    Weltpunkte der Impulsfront kommen von der Hand durch den Kameraraum
    nach vorn. Unabhängige Tiefen des Schaums, Spritzers und der drei
    Wellenkämme erzeugen Wachstum nach 1/Z und unterschiedliche Bewegung.
    Die korrekte Brettansicht liegt bereits darunter; alle Film-Layer
    verschwinden spätestens bei Ende, bevor der Treffer gezeichnet wird.
    """
    p=_clamp((phase-2.88)/.72)
    if p>=1.:
        return
    s,anker=_schlussbild(d,ziel.get_size())
    if anker is None:
        return
    if p<.44:
        s.set_alpha(round(255*(1.-_ramp(p,.07,.44))))
        ziel.blit(s,(0,0))
    sichtbar=_ramp(p,.0,.13)*(1.-_ramp(p,.72,1.))
    if sichtbar<=.004:
        return
    hand=anker["hand"]
    starttiefe=4.25
    startx=(hand[0]-BREITE/2)*starttiefe/_FOKAL
    starty=(HOEHE/2-hand[1])*starttiefe/_FOKAL
    schub=_ramp(p,.01,.74)
    z=_lerp(starttiefe,.82,schub)
    x=startx*(1.-schub*.92)
    y=starty*(1.-schub)-.06-.30*_ramp(p,.50,1.)
    q=_perspektive_linse(x,y,z)
    if q is None:
        return
    fx=_fx()
    cx,cy,f=q
    _licht(fx,cx/2,cy/2,75+160*schub,_TUERKIS,.88*sichtbar)
    # Druckfronten: echte Ringe in drei Ebenen senkrecht zur Angriffsachse
    # wachsen durch Perspektive und laufen von hinten nach vorn.
    for ring in range(3):
        rz=z+.55*ring
        radius=(.25+1.23*schub)*(1-.13*ring)
        pts=[]
        for j in range(65):
            a=j*math.tau/64
            r=radius*(1+.035*math.cos(5*a+p*17))
            v=_perspektive_linse(x+r*math.cos(a),y+r*math.sin(a)*.70,rz)
            if v is not None:
                pts.append(_punkt(v[0]/2,v[1]/2))
        if len(pts)>4:
            al=round(198*sichtbar*(1-ring*.22))
            pygame.draw.lines(fx,(40,169,238,al//2),False,pts,
                              max(2,round((7+13*schub)*(1-ring*.20))))
            pygame.draw.aalines(fx,(211,251,255,al),False,pts)
    _auftragen(ziel,fx)
    wave=_gebunden(d,WELLE,820)
    if wave is None:
        wave=_wellenersatz()
    # Drei texturierte Strömungsvolumen laufen mit räumlich verschiedenen
    # Kameratiefen. Das vorderste wird groß, bevor es unter der Linse
    # hinwegfließt und vollständig ausgeblendet wird.
    vorne=_fx()
    for j in (2,1,0):
        zz=z+.72*j
        v=_perspektive_linse(x+(j-.9)*.22,y+(j-1)*.12-.13*j,zz)
        if v is None:
            continue
        w=min(1800,(_lerp(.68,3.15,schub)*v[2]/2)*(1-.14*j))
        h=w*wave.get_height()/max(1,wave.get_width())
        mitte=(v[0]/2,v[1]/2+24*_ramp(p,.32,1.)+110*_ramp(p,.70,1.))
        _sprite(vorne,wave,mitte,w,h,7+14*schub-6*j,
                244*sichtbar*(1-.18*j),flip=(j==1))
    # Tropfen fliegen mit eigenen Bahngeschwindigkeiten zur Kamera. Nahe
    # Spritzer werden groß, fernere schmale Glanzpunkte bleiben dahinter.
    spritzer=[]
    for i in range(65):
        a=i*2.399
        verzug=(i%9)*.014
        u=_clamp((p-verzug)/max(.3,1-verzug))
        if u<=.01:
            continue
        tiefe=_lerp(4.6+.07*(i%7),.58+.22*(i%6),_ramp(u,0,.90))
        r=(.16+.78*u)*(1.+(i%5)*.11)
        xx=startx*(1-u)+math.cos(a)*r
        yy=starty*(1-u)+math.sin(a)*r*.75-.24*u
        v=_perspektive_linse(xx,yy,tiefe)
        if v is None:
            continue
        al=round(226*sichtbar*math.sin(math.pi*u))
        groesse=max(1.,v[2]*(.009+.004*(i%5))/2)
        spritzer.append((tiefe,v[0]/2,v[1]/2,groesse,al,math.degrees(a),i))
    tropfen=_gebunden(d,TROPFEN,100)
    for tiefe,sx,sy,r,al,a,i in sorted(spritzer,key=lambda b:-b[0]):
        if al<3:
            continue
        if tropfen is not None and i%4==0:
            _sprite(vorne,tropfen,(sx,sy),r*2.5,r*4.2,a,al)
        else:
            l=3+r*(1.5+schub*2)
            az=math.radians(a)
            dx,dy=math.cos(az),math.sin(az)
            pygame.draw.line(vorne,(169,239,255,al//2),_punkt(sx,sy),
                             _punkt(sx+dx*l,sy+dy*l),max(1,round(r)))
            pygame.draw.aaline(vorne,(243,251,255,al),_punkt(sx,sy),
                             _punkt(sx+dx*l*.7,sy+dy*l*.7))
    _auftragen(ziel,vorne)
