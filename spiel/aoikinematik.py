"""Aois 3,6-Sekunden-Kinokunst als nicht blockierende Pygame-Sequenz.

Die Komposition benutzt echte Einzelillustrationen als Bühnenbilder. Kamera,
Blüten, Licht, Lotus-Energie und Wellen werden zur Laufzeit gezeichnet. Der
Renderer liest ausschließlich die abgelaufene Filmzeit und verändert das
Spielfeld, den RNG und die Zug-/Treffersteuerung niemals.
"""
from functools import lru_cache
import math
import pygame

from spiel.darstellung import BREITE, HOEHE, GOLD, WEISS
from spiel.heldenoberflaeche import _fit
from spiel.ressourcen import pfad_zu_ressource
def aoi_kino_stil(a):
    """Kompatible Auskunft für alte Module: Es gibt ausschließlich 2,5D."""
    return "2_5d"


AOI_KINO_VOLL = 3.6
AOI_KINO_KURZ = .92
KINOSKIP_TASTE = pygame.Rect(1043, 666, 215, 38)
LOTUS_BILD = "kino_aoi_lotus.jpg"
AUGEN_BILD = "kino_aoi_augen.jpg"
BALKEN = 52
BLUETE = (255, 173, 208)
WASSER = (100, 232, 255)


def _clamp(p):
    return max(0., min(1., p))


def _ease(p):
    p = _clamp(p)
    return p * p * (3 - 2 * p)


def _fade(p, beginn, ende):
    return _ease((p - beginn) / (ende - beginn))


def _tint(ziel, farbe, alpha):
    if alpha <= 0:
        return
    ebene = pygame.Surface(ziel.get_size(), pygame.SRCALPHA)
    ebene.fill((*farbe, min(255, round(alpha))))
    ziel.blit(ebene, (0, 0))


