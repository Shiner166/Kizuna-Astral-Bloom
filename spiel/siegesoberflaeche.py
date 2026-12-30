"""Filmischer Ergebnisbildschirm: echte Abschlussdaten, keine zweite Gutschrift.

Alle zeitabhängigen Elemente sind rein visuell. Auch bei reduzierter Bewegung,
schnellem Weiterklicken oder fehlenden Medien bleibt der Spielstand unverändert.
"""
from dataclasses import dataclass
from functools import lru_cache
import math
import pygame

from spiel.ausbau import RESSOURCEN
from spiel.darstellung import BREITE, HOEHE, GOLD, CYAN, WEISS
from spiel.fortschritt import rang

ERGEBNIS_KARTE = pygame.Rect(558, 636, 191, 55)
ERGEBNIS_WEITER = pygame.Rect(763, 636, 279, 55)
ERGEBNIS_WIEDERHOLEN = pygame.Rect(1056, 636, 197, 55)
STERN_START, STERN_ABSTAND = .24, .45
ERGEBNIS_ANIMATION = 2.45
STERN_MITTEN = ((744, 156), (906, 144), (1068, 156))

# Gleiche Drehrichtung für alle Spielmodi. In den Boss-Slots bleiben die
# bereits bekannten Wächter-Motive enthalten; diese erscheinen nie nach
# einem gewöhnlichen Level. Neue Feierszenen funktionieren in jeder Welt.
SIEG_BILDFOLGE = ("sieg_normal.jpg", "sieg_aurora.jpg", "sieg_wald.jpg",
                  "sieg_jubel.jpg", "sieg_sternennacht.jpg")
BOSS_SIEG_BILDFOLGE = ("sieg_boss.jpg", "sieg_aurora.jpg", "sieg_boss.jpg",
                       "sieg_jubel.jpg", "sieg_sternennacht.jpg")


class SiegesbildRotation:
    """Reihum wählen, ohne Bildwiederholung nach einem Moduswechsel."""
    def __init__(self, start=0):
        self.naechstes = start % len(SIEG_BILDFOLGE)
        self.letztes = None

    def waehle(self, boss, ladbar):
        folge = BOSS_SIEG_BILDFOLGE if boss else SIEG_BILDFOLGE
        ersatz = None
        for i in range(len(folge)):
            index = (self.naechstes + i) % len(folge)
            datei = folge[index]
            if not ladbar(datei):
                continue
            if datei == self.letztes:
                # Nur wiederholen, falls überhaupt kein anderes Bild mehr
                # geladen werden kann (z. B. unvollständiges Medienpaket).
                if ersatz is None:
                    ersatz = (index, datei)
                continue
            ersatz = (index, datei)
            break
        if ersatz is None:
            return None
        index, datei = ersatz
        self.naechstes = (index + 1) % len(folge)
        self.letztes = datei
        return datei


def waehle_siegesbild(a):
    """Am echten Abschluss einmalig wählen, niemals beim Zeichnen.

    Die vorhandenen gespeicherten Tages-Siege und Festival-Prämienmarker
    geben beim Neustart einen Startversatz. Bei normalen Siegen am selben
    Tag läuft die Folge so auch nach einem Neustart weiter; ungespeicherte
    Wiederholungen in Zusatzmodi zählen innerhalb der laufenden Sitzung.
    Kein neuer Spielstand-Schlüssel oder zusätzlicher Speicherzugriff.
    """
    s = a.spiel
    if s is None or not s.gewonnen:
        return None
    rotation = getattr(a, "_siegesbild_rotation", None)
    if rotation is None:
        daten = a.speicherung.daten
        # Der Abschluss wurde bereits gespeichert. Mit -1 beginnt der
        # erste reguläre Sieg mit Bild 0, der zweite mit Bild 1 usw.
        siege = daten.get("tagesmissionen", {}).get("siege", 0)
        feste = len(daten.get("festival_belohnt", ()))
        start = max(0, siege + feste - 1)
        rotation = a._siegesbild_rotation = SiegesbildRotation(start)
    return rotation.waehle(
        bool(s.hueter_max),
        lambda datei: a.darstellung._originalbild(datei) is not None
    )


