"""Aoís perspektivisch verformbarer Illustrationskörper.

Ein kleines zweidimensionales, gewichtetes Gitter beschreibt die fiktive
Tiefe der Körperbereiche: entferntere Schulter, vorderer Arm, Haarspitzen,
Mantel und Beine haben verschiedene Bewegungsgewichte. Das inverse Mapping
zeichnet EIN Bild, keine übereinandergelegten Geisterposen. Es ist kein
vollständiges Skelett (die Illustrationen besitzen keine verdeckten Texturen),
sondern eine zur Laufzeit bewegliche 2,5D-Textur mit drei Original-Keyposes.
Alle Anker für die VFX benutzen dasselbe Gitter wie die Textur.
"""
from functools import lru_cache
import math
import pygame
try:
    import numpy as np
except ImportError:  # Altes Projekt ohne zusätzliche Bibliothek bleibt spielbar.
    np = None

POSEN = tuple(f"kino_aoi_v3_pose_{i}.png" for i in range(3))
POSE_ZEITEN = (1.15, 1.7382, 2.4129, 2.88)
_GITTER_W = 42
_GITTER_H = 56
_PAD = .085
# Gemessene Punkte auf den drei vorhandenen 650x887 Illustrationen.
# Anker auf der tatsächlichen Handfläche bzw. dem Gesicht, nicht im Bildkasten.
_ANKER = (
    {"kopf": (.528, .186), "hand": (.525, .265), "hand2": (.56, .264), "fuss": (.543, .949)},
    {"kopf": (.516, .174), "hand": (.155, .095), "hand2": (.91, .259), "fuss": (.513, .946)},
    {"kopf": (.569, .244), "hand": (.425, .282), "hand2": (.812, .463), "fuss": (.568, .949)},
)
# Schulter -> Ellbogen -> Hand. Der Einfluss wächst zur Handspitze und
# endet weich um die jeweilige Kontur; Gesichtsmaske bleibt getrennt.
_ARME = (
    (((.435,.261),(.384,.325),(.474,.273)), ((.579,.255),(.646,.324),(.580,.271))),
    (((.425,.254),(.285,.173),(.155,.095)), ((.61,.290),(.735,.332),(.91,.259))),
    (((.566,.348),(.486,.338),(.425,.282)), ((.687,.377),(.741,.411),(.812,.463))),
)
# Seitliche Haar-/Stoffregionen (Zentrum u,v, Radien u,v).
_HAARE = (
    ((.267,.278,.222,.205),(.763,.302,.23,.220)),
    ((.218,.294,.209,.191),(.76,.272,.24,.187)),
    ((.224,.282,.242,.232),(.786,.255,.178,.182)),
)
_STOFF = (
    ((.253,.555,.226,.275),(.768,.550,.224,.267)),
    ((.226,.558,.225,.287),(.757,.556,.230,.257)),
    ((.192,.550,.222,.278),(.770,.558,.205,.251)),
)


def _clamp(wert, lo=0., hi=1.):
    return min(hi, max(lo, wert))


def _smooth(wert):
    p = _clamp(wert)
    return p*p*(3.-2.*p)


def _pose_index(phase):
    return 0 if phase < POSE_ZEITEN[1] else 1 if phase < POSE_ZEITEN[2] else 2


def figur_verfuegbar(d):
    """Prüft die alten Originaldateien; V4 muss ohne neue Pose-Dateien laufen."""
    return all(d._originalbild(name) is not None for name in POSEN)


@lru_cache(maxsize=1)
def _raster():
    u = np.linspace(-_PAD, 1+_PAD, _GITTER_W, dtype=np.float32)[None,:]
    v = np.linspace(-_PAD, 1+_PAD, _GITTER_H, dtype=np.float32)[:,None]
    return np.broadcast_to(u, (_GITTER_H,_GITTER_W)).copy(), np.broadcast_to(v, (_GITTER_H,_GITTER_W)).copy()


