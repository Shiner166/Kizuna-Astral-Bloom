"""Filmische, interaktive Wächterarena – reine Darstellung der Spielregeln.

Das Brett bleibt vollständig spielbar. Die Gegnerillustration wird weich in
die Landschaft eingebettet; sämtliche Lebenspunkte, Ziele, Inventarwerte und
Angriffswarnungen stammen aus dem Modell. Kein blockierender Animationsloop.
"""
from functools import lru_cache
import math

import pygame

from spiel.darstellung import BREITE, HOEHE, GOLD, WEISS, CYAN, FARBEN_FIGUREN
from spiel.heldenoberflaeche import _rahmen, _ecken

KAMPFFARBEN = ((255, 116, 169), (127, 235, 145), (70, 223, 255),
               (255, 211, 124), (205, 142, 255))
GEFAHR = (255, 104, 121)
GOLDLICHT = (255, 233, 177)
NEBEL = (179, 213, 233)

# Die Klickflächen stimmen mit Anwendung überein. Das Modell kennt keine
# Pixelkoordinaten, die Darstellung verändert keine Trefferlogik.
BOSS_BRETT = pygame.Rect(43, 120, 512, 512)
BOSS_PAUSE = pygame.Rect(1112, 28, 122, 48)
BOSS_POWERUP_TASTEN = tuple(pygame.Rect(802+j*103, 550, 99, 62) for j in range(4))
BOSS_INFO = pygame.Rect(581, 118, 236, 423)
BOSS_ZIELE = pygame.Rect(581, 550, 207, 150)
BOSS_AUFTRITT_DAUER = .9
BOSS_SIEG_DAUER = 1.0

# Das Originalmotiv liegt direkt in der Arena, nicht in einem Bilderrahmen.
# Großzügige Überdeckung unter dem HUD ermöglicht nahtlose Lichtkanten.
_BOSSMOTIV = pygame.Rect(682, 75, 640, 640)
_BRETT_RAHMEN = pygame.Rect(27, 109, 542, 531)


def _text(d, b, inhalt, pos, groesse, farbe=WEISS, breite=999, mitte=False):
    """Lesbare Schrift mit Größenanpassung an die zweisprachigen Bezeichnungen."""
    while groesse > 11 and d.schrift(groesse).size(inhalt)[0] > breite:
        groesse -= 1
    return d.text(b, inhalt, pos, groesse, farbe, mitte)


def _mischfarbe(a, b, p):
    return tuple(round(x+(y-x)*max(0., min(1., p))) for x, y in zip(a, b))


def _sanft(p):
    p = max(0., min(1., p))
    return p*p*(3-2*p)


def _diamant(b, x, y, radius, farbe, kontur=False):
    punkte = [(x, y-radius), (x+radius, y), (x, y+radius), (x-radius, y)]
    pygame.draw.polygon(b, farbe, punkte, 1 if kontur else 0)


@lru_cache(maxsize=2)
def _abdunklung(breite, hoehe):
    """Ausreichend Kontrast für die Spieloberfläche bei sichtbarer Landschaft."""
    schicht = pygame.Surface((breite, hoehe), pygame.SRCALPHA)
    for y in range(hoehe):
        p = y / max(1, hoehe-1)
        alpha = round(100+65*abs(2*p-1))
        pygame.draw.line(schicht, (5, 11, 32, alpha), (0,y), (breite,y))
    return schicht


@lru_cache(maxsize=5)
def _phasenlicht(breite, hoehe, farbe):
    """Statischer, weltabhängiger Farbwechsel der Umgebung nach der Wandlung."""
    licht=pygame.Surface((breite,hoehe),pygame.SRCALPHA)
    for x in range(breite):
        alpha=round(14+29*(x/max(1,breite-1))**1.5)
        pygame.draw.line(licht,(*farbe,alpha),(x,0),(x,hoehe-1))
    return licht


