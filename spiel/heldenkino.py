"""Astral Ascendants: sechs eigenständige 2,5D-Ultimate-Inszenierungen.

Kamera, VFX-Knoten und Geometrie benutzen echte Weltkoordinaten und
Perspektivprojektion (1/Z), die Figur zwei animierte Illustrationsposen.
Nur verstrichene Filmzeit bestimmt sämtliche Frames; keine Zufallszustände,
Echtzeit-Abfragen oder Änderungen am Spielmodell. Die eigentliche Treffer-
und Soundsteuerung verbleibt in der Anwendung. Aois Renderer bleibt separat.
"""
from functools import lru_cache
import math
import pygame
from spiel.darstellung import BREITE, HOEHE, GOLD, WEISS
from spiel.heldenoberflaeche import _fit
from spiel.ultimates import ULTIMATES
from spiel.ressourcen import pfad_zu_ressource
from spiel.aoikinematik import (
    KINOSKIP_TASTE, _filmphase, _vignette, _titelschatten, _kamerabild,
)
from spiel.aoi_25d_szene import PerspektivKamera, _licht
from spiel import aoi_25d_figur as mesh
from spiel.akio_phoenix import flugzustand, flugbilder, flugtextur

_FOKAL = 1150.
_W, _H = BREITE//2, HOEHE//2
_NAMEN = ("", "Yuki", "Hana", "Luna", "Ren", "Kai", "Akio")
# Eigene filmische Signaturen (Transliteration, um keine neue Systemschrift
# vorauszusetzen); die bestehenden lokalisierten Ultimate-Namen bleiben exakt.
_TITEL_JP = ("", "Kesshō no Warutsu", "Hana no Seiiki", "Gesshoku",
             "Tasogare no Yaiba", "Hisui no Mori", "Hōō Shōten")
_TITEL_JAPANISCH = ("","結晶のワルツ","花の聖域","月食","黄昏の刃","翡翠の森","鳳凰昇天")
_UNTERTITEL = (
    (), ("Der Tanz des ewigen Frosts", "Dance of Eternal Frost"),
    ("Ein Garten der Hoffnung", "Garden of Hope"),
    ("Jenseits des Sternenschleiers", "Beyond the Veil of Stars"),
    ("Die Klinge des Himmels", "Heaven's Edge"),
    ("Herz des uralten Waldes", "Heart of the Ancient Forest"),
    ("Aus der Asche geboren", "Born from Ashes"),
)
_FERN = ("", "festival_winter.jpg", "kirschblueten.jpg", "kosmos.jpg",
         "himmel.jpg", "wald.jpg", "kristall.jpg")
# Sättigung und lokal verschiedenfarbige Lichtreflexe, nicht nur Typfarbe.
_PALETTEN = (
    (), ((82,168,242), (189,247,255), (245,250,255)),
    ((247,116,173),(255,202,219),(255,225,139)),
    ((119,71,235),(196,151,255),(255,218,122)),
    ((178,115,31),(255,209,94),(255,251,219)),
    ((35,145,106),(141,244,156),(255,235,142)),
    ((210,51,43),(255,132,63),(255,235,134)),
)
_AUGEN = {
    1: ((.60,.45),(.50,.435),(.73,.455)),
    2: ((.64,.48),(.51,.46),(.77,.50)),
    3: ((.55,.47),(.39,.48),(.70,.44)),
    4: ((.55,.45),(.42,.46),(.68,.445)),
    5: ((.57,.43),(.46,.43),(.70,.425)),
    6: ((.56,.42),(.43,.43),(.69,.40)),
}
# Kopf, aktive Hand, zweite Hand, Fuß. Koordinaten beziehen sich auf die
# GANZE Quelltextur, mit transparentem Rand. Art-Messungen pro Pose folgen.
_STANDARDANKER = {
    "kopf": (.50,.17), "hand": (.23,.43), "hand2": (.77,.43), "fuss": (.50,.94),
}
_ANKER = {
    (1,0): dict(kopf=(.4896,.1189),hand=(.5465,.2641),hand2=(.6644,.2924),fuss=(.5354,.9708)),
    (1,1): dict(kopf=(.5086,.1252),hand=(.2852,.2029),hand2=(.8716,.3825),fuss=(.5111,.968)),
    (2,0): dict(kopf=(.5212,.1163),hand=(.5461,.2721),hand2=(.6091,.2712),fuss=(.5476,.9654)),
    (2,1): dict(kopf=(.5594,.1204),hand=(.333,.1731),hand2=(.8969,.3602),fuss=(.5818,.9174)),
    (3,0): dict(kopf=(.4671,.1143),hand=(.3788,.2229),hand2=(.4703,.2287),fuss=(.4655,.9758)),
    (3,1): dict(kopf=(.5142,.1285),hand=(.293,.1217),hand2=(.866,.3816),fuss=(.5153,.9623)),
    (4,0): dict(kopf=(.545,.125),hand=(.668,.473),hand2=(.736,.445),fuss=(.525,.973)),
    (4,1): dict(kopf=(.62,.186),hand=(.766,.447),hand2=(.939,.076),fuss=(.45,.975)),
    (5,0): dict(kopf=(.57,.105),hand=(.525,.235),hand2=(.70,.315),fuss=(.58,.975)),
    (5,1): dict(kopf=(.515,.099),hand=(.323,.148),hand2=(.746,.306),fuss=(.52,.975)),
    (6,0): dict(kopf=(.518,.152),hand=(.397,.409),hand2=(.640,.413),fuss=(.50,.976)),
    (6,1): dict(kopf=(.581,.175),hand=(.316,.217),hand2=(.778,.353),fuss=(.50,.978)),
}
# Unterschiedliche Kamerapfade: Nah-/Fern- und Orbitamplituden sind pro Held
# bei identischer Zeitachse komponiert. Kein Vollbild-Kameraschütteln.
# gier_start, gier_ziel, dist_start, dist_weit, dist_stoss, neigung_start,
# neigung_ziel, aufstieg, z_impuls
_KAMERAPFADE = {
    1:(-.27,.29,6.6,7.15,5.50,.09,-.04,.20,.21),
    2:(.20,-.26,6.1,7.35,5.65,-.04,.08,.28,.18),
    3:(-.39,.32,6.3,7.55,5.55,-.10,.10,.46,.17),
    4:(.41,-.36,6.3,7.05,4.85,.02,-.09,.06,.47),
    5:(-.29,.25,6.5,7.25,5.75,-.10,.10,.12,.19),
    6:(.28,-.33,6.5,7.40,5.05,.03,-.12,.36,.33),
}


def _clamp(p):
    return min(1., max(0., p))


def _smooth(p):
    p=_clamp(p)
    return p*p*(3.-2.*p)


def _ramp(p,a,b):
    return _smooth((p-a)/(b-a))


def _mix(a,b,p):
    return a+(b-a)*p


def _xy(p):
    return round(p[0]/2),round(p[1]/2)


def _rgba(farbe,alpha):
    return (*farbe, max(0,min(255,round(alpha))))


def _farbe_mischen(a,b,p):
    return tuple(round(_mix(x,y,p)) for x,y in zip(a,b))


def _pose_name(typ,pose):
    return f"kino_held_{typ}_pose_{pose}.png"


def heldenkino_verfuegbar(d,typ):
    """Neue Medien optional: fehlende Ebenen fallen auf bestätigte Bilder zurück."""
    if type(typ) is not int or not 1<=typ<=6:
        return False
    return any(d._originalbild(name) is not None for name in
               (_pose_name(typ,0),_pose_name(typ,1),f"ultimate_{typ}.jpg",
                f"figur_{typ}.jpg"))


def heldenkino_deckt_brett(restzeit,dauer):
    """Nur der Augen-Cutin und die Bühne sind vollständig opak."""
    return restzeit>0 and dauer>0 and .43<=_filmphase(restzeit,dauer)<2.88