def _oval(u, v, cx, cy, rx, ry):
    q = np.clip(1.-((u-cx)/rx)**2-((v-cy)/ry)**2,0.,1.)
    return q*q*(3.-2.*q)


def _linie_distanz(u,v,a,b):
    ax,ay=a;bx,by=b
    p=np.clip(((u-ax)*(bx-ax)+(v-ay)*(by-ay))/max(.000001,(bx-ax)**2+(by-ay)**2),0.,1.)
    return (u-ax-p*(bx-ax))**2+(v-ay-p*(by-ay))**2


def _armmaske(u,v,punkte,pose,seite):
    schulter,ellbogen,hand=punkte
    dist=np.minimum(_linie_distanz(u,v,schulter,ellbogen),_linie_distanz(u,v,ellbogen,hand))
    breite=(.09 if pose==2 and seite==0 else .058)
    p=np.clip(1-dist/(breite*breite),0.,1.)
    # Die Hand bekommt eine zweite weiche Zone, damit ihre Silhouette
    # vollständig dem Arm folgt, statt Finger einzeln auseinanderzuziehen.
    breite_hand=.142 if pose==2 and seite==0 else .075
    palm=_oval(u,v,hand[0],hand[1],breite_hand,breite_hand*.87)
    gewicht=np.maximum(p*p*(3.-2.*p),palm)
    wurzel=np.clip(((u-schulter[0])**2+(v-schulter[1])**2)**.5/.105,0.,1.)
    return gewicht*wurzel*wurzel*(3.-2.*wurzel)


@lru_cache(maxsize=3)
def _gewichte(pose):
    u,v=_raster()
    hu,hv=_ANKER[pose]["kopf"]
    # Gesichtsschutz: selbst bei maximaler Auslenkung keine verzogenen Augen.
    gesicht=_oval(u,v,hu,hv,.125,.117)
    kopf_fest=1-gesicht
    arm_l=_armmaske(u,v,_ARME[pose][0],pose,0)*kopf_fest
    arm_r=_armmaske(u,v,_ARME[pose][1],pose,1)*kopf_fest
    arme=np.maximum(arm_l,arm_r)
    # Der Arm liegt sichtbar VOR den Haaren und darf nicht gegen den
    # Windvektor seiner Hintergrundfrisur verzerrt werden.
    haar_l=_oval(u,v,*_HAARE[pose][0])*kopf_fest*(1-.88*arme)
    haar_r=_oval(u,v,*_HAARE[pose][1])*kopf_fest*(1-.88*arme)
    stoff_l=_oval(u,v,*_STOFF[pose][0])*(1-.7*arme)
    stoff_r=_oval(u,v,*_STOFF[pose][1])*(1-.7*arme)
    # Volumetrischer Torso (fiktive Tiefe); Hals und Mitte stabiler als Ränder.
    torso=_oval(u,v,.538,.365,.162,.213)*kopf_fest
    seitengewicht=np.clip(abs(u-.53)/.36,0.,1.)
    tiefe=.28*torso+.48*gesicht+(1.05 if pose==2 else .28)*arm_l-.14*arm_r
    # Der Haarbogen und Saum bleiben am Ursprung befestigt; Auslenkung
    # nimmt erst in Richtung Spitze zu.
    haar_l*=.47+.53*np.clip((.46-u)/.24,0.,1.)
    haar_r*=.47+.53*np.clip((u-.61)/.24,0.,1.)
    stoff_l*=np.clip((v-.33)/.24,0.,1.)
    stoff_r*=np.clip((v-.33)/.24,0.,1.)
    return (u,v,gesicht,kopf_fest,arm_l,arm_r,haar_l,haar_r,stoff_l,stoff_r,torso,seitengewicht,tiefe)


