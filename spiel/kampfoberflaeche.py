"""Lebendiger Kampfbildschirm: acht mal acht echte Figuren, Gefährten und HUD.

Nur Darstellung: dieselben Kampagnenregeln, Animationsschritte, Inventare und
Levelziele wie zuvor. Klickflächen sind konstant und werden von Anwendung
geteilt, damit die optische Überarbeitung die Spiellogik nicht verändert.
"""

from functools import lru_cache
import math

import pygame

from spiel.darstellung import BREITE, HOEHE, CYAN, GOLD, WEISS, FARBEN_FIGUREN
from spiel.heldenoberflaeche import _rahmen, _funkeln, _fit
from spiel.speicherung import POWERUPS


NORMAL_PAUSE = pygame.Rect(1112, 28, 122, 48)
NORMAL_POWERUP_TASTEN = tuple(pygame.Rect(898 + j * 88, 576, 84, 62) for j in range(4))
NORMAL_ABSCHLUSS = pygame.Rect(898, 478, 351, 44)
_LINKS = pygame.Rect(12, 476, 331, 184)
_RECHTS = pygame.Rect(894, 96, 369, 470)
_HELLGOLD = (255, 236, 185)
_MOND = (186, 218, 237)
_ERFUELLT = (117, 232, 182)
_GEFAHR = (255, 148, 112)


def _lokal(a, deutsch, englisch):
    return deutsch if a.sprache.sprache == "de" else englisch


def _mittig(d, b, text, ort, breite, groesse, farbe=WEISS):
    return _fit(d, b, text, ort, breite, groesse, farbe, True)


def _absatz(d, b, text, rechteck, groesse, farbe=WEISS):
    """Bilinguale Texte werden passend umgebrochen, nicht abgeschnitten."""
    while groesse > 10:
        schrift = d.schrift(groesse)
        zeilen = []
        zeile = ""
        for wort in text.split():
            neu = f"{zeile} {wort}".strip()
            if zeile and schrift.size(neu)[0] > rechteck.width:
                zeilen.append(zeile)
                zeile = wort
            else:
                zeile = neu
        if zeile:
            zeilen.append(zeile)
        if ((len(zeilen)-1)*(groesse+4) + schrift.get_height() <= rechteck.height
                and all(schrift.size(l)[0] <= rechteck.width for l in zeilen)):
            break
        groesse -= 1
    # Bei einer später sehr langen Übersetzung soll nichts in andere Bedienelemente laufen.
    clip = b.get_clip()
    b.set_clip(rechteck.clip(clip))
    d.text_umgebrochen(b, text, rechteck.topleft, rechteck.width, groesse, farbe)
    b.set_clip(clip)


@lru_cache(maxsize=3)
def _randschatten(breite, hoehe):
    """Lastfreie, ruhige Lichtabstufung für den vollen Welt-Hintergrund."""
    bild = pygame.Surface((breite, hoehe), pygame.SRCALPHA)
    for y in range(hoehe):
        alpha = (round(186*(1-y/105)) if y < 105 else
                 round(122*(y-626)/(hoehe-626)) if y > 626 else 25)
        pygame.draw.line(bild, (6, 18, 40, max(0, min(255, alpha))), (0, y), (breite, y))
    return bild