def _kamera(typ,t):
    g0,g1,d0,d1,d2,n0,n1,auf,vor=_KAMERAPFADE[typ]
    weit=_ramp(t,0,.49)
    stoss=_ramp(t,.70,1.)
    # Ren schneidet rascher durch die Raumachse, Luna erhebt sich höher als
    # die anderen. Akio stürmt auf die Kamera, statt zu einem Zoom zu erstarren.
    gier=_mix(g0,g1,weit)-.27*stoss*(1 if g1>0 else -1)
    neigung=_mix(n0,n1,weit)-(.075 if typ in (1,2,5) else .14)*stoss
    distanz=_mix(_mix(d0,d1,weit),d2,stoss)
    zielhoehe=1.44+(.58 if typ==3 else .22)*weit+.29*stoss
    x=_mix(758,805,weit)-110*stoss
    y=340+17*weit-24*stoss
    # Genau ein gedämpfter Impuls, typabhängig und ohne Zufall.
    tau=max(0.,t-.76)
    impuls=math.sin(tau*37)*math.exp(-tau*15) if t>.76 else 0.
    return PerspektivKamera(gier,neigung,distanz,zielhoehe,x+impuls*5,y-impuls*3)


def _hintergrund(ziel,d,typ,kamera,t):
    name=f"kino_held_{typ}_buehne.jpg"
    bild=d._originalbild(name)
    if bild is None:
        name=_FERN[typ];bild=d._originalbild(name)
    if bild is None:
        ziel.fill((15,18,40))
    else:
        zoom=1.18+.13*_ramp(t,.65,.99)
        gerendert=_kamerabild(d,name,pygame.Rect(0,0,BREITE,HOEHE),zoom,
                             (max(-.48,min(.48,kamera.gier*.90)),
                              max(-.45,min(.45,kamera.neigung*2))))
        if gerendert is not None:ziel.blit(gerendert,(0,0))
    # Der Raum reagiert auf die beschworene Macht, besonders Lunas Eklipse.
    alpha=42+(59 if typ==3 else 22)*_ramp(t,.15,.65)-17*_ramp(t,.75,1)
    ziel.blit(_raumlicht(round(alpha/8)*8),(0,0))


@lru_cache(maxsize=10)
def _raumlicht(alpha):
    tint=pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA)
    tint.fill((8,13,35,alpha))
    # Vignette + Tönung ein Mal zusammenführen: zwei Vollbildblits
    # werden zu einer einzigen, begrenzt gespeicherten Ebene.
    tint.blit(_vignette(BREITE,HOEHE),(0,0))
    return tint


@lru_cache(maxsize=12)
def _bewegungstextur(original,h):
    w=max(1,round(original.get_width()/original.get_height()*h))
    if original.get_height()<=h:return original
    return pygame.transform.smoothscale(original,(w,h))


@lru_cache(maxsize=24)
def _warp_gewichte(typ,pose,ankertupel):
    """30-fps-taugliches inverses Texturgitter mit getrennten Körperzonen.

    Die Berechnung verwendet die existente, geprüfte 42×56-Meshabtastung
    und zusätzliche pro Pose gemessene Gesichts- und Handanker.
    """
    np=mesh.np
    u,v=mesh._raster()
    a=dict(ankertupel)
    hx,hy=a["kopf"]
    # Stabile Augen- und Nasenpartie; die angrenzenden Haare sind beweglich.
    ges=mesh._oval(u,v,hx,hy,.14,.12)
    hf=1-ges
    haare=(mesh._oval(u,v,hx-.20,hy+.13,.245,.31)+
           mesh._oval(u,v,hx+.20,hy+.13,.245,.31))*hf
    stoff=(mesh._oval(u,v,.24,.64,.27,.39)+mesh._oval(u,v,.76,.64,.27,.39))*hf
    arme=[]
    for seite,key in ((-.1,"hand"),(.1,"hand2")):
        ax,ay=hx+seite,hy+.15
        px,py=a[key]
        maske=mesh._armmaske(u,v,((ax,ay),((ax+px)*.5,(ay+py)*.5+.035),(px,py)),pose,0)
        arme.append((maske*hf,ax,ay))
    return u,v,ges,hf,haare,stoff,arme