@lru_cache(maxsize=10)
def _weicher_rand(breite, hoehe):
    """Alpha-Rand für Originalkunst, nur temporäre Pygame-Fläche.

    Keine Änderungen an den Originalmedien. Die größere linke Überblendung
    bindet den Wächter in den Himmel ein; rechts wird am Fensterrand beschnitten.
    """
    maske = pygame.Surface((breite, hoehe), pygame.SRCALPHA)
    for x in range(breite):
        alpha = round(255*_sanft(x/146))
        pygame.draw.line(maske, (255,255,255,alpha), (x,0), (x,hoehe-1))
    hoch = pygame.Surface((breite, hoehe), pygame.SRCALPHA)
    for y in range(hoehe):
        alpha = round(255*min(_sanft(y/60), _sanft((hoehe-1-y)/70)))
        pygame.draw.line(hoch, (255,255,255,alpha), (0,y), (breite-1,y))
    maske.blit(hoch, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
    return maske


@lru_cache(maxsize=14)
def _waechtermotiv(d, datei, index, breite, hoehe):
    """Gecachte Bildfläche, niemals gecachte Font-/Display-Handles."""
    bild = d._ausschnitt(datei, breite, hoehe)
    if bild is None:
        bild = d._ausschnitt(f"hueter_{index}.jpg", breite, hoehe)
    if bild is None:
        return None
    bild = bild.copy()
    bild.blit(_weicher_rand(breite, hoehe), (0,0), special_flags=pygame.BLEND_RGBA_MULT)
    return bild


def _balken(b, rect, anteil, farbe, segmente=0):
    """Schmuckvolle, aber exakt proportionale LP-Leiste mit optionaler Teilung."""
    pygame.draw.rect(b, (3,12,32), rect, border_radius=5)
    pygame.draw.rect(b, farbe, rect, 1, border_radius=5)
    innen = rect.inflate(-4,-4)
    anzahl = round(innen.w * max(0., min(1., anteil)))
    if anzahl:
        gefuellt = pygame.Rect(innen.x, innen.y, anzahl, innen.h)
        pygame.draw.rect(b, _mischfarbe(farbe, (20, 38, 67), .24), gefuellt, border_radius=3)
        pygame.draw.rect(b, farbe, (gefuellt.x, gefuellt.y, gefuellt.w, max(1, gefuellt.h-2)), border_radius=3)
        pygame.draw.line(b, _mischfarbe(farbe, WEISS, .7), (gefuellt.x+1, gefuellt.y+1),
                         (max(gefuellt.x+1, gefuellt.right-2), gefuellt.y+1))
    for j in range(1, segmente):
        x = innen.x+round(innen.w*j/segmente)
        pygame.draw.line(b, (23,25,48), (x,innen.y),(x,innen.bottom-1), 2)


def _anzeige_lp(a):
    """Liest das bestehende Animationsprotokoll, ohne Modellzustand zu ändern.

    Der Motor berechnet einen Zug vorab. Noch nicht abgespielte Treffer werden
    deshalb addiert; erst die freigegebene Trefferwelle zieht LP sichtbar ab.
    """
    s = a.spiel
    schritte = a.animationsschritte
    team_lp = s.bindung_lp + sum(x.boss_schaden for x in schritte)
    boss_lp = s.hueter_lp + sum(x.hueter_schaden for x in schritte)
    if (schritte and getattr(a, "_animationschritt_gestartet", True)
            and not a.cutin_zeit and not a.wandel_zeit):
        schritt = schritte[0]
        p = min(1., max(0., a.animationszeit / max(.001, schritt.dauer)))
        if schritt.art == "bossangriff":
            team_lp -= round(schritt.boss_schaden*p)
        if schritt.art == "treffer":
            boss_lp -= round(schritt.hueter_schaden*p)
    return max(0,min(s.bindung_max,team_lp)), max(0,min(s.hueter_max,boss_lp))


def _anzeige_phase(a, boss_lp):
    """Verhindert, dass die Verwandlung schon während einer Cut-in erscheint."""
    s = a.spiel
    if boss_lp*2 > s.hueter_max:
        return 1
    if any(x.boss_wandel for x in a.animationsschritte) or getattr(a, "_wandel_ausstehend", False):
        return 1
    if boss_lp == 0:
        # Anwendung merkt sich die tatsächlich abgespielte zweite Phase.
        # Die transformierte Silhouette bleibt dadurch auch nach dem letzten
        # Treffer-Popup bestehen, ohne dass der Renderer Zustand schreibt.
        if getattr(a, "boss_letzte_phase", 1) == 2:
            return 2
        schritt = a.popup_schritt
        return 2 if schritt and 0 < schritt.hueter_schaden*2 <= s.hueter_max else 1
    return 2


def _arenaenergie(a, i, farbe, phase, aktiv=True):
    """Fünf Welten, fünf charakteristische Energiefelder außerhalb des Bretts."""
    if a.reduziert or not aktiv:
        return
    b = a.zeichenflaeche
    t = a.zeit
    # Lokale Fläche: Keine Aura oder Attacke kann ein Spielplättchen übermalen.
    flaeche = pygame.Surface((698, 442), pygame.SRCALPHA)
    mx, my = 469, 236
    mehr = 1.35 if phase == 2 else 1.
    for j in range(3):
        w = (t*.35 + j*.65) % 1.
        rad = round(126 + w*180)
        alpha = round((1-w)*(100 if phase==2 else 65))
        if i in (0, 4):
            pygame.draw.ellipse(flaeche, (*farbe, alpha),
                                (mx-rad, my-rad//2, 2*rad, rad), 2+j%2)
        elif i == 2:
            pygame.draw.ellipse(flaeche, (*farbe, alpha),
                                (mx-rad, my-rad//3, 2*rad, 2*rad//3), 2)
    for j in range(round(22*mehr)):
        x = int((j*91+18*t) % 698)
        y = int((j*71 - t*(14+j%5*7)) % 442)
        alpha = 40+int(65*(1+math.sin(j+t*1.6))*.5)
        r = 2+j%4
        if i == 0:
            pygame.draw.polygon(flaeche, (*farbe,alpha),
                                [(x-r,y),(x,y-r*2),(x+r+2,y-2),(x,y+r)])
        elif i == 1:
            pygame.draw.line(flaeche,(*farbe,alpha),(x,y),(x-r*2,y+9),2)
            pygame.draw.circle(flaeche, (*farbe,alpha), (x,y), r, 1)
        elif i == 2:
            pygame.draw.circle(flaeche, (*farbe,alpha), (x,y), r+1, 1)
            pygame.draw.circle(flaeche, (*WEISS,alpha//2), (x-r//2,y-r//2), 1)
        else:
            _diamant(flaeche, x,y,r+1,(*farbe,alpha))
    # Goldene Himmelsblitze bzw. grüne Adern rahmen das Motiv statt das Brett.
    if i in (1,3):
        for j in range(2):
            p = [(613+j*61, -8)]
            for k in range(1,7):
                p.append((613+j*61+round(math.sin(k*1.9+t*.52)*33), k*62))
            pygame.draw.lines(flaeche, (*farbe,42), False, p, 2)
    b.blit(flaeche, (582,107))


def _waechter_zeichnen(a, i, c, phase, boss_lp):
    b = a.zeichenflaeche
    s = a.spiel
    d = a.darstellung
    bild = _waechtermotiv(d, f"boss_wandel_{i}.jpg" if phase==2 else f"boss_{i}.jpg",
                          i, _BOSSMOTIV.w, _BOSSMOTIV.h)
    verschiebung = 0 if a.reduziert else round(math.sin(a.zeit*1.5)*3)
    hoehenversatz = 0
    eintritt = getattr(a, "boss_auftritt_zeit", 0.)
    sieg = getattr(a, "boss_sieg_zeit", 0.)
    reaktion = (a.popup_schritt and a.popup_zeit>0 and
                a.popup_schritt.hueter_schaden and not a.cutin_zeit and not a.wandel_zeit)
    zauber = a.boss_info_zeit>0 and not a.cutin_zeit and not a.wandel_zeit
    if not a.reduziert:
        if zauber:
            verschiebung -= round(18*math.sin(math.pi*max(0.,min(1.,a.boss_info_zeit/1.2))))
        if reaktion:
            verschiebung += round(math.sin(a.zeit*31)*4*a.popup_zeit)
        if eintritt>0:
            p = _sanft(1-eintritt/BOSS_AUFTRITT_DAUER)
            verschiebung += round(60*(1-p))
            hoehenversatz = round(12*(1-p))
    if bild is not None:
        # Die geladene Fläche bleibt unverändert, auch bei Übergangstransparenz.
        deckkraft = 255
        if eintritt>0 and not a.reduziert:
            deckkraft = round(80+175*_sanft(1-eintritt/BOSS_AUFTRITT_DAUER))
        if boss_lp<=0:
            deckkraft = 160
            if sieg>0 and not a.reduziert:
                deckkraft = round(160+95*_sanft(sieg/BOSS_SIEG_DAUER))
        if deckkraft<255:
            bild = bild.copy()
            bild.set_alpha(deckkraft)
        b.blit(bild, _BOSSMOTIV.move(verschiebung, hoehenversatz))
    elif boss_lp:
        # Für eine fehlende Datei bleibt ein farbiges, eindeutiges Wächter-Siegel.
        mitte = (1052,325)
        pygame.draw.circle(b, c, mitte, 120, 5)
        d.stern(b, mitte, 50, True, True)

    _arenaenergie(a, i, c, phase, boss_lp>0)
    if s.hueter_schild and boss_lp>0:
        schild = pygame.Surface((474,409), pygame.SRCALPHA)
        mitte = (268,203)
        w = 0 if a.reduziert else a.zeit*.3
        punkte = [(round(mitte[0]+math.cos(w+j*math.tau/6)*166),
                   round(mitte[1]+math.sin(w+j*math.tau/6)*166)) for j in range(6)]
        pygame.draw.polygon(schild, (*c,13), punkte)
        pygame.draw.polygon(schild, (*c,105), punkte, 3)
        pygame.draw.circle(schild, (*c,90), mitte, 170, 2)
        b.blit(schild,(806,119))

    # Trefferzahl, Einzug und Sieg erscheinen später oberhalb der HUD-Flächen.
    return bool(reaktion)


def _kopf(a, i, c, phase, team_lp, boss_lp):
    d,b,t = a.darstellung,a.zeichenflaeche,a.uebersetzung
    s=a.spiel
    r = pygame.Rect(27,22,541,85)
    _rahmen(b,r,GOLD)
    _text(d,b,t("boss.welle",nummer=s.level.nummer),(44,31),18,GOLDLICHT,292)
    _text(d,b,t("spiel.zuege",zuege=s.zuege),(449,42),18,GOLD,210,True)
    _text(d,b,t("boss.bindung"),(44,59),14,NEBEL)
    _balken(b,pygame.Rect(44,81,420,15), team_lp/max(1,s.bindung_max),
            CYAN if team_lp>30 else GEFAHR)
    _text(d,b,f"{team_lp}/{s.bindung_max}",(512,88),16,WEISS,83,True)

    r = pygame.Rect(582,22,655,85)
    _rahmen(b,r,c)
    _text(d,b,t(f"hueter.{i+1}"),(598,30),27,GOLDLICHT,496)
    _text(d,b,t("boss.lp"),(600,63),12,NEBEL,190)
    _rahmen(b,BOSS_PAUSE,CYAN if a._hover(BOSS_PAUSE) else GOLD,a._hover(BOSS_PAUSE))
    pygame.draw.rect(b,GOLDLICHT,(1126,43,4,16),border_radius=1)
    pygame.draw.rect(b,GOLDLICHT,(1133,43,4,16),border_radius=1)
    _text(d,b,t("spiel.pause"),(1184,52),16,WEISS,88,True)
    _balken(b,pygame.Rect(600,82,501,17),boss_lp/max(1,s.hueter_max),
            c if phase==1 else GEFAHR,segmente=12)
    _text(d,b,f"{boss_lp}/{s.hueter_max}",(1167,90),17,WEISS,112,True)


def _brett(a):
    b = a.zeichenflaeche
    _rahmen(b,_BRETT_RAHMEN,GOLD)
    a._zeichne_brett()
    # Dünne Konturen außerhalb der 64 Zellen; Treffer liegen weiter im Brett.
    pygame.draw.lines(b,GOLDLICHT,True,_ecken(_BRETT_RAHMEN.inflate(-2,-2),12),2)
    for x in (_BRETT_RAHMEN.x+20,_BRETT_RAHMEN.right-20):
        _diamant(b,x,_BRETT_RAHMEN.y+6,3,CYAN)
        _diamant(b,x,_BRETT_RAHMEN.bottom-7,3,CYAN)


def _warnung(a,i,c,phase,boss_lp):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    s=a.spiel
    r=BOSS_INFO
    if boss_lp<=0:
        # Nach dem Kampf ist die Angriffsprognose nicht mehr nötig. Die Karte
        # wird kürzer, damit die Arena und der Sieg stärker präsent bleiben.
        r=pygame.Rect(r.x,r.y,r.w,150)
        _rahmen(b,r,GOLD)
        _text(d,b,t("boss.besiegt"),(r.centerx,151),19,GOLD,210,True)
        schluessel="spiel.ziel_erreicht" if s.ziel_erreicht else "boss.restziele"
        d.text_umgebrochen(b,t(schluessel),(r.x+15,182),r.w-30,17,WEISS)
        return
    _rahmen(b,r,c)
    gefahr=s.hueter_angriff_zaehler<=1
    _text(d,b,t("boss.phase",phase=phase),(r.centerx,140),17,GEFAHR if phase==2 else GOLDLICHT,212,True)
    if phase==2:
        _text(d,b,t("boss.wut"),(r.centerx,162),12,GEFAHR,210,True)
    else:
        pygame.draw.line(b,c,(r.x+16,164),(r.right-16,164),1)
    _text(d,b,t("boss.angriff."+str(i)),(r.centerx,191),23,c,211,True)
    warnt=pygame.Rect(r.x+12,211,r.w-24,67)
    rand=GEFAHR if gefahr else c
    _rahmen(b,warnt,rand,gefahr)
    _text(d,b,t("boss.naechster_ein" if gefahr else "boss.naechster",
                 zahl=s.hueter_angriff_zaehler),(warnt.centerx,229),14,WEISS,warnt.w-14,True)
    _text(d,b,t("boss.drohschaden",lp=s.hueter_angriffsschaden+(phase-s.hueter_phase)*6),
          (warnt.centerx,258),18,GEFAHR if gefahr else c,warnt.w-13,True)
    if gefahr and not a.reduziert:
        pulse=.5+.5*math.sin(a.zeit*3.1)
        pygame.draw.lines(b,_mischfarbe(GEFAHR,WEISS,pulse*.6),True,
                          _ecken(warnt.inflate(4,4),11),1+round(pulse))
    _text(d,b,t("boss.abwehr"),(r.x+15,290),16,GOLD,r.w-30)
    portr=pygame.Rect(r.x+16,318,49,49)
    d.portraet(b,portr,s.hueter_typ,reduziert=True)
    pygame.draw.rect(b,FARBEN_FIGUREN[s.hueter_typ],portr,2,border_radius=5)
    _text(d,b,t("figur."+str(s.hueter_typ)),(r.x+75,319),20,FARBEN_FIGUREN[s.hueter_typ],r.w-88)
    _text(d,b,t("boss.schwaeche"),(r.x+75,344),12,NEBEL,r.w-88)

    # Die vollständige Verteidigungsregel bleibt in beiden Sprachen erhalten.
    d.text_umgebrochen(b,t("boss.abwehr_hilfe"),(r.x+15,378),r.w-30,13,WEISS)
    pygame.draw.line(b,(65,108,144),(r.x+15,452),(r.right-15,452),1)
    d.spezialsymbol(b,(r.x+26,469),11,s.hueter_kraft)
    _text(d,b,t("spezial."+s.hueter_kraft),(r.x+44,460),14,GOLD,r.w-56)
    if s.hueter_felder:
        _text(d,b,t("boss.fluch_aktiv",zahl=len(s.hueter_felder)),(r.x+15,486),12,(221,157,255),r.w-30)
    _text(d,b,t("boss.schild" if s.hueter_schild else "boss.offen"),(r.x+15,513),
          14,CYAN if s.hueter_schild else c,r.w-30)


def _ziele_und_inventar(a, boss_lp):
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    s=a.spiel
    level=s.level
    _rahmen(b,pygame.Rect(27,641,541,59),GOLD)
    _text(d,b,t("spiel.punkte"),(43,650),14,NEBEL)
    punkte=round(a.punkte_von+(a.punkte_bis-a.punkte_von)*min(1.0,a.punkte_animation))
    _text(d,b,f"{punkte}/{level.punkteziel}",(43,671),19,GOLDLICHT,155)
    pygame.draw.line(b,(115,133,156),(203,651),(203,690),1)
    for j,schwelle in enumerate(level.sterne):
        x=257+j*113
        erreicht=s.ziel_erreicht and punkte>=schwelle and boss_lp<=0
        d.stern(b,(x,656),10,erreicht)
        _text(d,b,str(schwelle),(x,679),14,GOLD if erreicht else WEISS,105,True)

    r=BOSS_ZIELE
    _rahmen(b,r,CYAN)
    _text(d,b,t("boss.ziele"),(r.x+15,560),16,GOLDLICHT,r.w-30)
    y=588
    for typ,menge in level.sammelziele.items():
        _text(d,b,t("spiel.sammeln",name=t("figur."+str(typ)),
                     aktuell=s.gesammelt.get(typ,0),ziel=menge),
              (r.x+15,y),14,FARBEN_FIGUREN[typ],r.w-30)
        y+=22
    if level.hindernisziel:
        _text(d,b,t("spiel.hindernisse",aktuell=s.entfernte_hindernisse,
                    ziel=level.hindernisziel),(r.x+15,y),14,CYAN,r.w-30)
        y+=22
    _text(d,b,t("boss.besiegt" if boss_lp==0 else "boss.besiege"),
          (r.x+15,y),14,GOLD,r.w-30)
    # Der Hinweis ist auch dann sichtbar, wenn der Abschlussbutton die
    # ausführliche Stern-Hilfe ersetzt. Sonst genügt die große Anzeige rechts.
    if s.ziel_erreicht and not s.beendet and boss_lp<=0:
        _text(d,b,t("spiel.sternziele"),(r.x+15,675),12,NEBEL,r.w-30)

    from spiel.anwendung import POWERUPS
    for j,(produkt,r) in enumerate(zip(POWERUPS,BOSS_POWERUP_TASTEN)):
        aktiv = a._hover(r) or (a.hammer_zielauswahl and produkt=="hammer") or (a.astralsegen_zielauswahl and produkt=="astralsegen")
        _rahmen(b,r,GOLDLICHT if aktiv else GOLD,aktiv)
        d.powerup_symbol(b,pygame.Rect(r.x+7,r.y+7,30,30),produkt)
        _text(d,b,t("powerup.kurz."+produkt),(r.x+41,r.y+11),13,WEISS,r.w-45)
        _text(d,b,f"{j+1}  ×{a.speicherung.daten['inventar'][produkt]}",
              (r.centerx-21,r.y+38),14,GOLD,r.w-14)
    if s.ziel_erreicht and not s.beendet and boss_lp<=0:
        r=a.abschluss_rechteck
        _rahmen(b,r,GOLDLICHT,not a.animation_laeuft,a.animation_laeuft)
        _text(d,b,t("spiel.abschliessen"),r.center,17,WEISS,r.w-16,True)
    else:
        # Dunkle Unterlage verhindert, dass die große Illustration Text überstrahlt.
        r=pygame.Rect(802,627,402,69)
        _rahmen(b,r,CYAN)
        _text(d,b,t("boss.sternhilfe"),(r.centerx,644),15,GOLDLICHT,r.w-18,True)
        _text(d,b,t("boss.plan",punkte=level.punkteziel//4),(r.centerx,672),14,NEBEL,r.w-18,True)
    if a.status_zeit>0 and a.status_schluessel:
        _text(d,b,t(a.status_schluessel,**a.status_werte),(640,709),14,GOLD,1240,True)


def _angriffsbild(a,index,farbe):
    """Kampfreaktion im Gegnerbereich; keine deckende Meldung über dem Brett."""
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    s=a.boss_info
    if not s or a.boss_info_zeit<=0:
        return
    p=max(0.,min(1.,1-a.boss_info_zeit/1.2))
    farbe=CYAN if s.boss_abwehr else farbe
    if not a.reduziert:
        # Die Energiebahn endet an der Brettkante, statt Porträts zu verdecken.
        schicht=pygame.Surface((698,442),pygame.SRCALPHA)
        staerke=max(0.,math.sin(math.pi*p))
        k=min(1.,p*1.55)
        start=(500,195);ziel=(8,245)
        x=round(start[0]+(ziel[0]-start[0])*k)
        y=round(start[1]+(ziel[1]-start[1])*k)
        if index==0:
            for j in range(12):
                w=j*math.tau/12+p*4;rad=round(34+125*k)
                px=round(x+math.cos(w)*rad);py=round(y+math.sin(w)*rad*.58)
                pygame.draw.polygon(schicht,(*farbe,125),[(px,py),(px-25,py+10),(px-7,py+20)])
        elif index==1:
            for j in range(5):
                pts=[(round(545-n*90*k),round(66+j*65+math.sin(n*1.8+p*5+j)*26)) for n in range(6)]
                pygame.draw.lines(schicht,(*farbe,145),False,pts,5)
        elif index==2:
            for j in range(4):
                pts=[(round(x+math.cos(w*.25+j)*115),round(y+math.sin(w*.25+j)*78)) for w in range(26)]
                pygame.draw.lines(schicht,(*farbe,125),False,pts,6)
        elif index==3:
            for j in range(4):
                pts=[(580,9+j*80),(440,87+j*65),(335,42+j*72),(170,145+j*40),(x,y)]
                pygame.draw.lines(schicht,(*farbe,170),False,pts,3)
        else:
            for j in range(4):
                pygame.draw.circle(schicht,(*farbe,140),(x,y),round(20+k*(66+j*39)),3)

        for j in range(6,0,-1):
            pygame.draw.circle(schicht,(*farbe,round((12+j*4)*staerke)),(x,y),j*8)
        pygame.draw.circle(schicht,(*farbe,round(210*staerke)),(x,y),max(3,round(20*staerke)))
        for j in range(21):
            w=j*2.399963;dist=(25+j%7*14)*k
            px=round(x+math.cos(w+p*3)*dist);py=round(y+math.sin(w+p*3)*dist)
            pygame.draw.line(schicht,(*farbe,round(160*staerke)),(px,py),
                             (round(px+math.cos(w)*14),round(py+math.sin(w)*14)),2)
        # Der Warntext bleibt selbst während eines gegnerischen Angriffs
        # lesbar: die Partikel sind auf die freie Bildhälfte begrenzt.
        clip=b.get_clip()
        b.set_clip(pygame.Rect(822,107,458,439).clip(clip))
        try:
            b.blit(schicht,(582,107))
        finally:
            b.set_clip(clip)
        # Auch die Bordkante reagiert auf Treffer oder Abwehr, nicht die Zellen.
        pygame.draw.lines(b,_mischfarbe(GOLD,farbe,staerke),True,_ecken(_BRETT_RAHMEN,12),2)
    r=pygame.Rect(829,451,404,76)
    _rahmen(b,r,farbe,True)
    _text(d,b,t(f"boss.angriff.{index}"),(r.centerx,r.y+19),16,farbe,r.w-16,True)
    text=t("boss.abgewehrt_punkte",punkte=s.punkte) if s.boss_abwehr else t("boss.schaden",lp=s.boss_schaden)
    _text(d,b,text,(r.centerx,r.y+50),24,WEISS,r.w-16,True)


def _filmisches_feedback(a,i,c,boss_lp,treffer):
    """Kurze Einzugs-/Siegesreaktion, zeitgesteuert und ohne eigenen Spielzustand."""
    d,b,t=a.darstellung,a.zeichenflaeche,a.uebersetzung
    eintritt=getattr(a,"boss_auftritt_zeit",0.)
    sieg=getattr(a,"boss_sieg_zeit",0.)
    if a.kapitel_intro or a.boss_tutorial_sichtbar or a.cutin_zeit or a.wandel_zeit:
        return
    if treffer and boss_lp>0:
        y=150 if a.reduziert else 151-round((1-min(1.,a.popup_zeit))*30)
        r=pygame.Rect(961,y,138,52)
        _rahmen(b,r,GOLD,True)
        _text(d,b,f"−{a.popup_schritt.hueter_schaden}",r.center,29,GOLDLICHT,r.w-14,True)
    if eintritt>0 and not a.reduziert:
        r=pygame.Rect(829,451,404,76)
        _rahmen(b,r,c,True)
        _text(d,b,t("hueter.kampf"),(r.centerx,r.y+21),19,c,r.w-20,True)
        _text(d,b,t(f"hueter.{i+1}"),(r.centerx,r.y+53),26,GOLDLICHT,r.w-20,True)
    if boss_lp<=0:
        if sieg>0 and not a.reduziert:
            p=max(0.,min(1.,1-sieg/BOSS_SIEG_DAUER))
            schicht=pygame.Surface((470,380),pygame.SRCALPHA)
            for j in range(25):
                w=j*math.tau/25;rad=40+round(p*154)+(j%4)*13
                x=235+round(math.cos(w)*rad);y=181+round(math.sin(w)*rad*.7)
                _diamant(schicht,x,y,3+j%3,(*GOLDLICHT,round(215*(1-p))))
            pygame.draw.ellipse(schicht,(*GOLDLICHT,round(150*(1-p))),
                                (235-round(110*p),181-round(80*p),max(1,round(220*p)),max(1,round(160*p))),3)
            b.blit(schicht,(805,112))
        r=pygame.Rect(829,451,404,76)
        _rahmen(b,r,GOLDLICHT,True)
        _text(d,b,t("boss.besiegt"),r.center,31,GOLDLICHT,r.w-20,True)


def zeichne_bossarena(a):
    """Zeichnet eine echte Momentaufnahme der Arena, ohne den Spielstand zu ändern."""
    d,b=a.darstellung,a.zeichenflaeche
    s=a.spiel
    i=s.hueter_index
    c=KAMPFFARBEN[i]
    team_lp,boss_lp=_anzeige_lp(a)
    phase=_anzeige_phase(a,boss_lp)
    d.hintergrund(b,a.zeit,a.reduziert,s.level.hintergrund)
    b.blit(_abdunklung(BREITE,HOEHE),(0,0))
    if phase==2 and boss_lp>0:
        # Die ganze Kulisse reagiert auf die Wutphase, ohne das Brett einzufärben.
        b.blit(_phasenlicht(BREITE,HOEHE,c),(0,0))
    treffer=_waechter_zeichnen(a,i,c,phase,boss_lp)
    _kopf(a,i,c,phase,team_lp,boss_lp)
    _brett(a)
    _warnung(a,i,c,phase,boss_lp)
    _ziele_und_inventar(a,boss_lp)
    if not a.kapitel_intro and not a.boss_tutorial_sichtbar and a.screen=="spiel" and not a.wandel_zeit and not a.cutin_zeit:
        _angriffsbild(a,i,c)
        _filmisches_feedback(a,i,c,boss_lp,treffer)
    from spiel.ultimateoberflaeche import zeichne_ultimate_hud
    zeichne_ultimate_hud(a)
    # Bestehende Spezial-Cut-ins und Tutorials zeichnen zuletzt. Nichts spielt
    # den Angriff sichtbar ab, bevor Anwendung dessen Animation freigibt.
    a._zeichne_spieloverlays()