@dataclass(frozen=True)
class ErgebnisFortschritt:
    """Momentaufnahme der tatsächlich gespeicherten Werte eines Abschlusses."""
    xp_vor: int = 0
    xp_nach: int = 0
    bestwert: int = 0
    neuer_rekord: bool = False
    gespeichert: bool = True
    bilddatei: str | None = None

    @property
    def xp_gewinn(self):
        return max(0, self.xp_nach-self.xp_vor)


def sichtbare_sterne(verdient, zeit, reduziert):
    zeit = max(0., zeit)
    return verdient if reduziert else min(verdient, max(0, 1+int((zeit-STERN_START)/STERN_ABSTAND)) if zeit>=STERN_START else 0)


def naechstes_level(a):
    s = a.spiel
    if (s and s.gewonnen and s.level.modus=="kampagne" and a.level_nummer<20
            and a.speicherung.daten["freigeschaltet"]>a.level_nummer):
        return a._level(a.level_nummer+1)
    if s and s.gewonnen and s.level.modus=="festival":
        from spiel.spielmodi import SAISONEN, FESTIVAL_STUFEN, festival_freigeschaltet, zusatzlevel
        stufe=(s.level.festival_stufe or 1)+1
        if stufe<=FESTIVAL_STUFEN and festival_freigeschaltet(a.speicherung.daten,s.level.saison,stufe):
            return zusatzlevel("festival",saison=SAISONEN.index(s.level.saison),stufe=stufe)
    return None


def wiederholen_angeboten(a):
    return bool(a.spiel and a.spiel.gewonnen and (
        (a.spiel.level.modus=="kampagne" and (naechstes_level(a) is not None or a.level_nummer==20))
        or (a.spiel.level.modus=="festival" and naechstes_level(a) is not None)))


def ergebnis_tasten(a):
    """IDs und Rechtecke; dieselbe Quelle für Zeichnen, Klicks und Tastatur."""
    knoepfe = [(1, ERGEBNIS_KARTE)]
    knoepfe.append((0, ERGEBNIS_WEITER if wiederholen_angeboten(a) else pygame.Rect(763,636,490,55)))
    if wiederholen_angeboten(a):
        knoepfe.append((2, ERGEBNIS_WIEDERHOLEN))
    return knoepfe


def _weich(wert):
    p=max(0.,min(1.,wert))
    return p*p*(3.-2.*p)


def _zahl(a, wert):
    text=f"{max(0,int(wert)):,}"
    return text.replace(",",".") if a.sprache.sprache=="de" else text


def _ecken(r, e=12):
    return [(r.x+e,r.y),(r.right-e-1,r.y),(r.right-1,r.y+e),(r.right-1,r.bottom-e-1),
            (r.right-e-1,r.bottom-1),(r.x+e,r.bottom-1),(r.x,r.bottom-e-1),(r.x,r.y+e)]