def _bewegte_figur(ziel,d,typ,phase,kamera,fuss,hoehe):
    """Einzelne Arme, Haare und Stoffränder bewegen sich unabhängig.

    Das Gesicht bleibt geschützt. Der Posenwechsel ist ein Anime-Cut,
    keine Geisterbild-Überblendung; kein vollständiges Skelett nötig.
    """
    t=_clamp((phase-1.15)/1.73);pose=int(t>=.62)
    name=_pose_name(typ,pose)
    bild=d._originalbild(name)
    if bild is None:
        pose=1-pose;bild=d._originalbild(_pose_name(typ,pose))
    if bild is None:
        # Bewusst bildbasierter Fallback, nicht ein leerer schwarzer Frame.
        bild=d._originalbild(f"ultimate_{typ}.jpg") or d._originalbild(f"figur_{typ}.jpg")
        if bild is None:
            return dict(kopf=(int(fuss[0]),int(fuss[1]-hoehe*.77)),
                        hand=(int(fuss[0]-80),int(fuss[1]-hoehe*.53)),
                        hand2=(int(fuss[0]+80),int(fuss[1]-hoehe*.53)),
                        fuss=(int(fuss[0]),int(fuss[1])))
        r=pygame.Rect(0,0,410,460);r.midbottom=(round(fuss[0]),round(fuss[1]))
        b=_kamerabild(d,f"ultimate_{typ}.jpg",r,1.+.06*t)
        if b is None:b=_kamerabild(d,f"figur_{typ}.jpg",r,1.)
        if b is not None:
            # Fallback wird als kunstvoll gerahmtes Illusionsporträt gezeigt,
            # nicht vorgetäuscht als tatsächlich freigestellter Körper.
            maske=_portraet_maske(r.w,r.h)
            b=b.convert_alpha();b.blit(maske,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
            ziel.blit(b,r)
        return dict(kopf=(r.centerx,r.top+128),hand=(r.left+85,r.centery),
                    hand2=(r.right-85,r.centery),fuss=r.midbottom)
    a=_ANKER.get((typ,pose),_STANDARDANKER)
    breite=hoehe*bild.get_width()/bild.get_height()
    gier=max(-1.,min(1.,kamera.gier/.42))
    stoss=_ramp(t,.64,.98)
    ladung=_ramp(t,.1,.61)
    wind=math.sin(t*9+typ*.75)*.6+stoss*.7
    if mesh.np is not None:
        np=mesh.np
        u,v,ges,hf,haare,stoff,arme=_warp_gewichte(typ,pose,tuple(a.items()))
        # Langsames Wiegen (Yuki), wachsender Wind (Hana/Kai), kurzer
        # Kraftstoß (Ren/Akio) – eigene Frequenzen und Auslenkungen.
        haarfaktor=(.0,.030,.055,.038,.025,.048,.057)[typ]
        stofffaktor=(.0,.040,.051,.056,.031,.048,.060)[typ]
        dx=(hf*.013*gier*(u-.5)+
            haare*haarfaktor*(np.sin(phase*8-v*11+u*5)+wind)*.65+
            stoff*stofffaktor*(np.sin(phase*7-v*10+u*3)+.85*wind)*.70)
        dy=(haare*haarfaktor*.33*np.cos(phase*7-v*10)+
            stoff*stofffaktor*.38*np.cos(phase*9-v*8+u*4))
        for seite,(maske,ax,ay) in enumerate(arme):
            winkel=(1-2*seite)*(.055*math.sin(phase*(5+typ*.55))+
                    (.065 if typ in (4,6) else .035)*stoss)
            co,si=math.cos(winkel),math.sin(winkel)
            ratio=bild.get_height()/bild.get_width()
            dx+=maske*((u-ax)*(co-1)-(v-ay)*ratio*si)
            dy+=maske*((v-ay)*(co-1)+(u-ax)/ratio*si)
        dx=(dx*hf+ges*.010*gier).clip(-.065,.065)
        dy=(dy*hf+ges*.003*math.sin(t*8)).clip(-.035,.035)
        # Abtastgröße folgt dem sichtbaren Körper, nicht der 1000px-
        # Quelldatei. Große Nahaufnahmen behalten mehr Details.
        quelle=_bewegungstextur(bild,480 if hoehe<510 else 565)
        warped,iw,ih,pw,ph=mesh._warp(quelle,dx,dy)
        a2={key:mesh._anker_verformen(dx,dy,*uv) for key,uv in a.items()}
        fu,fv=a2["fuss"];ox=fuss[0]-breite*fu;oy=fuss[1]-hoehe*fv
        h=max(1,round(hoehe*warped.get_height()/ih))
        w=max(1,round(breite*warped.get_width()/iw))
        out=pygame.transform.smoothscale(warped,(w,h))
        # Kleine vorberechnete Gradienten statt per-pixel Beleuchtung.
        licht=_lichtkarte(typ,round(10+19*ladung),round(gier*4))
        out.blit(pygame.transform.smoothscale(licht,out.get_size()),(0,0),
                 special_flags=pygame.BLEND_RGB_ADD)
        ziel.blit(out,(round(ox-pw/iw*breite),round(oy-ph/ih*hoehe)))
        return {key:(round(ox+uv[0]*breite),round(oy+uv[1]*hoehe)) for key,uv in a2.items()}
    # Pygame-Streifenersatz bei fehlendem NumPy. Bewegt Konturen ohne
    # komplette Grafikverschiebung; verhindert Startfehler bei Teilinstallation.
    w=max(1,round(breite));h=max(1,round(hoehe));out=pygame.transform.smoothscale(bild,(w,h))
    ox=fuss[0]-w*a["fuss"][0];oy=fuss[1]-h*a["fuss"][1]
    def drift(v):return round(w*.027*wind*math.sin(v*math.pi)**2*math.cos(v*9+t*8))
    for j in range(0,h,8):
        dh=min(8,h-j)
        ziel.blit(out.subsurface((0,j,w,dh)),(round(ox+drift((j+dh*.5)/h)),round(oy+j)))
    return {key:(round(ox+uv[0]*w+drift(uv[1])),round(oy+uv[1]*h)) for key,uv in a.items()}


@lru_cache(maxsize=4)
def _portraet_maske(w,h):
    s=pygame.Surface((w,h),pygame.SRCALPHA)
    for i in range(12):
        pygame.draw.ellipse(s,(255,255,255,round(255*(i+1)/12)),
                            pygame.Rect(10+i*3,3+i*2,w-20-i*6,h-6-i*4))
    return s


@lru_cache(maxsize=30)
def _lichtkarte(typ,ladung,gier):
    s=pygame.Surface((12,12),depth=32)
    farbe=_PALETTEN[typ][1]
    for i in range(12):
        for j in range(12):
            u,v=i/11,j/11
            faktor=(.18+.82*abs(2*u-1)**1.5)*(1-.30*v)*(.9+.16*(u-.5)*gier)
            s.set_at((i,j),tuple(round(c/255*ladung*faktor) for c in farbe))
    return s


class RaumVFX:
    """Kleine Tiefenpipeline. Geometrie wird vor/nach der Figur gezeichnet,
    sortiert nach echter Kameratiefe; Buffers werden pro Frame wiederverwendet."""
    def __init__(self,kamera,typ,staerke,figurentiefe,textur=None):
        self.kamera=kamera;self.typ=typ;self.staerke=staerke
        self.figurentiefe=figurentiefe
        self.objekte=[]
        self.palette=_PALETTEN[typ]
        self.textur=textur
        self.phoenix_bilder=None
        self._sortiert=None
        self._cg,self._sg=math.cos(kamera.gier),math.sin(kamera.gier)
        self._cn,self._sn=math.cos(kamera.neigung),math.sin(kamera.neigung)

    def projektion(self,x,y,z):
        k=self.kamera;cg,sg,cn,sn=self._cg,self._sg,self._cn,self._sn
        yy=y-k.zielhoehe
        rechts=x*cg-z*sg
        nach_oben=-x*sg*sn+yy*cn-z*cg*sn
        tiefe=k.distanz-x*sg*cn-yy*sn-z*cg*cn
        if tiefe<.18:return None
        faktor=_FOKAL/tiefe
        return (k.bildmitte_x+rechts*faktor,k.bildmitte_y-nach_oben*faktor,tiefe,faktor)

    def _projektion(self,punkte):
        qs=[self.projektion(*p) for p in punkte]
        if any(q is None for q in qs):return None
        return [_xy(q) for q in qs],sum(q[2] for q in qs)/len(qs),sum(q[3] for q in qs)/len(qs)

    def form(self,punkte,farbe,alpha,rand=None):
        q=self._projektion(punkte)
        if q:self.objekte.append((q[1],"form",q[0],farbe,alpha,rand))

    def band(self,punkte,farbe,alpha,dicke=1,glanz=True):
        # Segmentweise Tiefe: Schlaufen können um die Figur herumführen.
        qs=[self.projektion(*p) for p in punkte]
        for a,b in zip(qs,qs[1:]):
            if a is None or b is None:continue
            f=(a[3]+b[3])*.5
            w=max(1,min(65,round(dicke*f/200)))
            self.objekte.append(((a[2]+b[2])/2,"band",(_xy(a),_xy(b)),farbe,alpha,(w,glanz)))

    def punkt(self,p,farbe,alpha,r,art="funken"):
        q=self.projektion(*p)
        if q is None:return
        radius=max(1,min(85,round(r*q[3]/2)))
        self.objekte.append((q[2],art,_xy(q),farbe,alpha,radius))

    def sprite(self,p,hoehe,winkel,alpha,breite=None):
        """Freigestellte Illustration als räumliches, transparentes Billboard."""
        q=self.projektion(*p)
        if q is None or self.textur is None:return
        h=max(3,round(hoehe*q[3]/2))
        w=round(h*self.textur.get_width()/self.textur.get_height()) if breite is None else round(breite*q[3]/2)
        self.objekte.append((q[2],"sprite",_xy(q),(0,0,0),alpha,(w,h,winkel)))

    def phoenix_sprite(self,bild,p,breite,winkel,alpha):
        """Flugpose mit eigenem Bild; Brustanker bleibt im Raum fixiert."""
        q=self.projektion(*p)
        if q is None or bild is None:return
        w=max(4,round(breite*q[3]/2))
        h=max(4,round(w*bild.get_height()/bild.get_width()))
        self.objekte.append((q[2],"phoenix",_xy(q),(0,0,0),alpha,(bild,w,h,winkel)))

    def sprite_strecke(self,start,ende,alpha,breite=.55):
        """Blatt folgt Richtung und Verkürzung eines projizierten Raumvektors."""
        if self.textur is None:return
        a=self.projektion(*start);b=self.projektion(*ende)
        if a is None or b is None:return
        dx=b[0]-a[0];dy=b[1]-a[1]
        h=max(6,round(math.hypot(dx,dy)/2))
        w=max(4,round(h*breite))
        winkel=math.degrees(math.atan2(-dx,-dy))+34
        self.objekte.append(((a[2]+b[2])/2,"sprite",_xy(((a[0]+b[0])/2,(a[1]+b[1])/2)),
                             (0,0,0),alpha,(w,h,winkel)))

    def render(self,ebene,vorne):
        if self._sortiert is None:
            self._sortiert=sorted(self.objekte,key=lambda o:-o[0])
        for tiefe,art,punkte,c,alpha,extra in self._sortiert:
            if (tiefe<self.figurentiefe)!=vorne:continue
            a=alpha if art=="phoenix" else alpha*self.staerke
            if vorne and art in ("form","sprite") and self.typ in (1,2):
                # Die vordersten Kristalle/Petalen glänzen durchscheinend,
                # statt Schuhe, Rock oder Silhouette zu verdecken.
                a*=.68
            if a<=1:continue
            col=_rgba(c,a)
            if art=="sprite":
                w,h,winkel=extra
                bild=_vfx_sprite(self.textur,max(4,min(950,round(w/6)*6)),
                                 max(4,min(600,round(h/6)*6)),round(winkel/5)*5)
                bild.set_alpha(round(max(0,min(255,a))))
                ebene.blit(bild,bild.get_rect(center=punkte))
            elif art=="phoenix":
                quelle,w,h,winkel=extra
                bild=_phoenix_sprite(quelle,max(4,min(950,round(w/4)*4)),
                                     max(4,min(600,round(h/4)*4)),round(winkel/2)*2)
                bild.set_alpha(round(max(0,min(255,a))))
                ebene.blit(bild,bild.get_rect(center=punkte))
            elif art=="band":
                w,glanz=extra
                if glanz:
                    pygame.draw.line(ebene,_rgba(c,a*.30),*punkte,w+5)
                pygame.draw.line(ebene,col,*punkte,w)
                if glanz:
                    pygame.draw.line(ebene,_rgba(_farbe_mischen(c,(255,255,255),.76),a*.9),*punkte,max(1,w//4))
            elif art=="form":
                if len(set(punkte))<3:continue
                pygame.draw.polygon(ebene,col,punkte)
                if extra:
                    pygame.draw.aalines(ebene,_rgba(extra,a*.9),True,punkte)
            elif art in ("kugel","mond","schattenmond"):
                r=extra;x,y=punkte
                k=_planet(c,max(2,round(r/2)*2),art)
                k.set_alpha(round(a))
                ebene.blit(k,k.get_rect(center=(x,y)))
            else:
                r=extra;x,y=punkte
                pygame.draw.polygon(ebene,col,[(x,y-r*2),(x+r,y),(x,y+r*2),(x-r,y)])
                if r>2:pygame.draw.line(ebene,_rgba((255,250,232),a*.8),(x,y-r),(x,y+r),1)


@lru_cache(maxsize=40)
def _vfx_sprite(textur,w,h,winkel):
    b=pygame.transform.smoothscale(textur,(w,h))
    return pygame.transform.rotate(b,winkel) if winkel else b


@lru_cache(maxsize=36)
def _phoenix_sprite(textur,w,h,winkel):
    b=pygame.transform.smoothscale(textur,(w,h))
    return pygame.transform.rotate(b,winkel) if winkel else b


@lru_cache(maxsize=36)
def _planet(c,r,art):
    """Weich beleuchtete Planeten, echte Schattenseite in der Eklipse."""
    basis=pygame.Surface((96,96),pygame.SRCALPHA)
    dunkel=(12,13,38) if art=="schattenmond" else _farbe_mischen(c,(7,8,36),.63)
    hell=_farbe_mischen(c,(239,242,255),.45)
    if art!="schattenmond":
        for i in range(47,36,-1):
            pygame.draw.circle(basis,_rgba(c,round(75*(47-i)/11)),(48,48),i)
    pygame.draw.circle(basis,(*dunkel,255),(48,48),36)
    if art!="schattenmond":
        for i in range(34,0,-1):
            f=(34-i)/34
            pos=(48-round(12*f),48-round(12*f))
            pygame.draw.circle(basis,(*_farbe_mischen(dunkel,hell,.25+.75*f),255),pos,i)
        if art=="mond":
            for j in range(10):
                a=j*2.399
                x=round(48+math.cos(a)*(9+j%4*5));y=round(48+math.sin(a)*(9+j%4*5))
                pygame.draw.circle(basis,(*_farbe_mischen(c,dunkel,.35),190),(x,y),2+j%3,1)
    return pygame.transform.smoothscale(basis,(max(3,round(r*2.65)),)*2)


def _ring(r,y,phase=0,count=48,streckung=1.):
    return [(r*math.cos(i*math.tau/count+phase),y,r*math.sin(i*math.tau/count+phase)*streckung)
            for i in range(count+1)]


def _eisprisma(v,x,y,z,r,h,rot):
    """Drei sichtbare Kristallfacetten mit realer Pyramiden-/Prismengeometrie."""
    c,c2,c3=v.palette
    if v.textur is not None:
        v.sprite((x,y+h*.52,z),h,math.sin(rot)*11,232,breite=min(r*2.7,h*.37))
        return
    grund=[(x+r*math.cos(rot+i*math.tau/6),y,z+r*math.sin(rot+i*math.tau/6)) for i in range(6)]
    oben=[(a,b+h*.68,d) for a,b,d in grund]
    spitze=(x,y+h,z)
    for j in range(6):
        k=(j+1)%6;farbe=_farbe_mischen(c,c2,.18+.12*j)
        v.form([grund[j],grund[k],oben[k],oben[j]],farbe,156,c2)
        v.form([oben[j],oben[k],spitze],_farbe_mischen(farbe,c3,.40),186,c3)
    v.band([grund[1],oben[1],spitze],c3,220,1)


def _yuki(v,t,ladung,stoss):
    c,c2,c3=v.palette
    # Der frostige Saal kristallisiert in zwei Reihen, dann drehen drei
    # große Eisstelen um Yuki wie in einem Walzer um ihre Achse.
    for i in range(8):
        winkel=i*math.tau/8+t*.62
        radius=2.1+.36*math.sin(i*1.9)
        x,z=radius*math.cos(winkel),radius*math.sin(winkel)
        wachstum=_ramp(t,.03+i*.025,.48+i*.020)
        h=(.85+.9*(i%3))*wachstum
        if h>.02:_eisprisma(v,x,0,z,.20+.055*(i%3),h,winkel+.5)
    for j in range(5):
        a=j*math.tau/5+t*1.90;rad=1.60+.49*ladung+.27*stoss
        h=(.42+1.50*(j%3)/2)*ladung
        _eisprisma(v,rad*math.cos(a),h,rad*math.sin(a),.16+.07*ladung,
                   .46+.64*ladung,a-t*2)
    # Die frostige Spiralbahn enthält echte sechseckige Schneekristalle.
    for i in range(3):
        pts=[(2.40*math.cos(j*.16+t*1.4+i*2),.20+i*.65+j*.011,
              2.40*math.sin(j*.16+t*1.4+i*2)) for j in range(40)]
        v.band(pts,c2,112+73*ladung,3)
    for i in range(36):
        a=i*2.399+t*.8;r=1.0+(i%7)*.34
        y=.3+((i*.173+t*(.4+i%4*.10))%2.85)
        x,z=r*math.cos(a),r*math.sin(a)
        sz=.035+.016*(i%5)
        for j in range(3):
            w=j*math.pi/3+t*.5
            v.band([(x+sz*math.cos(w),y+sz*math.sin(w),z),
                    (x-sz*math.cos(w),y-sz*math.sin(w),z)],c3,196,1)


def _bluetenblatt(v,x,y,z,r,a,neigung=0.):
    """Gebogene Petalentextur als Facetten, Außenrand warm beleuchtet."""
    c,p,g=v.palette;co,si=math.cos(a),math.sin(a)
    if v.textur is not None:
        v.sprite_strecke((x,y,z),(x+co*r,y+r*(.40+neigung),z+si*r),220,breite=.69)
        return
    def punkt(u,h,breite):
        # Heben und Krümmen in Welt-Y und Z, nicht nur 2D-Drehung.
        return (x+co*u*r-si*breite*r,y+h*r+neigung*u*r,z+si*u*r+co*breite*r)
    l=punkt(.52,.20,-.37);m=punkt(.94,.43,-.10);o=punkt(1.05,.40,0.)
    n=punkt(.94,.43,.10);rr=punkt(.52,.20,.37);inn=punkt(.42,.11,0.);b=(x,y,z)
    v.form([b,l,m,o,inn],_farbe_mischen(c,p,.28),177,p)
    v.form([b,inn,o,n,rr],p,165,g)
    v.form([b,punkt(.51,.28,-.19),punkt(.79,.40,-.07),o,inn],g,83,None)
    v.band([b,inn,punkt(.76,.38,0.),o],g,156,1)
    if r>.5:
        v.band([l,punkt(.64,.31,-.17),inn],p,130,1)
        v.band([rr,punkt(.64,.31,.17),inn],g,134,1)


def _hana(v,t,ladung,stoss):
    c,p,g=v.palette
    # Das Heiligtum öffnet sich vom Fuß her: zwei gestaffelte Blüten,
    # innere Blätter steigen, äußere Blätter wachsen in die Tiefe.
    b=_ramp(t,.025,.65)
    for ring in range(2):
        for j in range(10):
            a=j*math.tau/10+ring*.18+t*(.17 if ring else -.26)
            r=(1.68+ring*.78)*(.26+.74*b)
            _bluetenblatt(v,0.,.02+ring*.17,0.,r,a,.1+ring*.12)
    for j in range(3):
        pts=[(2.1*math.cos(i*.19+t*1.2+j*2),
              .62+j*.40+.34*math.sin(i*.065+t),
              2.1*math.sin(i*.19+t*1.2+j*2)) for i in range(35)]
        v.band(pts,p,136,3)
    for i in range(42):
        a=i*2.399+t*(.4+i%4*.2)
        r=(.85+(i%8)*.26)*(.8+.34*b)
        y=.30+(i*.179+t*.42)%2.9
        if stoss>.1:r*=1+stoss*.6
        _bluetenblatt(v,r*math.cos(a),y,r*math.sin(a),
                       .09+.045*(i%4),a*1.5,t*.2)
    for j in range(22):
        a=j*2.399+t*.64;r=.65+(j%8)*.27
        v.punkt((r*math.cos(a),.3+(j*.19+t*.64)%2.65,r*math.sin(a)),g,185,.024)


def _luna(v,t,ladung,stoss):
    c,p,g=v.palette
    # Mond und Schattenkörper wandern in ihre Konjunktion. Der Mond liegt
    # hinter Luna; beide Ringe verlaufen in anderen Raumebenen.
    q=v.kamera.projiziere(-1.37,2.95,-1.7)
    if q is not None:
        r=round((.72+.44*ladung)*q[3]/2)
        if v.textur is None:
            v.objekte.append((q[2],"mond",_xy(q),p,241,r))
            q2=v.kamera.projiziere(-1.37+1.24*(1-ladung),2.95+.28*(1-ladung),-1.50)
            if q2 is not None:
                v.objekte.append((q2[2],"schattenmond",_xy(q2),(11,12,44),249,max(2,r-5)))
        else:
            v.sprite((-1.37,2.95,-1.7),1.72+.48*ladung,-22*t,250)

    for i in range(3):
        pts=[]
        for j in range(61):
            a=j*math.tau/60+t*(.45+i*.12);r=1.46+i*.40+.20*ladung
            pts.append((r*math.cos(a),1.78+r*math.sin(a)*(.80-i*.17),
                        r*math.sin(a)*(.72+i*.07)*(-1 if i==1 else 1)))
        v.band(pts,g if i==1 else p,154+47*ladung,2)
    for i in range(8):
        a=i*math.tau/8+t*.88;r=2.02 if i%2 else 1.65
        v.punkt((r*math.cos(a),1.7+.86*math.sin(a*1.17),r*math.sin(a)),
                p if i%2 else g,217,.10+(i%3)*.035,"kugel")
    for j in range(38):
        a=j*2.399+t*.45;r=1.1+(j%9)*.26
        v.punkt((r*math.cos(a),.28+(j*.274)%3.42,r*math.sin(a)),g if j%5==0 else p,185,.027)
    if stoss>.1:
        # Zwei schräg durch den Raum laufende Resonanzachsen passen exakt
        # zum diagonalen echten Lunar-Eclipse-Treffer (ohne ihn zu verändern).
        for sign in (-1,1):
            v.band([(-4.,.05,-.8),(0.,1.62,.35),(4.,3.55,1.25)] if sign>0 else
                   [(-4.,3.55,-.8),(0.,1.62,.35),(4.,.05,1.25)],p,185*stoss,8)


def _blitzpfad(start,ende,seed,t,n=11,staerke=.25):
    """Deterministische verzweigte Zickzackpfade in Weltkoordinaten."""
    result=[start]
    for i in range(1,n):
        s=i/n
        faktor=math.sin(s*math.pi)*staerke
        result.append((_mix(start[0],ende[0],s)+faktor*math.sin(i*8.371+seed+t*13),
                       _mix(start[1],ende[1],s)+faktor*math.cos(i*4.273+seed+t*11),
                       _mix(start[2],ende[2],s)+faktor*math.sin(i*6.811+seed+t*9)))
    return result+[ende]


def _ren(v,t,ladung,stoss):
    c,g,w=v.palette
    # Einschlag in weit entfernten Ruinen. Verzweigungen bleiben hinter
    # Rens Kopf; die spätere Schwertbahn führt seitlich durch den Raum.
    for j in range(5):
        a=j*math.tau/5+t*.43;r=2.3
        start=(r*math.cos(a),4.8,r*math.sin(a)-.7)
        ende=(r*.70*math.cos(a),.04,r*.7*math.sin(a))
        pts=_blitzpfad(start,ende,j*7,t,15,.36)
        v.band(pts,g,120+75*ladung,4)
        for i in (4,9):
            b=pts[i];ziel=(b[0]+.54*math.cos(j+i),b[1]-.62,b[2]+.40*math.sin(i))
            v.band(_blitzpfad(b,ziel,4*j+i,t,5,.12),w,145,1)
    v.band(_ring(1.7,.05,t*.7),g,198,3)
    # Nur ein klarer Hieb: dickes energieleuchtendes Blatt mit Klingen-
    # silhouette, gekrümmte Flugbahn in VORNE/HINTEN unterschiedlichen Tiefen.
    if stoss>.01:
        if v.textur is not None:
            v.sprite((.15,1.31,1.09),.94+1.65*stoss,48-93*stoss,244*stoss,breite=2.8+1.86*stoss)
        start=t*1.6
        for sign in (-1,1):
            pts=[(3.1*math.cos(i*.08+start),1.20+sign*.82*math.sin(i*.08+start),
                  1.55*math.sin(i*.08+start)) for i in range(50)]
            v.band(pts,g,215*stoss,12)
            v.band(pts,w,228*stoss,3)
    for j in range(28):
        a=j*2.399+t*.96;r=.9+(j%8)*.29
        v.punkt((r*math.cos(a),.2+(j*.29+t*1.4)%3.1,r*math.sin(a)),w,180,.024)


def _blattranke(v,punkte,farbe,glanz,staerke):
    v.band(punkte,farbe,205,5,False)
    v.band(punkte,glanz,158,1)
    for k in range(2,len(punkte)-1,4):
        x,y,z=punkte[k]
        a=k*2.399
        sz=(.16+.12*(k%3))*staerke
        l=(x+sz*math.cos(a),y+sz*.6,z+sz*math.sin(a))
        m=(x+sz*1.8*math.cos(a+.24),y+sz*1.5,z+sz*1.8*math.sin(a+.24))
        r=(x+sz*math.cos(a+.66),y+sz*.8,z+sz*math.sin(a+.66))
        v.form([(x,y,z),l,m,r],farbe,220,glanz)
        v.band([(x,y,z),m],glanz,174,1)


def _kai(v,t,ladung,stoss):
    c,g,w=v.palette
    if v.textur is not None:
        growth=.25+.75*_ramp(t,.04,.64)
        # Zwei versetzte, sich öffnende Rankenbögen: einer vor, einer
        # hinter Kai, beide am Boden verankert.
        v.sprite((-1.33,1.16*growth,-.90),2.32*growth,-13+13*t,232,2.0*growth)
        v.sprite((1.28,.97*growth,1.01),1.94*growth,13-12*t,210,1.85*growth)
    # Kein identisches Orbitmotiv: Wurzeln brechen aus dem Boden und
    # wachsen in die Baumkronen, junge Blätter entfalten sich an Zweigen.
    for i in range(9):
        a=i*math.tau/9+.12*math.sin(t);wachstum=_ramp(t,.02+i*.02,.53+i*.025)
        r=2.6
        pts=[]
        for j in range(24):
            p=j/23*wachstum
            x=(.24+r*p)*math.cos(a+.28*math.sin(p*6))
            z=(.24+r*p)*math.sin(a+.28*math.sin(p*6))
            y=.06+.18*math.sin(p*7)+3.0*p*p
            pts.append((x,y,z))
        _blattranke(v,pts,c,g,max(.01,wachstum))
    for j in range(5):
        a=j*math.tau/5+t*.18;r=2.25
        b=(r*math.cos(a),2.25+ladung*.36,r*math.sin(a))
        for k in range(5):
            ba=a+k*.73
            e=(b[0]+.69*math.cos(ba),b[1]+.57,b[2]+.69*math.sin(ba))
            m=tuple(_mix(x,y,.58) for x,y in zip(b,e))
            dx=.17*math.sin(ba);dz=.17*math.cos(ba)
            v.band([b,m,e],g,165,3,False)
            v.form([b,(m[0]+dx,m[1]+.08,m[2]-dz),e,m],c,166,g)
            v.form([b,m,e,(m[0]-dx,m[1]-.05,m[2]+dz)],g,155,w)
    for j in range(33):
        a=j*2.399+t*.35;r=.85+(j%8)*.31
        v.punkt((r*math.cos(a),.25+(j*.21+t*.36)%3.2,r*math.sin(a)),w if j%5 else g,175,.029)


def _feder(v,b,e,breite,farbe,glanz,alpha):
    # Individuelle Feuerfedern erhalten geschwungene, mehrteilige Flächen
    # und einen hellen Kiel statt eines flachen, dreieckigen Lichtstrahls.
    x,y,z=b;ex,ey,ez=e
    m=tuple(_mix(vv,ee,.42) for vv,ee in zip(b,e))
    n=tuple(_mix(vv,ee,.80) for vv,ee in zip(b,e))
    mitte=(m[0],m[1]+breite*.33,m[2])
    oben=(m[0]-.035,m[1]+breite,m[2]-.10)
    spitze=(n[0],n[1]+breite*.45,n[2]-.06)
    unten=(m[0]+.035,m[1]-breite*.49,m[2]+.08)
    v.form([b,oben,spitze,e,mitte],farbe,alpha,glanz)
    v.form([b,mitte,e,unten],_farbe_mischen(farbe,glanz,.34),alpha*.89,None)
    v.band([b,mitte,n,e],glanz,alpha*.83,1)


def _akio(v,t,ladung,stoss):
    c,f,g=v.palette
    # Der Vogel fliegt aus der Tiefe ins Bild, statt nur an einem festen
    # Ort größer zu werden. Die Brust aller vier Posen ist ausgerichtet.
    flug=flugzustand(t)
    z=flug.ort[2]
    if v.phoenix_bilder is not None:
        bild=flugtextur(v.phoenix_bilder,flug.fluegel)
        v.phoenix_sprite(bild,flug.ort,flug.breite,flug.rollwinkel,flug.alpha)
    elif v.textur is not None:
        # Der alte vollständige Sprite bleibt bei fehlenden Zusatzmedien
        # benutzbar. Auch er folgt derselben Flugbahn und schlägt die Flügel.
        schlag=flug.fluegel
        v.sprite(flug.ort,2.25+.15*schlag,flug.rollwinkel,flug.alpha,
                 breite=flug.breite*(.85+.15*(1.-abs(schlag))))
    else:
        # Der Kopf fliegt bewusst seitlich über Akio, damit er nicht hinter
        # dessen Haaren verschwindet. Die Flügel haben zwei echte Federreihen
        # und ihre Ausladung ändert sich durch den Schlag im 3D-Raum.
        x=flug.ort[0]
        y=flug.ort[1]-2.68
        fluegel=.66+.34*(1.-abs(flug.fluegel))
        schlag=flug.fluegel*.58
        def pos(px,py,pz=z):return (x+px,y+py,pz)
        kopf=pos(-.21,3.25,z-.15)
        v.form([pos(-.35,2.38),pos(-.38,2.85),pos(-.45,3.14),kopf,
                pos(.14,3.04),pos(.31,2.49),pos(.30,2.19),pos(0,1.93)],
               f,251,g)
        v.form([kopf,pos(-.59,3.10,z-.14),pos(-.33,2.99,z-.14)],g,250,None)
        v.form([kopf,pos(.05,3.58,z-.06),pos(.17,3.20,z-.06)],c,230,g)
        v.form([pos(-.30,2.92,z+.06),pos(-.18,2.55,z+.07),pos(.15,2.24,z+.08),
                pos(0,2.66,z+.08)],g,184,None)
        v.punkt(pos(-.32,3.12,z+.075),g,253,.047,"kugel")
        for seite in (-1,1):
            for j in range(12):
                p=j/11
                b=pos(seite*(.15+p*.52),2.50+p*.18)
                ex=seite*(.72+3.01*p)*fluegel
                ey=3.77-.92*p-1.03*p*p+schlag*p
                ez=z+.54*p*math.sin(t*5)
                _feder(v,b,pos(ex,ey,ez),.35*(1-.44*p),f if j%2 else c,g,212+29*ladung)
            for j in range(7):
                p=j/6
                b=pos(seite*(.15+.46*p),2.42+.18*p,z+.04)
                e=pos(seite*(.46+1.75*p)*fluegel,2.79+.45*math.sin(p*math.pi),z+.15)
                _feder(v,b,e,.24,_farbe_mischen(f,g,.25),g,202*ladung)
            v.band([pos(seite*.33,2.72),pos(seite*1.04,3.52),
                    pos(seite*2.76*fluegel,3.05+schlag,z-.1)],g,200,4)
        for j in range(7):
            a=(j-3)*.21
            _feder(v,pos(0.,2.15),pos(a*1.8,.20-.16*(j%2),z+.35*math.cos(a)),
                   .23,c if j%2 else f,g,193)
    # Feuerreste verbleiben kurz hinter der Flugbahn. Alter und Drift
    # werden für jedes Partikel aus der Filmzeit bestimmt – keine RNG-Spur.
    for j in range(30):
        alter=(j+1)*.011
        if t<alter:continue
        vorher=flugzustand(t-alter)
        x,y,z0=vorher.ort
        drift=(j%5-2)*.07*(1.+alter*5.)
        p0=(x-.25-alter*.7,y-.47-alter*.7+drift,z0+.1*math.sin(j*2.399))
        p1=(p0[0]-.12-alter*.18,p0[1]-.06,p0[2]-.03)
        a=190*(1.-alter/.35)
        v.band([p1,p0],f,a,2,True)
        v.punkt(p0,g if j%3 else f,a,.023+(.018 if j%4==0 else .0))
    # Glühende Funken und aufbrechende polygonale Lavaspalten am Boden.
    for j in range(7):
        a=j*math.tau/7
        b=(.25*math.cos(a),.03,.25*math.sin(a))
        e=(2.65*math.cos(a),.05,2.65*math.sin(a))
        v.band(_blitzpfad(b,e,j,t*.22,7,.13),f,175*ladung,6)
    for j in range(46):
        a=j*2.399+t*.83;r=.85+(j%9)*.27
        y=.15+(j*.213+t*(.55+j%4*.16))%3.25
        v.punkt((r*math.cos(a),y,r*math.sin(a)),g if j%3 else f,189,.023+(j%3)*.014)


_MOTIVE={1:_yuki,2:_hana,3:_luna,4:_ren,5:_kai,6:_akio}


def _auftragen(ziel,ebene):
    ziel.blit(pygame.transform.smoothscale(ebene,ziel.get_size()),(0,0))


@lru_cache(maxsize=3)
def _leere_ebene(index):
    """Wiederverwendete Halbflächen, nicht je Objekt eine Surface."""
    return pygame.Surface((_W,_H),pygame.SRCALPHA)


def _fx(index=0):
    ebene=_leere_ebene(index)
    ebene.fill((0,0,0,0))
    return ebene


@lru_cache(maxsize=20)
def _sichtmaske(w,h):
    """Weicher, ovaler Transparenzabzug schützt Gesicht und Augenkontur."""
    basis=pygame.Surface((72,72),pygame.SRCALPHA)
    for r in range(35,0,-1):
        alpha=round(220*(1-r/36.)**.64)
        pygame.draw.circle(basis,(0,0,0,alpha),(36,36),r)
    return pygame.transform.smoothscale(basis,(w,h))


def _gesicht_freihalten(ebene,anker,hoehe):
    px,py=_xy(anker["kopf"])
    w=max(42,round(hoehe*.20/6)*6)
    h=max(54,round(hoehe*.25/6)*6)
    maske=_sichtmaske(w,h)
    ebene.blit(maske,maske.get_rect(center=(px,py)),special_flags=pygame.BLEND_RGBA_SUB)


def _buehne(ziel,d,typ,phase):
    """Echte 1/Z-Perspektive für Körper, VFX-Knoten und Boden."""
    t=_clamp((phase-1.15)/1.73)
    ladung=_ramp(t,.025,.62)
    stoss=_ramp(t,.65,.995)
    kamera=_kamera(typ,t)
    # Eigene Gewichtung: Luna schwebt, Ren springt zum Stich, Kai steht
    # geerdet. Flug und Dolly bleiben an die durchgängige Kamera gekoppelt.
    hub=(0,.13,.16,.50,.045,.02,.22)[typ]
    vor=(0,.13,.13,.19,.40,.08,.28)[typ]
    y=.05+hub*_ramp(t,0,.54)+.08*math.sin(t*7)+(.15 if typ in (4,6) else .06)*stoss
    z=vor*stoss
    fuss=kamera.projiziere(0,y,z)
    kopf=kamera.projiziere(0,y+3.00,z)
    basis=kamera.projiziere(0,.01,0)
    _hintergrund(ziel,d,typ,kamera,t)
    if not (fuss and kopf and basis):
        return None
    h=max(100.,min(665.,math.hypot(fuss[0]-kopf[0],fuss[1]-kopf[1])))
    c,p,g=_PALETTEN[typ]
    hinten=_fx(0)
    # Ein weicher Kontaktschatten unter vorhandenen Schuhen hält die
    # Figuren im Raum. Bei absichtlich schwebenden Charakteren bleibt
    # der Schatten am Boden zurück und wird mit der Höhe schwächer.
    bx,by=basis[0]/2,basis[1]/2
    for i in range(6,0,-1):
        rw=round(30+i*5+12*y);rh=round(4+i*2+4*y)
        pygame.draw.ellipse(hinten,(5,10,26,round((84-i*7)*(1-.68*y))),
                            (round(bx-rw),round(by-rh),rw*2,rh*2))
    # Lichtquellen hängen an derselben Ebene wie Boden und Körper.
    _licht(hinten,basis[0]/2,basis[1]/2-6,104,p,.66*ladung,1.9)
    _licht(hinten,kopf[0]/2,kopf[1]/2+90,155,c,.52+.40*ladung)
    textur=d._originalbild(f"kino_held_{typ}_vfx.png")
    v=RaumVFX(kamera,typ,.48+.52*ladung,(kopf[2]+fuss[2])/2,textur)
    if typ==6:v.phoenix_bilder=flugbilder(d)
    if typ not in (2,5,6):
        v.band(_ring(1.7,.025,t*.4,48),p,125,2)
        v.band(_ring(2.1,.04,-t*.5,48),g,122,1)
    _MOTIVE[typ](v,t,ladung,stoss)
    v.render(hinten,False)
    _auftragen(ziel,hinten)
    anker=_bewegte_figur(ziel,d,typ,phase,kamera,fuss[:2],h)
    vorne=_fx(1)
    v.render(vorne,True)
    _gesicht_freihalten(vorne,anker,h)
    # Handlicht ist am verformten Keypose verankert. Seine Größe wächst
    # beim Ausbruch, nicht als beliebiger Effekt in der Bildschirmmitte.
    for j,key in enumerate(("hand","hand2")):
        x0,y0=_xy(anker[key])
        _licht(vorne,x0,y0,30+24*stoss,p,(.30+.55*ladung)*(1-.23*j))
        if ladung>.30:
            _licht(vorne,x0,y0,14+11*stoss,g,.80*ladung*(1-.28*j))
        for i in range(9):
            a=phase*(2.+.55*j)+i*math.tau/9
            r=(7+10*ladung+4*(i%3))*(1+.48*stoss)
            x1=round(x0+r*math.cos(a));y1=round(y0+r*.65*math.sin(a))
            pygame.draw.circle(vorne,_rgba(g,140*ladung),(x1,y1),1+i%2)
    _auftragen(ziel,vorne)
    return anker


def _einstieg(ziel,typ,phase):
    c,p,g=_PALETTEN[typ]
    f=_ramp(phase,0,.38)
    ebene=_fx()
    # Das reale Brett wird nur abgedunkelt. Die Formen sind keine falschen
    # Trefferanzeigen: sie beginnen am Rand und konzentrieren sich im Raum.
    ebene.fill((6,12,30,round(72+104*f)))
    for i in range(18):
        x=_W/2+(i*137%(_W+160)-_W/2-80)*(1-.28*f)
        y=_H/2+(i*91%(_H+130)-_H/2-65)*(1-.20*f)
        r=2+i%4
        if typ in (2,5):
            pygame.draw.ellipse(ebene,_rgba(p,140*f),(round(x),round(y),r*3,r*2))
        elif typ==4:
            pygame.draw.line(ebene,_rgba(g,136*f),(round(x),round(y)),(round(x+(i%3-1)*16),round(y-13)),2)
        elif typ==1:
            pygame.draw.polygon(ebene,_rgba(p,170*f),[(round(x),round(y-r*2)),(round(x+r),round(y)),(round(x),round(y+r*2)),(round(x-r),round(y))],1)
        else:
            pygame.draw.circle(ebene,_rgba(g,145*f),(round(x),round(y)),r)
    _auftragen(ziel,ebene)


# Gemessene Augenpositionen der verbindlichen Standardporträts.
_AUGEN.update({
    1:((.48,.445),(.35,.454),(.61,.428)),
    2:((.51,.445),(.37,.451),(.64,.429)),
    3:((.52,.435),(.40,.457),(.66,.407)),
    4:((.535,.404),(.405,.416),(.666,.392)),
    5:((.515,.392),(.365,.40),(.665,.385)),
    6:((.553,.376),(.412,.392),(.695,.360)),
})


def _augen(ziel,d,typ,phase):
    """Breitbild-Augen-Cutin ohne Verzerrung, mit echten Irisankern."""
    p=_ramp(phase,.43,1.15)
    c,farbe,gold=_PALETTEN[typ]
    ziel.fill((4,7,23))
    r=pygame.Rect(0,146,BREITE,428)
    bild=d._originalbild(f"figur_{typ}.jpg")
    if bild is None:bild=d._originalbild(f"ultimate_{typ}.jpg")
    if bild is not None:
        bw,bh=bild.get_size()
        mitte,l,r2=_AUGEN[typ]
        cw=max(1,round(bw*(.91-.11*p)))
        ch=max(1,min(bh,round(cw*r.h/r.w)))
        cx=bw*mitte[0]+(p-.5)*bw*.032
        cy=bh*mitte[1]
        crop=pygame.Rect(max(0,min(bw-cw,round(cx-cw/2))),
                         max(0,min(bh-ch,round(cy-ch/2))),cw,ch)
        ziel.blit(pygame.transform.smoothscale(bild.subsurface(crop),r.size),r)
        fx=_fx()
        for u,v in (l,r2):
            x=(u*bw-crop.x)*r.w/crop.w/2
            y=(r.y+(v*bh-crop.y)*r.h/crop.h)/2
            _licht(fx,x,y,18,farbe,.40+.35*p,1.45)
            pygame.draw.line(fx,_rgba(gold,100*p),(round(x-19),round(y)),(round(x+19),round(y)),1)
        # Randfunken und einmalige Lichtspur, kein Vollbild-Weißblitz.
        k=math.sin(p*math.pi)
        pygame.draw.line(fx,_rgba(farbe,85*k),(0,round(r.top/2+17*p)),(_W,round(r.top/2+17*p)),2)
        _auftragen(ziel,fx)
    pygame.draw.line(ziel,farbe,(0,r.top-2),(BREITE,r.top-2),2)
    pygame.draw.line(ziel,farbe,(0,r.bottom+2),(BREITE,r.bottom+2),2)
    pygame.draw.line(ziel,gold,(26,r.top-2),(211,r.top-2),2)
    pygame.draw.line(ziel,gold,(26,r.bottom+2),(211,r.bottom+2),2)
    ziel.blit(_vignette(BREITE,HOEHE),(0,0))


@lru_cache(maxsize=6)
def _japanischer_titel(typ):
    try:
        font=pygame.font.Font(str(pfad_zu_ressource("medien","schriften","Kizuna-AscendantTitle.otf")),32)
        titel=_TITEL_JAPANISCH[typ]
        if all(m is not None for m in font.metrics(titel)):
            return font.render(titel,True,_PALETTEN[typ][2]).convert_alpha()
    except (OSError, pygame.error):
        pass
    return None


@lru_cache(maxsize=12)
def _titelflaeche(d,typ,de):
    b=pygame.Surface((590,HOEHE),pygame.SRCALPHA)
    versatz=145 if typ==6 else 0
    if typ==6:
        # Der obere Bildbereich bleibt für den hereinfliegenden Phönix frei.
        schatten=_titelschatten(590,320).copy()
        weich=pygame.Surface(schatten.get_size(),pygame.SRCALPHA)
        for y in range(320):
            alpha=round(255*_ramp(y,0,74)*(1-_ramp(y,275,320)))
            pygame.draw.line(weich,(255,255,255,alpha),(0,y),(589,y))
        schatten.blit(weich,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
        b.blit(schatten,(0,350))
    else:
        b.blit(_titelschatten(590,HOEHE),(0,0))
    c,p,g=_PALETTEN[typ]
    pygame.draw.line(b,p,(62,256+versatz),(121,256+versatz),2)
    _fit(d,b,_NAMEN[typ].upper(),(62,273+versatz),420,24,WEISS)
    jp=_japanischer_titel(typ)
    if jp is not None:b.blit(jp,(62,303+versatz))
    else:_fit(d,b,_TITEL_JP[typ],(62,309+versatz),420,25,g)
    _fit(d,b,ULTIMATES[typ].name[0 if de else 1],(62,351+versatz),430,42,WEISS)
    pygame.draw.line(b,p,(62,407+versatz),(418,407+versatz),1)
    _fit(d,b,_UNTERTITEL[typ][0 if de else 1],(62,421+versatz),425,19,p)
    return b


def _signatur(ziel,d,typ,de,phase):
    a=_ramp(phase,1.30,1.65)*(1-_ramp(phase,2.38,2.64))
    if a<=.01:return
    b=_titelflaeche(d,typ,de)
    b.set_alpha(round(255*a))
    ziel.blit(b,(round((a-1)*30),0))


@lru_cache(maxsize=3)
def _schlussbild(d,typ):
    b=pygame.Surface((BREITE,HOEHE))
    _buehne(b,d,typ,2.88)
    return b


def _offenbarung(ziel,d,typ,phase):
    """Sichtbarer Übergang der individuellen Magie zum echten Vorher-Feld.

    Eine einzige gerichtete Ausbreitung; ab 3,60 s exakt unverändert.
    Keine Spielfeldlogik, kein Overlay über aktive Treffer hinweg.
    """
    t=_clamp((phase-2.88)/.72)
    if t>=1-.000001:return
    if t<.51:
        b=_schlussbild(d,typ)
        b.set_alpha(round(255*(1-_ramp(t,0,.51))))
        ziel.blit(b,(0,0))
    c,p,g=_PALETTEN[typ]
    a=_ramp(t,0,.09)*(1-_ramp(t,.56,1.))
    if a<=.001:return
    fx=_fx();cx,cy=_W//2,_H//2
    radius=24+_ramp(t,0,1)*490
    if typ==1: # Eisklingen und Kristallsplitter aus einem Frostwirbel.
        for i in range(20):
            phi=i*math.tau/20+t*.65
            r=radius*(.68+.26*(i%3))
            x=cx+r*math.cos(phi);y=cy+.63*r*math.sin(phi)
            h=10+23*(i%3)/2*(1-t)
            poly=[(round(x+h*math.cos(phi)),round(y+h*math.sin(phi))),
                  (round(x+h*.45*math.cos(phi+1.6)),round(y+h*.45*math.sin(phi+1.6))),
                  (round(x-h*math.cos(phi)),round(y-h*math.sin(phi))),
                  (round(x+h*.45*math.cos(phi-1.6)),round(y+h*.45*math.sin(phi-1.6)))]
            pygame.draw.polygon(fx,_rgba(c,145*a),poly)
            pygame.draw.aalines(fx,_rgba(p,225*a),True,poly)
    elif typ==2: # Aus der Blüte gewehte, radial aufsteigende Petalen.
        for i in range(34):
            phi=i*2.399+t*.67
            r=radius*(.57+.39*(i%5)/4)
            x=cx+r*math.cos(phi);y=cy+.70*r*math.sin(phi)-34*t
            h=7+i%5*2
            pts=[(round(x+h*math.cos(phi)),round(y+h*math.sin(phi))),
                 (round(x+h*math.cos(phi+1.8)),round(y+h*math.sin(phi+1.8))),
                 (round(x-h*.72*math.cos(phi)),round(y-h*.72*math.sin(phi))),
                 (round(x+h*math.cos(phi-1.8)),round(y+h*math.sin(phi-1.8)))]
            pygame.draw.polygon(fx,_rgba(p,152*a),pts)
            pygame.draw.aalines(fx,_rgba(g,152*a),True,pts)
    elif typ==3: # Sternschleier zerreißt diagonal in zwei Resonanzachsen.
        r=round(radius)
        pygame.draw.ellipse(fx,_rgba(c,105*a),(cx-r,cy-r//2,2*r,r),5)
        for zeichen in (-1,1):
            start=(cx-r,cy-round(r*.58*zeichen));ende=(cx+r,cy+round(r*.58*zeichen))
            pygame.draw.line(fx,_rgba(c,110*a),start,ende,30)
            pygame.draw.line(fx,_rgba(p,205*a),start,ende,5)
    elif typ==4: # Die Schwertspur schneidet in zwei räumlichen Richtungen.
        r=round(radius)
        for st,en in (((cx-r,cy-17),(cx+r,cy+17)),((cx+8,cy-r),(cx-8,cy+r))):
            pygame.draw.line(fx,_rgba(c,105*a),st,en,24)
            pygame.draw.line(fx,_rgba(p,205*a),st,en,7)
            pygame.draw.line(fx,_rgba(g,239*a),st,en,2)
    elif typ==5: # Wachsende smaragdgrüne Naturströme und Blätter.
        for i in range(8):
            phi=i*math.tau/8
            pts=[]
            for j in range(22):
                f=j/21
                r=radius*f
                w=24*math.sin(f*9+t*8+i)*f
                pts.append((round(cx+r*math.cos(phi)+w*math.sin(phi)),round(cy+.67*r*math.sin(phi)+w*math.cos(phi))))
            pygame.draw.lines(fx,_rgba(c,150*a),False,pts,7)
            pygame.draw.aalines(fx,_rgba(p,212*a),False,pts)
            for x,y in pts[4::5]:
                pygame.draw.ellipse(fx,_rgba(g,124*a),(x-4,y-8,9,15))
    else: # Phönixflügel fächern sich zum Publikum auf.
        for i in range(16):
            phi=i*math.pi/15
            x=cx+radius*math.cos(phi);y=cy-radius*.60*math.sin(phi)+36*t
            for j in range(2):
                k=1-j*.38
                st=(round(cx+(x-cx)*.35),round(cy+(y-cy)*.35))
                en=(round(cx+(x-cx)*k),round(cy+(y-cy)*k))
                pygame.draw.line(fx,_rgba(c,100*a),st,en,14)
                pygame.draw.line(fx,_rgba(p if j==0 else g,202*a),st,en,5)
        for i in range(32):
            phi=i*2.399+t
            r=radius*(.5+.51*(i%4)/3)
            x=round(cx+r*math.cos(phi));y=round(cy+.65*r*math.sin(phi))
            pygame.draw.circle(fx,_rgba(g,188*a),(x,y),1+i%3)
    _auftragen(ziel,fx)


def zeichne_heldenkino(a,typ,restzeit,dauer):
    """Öffentliche, rein zeitbasierte Renderfunktion für Labor und Spiel."""
    if type(typ) is not int or not 1<=typ<=6 or dauer<=0 or restzeit<=0:
        return
    phase=_filmphase(restzeit,dauer)
    d,ziel=a.darstellung,a.zeichenflaeche
    de=a.sprache.sprache=="de"
    if phase<.43:
        _einstieg(ziel,typ,phase)
    elif phase<1.15:
        _augen(ziel,d,typ,phase)
    elif phase<2.88:
        _buehne(ziel,d,typ,phase)
        _signatur(ziel,d,typ,de,phase)
    else:
        _offenbarung(ziel,d,typ,phase)
    rand=max(0,round(52*(1-_ramp(phase,3.35,3.6))))
    if rand:
        pygame.draw.rect(ziel,(3,6,18),(0,0,BREITE,rand))
        pygame.draw.rect(ziel,(3,6,18),(0,HOEHE-rand,BREITE,rand))
    if phase<3.36:
        pygame.draw.line(ziel,(55,68,99),(20,HOEHE-52),(BREITE-20,HOEHE-52),2)
        pygame.draw.line(ziel,_PALETTEN[typ][2],(20,HOEHE-52),
                         (20+round((BREITE-40)*_clamp(1-restzeit/dauer)),HOEHE-52),2)
        pygame.draw.rect(ziel,(22,44,74),KINOSKIP_TASTE,border_radius=8)
        pygame.draw.rect(ziel,(153,183,212),KINOSKIP_TASTE,1,border_radius=8)
        _fit(d,ziel,"Überspringen · Leertaste" if de else "Skip · Space",
             KINOSKIP_TASTE.center,KINOSKIP_TASTE.width-16,16,WEISS,True)