def _bewegungen(pose,phase,wind):
    t=_clamp((phase-POSE_ZEITEN[0])/(POSE_ZEITEN[-1]-POSE_ZEITEN[0]))
    abschnitt=_clamp((phase-POSE_ZEITEN[pose])/(POSE_ZEITEN[pose+1]-POSE_ZEITEN[pose]))
    aufbau=_smooth(abschnitt)
    # Aufziehen, Öffnen und Vorstoß: kleine Gelenkbewegungen werden an
    # den Schnittpunkten kräftiger, lösen sich nach dem Vorstoß federnd.
    if pose==0:
        winkel_l=-.075*aufbau+.022*math.sin(13*t)
        winkel_r=.075*aufbau-.022*math.sin(13*t+.4)
    elif pose==1:
        winkel_l=.080*(1-aufbau)-.033*math.sin(7*abschnitt)
        winkel_r=-.070*(1-aufbau)+.030*math.sin(7*abschnitt)
    else:
        rueckstoss=math.sin(abschnitt*math.pi)*math.exp(-2.2*abschnitt)
        winkel_l=.057*math.sin(abschnitt*7)-.072*rueckstoss
        winkel_r=-.108*rueckstoss+.025*math.sin(10*abschnitt)
    stoss=_smooth((t-.70)/.20)
    wind=_clamp(wind,-1.,1.)
    return t,abschnitt,stoss,winkel_l,winkel_r,wind


def _gitter(pose,phase,gier,wind):
    u,v,gesicht,kopf_fest,arm_l,arm_r,h_l,h_r,s_l,s_r,torso,seiten,tiefe=_gewichte(pose)
    t,abschnitt,stoss,wl,wr,wind=_bewegungen(pose,phase,wind)
    gier=_clamp(gier,-1.,1.)
    # Pseudo-Tiefenprojektion eines gebogenen Körpers: die nahe Schulter
    # wandert schneller als der Torso; bei der Vorstoßpose hat die vordere
    # Hand deutlich mehr Tiefe als der Körper. Gesicht fast starr.
    dx=(.036*gier*tiefe - .095*gier*gier*(u-.53)*(1-.52*gesicht)).astype(np.float32)
    dy=(.011*gier*(u-.53)*seiten*(1-gesicht)).astype(np.float32)
    atmung=math.sin(phase*6.4)
    dx+=torso*(.006*atmung+.008*stoss)
    dy+=torso*(.008*atmung-.012*stoss)
    # Haarwellen laufen vom Ansatz nach außen, linke/rechte Phase getrennt.
    dx+=h_l*(.026*wind + (.024+.018*stoss)*np.sin(phase*9.8-v*15+.8))
    dx+=h_r*(.026*wind + (.025+.019*stoss)*np.sin(phase*9.8-v*13+2.7))
    dy+=h_l*(.019*np.sin(phase*10.4-u*17)-.015*stoss)
    dy+=h_r*(.019*np.sin(phase*10.4+u*16+1.6)-.012*stoss)
    # Mantelsäume treiben gegenüber den Haaren langsamer und haben einen
    # anderen Drehimpuls; zentrale Beine und Taille bleiben als Massenträger.
    dx+=s_l*(.032*wind + (.035+.021*stoss)*np.sin(phase*7.7-v*12+1.4))
    dx+=s_r*(.032*wind + (.032+.024*stoss)*np.sin(phase*7.7-v*13+4.0))
    dy+=s_l*(.020*np.sin(phase*9.2-v*6-.7)-.018*stoss)
    dy+=s_r*(.018*np.sin(phase*9.2-v*6+2.0)-.016*stoss)
    # Kleinräumige Arm-/Handrotation um die gezeichnete Schulter statt
    # bloßer Verschiebung des ganzen Sprites.
    for seite,(maske,winkel) in enumerate(((arm_l,wl),(arm_r,wr))):
        ax,ay=_ARME[pose][seite][0]
        co,si=math.cos(winkel),math.sin(winkel)
        ratio=887/650
        dx+=maske*((u-ax)*(co-1)-(v-ay)*ratio*si)
        dy+=maske*((v-ay)*(co-1)+(u-ax)/ratio*si)
    if pose==2:
        hx,hy=_ANKER[2]["hand"]
        handvolumen=.12*stoss+.08*gier
        dx+=arm_l*(u-hx)*handvolumen
        dy+=arm_l*(v-hy)*handvolumen
    # Gesicht bleibt an seiner Tiefenebene fest; nur minimaler
    # gleichmäßiger Nicken-/Schulterimpuls, keine Texturdehnung der Augen.
    dx=dx*kopf_fest+gesicht*(.016*gier+.002*atmung)
    dy=dy*kopf_fest+gesicht*(.003*atmung-.006*stoss)
    return np.clip(dx,-.070,.070),np.clip(dy,-.040,.040)