@lru_cache(maxsize=3)
def _vignette(breite, hoehe):
    # Einmalig gerasterte, vignettierte Bühnenbeleuchtung – kein Per-Pixel-Loop je Frame.
    klein = pygame.Surface((breite // 8, hoehe // 8), pygame.SRCALPHA)
    w, h = klein.get_size()
    for y in range(h):
        for x in range(w):
            sx = abs(x / max(1, w - 1) * 2 - 1)
            sy = abs(y / max(1, h - 1) * 2 - 1)
            a = round(138 * _clamp((sx * sx + sy * sy) * .67))
            klein.set_at((x, y), (5, 10, 34, a))
    return pygame.transform.smoothscale(klein, (breite, hoehe))


@lru_cache(maxsize=3)
def _titelschatten(breite, hoehe):
    """Weiche, seitliche Lesebühne statt eines verdeckenden Textkastens."""
    bild = pygame.Surface((breite, hoehe), pygame.SRCALPHA)
    for x in range(breite):
        p = x / max(1, breite - 1)
        alpha = round(218 * (1 - _ease(p)))
        pygame.draw.line(bild, (6, 12, 35, alpha), (x, 0), (x, hoehe))
    return bild


@lru_cache(maxsize=1)
def _japanischer_titel():
    # Kleiner mitgelieferter OFL-Zeichensatz – keine Abhängigkeit von der
    # installierten Windows-/Linux-Systemschrift. Lesbarer Fallback bei Defekt.
    pfad = pfad_zu_ressource("medien", "schriften", "Kizuna-Kinotitel.otf")
    try:
        font = pygame.font.Font(str(pfad), 43)
        if all(m is not None for m in font.metrics("潮の王冠")):
            return font.render("潮の王冠", True, (255, 224, 172)).convert_alpha()
    except (OSError, pygame.error):
        pass
    return None


def _kamerabild(d, name, rechteck, zoom=1., verschiebung=(0., 0.)):
    """Reale Bildausschnitte; Zoom/Versatz vergrößern nicht die Ausgabefläche."""
    original = d._originalbild(name)
    if original is None:
        return None
    w, h = original.get_size()
    faktor = max(rechteck.width / w, rechteck.height / h) * max(1., zoom)
    cw = max(1, min(w, round(rechteck.width / faktor)))
    ch = max(1, min(h, round(rechteck.height / faktor)))
    x = round((w - cw) * (.5 + verschiebung[0]))
    y = round((h - ch) * (.5 + verschiebung[1]))
    r = pygame.Rect(max(0, min(w-cw, x)), max(0, min(h-ch, y)), cw, ch)
    return pygame.transform.smoothscale(original.subsurface(r), rechteck.size)


def _bluetenschicht(ziel, zeit, staerke=1., tiefe=0):
    """Zwei geschwindigkeitsverschiedene Ebenen erzeugen echte Parallaxe."""
    if staerke <= 0:
        return
    w, h = ziel.get_size()
    ebene = pygame.Surface((w, h), pygame.SRCALPHA)
    bw, bh = w//2, h//2
    for i in range(25 if tiefe == 0 else 31):
        # Niedrige Frequenz, deterministische Bewegung, keine RNG-Seiteneffekte.
        vp = i * 2.399 + zeit * (.8 + i % 4 * .12)
        faktor = 1. if tiefe == 0 else 2.15
        x = round(((i * 197 + 61) + zeit * (40 + 9 * (i % 5)) * faktor
                   + 30 * math.sin(vp * .8)) % (bw + 50)) - 25
        y = round(((i * 107 + 9) + zeit * (22 + 7 * (i % 4)) * faktor) % (bh + 50)) - 25
        r = (2.1 + (i % 4) * .8) * (1. if tiefe == 0 else 1.65)
        cos, sin = math.cos(vp), math.sin(vp)
        pol = []
        # Stilisierte, an der Spitze gekerbte Kirschblütenblätter, keine Sterne.
        for xx, yy in ((0,-1),(.67,-.7),(1,.05),(.58,.8),(.09,.55),(-.26,.9),(-.85,.33),(-.72,-.44)):
            pol.append((round(2*(x + (xx*cos-yy*sin)*r)), round(2*(y + (xx*sin+yy*cos)*r))))
        alpha = round((100 if tiefe == 0 else 162) * _clamp(staerke))
        farbe = (255, (192+i%3*13), (214+i%2*22), alpha)
        pygame.draw.polygon(ebene, farbe, pol)
        pygame.draw.aalines(ebene, (255,222,238,alpha), True, pol)
    ziel.blit(ebene, (0, 0))


def _funken(ziel, zeit, staerke, mitte=(810,360), radius=300):
    if staerke <= 0:
        return
    ebene = pygame.Surface(ziel.get_size(), pygame.SRCALPHA)
    for i in range(42):
        a = i * 2.399 + zeit * .24
        r = (45 + (i % 13) * radius / 13) * (1 + zeit * .08)
        x = round(mitte[0] + r * math.cos(a))
        y = round(mitte[1] + r * math.sin(a) * .72)
        groesse = 2 + i % 3
        al = round(160 * _clamp(staerke) * (.55 + .45 * math.sin(zeit*3+i)**2))
        farbe = (*GOLD, al) if i % 2 else (*WASSER, al)
        pygame.draw.polygon(ebene, farbe, [(x,y-groesse*2),(x+groesse,y),(x,y+groesse*2),(x-groesse,y)])
    ziel.blit(ebene, (0, 0))


def _energie_lotus(ziel, zeit, staerke):
    """Drehende Lichtbögen um die physische Lotusbühne – kein flackernder Vollbildblitz."""
    if staerke <= 0:
        return
    ebene = pygame.Surface(ziel.get_size(), pygame.SRCALPHA)
    cx, cy = 740, 558
    for i in range(3):
        w = round(560 + i * 144 + math.sin(zeit * .9 + i) * 24)
        h = round(64 + i * 54)
        r = pygame.Rect(cx-w//2, cy-h//2+12*i, w, h)
        anfang = (zeit*.64 + i*.79) % math.tau
        farbe = GOLD if i % 2 else BLUETE
        pygame.draw.arc(ebene, (*farbe, round(75*staerke)), r.inflate(8,8), anfang, anfang + 2.7, 9)
        pygame.draw.arc(ebene, (*farbe, round(182*staerke)), r, anfang, anfang + 2.7, 2)
    ziel.blit(ebene, (0, 0))


def _augen(ziel, d, p):
    """Breiter Eye-Cut-in: lebendige Kamera und Lichtreflexe auf echten Irispositionen."""
    ziel.fill((5, 9, 29))
    bild = d._originalbild(AUGEN_BILD)
    r = pygame.Rect(0, 147, BREITE, 426)
    hochaufgeloest = bild is not None and bild.get_width() >= 700
    if hochaufgeloest:
        w,h=bild.get_size()
        zoom=1.09-.09*_ease(p)
        cw=round(w/zoom);ch=round(cw*r.h/r.w)
        crop=pygame.Rect((w-cw)//2,round(h*.54-ch/2),cw,ch).clip(bild.get_rect())
        ziel.blit(pygame.transform.smoothscale(bild.subsurface(crop),r.size),r)
        # Die Irislichter sind im hochaufgelösten Schlüsselbild schon gezeichnet.
        # Darüber gleiten dezente Wasserreflexe in derselben Kameraperspektive.
        ebene=pygame.Surface(ziel.get_size(),pygame.SRCALPHA)
        leuchten=_fade(p,.12,.65)
        for px,py in ((.296,.587),(.706,.58)):
            x=r.x+round((px*w-crop.x)*r.w/crop.w)
            y=r.y+round((py*h-crop.y)*r.h/crop.h)
            for i in range(3,0,-1):
                pygame.draw.circle(ebene,(50,190,255,round((10+i*5)*leuchten)),(x,y),i*19)
            pygame.draw.line(ebene,(166,249,255,round(138*leuchten)),(x-66,y),(x+66,y),2)
        ziel.blit(ebene,(0,0))
    else:
        bild=d._originalbild("figur_0.jpg")
    if not hochaufgeloest and bild is not None and bild.get_width() >= 350 and bild.get_height() >= 260:
        # Porträtkoordinaten der kanonischen Aoi (400 x 400).
        faktor = bild.get_width()/400
        zoom = 1.08 - .08*_ease(p)
        breite = round(326*faktor/zoom)
        hoehe = round(114*faktor/zoom)
        cx, cy = round((205+4*p)*faktor), round(174*faktor)
        crop = pygame.Rect(cx-breite//2,cy-hoehe//2,breite,hoehe).clip(bild.get_rect())
        bild2 = pygame.transform.smoothscale(bild.subsurface(crop), r.size)
        ziel.blit(bild2,r)
        # Irisreflexe folgen demselben Ausschnitt und derselben Kameraskalierung.
        ebene = pygame.Surface(ziel.get_size(), pygame.SRCALPHA)
        leuchten = _fade(p,.12,.65)
        for px,py in ((160,185),(257,164)):
            x=r.x+round((px*faktor-crop.x)*r.w/crop.w)
            y=r.y+round((py*faktor-crop.y)*r.h/crop.h)
            for i in range(3,0,-1):
                pygame.draw.circle(ebene,(50,190,255,round((10+i*7)*leuchten)),(x,y),i*12)
            pygame.draw.circle(ebene,(224,255,255,round(150*leuchten)),(x-3,y-3),5)
            pygame.draw.line(ebene,(166,249,255,round(125*leuchten)),(x-34,y),(x+34,y),2)
        ziel.blit(ebene,(0,0))
    elif not hochaufgeloest:
        bild2 = _kamerabild(d,"aktion_0.jpg",r,1.4)
        if bild2 is not None:ziel.blit(bild2,r)
    # Leuchtende diagonale filmische Ränder anstelle eines harten Weißblitzes.
    for y in (r.top-2,r.bottom+2):
        pygame.draw.line(ziel,(59,177,238),(0,y),(BREITE,y),2)
        pygame.draw.line(ziel,GOLD,(25,y),(255,y),2)
    ungefaehr = _fade(p,0,.1)
    _tint(ziel,(4,9,25),140*(1-ungefaehr))
    ziel.blit(_vignette(BREITE,HOEHE),(0,0))


@lru_cache(maxsize=4)
def _signatur_bild(d,de):
    """Einmal gerasterter bilingualer Titel mit echten japanischen Zeichen."""
    schicht = pygame.Surface((770,HOEHE),pygame.SRCALPHA)
    schicht.blit(_titelschatten(770,HOEHE),(0,0))
    x=62
    y=266
    # Die Schrift bekommt durch den seitlichen dunklen Verlauf zuverlässig Kontrast.
    pygame.draw.line(schicht,GOLD,(x,y-8),(x+79,y-8),2)
    _fit(d,schicht,"AOI",(x,y+8),410,36,WEISS)
    japan = _japanischer_titel()
    if japan is None:
        _fit(d,schicht,"Shio no Ōkan",(x,y+58),420,34,GOLD)
    else:
        schicht.blit(japan,(x,y+52))
    _fit(d,schicht,"Gezeitenkrone" if de else "Tidal Crown",(x,y+117),507,57,WEISS)
    pygame.draw.line(schicht,BLUETE,(x,y+180),(x+418,y+180),2)
    _fit(d,schicht,"Himmlisches Blütenerwachen" if de else "Celestial Blossom Awakening",
         (x,y+198),500,20,GOLD)
    return schicht


def _signatur(ziel,d,de,p):
    """Sanfter Einschub der zwischengespeicherten Signatur, ohne Text-Neurasterung."""
    p=_clamp(p)
    if p<=0:return
    schicht=_signatur_bild(d,de)
    schicht.set_alpha(round(255*p))
    ziel.blit(schicht,(-round((1-_ease(p))*28),0))


def _welle(ziel, p):
    """Zwei geschwungene Wasserkämme mit rosa/goldener Ahnenenergie.

    Dieser letzte Filmteil ist rein inszenatorisch. Echte Trefferfelder und
    die Spiel-VFX erscheinen erst nachdem der Film vollständig beendet wurde.
    """
    p = _clamp(p)
    alfa = _fade(p,0,.15)*(1-_fade(p,.72,1.))
    if alfa <= 0:return
    ebene = pygame.Surface((BREITE//2,HOEHE//2),pygame.SRCALPHA)
    w,h=ebene.get_size()
    front = -190+(w+380)*_ease(p)
    for i in range(5):
        pts=[]
        for j in range(48):
            y=j*h/47
            x=front+(i-2)*24 + math.sin(y*.025+p*5+i*.40)*34 + (y-h*.5)**2/580
            pts.append((round(x),round(y)))
        farbe=(100,231,255) if i in (0,2,4) else (255,174,205) if i==1 else (255,217,129)
        pygame.draw.lines(ebene,(*farbe,round(117*alfa)),False,pts,28)
        pygame.draw.lines(ebene,(238,251,255,round(226*alfa)),False,pts,3)
    ziel.blit(pygame.transform.smoothscale(ebene,ziel.get_size()),(0,0))


def _filmphase(rest,dauer):
    zeit=max(0., min(dauer,dauer-rest))
    if dauer < AOI_KINO_VOLL-.1:
        if zeit < .10:return .2
        if zeit < .62:return 1.15+(zeit-.10)/.52*1.73
        return 2.88+(zeit-.62)/.30*.72
    return zeit


def aoi_kino_deckt_brett(rest,dauer):
    """Die beiden mittleren Bilder sind opak; unnötiges HUD-Raster sparen."""
    return rest>0 and dauer in (AOI_KINO_VOLL,AOI_KINO_KURZ) and .43<=_filmphase(rest,dauer)<2.88


def zeichne_aoi_kino(a, rest, dauer):
    """Zeichnet genau einen Frame des vollen oder verkürzten Films.

    ``a`` darf sowohl die echte Anwendung als auch die Übungsadapter sein.
    Kein time.sleep, keine Frameschleife und keine Mutation des Spielmodells.
    """
    if rest<=0 or dauer<=0:return
    d,ziel=a.darstellung,a.zeichenflaeche
    de=a.sprache.sprache=="de"
    zeit=max(0., min(dauer,dauer-rest))
    # Quick-Version bildet den Titel und Übergang direkt ab; die lange
    # Version beginnt auf dem noch eingefrorenen Brett und zoomt ins Auge.
    phase=_filmphase(rest,dauer)
    # Ausschließlich die räumliche Choreografie; bei beschädigten/fehlenden
    # Medien gibt es einen reduzierten statischen Notbehelf statt Altfilm.
    szene_25d = None
    if phase >= 1.15:
        try:
            from spiel import aoi_25d_szene
        except ImportError:  # Teilinstallation: sicherer Mediennotbehelf.
            aoi_25d_szene = None
        if aoi_25d_szene is not None and aoi_25d_szene.szene_25d_verfuegbar(d):
            szene_25d = aoi_25d_szene
    if phase<.43:
        _tint(ziel,(7,14,44),85+105*_fade(phase,0,.32))
        _bluetenschicht(ziel,zeit,.8,0)
        _funken(ziel,zeit,_fade(phase,0,.27),(640,360),390)
    elif phase<1.15:
        _augen(ziel,d,(phase-.43)/.72)
        _bluetenschicht(ziel,zeit,.7,0)
    elif phase<2.88 and szene_25d is not None:
        szene_25d.zeichne_szene_25d(ziel,d,phase)
        _signatur(ziel,d,de,_fade(phase,1.42,1.70)*(1-_fade(phase,2.38,2.57)))
    elif phase<2.88:
        p=_fade(phase,1.15,2.4)
        r=pygame.Rect(0,0,BREITE,HOEHE)
        bild=_kamerabild(d, LOTUS_BILD, r, 1.13-.13*p, (0.25*(1-p),.1))
        if bild is None:
            bild=_kamerabild(d,"ultimate_0.jpg",r,1.09-.09*p,(.1,-.28))
        if bild is None:
            ziel.fill((12,35,67))
        else:
            ziel.blit(bild,(0,0))
        ziel.blit(_vignette(BREITE,HOEHE),(0,0))
        _bluetenschicht(ziel,zeit,.72,0)
        _energie_lotus(ziel,zeit,.7)
        _funken(ziel,zeit,.9)
        _signatur(ziel,d,de,_fade(phase,1.28,1.64)*(1-_fade(phase,2.52,2.65)))
        _bluetenschicht(ziel,zeit,.83,1)
        if phase>=2.62:
            # Ein einzelnes kontrastreiches Anime-Impact-Frame am Übergang.
            # Keine periodischen Vollbildblitze; Lichtstreifen bleiben am Rand.
            impact=_fade(phase,2.62,2.69)
            _tint(ziel,(5,16,44),98*impact)
            ebene=pygame.Surface(ziel.get_size(),pygame.SRCALPHA)
            for i in range(8):
                x=i*67; y=HOEHE-100+i*9
                pygame.draw.line(ebene,(73,215,255,round(138*impact)),(x,y),(x+380,y-146),6)
            for i in range(5):
                x=BREITE-160+i*56; y=140+i*12
                pygame.draw.line(ebene,(255,214,150,round(186*impact)),(x,y),(x-330,y+121),3)
            ziel.blit(ebene,(0,0))
    elif szene_25d is not None:
        szene_25d.zeichne_welle_25d(ziel,d,phase)
    else:
        p=_clamp((phase-2.88)/.72)
        if p<.58:
            # Bühnenbild löst sich auf; dahinter ist weiterhin das echte
            # Vorher-Brett. Gegen Filmende bleibt es komplett sichtbar.
            bild=_kamerabild(d,LOTUS_BILD,pygame.Rect(0,0,BREITE,HOEHE),1.0+.06*p)
            if bild is None:bild=_kamerabild(d,"ultimate_0.jpg",pygame.Rect(0,0,BREITE,HOEHE))
            if bild is not None:
                bild.set_alpha(round(255*(1-_fade(p,0,.58))))
                ziel.blit(bild,(0,0))
        _welle(ziel,p)
        _bluetenschicht(ziel,zeit,.55*(1-_fade(p,.35,.95)),1)
    # Filmstreifen wächst zu Beginn, verschwindet vor dem Bretttreffer.
    rand = max(0, round(BALKEN * (1-_fade(phase,3.35,3.6))))
    if rand:
        pygame.draw.rect(ziel,(3,6,18),(0,0,BREITE,rand))
        pygame.draw.rect(ziel,(3,6,18),(0,HOEHE-rand,BREITE,rand))
    # Dezenter Zeitfortschritt und sichtbare Skip-Aktion. Kein dekorativer Fake-Button.
    if phase<3.36:
        pygame.draw.line(ziel,(56,68,99),(20,HOEHE-52),(BREITE-20,HOEHE-52),2)
        pygame.draw.line(ziel,GOLD,(20,HOEHE-52),(20+round((BREITE-40)*(zeit/dauer)),HOEHE-52),2)
        pygame.draw.rect(ziel,(22,44,74),KINOSKIP_TASTE,border_radius=8)
        pygame.draw.rect(ziel,(153,183,212),KINOSKIP_TASTE,1,border_radius=8)
        _fit(d,ziel,"Überspringen · Leertaste" if de else "Skip · Space",KINOSKIP_TASTE.center,
             KINOSKIP_TASTE.width-16,16,WEISS,True)