@lru_cache(maxsize=24)
def _gefaehrtenbild(d, datei, breite, hoehe):
    """Leicht ausgeblendeter Rand: die Illustration gehört zur Szene, nicht zur Kachel."""
    original = d._originalbild(datei)
    if original is None:
        return None
    w, h = original.get_size()
    faktor = max(breite / w, hoehe / h)
    skal = pygame.transform.smoothscale(original, (max(breite, round(w*faktor)),
                                                  max(hoehe, round(h*faktor))))
    ueberschuss = skal.get_height()-hoehe
    ausschnitt = pygame.Rect((skal.get_width()-breite)//2, round(ueberschuss*.18),
                              breite, hoehe)
    flaeche = skal.subsurface(ausschnitt).convert_alpha()
    # Weiche Kontur wird einmal berechnet; keine Per-Pixel-Schleife im Spielframe.
    horizontal = pygame.Surface((breite, hoehe), pygame.SRCALPHA)
    vertikal = pygame.Surface((breite, hoehe), pygame.SRCALPHA)
    for x in range(breite):
        alpha = min(255, round(255*min((x+1)/13, (breite-x)/28)))
        pygame.draw.line(horizontal, (255,255,255,alpha), (x,0), (x,hoehe-1))
    for y in range(hoehe):
        alpha = min(255, round(255*min((y+1)/15,(hoehe-y)/38)))
        pygame.draw.line(vertikal,(255,255,255,alpha),(0,y),(breite-1,y))
    flaeche.blit(horizontal,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
    flaeche.blit(vertikal,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
    return flaeche


def _kopf(a):
    d,b,t = a.darstellung,a.zeichenflaeche,a.uebersetzung
    level = a.spiel.level
    _funkeln(b,(27,34),10,_HELLGOLD)
    _fit(d,b,"KIZUNA: Astral Bloom",(47,20),287,22,_HELLGOLD)
    pygame.draw.line(b, GOLD,(20,54),(333,54),1)

    titel = t("spiel.level",nummer=level.nummer) if level.modus=="kampagne" else t(level.kapitel)
    r = pygame.Rect(448, 17, 341, 53)
    _rahmen(b,r,GOLD,True)
    _mittig(d,b,titel,(r.centerx,r.centery),r.w-34,28,_HELLGOLD)
    untertitel = (t(level.kapitel) if level.modus=="kampagne" else
                  t("festival.kampf_etappe",stufe=level.festival_stufe or 1) if level.modus=="festival" else t("modus.lokal"))
    _mittig(d,b,untertitel,(r.centerx,82),r.w+30,17,CYAN)
    for start,ende in (((356,43),(442,43)), ((795,43),(888,43))):
        pygame.draw.line(b,GOLD,start,ende,1)
        _funkeln(b, start if start[0]<400 else ende,5,_HELLGOLD)

    r=NORMAL_PAUSE
    _rahmen(b,r,CYAN if a._hover(r) else GOLD,a._hover(r))
    pygame.draw.rect(b,WEISS,(r.x+14,r.y+15,4,18),border_radius=1)
    pygame.draw.rect(b,WEISS,(r.x+22,r.y+15,4,18),border_radius=1)
    _fit(d,b,t("spiel.pause"),(r.x+36,r.y+14),r.w-43,17,WEISS)


def _gefaehrte(a):
    d,b,t = a.darstellung,a.zeichenflaeche,a.uebersetzung
    level=a.spiel.level
    schritt=a.popup_schritt
    reaktion=bool(schritt and a.popup_zeit>0 and
                 (schritt.spezial_aktiv or schritt.spezial_neu or schritt.kaskade>1
                  or schritt.kombinationen>1 or schritt.ultimate_typ>=0))
    # Das bisherige wechselnde Gefährtenporträt wird zur großen Illustration.
    # Beim Kombinieren erscheint derjenige, der tatsächlich reagiert.
    typ=a.reaktion_typ if reaktion else (level.nummer+(0 if a.reduziert else int(a.zeit//9)))%7
    farbe=FARBEN_FIGUREN[typ]
    from spiel.bindungen import aktives_kostuem, kostuem_bilddatei
    datei = (f"ultimate_{typ}.jpg" if reaktion and schritt.ultimate_typ>=0 else
             f"aktion_{typ}.jpg" if reaktion else
             kostuem_bilddatei(typ,aktives_kostuem(a.speicherung.daten,typ),gross=True))
    hero=_gefaehrtenbild(d,datei,352,341)
    if hero is None:
        hero=_gefaehrtenbild(d,f"aktion_{typ}.jpg",352,341)
    # Eine sanfte Auf- und Abbewegung, kein Springen der Bedienelemente.
    dy=0 if a.reduziert else round(math.sin(a.zeit*1.35)*2)
    if hero is not None:
        b.blit(hero, (0, 91+dy))
    else:
        d.portraet(b,pygame.Rect(17,98,318,318),typ,a.zeit,reduziert=a.reduziert)
    if not a.reduziert:
        for i in range(6 if not reaktion else 12):
            x=16+(i*79+int(a.zeit*17))%319
            y=99+(i*71-int(a.zeit*19))%264
            _funkeln(b,(x,y),1+i%3,farbe if reaktion else _HELLGOLD)
    r=pygame.Rect(20,368,315,53)
    _rahmen(b,r,farbe,reaktion)
    _mittig(d,b,t(f"figur.{typ}"),(r.centerx,383),r.width-32,23,_HELLGOLD)
    _mittig(d,b,t(f"figur.rolle.{typ}"),(r.centerx,407),r.width-32,14,farbe)
    r=pygame.Rect(12,427,331,43)
    _rahmen(b,r,GOLD)
    _absatz(d,b,a.narrativ.menuezeile(typ),r.inflate(-24,-8),13,_MOND)


def _astralkraefte(a):
    d,b,t = a.darstellung,a.zeichenflaeche,a.uebersetzung
    r=_LINKS
    _rahmen(b,r,GOLD)
    _mittig(d,b,t("spiel.astralkraefte"),(r.centerx,493),r.width-24,19,_HELLGOLD)
    pygame.draw.line(b,(141,156,169),(r.x+36,508),(r.right-36,508),1)
    for i,(muster,spezial) in enumerate((
        ("4 H","linie_h"),("4 V","linie_v"),("2×2","diagonal"),
        ("5","aura"),("T/L","explosion"),("+","kreuz"),("6+","nova"),
    )):
        y=521+i*20
        d.spezialsymbol(b,(39,y),9,spezial)
        _fit(d,b,muster,(58,y-8),42,13,CYAN)
        _fit(d,b,t("spezial."+spezial),(110,y-9),210,15,WEISS)


def _brett(a):
    # Die Goldkante umgibt das echte Brett, verdeckt keine der 64 Klickflächen.
    r=pygame.Rect(a.brett_x-15,a.brett_y-15,542,542)
    _rahmen(a.zeichenflaeche,r,GOLD)
    a._zeichne_brett()
    for x,y in ((r.centerx,r.y),(r.centerx,r.bottom-1)):
        _funkeln(a.zeichenflaeche,(x,y),6,_HELLGOLD)
    pygame.draw.line(a.zeichenflaeche,CYAN,(r.x+15,r.y+3),(r.right-15,r.y+3),1)


def _hud(a):
    d,b,t = a.darstellung,a.zeichenflaeche,a.uebersetzung
    s=a.spiel
    level=s.level
    r=_RECHTS
    _rahmen(b,r,GOLD)
    x=r.x+17
    breite=r.width-34

    punkte_animiert=a.punkte_von+(a.punkte_bis-a.punkte_von)*min(1.0,a.punkte_animation)
    endlos=level.modus=="endlos"
    rekord=a.speicherung.daten["zusatzrekorde"].get("endlos",0) if endlos else 0
    balkenziel=rekord or 1000 if endlos else level.punkteziel
    zieltext=t("modus.rekord",punkte=rekord) if endlos else t("spiel.ziel",punkte=level.punkteziel)
    _fit(d,b,t("spiel.punkte"),(x,112),breite,18,_MOND)
    _fit(d,b,str(round(punkte_animiert)),(x,136),breite//2,34,GOLD)
    _mittig(d,b,zieltext,(r.right-100,157),174,16,WEISS)
    balken=pygame.Rect(x,184,breite,13)
    anteil=max(0.0,min(1.0,punkte_animiert/max(1,balkenziel)))
    d.fortschrittsbalken(b,balken,anteil,CYAN)
    # Kleiner Lichtreflex auf dem bereits erreichten Teil des Balkens, nie
    # außerhalb des tatsächlichen Punktestands oder auf dem Spielfeld.
    gefuellt=round(balken.width*anteil)
    if gefuellt>12 and not a.reduziert:
        glanz_x=balken.x+6+round((gefuellt-12)*(.5+.5*math.sin(a.zeit*1.65)))
        pygame.draw.line(b,(195,251,255),(glanz_x-4,balken.y+3),(glanz_x+4,balken.y+3),2)
    pygame.draw.rect(b,(144,200,224),balken,1,border_radius=7)
    if not a.reduziert and a.punkte_animation<1 and a.punkte_bis>a.punkte_von:
        _mittig(d,b,f"+{a.punkte_bis-a.punkte_von}",(r.right-57,207-round(3*a.punkte_animation)),100,12,GOLD)

    zuege=pygame.Rect(x,215,breite,44)
    zugfarbe=_GEFAHR if not endlos and s.zuege<=5 else CYAN
    _rahmen(b,zuege,zugfarbe,True)
    _mittig(d,b,t("modus.ohne_limit") if endlos else t("spiel.zuege",zuege=s.zuege),
           zuege.center,zuege.w-22,22,zugfarbe)

    _mittig(d,b,t("modus.meilensteine") if endlos else t("spiel.sternziele"),
           (r.centerx,278),breite,16,_HELLGOLD)
    for i,schwelle in enumerate(level.sterne):
        cx=x+breite//6+round(i*breite/3)
        erreicht=s.ziel_erreicht and punkte_animiert>=schwelle
        d.stern(b,(cx,308),17,erreicht)
        if erreicht and not a.reduziert:
            _funkeln(b,(cx+20,294),2+round(.5+.5*math.sin(a.zeit*2.1+i)),_HELLGOLD)
        _mittig(d,b,str(schwelle),(cx,339),breite//3-12,17,GOLD if erreicht else WEISS)
        if i<2:
            pygame.draw.line(b,(90,123,155),(cx+breite//6,292),(cx+breite//6,349),1)

    zielkarte=pygame.Rect(x,361,breite,106)
    _rahmen(b,zielkarte,(124,202,228))
    _fit(d,b,_lokal(a,"Levelziele","Level objectives"),
         (x+11,369),breite-22,17,_HELLGOLD)
    if endlos:
        _absatz(d,b,t("modus.endlos_hilfe"),pygame.Rect(x+11,394,breite-22,61),15,_MOND)
    else:
        zeilen=[(t("spiel.ziel",punkte=level.punkteziel),
                 punkte_animiert>=level.punkteziel,GOLD)]
        for typ,menge in level.sammelziele.items():
            aktuell=s.gesammelt.get(typ,0)
            zeilen.append((t("spiel.sammeln",name=t("figur."+str(typ)),aktuell=aktuell,ziel=menge),
                           aktuell>=menge,FARBEN_FIGUREN[typ]))
        if level.hindernisziel:
            zeilen.append((t("spiel.hindernisse",aktuell=s.entfernte_hindernisse,ziel=level.hindernisziel),
                           s.entfernte_hindernisse>=level.hindernisziel,CYAN))
        # Drei Zeilen in den regulären Leveln: Punktziel, Figur, Siegel.
        # Bei einer zukünftigen Zielkombination bleiben auch mehr Zeilen lesbar.
        schritt=min(22, max(11, 64//len(zeilen)))
        for i,(text,erfuellt,farbe) in enumerate(zeilen):
            y=397+i*schritt
            if erfuellt:
                pygame.draw.lines(b,_ERFUELLT,False,[(x+11,y+7),(x+15,y+11),(x+22,y+3)],2)
            else:
                pygame.draw.circle(b,farbe,(x+17,y+7),4,1)
            _fit(d,b,text,(x+29,y-2),breite-40,min(15,schritt-1),_ERFUELLT if erfuellt else WEISS)

    if s.ziel_erreicht and not s.beendet:
        abschluss=NORMAL_ABSCHLUSS
        gesperrt=a.animation_laeuft
        _rahmen(b,abschluss,GOLD,not gesperrt,gesperrt)
        _mittig(d,b,t("modus.endlos_ende") if endlos else t("spiel.abschliessen"),
               abschluss.center,abschluss.w-22,19,WEISS)
        _mittig(d,b,t("modus.endlos_hilfe_kurz") if endlos else t("spiel.ziel_erreicht"),
               (r.centerx,542),breite,14,_ERFUELLT)
    else:
        _absatz(d,b,t("spiel.kristall_hilfe") if level.hindernisziel else t("spiel.spezial_hilfe"),
                pygame.Rect(x+4,482,breite-8,72),15,_MOND)


def _inventar(a):
    d,b,t = a.darstellung,a.zeichenflaeche,a.uebersetzung
    if a.spiel.level.modus in ("atelier","endlos"):
        r=pygame.Rect(898,576,346,62)
        _rahmen(b,r,(119,165,196))
        _absatz(d,b,t("modus.keine_powerups"),r.inflate(-22,-18),15,_MOND)
        return
    for i,(produkt,r) in enumerate(zip(POWERUPS,NORMAL_POWERUP_TASTEN)):
        anzahl=a.speicherung.daten["inventar"][produkt]
        aktiv=a._hover(r) or (a.hammer_zielauswahl and produkt=="hammer") or (a.astralsegen_zielauswahl and produkt=="astralsegen")
        _rahmen(b,r,CYAN if aktiv else GOLD,aktiv)
        d.powerup_symbol(b,pygame.Rect(r.x+6,r.y+7,27,27),produkt)
        _fit(d,b,t("powerup.kurz."+produkt),(r.x+36,r.y+10),r.w-40,13,WEISS)
        _fit(d,b,f"{i+1}  ×{anzahl}",(r.centerx-21,r.y+38),r.w-12,15,GOLD)


def zeichne_kampf(a):
    """Kampagne und alle lokalen Modi verwenden das neue, echte Kampflayout."""
    d,b,t = a.darstellung,a.zeichenflaeche,a.uebersetzung
    level=a.spiel.level
    d.hintergrund(b,a.zeit,a.reduziert,level.hintergrund,level.saison)
    b.blit(_randschatten(BREITE,HOEHE),(0,0))
    _kopf(a)
    _gefaehrte(a)
    _astralkraefte(a)
    _brett(a)
    _hud(a)
    _inventar(a)
    from spiel.ultimateoberflaeche import zeichne_ultimate_hud, ultimate_tasten
    zeichne_ultimate_hud(a)
    _fit(d,b,t("musik.titel",name=a.audio.musiktitel),(12,669) if ultimate_tasten(a) else (366,647),
         330 if ultimate_tasten(a) else 510,14,_MOND)
    if not ultimate_tasten(a):_mittig(d,b,t("spiel.fps",fps=int(a.fps)),(1207,656),98,12,_MOND)
    if a.status_schluessel and a.status_zeit>0:
        _mittig(d,b,t(a.status_schluessel,**a.status_werte),(640,695),1180,17,GOLD)
    # Vorhandene Tutorials, Team-Cut-ins und Effekte werden unverändert mit
    # ihrer bereits erprobten Reihenfolge vom Hauptloop dargestellt.
    a._zeichne_spieloverlays()