@lru_cache(maxsize=6)
def _abtastung(bild):
    # Quelltextur hoch genug für Nahaufnahme, aber begrenzter CPU-Aufwand.
    # Die originale 650x887-Textur bleibt unverändert. Zwischenfläche
    # inklusive transparentem Rand verhindert abgeschnittene Haarspitzen.
    w,h=bild.get_size()
    f=min(1.,470/w,642/h)
    iw=max(4,round(w*f));ih=max(4,round(h*f))
    pw=round(iw*_PAD);ph=round(ih*_PAD)
    sw=iw+2*pw;sh=ih+2*ph
    src=pygame.Surface((sw,sh),pygame.SRCALPHA,32)
    src.blit(pygame.transform.smoothscale(bild,(iw,ih)),(pw,ph))
    # RGBA als ein gepacktes 32-Bit-Wort abtasten, nicht vier
    # einzelne Kanäle per Fancy-Indexing kopieren. Das ist erheblich
    # schneller und lässt die Reihenfolge der Bytekanäle unverändert.
    rgba=np.frombuffer(pygame.image.tobytes(src,"RGBA"),dtype=np.uint32)
    xv=np.arange(sw,dtype=np.float32)
    yv=np.arange(sh,dtype=np.float32)
    xq=np.clip(((xv-pw)/iw+_PAD)/(1+2*_PAD)*(_GITTER_W-1),0.,_GITTER_W-1.0001)
    yq=np.clip(((yv-ph)/ih+_PAD)/(1+2*_PAD)*(_GITTER_H-1),0.,_GITTER_H-1.0001)
    xi=xq.astype(np.int32); yi=yq.astype(np.int32)
    xf=xq-xi; yf=yq-yi
    return (iw,ih,pw,ph,sw,sh,rgba,xv,yv,xi,yi,xf.astype(np.float32),yf.astype(np.float32))


def _interp(gitter,xi,yi,xf,yf):
    # Separabel bilinear: feines Mapping aus nur 42x56 Eckpunkten. Keine
    # Python-Pixel-Schleife, kein teures Neuberechnen der Masken pro Pixel.
    z=gitter[:,xi]+(gitter[:,xi+1]-gitter[:,xi])*xf[None,:]
    z=z.copy(order='C')
    a=z[yi,:]
    a+=(z[yi+1,:]-a)*yf[:,None]
    return a


def _warp(bild,gx,gy):
    iw,ih,pw,ph,sw,sh,rgba,xv,yv,xi,yi,xf,yf=_abtastung(bild)
    # Inverse Texturabbildung (Zielpixel -> Quellpixel). Kein Loch zwischen
    # benachbarten Tris/Masken; Transparenz der Originalart bleibt erhalten.
    dx=_interp(gx,xi,yi,xf,yf)
    dy=_interp(gy,xi,yi,xf,yf)
    # Hochauflösende Zwischenfläche plus finale bilineare Glättung
    # verhindert starke Pixelstufen, auch bei bewegten Haarsträhnen.
    sx=np.rint(xv[None,:]-dx*iw).astype(np.int32)
    sy=np.rint(yv[:,None]-dy*ih).astype(np.int32)
    np.clip(sx,0,sw-1,out=sx)
    np.clip(sy,0,sh-1,out=sy)
    pixels=rgba[(sx+sy*sw).ravel()]
    warped=pygame.image.frombuffer(pixels,(sw,sh),"RGBA")
    return warped,iw,ih,pw,ph