@lru_cache(maxsize=40)
def _glas(w,h,rand,aktiv=False):
    """Abgeschrägte gold-/türkisfarbene Glasschaltflächen als Cache."""
    b=pygame.Surface((w,h),pygame.SRCALPHA)
    maske=pygame.Surface((w,h),pygame.SRCALPHA)
    e=min(12,h//4)
    pygame.draw.polygon(maske,(255,255,255,255),_ecken(maske.get_rect(),e))
    anfang=(23,125,155) if aktiv else (10,46,74)
    ende=(7,62,104) if aktiv else (5,20,43)
    for y in range(h):
        p=y/max(1,h-1)
        c=tuple(round(x+(z-x)*p) for x,z in zip(anfang,ende))
        pygame.draw.line(b,(*c,250 if aktiv else 234),(0,y),(w,y))
    b.blit(maske,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
    pygame.draw.polygon(b,(*rand,255),_ecken(b.get_rect(),e),2)
    pygame.draw.polygon(b,(*rand,90),_ecken(b.get_rect().inflate(-8,-8),max(3,e-3)),1)
    pygame.draw.line(b,(*WEISS,150 if aktiv else 65),(e+4,3),(w-e-5,3))
    return b


def _rahmen(b,r,rand=GOLD,aktiv=False):
    pygame.draw.polygon(b,(3,10,26),_ecken(r.move(0,3)))
    b.blit(_glas(r.w,r.h,rand,aktiv),r)


@lru_cache(maxsize=4)
def _schatten(boss=False, verloren=False):
    bild=pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA)
    for x in range(BREITE):
        anteil=_weich((x-420)/260)
        alpha=round((43 if verloren else 9)+155*anteil)
        pygame.draw.line(bild,(11,8,32,alpha) if boss else (3,17,37,alpha),(x,0),(x,HOEHE))
    return bild


@lru_cache(maxsize=32)
def _glanz(radius, farbe):
    flaeche=pygame.Surface((2*radius+2,2*radius+2),pygame.SRCALPHA)
    zentrum=(radius+1,radius+1)
    for r in range(radius,0,-1):
        alpha=int(110*(1-r/radius)**1.65)
        pygame.draw.circle(flaeche,(*farbe,alpha),zentrum,r)
    return flaeche


def _serife(d,groesse):
    # Font-Objekte gehören zur jeweiligen Pygame-Instanz; nach pygame.quit()
    # dürfen sie beim Neustart nicht aus einem globalen Cache stammen.
    cache=getattr(d,"_sieg_schriften",None)
    if cache is None:
        cache=d._sieg_schriften={}
    if groesse not in cache:
        cache[groesse]=pygame.font.SysFont("georgia,dejavuserif,timesnewroman",groesse,bold=True)
    return cache[groesse]


def _goldtitel(d,b,text,mitte,breite,groesse,farbe):
    while groesse>18 and _serife(d,groesse).size(text)[0]>breite: groesse-=1
    font=_serife(d,groesse)
    bild=font.render(text,True,farbe)
    schatten=font.render(text,True,(32,24,43))
    r=bild.get_rect(center=mitte)
    b.blit(schatten,r.move(1,3));b.blit(bild,r)


def _fit(d,b,text,mitte,breite,groesse,farbe=WEISS):
    while groesse>12 and d.schrift(groesse).size(text)[0]>breite:groesse-=1
    d.text(b,text,mitte,groesse,farbe,True)


def _diamant(b,x,y,r,farbe):
    pygame.draw.polygon(b,farbe,[(x,y-r),(x+max(1,r//3),y-1),(x+r,y),
                                 (x+max(1,r//3),y+1),(x,y+r),(x-max(1,r//3),y+1),
                                 (x-r,y),(x-max(1,r//3),y-1)])


def _stern(b,mitte,r,aktiv):
    """Facettierter Fünfzackstern mit dunklem Leerzustand, nicht Font-Glyph."""
    x,y=mitte
    punkte=[(round(x+math.cos(-math.pi/2+i*math.pi/5)*r*(1 if i%2==0 else .44)),
              round(y+math.sin(-math.pi/2+i*math.pi/5)*r*(1 if i%2==0 else .44))) for i in range(10)]
    if not aktiv:
        pygame.draw.polygon(b,(12,33,61),punkte)
        pygame.draw.polygon(b,(97,133,164),punkte,2);return
    b.blit(_glanz(83,(255,184,55)),(x-84,y-84))
    for i in range(10):
        farbe=((255,225,129),(197,104,30),(255,244,187),(234,151,35),(255,211,91))[i%5]
        pygame.draw.polygon(b,farbe,[mitte,punkte[i],punkte[(i+1)%10]])
    pygame.draw.lines(b,(255,244,198),True,punkte,2)
    for i in range(0,10,2):
        pygame.draw.line(b,(255,232,150),mitte,punkte[i],1)
    _diamant(b,x,y,5,(255,250,224))


@lru_cache(maxsize=24)
def _belohnungs_icon(d,art):
    """Gemalte Ressource mit weicher Kante als kleine UI-Sprite."""
    original=d._originalbild("sieg_icon_"+art+".png")
    if original is None:return None
    bild=pygame.transform.smoothscale(original,(74,74)).convert_alpha()
    # Der dunkle Bildrand verschmilzt mit der Glasfläche statt als Quadrat
    # aufzutauchen. Die Mitte und originale Illustration bleiben unverändert.
    maske=pygame.Surface((74,74),pygame.SRCALPHA)
    for r in range(37,0,-1):
        alpha=round(255*min(1.,(37-r)/10))
        pygame.draw.circle(maske,(255,255,255,alpha),(37,37),r)
    bild.blit(maske,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
    return bild


def _symbol(b,art,mitte):
    """Originale facettierte Ressourcenzeichen – unabhängig von Emojischriften."""
    x,y=mitte
    farbe={"muenzen":GOLD,"holz":(226,162,100),"kristall":CYAN,"essenz":(198,140,255)}[art]
    b.blit(_glanz(40,farbe),(x-41,y-41))
    if art=="muenzen":
        pygame.draw.ellipse(b,(153,77,16),(x-25,y-22,53,49))
        pygame.draw.ellipse(b,(255,182,45),(x-26,y-25,51,48))
        pygame.draw.ellipse(b,(255,235,153),(x-26,y-25,51,48),3)
        pygame.draw.ellipse(b,(190,109,24),(x-19,y-18,37,34),2)
        for i in range(5):
            w=i*math.tau/5
            px,py=round(x+math.cos(w)*8),round(y-1+math.sin(w)*8)
            pygame.draw.ellipse(b,(255,239,155),(px-5,py-5,10,10),2)
        pygame.draw.circle(b,(255,249,199),(x,y-1),3)
    elif art=="holz":
        for dx,dy in ((-4,-11),(5,5),(-12,10)):
            punkte=[(x+dx-20,y+dy+4),(x+dx+10,y+dy-17),(x+dx+23,y+dy-7),(x+dx-8,y+dy+13)]
            pygame.draw.polygon(b,(133,72,49),punkte)
            pygame.draw.lines(b,(227,159,99),False,punkte[:3],3)
            pygame.draw.ellipse(b,(213,148,91),(x+dx-23,y+dy-2,21,17))
            pygame.draw.ellipse(b,(109,66,45),(x+dx-20,y+dy+1,15,12),2)
            pygame.draw.ellipse(b,(251,199,139),(x+dx-17,y+dy+4,8,6),1)
    elif art=="kristall":
        for dx,dy,r in ((-15,11,15),(16,8,17),(0,-5,28)):
            px,py=x+dx,y+dy
            p=[(px,py-r),(px+int(r*.53),py-4),(px+int(r*.35),py+r*.62),
               (px,py+r),(px-int(r*.37),py+r*.58),(px-int(r*.47),py-4)]
            pygame.draw.polygon(b,(34,147,227),p)
            pygame.draw.polygon(b,(132,239,255),[p[0],p[5],p[4],(px,py)])
            pygame.draw.polygon(b,(38,79,177),[p[1],p[2],p[3],(px,py)])
            pygame.draw.lines(b,(207,251,255),True,p,1)
    else:
        for i in range(3):
            r=27-i*6
            pygame.draw.arc(b,((116,96,238),(187,135,255),(140,229,255))[i],
                            (x-r,y-r,2*r,2*r),.7+i*.7,6.0+i*.35,3)
        pygame.draw.polygon(b,(179,109,255),[(x,y-23),(x+13,y-1),(x+6,y+19),(x-9,y+15),(x-14,y-2)])
        pygame.draw.polygon(b,(232,210,255),[(x,y-23),(x+4,y-1),(x,y+12),(x-12,y-2)])
        _diamant(b,x,y,9,(237,246,255))


def _kulisse(a,boss,gewonnen):
    d,b=a.darstellung,a.zeichenflaeche
    s=a.spiel
    # Das Motiv gehört zur unveränderlichen Abschluss-Momentaufnahme.
    # Nur ältere oder unvollständige Medienpakete brauchen den Rückfall.
    datei = a.ergebnis_fortschritt.bilddatei or (
        "sieg_boss.jpg" if boss else "sieg_normal.jpg")
    if not gewonnen or not (d.ausschnitt(b,datei,pygame.Rect(0,0,BREITE,HOEHE)) or
                             d.ausschnitt(b,"sieg_normal.jpg",pygame.Rect(0,0,BREITE,HOEHE))):
        d.hintergrund(b,a.zeit,a.reduziert,s.level.hintergrund)
        # Fehlt ein neues Motiv, bleiben vorhandene Standardillustrationen nutzbar.
        if gewonnen:
            d.ausschnitt(b,"aktion_2.jpg",pygame.Rect(16,123,523,541))
        else:
            d.ausschnitt(b,"aktion_4.jpg",pygame.Rect(16,123,523,541))
    b.blit(_schatten(boss,not gewonnen),(0,0))
    pygame.draw.lines(b,(193,157,83),True,_ecken(pygame.Rect(8,8,1264,704),24),2)
    pygame.draw.lines(b,(84,166,187),True,_ecken(pygame.Rect(15,15,1250,690),18),1)
    for x,y in ((28,28),(1252,28),(28,692),(1252,692)):
        _diamant(b,x,y,9,GOLD)
    _rahmen(b,pygame.Rect(33,22,279,38),(156,133,84))
    _fit(d,b,"KIZUNA: Astral Bloom",(172,41),261,20,GOLD)
    if gewonnen and not a.reduziert:
        # Bewegung bleibt außerhalb der Ergebniswerte und Schaltflächen.
        clip=b.get_clip();b.set_clip(pygame.Rect(16,64,530,616))
        for i in range(36 if boss else 26):
            x=round(20+(i*137+a.zeit*(11+i%5))%520)
            y=round(72+(i*81-a.zeit*(17+i%8))%606)
            r=2+i%4
            _diamant(b,x,y,r,(GOLD,CYAN,(255,167,212))[i%3])
        b.set_clip(clip)


def zeichne_ergebnis(a):
    s=a.spiel
    if s is None:return
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    gewonnen=s.gewonnen
    boss=bool(s.hueter_max and gewonnen)
    kampagne=s.level.modus=="kampagne"
    zeit=ERGEBNIS_ANIMATION+1 if a.reduziert else a.ergebnis_zeit
    stand=a.ergebnis_fortschritt
    _kulisse(a,boss,gewonnen)
    if s.level.modus=="endlos":titel=t("modus.lauf_beendet")
    elif boss:titel=t("ergebnis.boss_sieg")
    elif gewonnen:titel=t("ergebnis.sieg")
    else:titel=t("ergebnis.niederlage")
    _goldtitel(d,b,titel.upper(),(906,61),680,55,GOLD if gewonnen else (207,224,242))
    for x in (570,1241):
        _diamant(b,x,65,10,GOLD)
    for i,(mitte,schwelle) in enumerate(zip(STERN_MITTEN,s.level.sterne)):
        aktiv=i<a.sterne_gezeigt if not a.reduziert else gewonnen and s.punkte>=schwelle
        seit=zeit-STERN_START-i*STERN_ABSTAND
        puls=0 if a.reduziert or not aktiv else round(13*max(0.,1-seit/.26))
        radius=(43 if i!=1 else 48)+puls
        _stern(b,mitte,radius,aktiv)
        if aktiv and not a.reduziert and 0<=seit<.55:
            for j in range(11):
                w=j*math.tau/11;abstand=radius+seit*72
                _diamant(b,round(mitte[0]+math.cos(w)*abstand),round(mitte[1]+math.sin(w)*abstand),
                          max(1,round(5*(1-seit/.55))),GOLD)
        _fit(d,b,_zahl(a,schwelle),(mitte[0],204),144,17,GOLD if aktiv else (171,195,220))
    if kampagne:
        beschriftung=t("ergebnis.level_fertig" if gewonnen else "spiel.level",nummer=a.level_nummer)
    elif s.level.modus=="festival":
        beschriftung=t("ergebnis.festival_etappe",stufe=s.level.festival_stufe or 1,name=t(s.level.kapitel))
    else: beschriftung=t(s.level.kapitel)
    _fit(d,b,beschriftung,(906,231),645,22,WEISS)
    if boss:
        _rahmen(b,pygame.Rect(34,615,490,63),GOLD)
        _fit(d,b,t(f"hueter.{(s.level.nummer+3)//4}"),(279,636),457,22,GOLD)
        _fit(d,b,t("boss.besiegt"),(279,660),450,16,WEISS)

    r=pygame.Rect(558,251,695,78)
    _rahmen(b,r,CYAN)
    _fit(d,b,t("spiel.punkte").upper(),(r.x+100,r.centery),176,22,GOLD)
    pygame.draw.line(b,GOLD,(r.x+194,r.y+14),(r.x+194,r.bottom-14),1)
    punkte=round(s.punkte*_weich((zeit-.10)/1.30))
    _goldtitel(d,b,_zahl(a,punkte),(r.x+345,r.centery),286,45,GOLD)
    if stand.neuer_rekord:
        if zeit>=.9:
            badge=pygame.Rect(r.right-187,r.y+17,174,44)
            _rahmen(b,badge,GOLD,True)
            _fit(d,b,t("ergebnis.rekord"),badge.center,158,17,GOLD)
            if not a.reduziert and (zeit%1.8)<.6:
                _diamant(b,badge.right-9,badge.y+4,4+round(4*math.sin(zeit*math.pi/0.6)**2),GOLD)
    else:
        _fit(d,b,t("ergebnis.bestwert"),(r.right-96,r.y+24),165,15,(173,216,234))
        _fit(d,b,_zahl(a,stand.bestwert),(r.right-96,r.y+51),165,23,WEISS)

    # Nur Kampagnen erhalten Stadtressourcen. Kein fiktives Einkommen in Extras.
    if kampagne and gewonnen:
        werte=[("muenzen",a.abschluss_belohnung)]+[(k,a.ressourcen_belohnung.get(k,0)) for k in RESSOURCEN]
    elif gewonnen and s.level.modus=="festival":
        werte=[("muenzen",a.abschluss_belohnung)]
    else:
        werte=[]
    if werte:
        abstand=10;breite=(695-abstand*(len(werte)-1))//len(werte)
        for i,(art,wert) in enumerate(werte):
            r=pygame.Rect(558+i*(breite+abstand),339,breite,112)
            _rahmen(b,r,GOLD if art=="muenzen" else (104,187,209))
            p=_weich((zeit-.65-i*.10)/.75)
            y=r.y+36+round(8*(1-p))
            icon=_belohnungs_icon(d,art)
            if icon is None:
                _symbol(b,art,(r.centerx,y))
            else:
                b.blit(icon,(r.centerx-37,y-37))
            if not a.reduziert and 0<p<1:
                for j in range(7):
                    winkel=j*math.tau/7
                    abstand=24+22*p
                    _diamant(b,round(r.centerx+math.cos(winkel)*abstand),round(y+math.sin(winkel)*abstand*.62),
                               max(1,round(4*(1-p))),GOLD if art=="muenzen" else CYAN)
            label=t("ergebnis.muenzen") if art=="muenzen" else t("stadt.res."+art)
            _fit(d,b,label,(r.centerx,r.y+72),r.w-12,16,WEISS)
            _fit(d,b,"+"+_zahl(a,round(wert*p)),(r.centerx,r.y+94),r.w-10,23,GOLD)
    else:
        r=pygame.Rect(558,339,695,112);_rahmen(b,r,CYAN)
        _fit(d,b,t("ergebnis.keine_praemie" if kampagne or s.level.modus=="festival" else "ergebnis.zusatzmodus"),
             r.center,r.w-28,22,WEISS)

    # XP wird aus den alten und neuen Bestwerten berechnet, nicht frei erfunden.
    xp=stand.xp_vor+round(stand.xp_gewinn*_weich((zeit-1.10)/1.25))
    stufe,fort,maximal=rang(xp)
    _fit(d,b,t("ergebnis.rang",stufe=stufe),(712,471),303,20,WEISS)
    _fit(d,b,"+"+_zahl(a,xp-stand.xp_vor)+(" EP" if a.sprache.sprache=="de" else " XP"),(1160,471),170,22,CYAN)
    balken=pygame.Rect(570,491,671,17)
    pygame.draw.rect(b,(12,37,66),balken,border_radius=8)
    d.fortschrittsbalken(b,balken,fort/maximal,CYAN)
    pygame.draw.rect(b,(176,222,239),balken,1,border_radius=8)
    if fort and not a.reduziert:
        x=balken.x+round(balken.w*fort/maximal)
        _diamant(b,x,balken.centery,8,WEISS)
    _fit(d,b,f"{_zahl(a,fort)} / {maximal}",(balken.centerx,520),190,14,(182,216,235))

    r=pygame.Rect(558,539,695,82);_rahmen(b,r,CYAN)
    folge=naechstes_level(a)
    if s.level.modus=="festival" and gewonnen and stand.gespeichert:
        from spiel.festivaloberflaeche import FEST_GESCHICHTEN
        from spiel.spielmodi import SAISONEN, festival_kostueme, festival_fortschritt
        saison=s.level.saison
        stufe=s.level.festival_stufe or 1
        lang=int(a.sprache.sprache!="de")
        nachklang=FEST_GESCHICHTEN[SAISONEN.index(saison)][stufe-1][2][lang]
        if stufe==3 and festival_fortschritt(a.speicherung.daten,saison)==3:
            kostueme=festival_kostueme(saison)
            if a.abschluss_belohnung<=0:
                titel=t("ergebnis.festival_fertig")
            elif len(kostueme)==1:
                titel=t("ergebnis.festival_kostuem",name=kostueme[0][1][lang])
            else:
                namen=" & ".join(n[lang] for _,n in kostueme)
                titel=("Zwei Kostüme freigeschaltet: " if lang==0 else "Two outfits unlocked: ")+namen
            _fit(d,b,titel,(r.centerx,r.y+19),r.w-22,19,GOLD)
            d.text_umgebrochen(b,nachklang,(r.x+12,r.y+36),r.w-24,14,WEISS)
        else:
            _fit(d,b,t("ergebnis.festival_weiter") if folge else t("ergebnis.festival_fertig"),(r.centerx,r.y+19),r.w-22,18,GOLD)
            d.text_umgebrochen(b,nachklang,(r.x+12,r.y+36),r.w-24,15,WEISS)
    elif folge is not None:
        bild=pygame.Rect(r.x+6,r.y+6,186,r.h-12)
        name=t(f"hueter.{folge.nummer//4}") if folge.nummer%4==0 else t(folge.kapitel)
        datei=f"boss_{folge.nummer//4-1}.jpg" if folge.nummer%4==0 else folge.hintergrund+".jpg"
        d.ausschnitt(b,datei,bild)
        pygame.draw.rect(b,(124,207,230),bild,1)
        _fit(d,b,t("ergebnis.naechstes",nummer=folge.nummer),(r.x+440,r.y+22),478,17,GOLD)
        _fit(d,b,name,(r.x+440,r.y+53),478,25,WEISS)
    else:
        key="spiel.kampagnenende" if kampagne and gewonnen and a.level_nummer==20 else (
            "ergebnis.speicherfehler" if not stand.gespeichert else "ergebnis.neuer_versuch")
        _fit(d,b,t(key),r.center,r.w-28,22,GOLD if gewonnen else WEISS)
    # Auch ein Speicherfehler wird nicht durch Erfolgsgrafik verschleiert.
    if not stand.gespeichert:
        _fit(d,b,t("ergebnis.speicherfehler"),(906,534),680,15,(255,163,165))

    labels={0: ("ergebnis.festival_weiter" if folge.modus=="festival" else "spiel.naechstes") if folge else "ergebnis.hauptmenue" if kampagne and gewonnen and a.level_nummer==20 else "spiel.nochmal",
            1: "ergebnis.weltkarte" if kampagne else "menue.zurueck",2:"ergebnis.wiederholen"}
    for index,r in ergebnis_tasten(a):
        aktiv=index==0 or a._hover(r) or a.ergebnis_fokus==index
        _rahmen(b,r,GOLD if index==0 else CYAN,aktiv)
        if a.ergebnis_fokus==index:
            pygame.draw.polygon(b,GOLD,_ecken(r.inflate(-8,-8),8),1)
        _fit(d,b,t(labels[index]).upper(),r.center,r.w-20,20 if index==0 else 17,WEISS)