def _aus_gitter(gitter,u,v):
    x=_clamp((u+_PAD)/(1+2*_PAD)*(_GITTER_W-1),0.,_GITTER_W-1.0001)
    y=_clamp((v+_PAD)/(1+2*_PAD)*(_GITTER_H-1),0.,_GITTER_H-1.0001)
    xi=int(x);yi=int(y);tx=x-xi;ty=y-yi
    return float((gitter[yi,xi]*(1-tx)+gitter[yi,xi+1]*tx)*(1-ty)+
                 (gitter[yi+1,xi]*(1-tx)+gitter[yi+1,xi+1]*tx)*ty)


def _anker_verformen(gx,gy,u,v):
    # Dieselbe inverse Abbildung; Festpunktiteration bestimmt das Ziel
    # des tatsächlich sichtbaren Quellankers auf Subpixel-Ebene.
    x,y=u,v
    for _ in range(5):
        x,y=u+_aus_gitter(gx,x,y),v+_aus_gitter(gy,x,y)
    return x,y


def _ausgleich(pose,phase,breite,hoehe):
    # Anime-Keypose-Schnitte wechseln die Armhaltung, aber der Blickpunkt
    # soll anfangs weiterlaufen. Kurzer Bildraum-Ausgleich statt einer
    # transparenten Überblendung zweier verschiedener Gesichter.
    if pose==0:return 0.,0.
    p=1-_smooth((phase-POSE_ZEITEN[pose])/.16)
    alt,neu=_ANKER[pose-1],_ANKER[pose]
    dx=(alt["kopf"][0]-alt["fuss"][0])-(neu["kopf"][0]-neu["fuss"][0])
    dy=(alt["kopf"][1]-alt["fuss"][1])-(neu["kopf"][1]-neu["fuss"][1])
    return dx*breite*p,dy*hoehe*p


def _fallback(ziel,bild,pose,phase,cx,fuss,hoehe,gier,wind):
    """Leichter Pygame-Ersatz: zeilenbasierte Raumverformung ohne NumPy."""
    h=max(1,round(hoehe));w=max(1,round(bild.get_width()/bild.get_height()*h))
    im=pygame.transform.smoothscale(bild,(w,h))
    fu,fv=_ANKER[pose]["fuss"]
    ox,oy=_ausgleich(pose,phase,w,h)
    x=cx-w*fu+ox;y=fuss-h*fv+oy
    _,_,_,_,_,wind=_bewegungen(pose,phase,wind)
    def auslenkung(v):
        stoff=_smooth((v-.33)/.31)*(1-_smooth((v-.79)/.18))
        return round(w*(.028*stoff*math.sin(phase*12-v*8)+.035*stoff*wind+.01*gier*(1-v)))
    def schmal(v):
        return 1-.075*gier*gier*(1-_smooth((v-.72)/.18))
    rect=pygame.Rect(round(x),round(y),w,h)
    for zeile in range(0,h,8):
        dh=min(8,h-zeile)
        v=(zeile+dh*.5)/h
        dw=max(1,round(w*schmal(v)))
        band=im.subsurface((0,zeile,w,dh))
        if dw!=w:band=pygame.transform.smoothscale(band,(dw,dh))
        ziel.blit(band,(round(x+(w-dw)*.5+auslenkung(v)),round(y)+zeile))
    anker={key:(round(x+(u-.5)*w*schmal(v)+.5*w+auslenkung(v)),round(y+v*h)) for key,(u,v) in _ANKER[pose].items()}
    anker["rect"]=rect
    return anker



@lru_cache(maxsize=32)
def _lichtkarte(gier_stufe,ladung):
    """Subtiler, räumlicher Farbschimmer auf Stoff und Haar.

    Kleine Gradienttextur, die mit der Lichtstärke des Angriffs zunimmt.
    RGB-Addition (nicht Alpha) erhält die harte Freistellung der Originale.
    """
    licht=pygame.Surface((12,12),depth=32)
    gier=gier_stufe/4
    for i in range(12):
        u=i/11
        for j in range(12):
            v=j/11
            rand=abs(2*u-1)**1.35
            nah=_clamp(.65-(u-.5)*gier)
            # Stärker an den Außenseiten der Haare/Tunika, zurückhaltend
            # in der Gesichtsmitte. Der Ladungsanstieg liefert die Farbe.
            staerke=(.3+.7*rand)*(.8+.2*nah)*(1-.32*v)
            k=ladung*staerke
            licht.set_at((i,j),(round(k*.23),round(k*.77),round(k)))
    return licht


def _licht_auftragen(bild,phase,gier):
    ladung=round(4+16*_smooth((phase-1.42)/1.07))
    lich=_lichtkarte(round(gier*4),ladung)
    bild.blit(pygame.transform.smoothscale(lich,bild.get_size()),(0,0),special_flags=pygame.BLEND_RGB_ADD)


def zeichne_figur_25d(ziel,d,phase:float,cx:float,fuss:float,hoehe:float,gier:float,wind:float):
    """Deformiert und zeichnet Aoi; liefert genaue Bildschirmanker der VFX.

    cx, fuss bezeichnen den perspektivisch projizierten Basis-/Standpunkt,
    hoehe die Höhe der Originaltextur (ohne den zusätzlichen Alpharand).
    Gier und Wind liegen in [-1,1]. Die drei Posen bleiben die Keyframes.
    """
    phase=_clamp(float(phase),POSE_ZEITEN[0],POSE_ZEITEN[-1])
    gier=_clamp(float(gier),-1.,1.);wind=_clamp(float(wind),-1.,1.)
    hoehe=max(8.,min(float(hoehe),2200.))
    pose=_pose_index(phase)
    bild=d._originalbild(POSEN[pose])
    if bild is None:
        for i,name in enumerate(POSEN):
            bild=d._originalbild(name)
            if bild is not None:pose=i;break
    if bild is None:
        return {"kopf":(round(cx),round(fuss-hoehe*.77)),
                "hand":(round(cx),round(fuss-hoehe*.58)),
                "hand2":(round(cx),round(fuss-hoehe*.58)),
                "fuss":(round(cx),round(fuss)),
                "rect":pygame.Rect(round(cx),round(fuss-hoehe),1,round(hoehe))}
    if np is None:
        return _fallback(ziel,bild,pose,phase,cx,fuss,hoehe,gier,wind)
    gx,gy=_gitter(pose,phase,gier,wind)
    warped,iw,ih,pw,ph=_warp(bild,gx,gy)
    # Normierte Posebasis inklusive der Deformation stabilisieren; der
    # Umgebungsrenderer kann Lotus/Partikel an derselben Koordinate halten.
    breite=hoehe*bild.get_width()/bild.get_height()
    phys={key:_anker_verformen(gx,gy,*uv) for key,uv in _ANKER[pose].items()}
    fu,fv=phys["fuss"]
    korrx,korry=_ausgleich(pose,phase,breite,hoehe)
    x=cx-breite*fu+korrx;y=fuss-hoehe*fv+korry
    schw=max(1,round(breite*warped.get_width()/iw))
    schh=max(1,round(hoehe*warped.get_height()/ih))
    # Die Platzierung des transparenten Randes nutzt genau denselben
    # Maßstab wie das Originalbild und die berechneten Anker.
    px=round(x-pw/iw*breite);py=round(y-ph/ih*hoehe)
    out=pygame.transform.smoothscale(warped,(schw,schh))
    _licht_auftragen(out,phase,gier)
    ziel.blit(out,(px,py))
    anker={key:(round(x+u*breite),round(y+v*hoehe)) for key,(u,v) in phys.items()}
    anker["rect"]=pygame.Rect(round(x),round(y),max(1,round(breite)),max(1,round(hoehe)))
    return anker
