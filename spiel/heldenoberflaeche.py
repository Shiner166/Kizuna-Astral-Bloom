"""Himmlisches Gefährtenporträt mit echter Bindung, Talenten und Kostümen.

Diese Ansicht liest ausschließlich den bestehenden Spielstand. Die Navigation
und alle Änderungen am Spielstand bleiben in Anwendung / Speicherung.
"""
from functools import lru_cache
import math

import pygame

from spiel.ausbau import talentpunkte
from spiel.darstellung import BREITE, HOEHE, CYAN, GOLD, WEISS, FARBEN_FIGUREN
from spiel.fortschritt import rang, rahmen_stufe

# Feste Interaktionsflächen auf der logischen 1280 × 720-Zeichenfläche.
SAMMEL_TASTEN = tuple(pygame.Rect(30 + typ * 147, 568, 137, 128) for typ in range(7))
SAMMLUNG_AVATAR = pygame.Rect(51, 502, 499, 44)
HELDEN_TALENT = pygame.Rect(51, 373, 499, 65)
HELDEN_STORY = pygame.Rect(51, 447, 243, 45)
HELDEN_KOSTUEM = pygame.Rect(307, 447, 243, 45)
HELDEN_ZURUECK = pygame.Rect(1080, 635, 155, 48)
HELDEN_EXTRA = ((pygame.Rect(751, 30, 170, 42), 1),
                (pygame.Rect(931, 30, 170, 42), 10))

_DETAIL = pygame.Rect(30, 94, 540, 463)
_GROSSBILD = pygame.Rect(584, 94, 667, 463)
_MOND = (176, 217, 240)
_TINTENBLAU = (9, 26, 51)
_GOLDLICHT = (255, 235, 181)


def _sprache(a, deutsch, englisch):
    """Wenige neue Ansichtsbegriffe, bestehende Texte bleiben im Sprachkatalog."""
    return deutsch if a.sprache.sprache == "de" else englisch


def _fit(d, b, text, position, breite, groesse, farbe=WEISS, zentriert=False):
    while groesse > 11 and d.schrift(groesse).size(text)[0] > breite:
        groesse -= 1
    return d.text(b, text, position, groesse, farbe, zentriert)


def _ecken(rect, ecke):
    """Acht abgeschrägte Rahmenecken im Stil der astralen Stadt."""
    x, y, r, u = rect.x, rect.y, rect.right - 1, rect.bottom - 1
    return [(x+ecke, y), (r-ecke, y), (r, y+ecke), (r, u-ecke),
            (r-ecke, u), (x+ecke, u), (x, u-ecke), (x, y+ecke)]


@lru_cache(maxsize=64)
def _glasrahmen(breite, hoehe, rand, aktiv=False, deaktiviert=False):
    """Eine einmalig berechnete blau-goldene Glasscheibe mit Lichtkante."""
    bild = pygame.Surface((breite, hoehe), pygame.SRCALPHA)
    maske = pygame.Surface(bild.get_size(), pygame.SRCALPHA)
    ecke = min(14, hoehe//4)
    pygame.draw.polygon(maske, (255, 255, 255, 255), _ecken(maske.get_rect(), ecke))
    start = (15, 69, 108) if aktiv else (12, 38, 68)
    unten = (5, 39, 68) if aktiv else (6, 18, 45)
    if deaktiviert:
        start, unten = (38, 50, 72), (24, 33, 54)
    for y in range(hoehe):
        p = y / max(1, hoehe - 1)
        rgb = tuple(round(v+(w-v)*p) for v, w in zip(start, unten))
        pygame.draw.line(bild, (*rgb, 243 if aktiv else 237), (0, y), (breite, y))
    bild.blit(maske, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    pygame.draw.lines(bild, (*rand, 240), True, _ecken(bild.get_rect(), ecke), 2)
    pygame.draw.lines(bild, (*rand, 105), True, _ecken(bild.get_rect().inflate(-8, -8), max(4, ecke - 3)), 1)
    pygame.draw.line(bild, (*_GOLDLICHT, 210 if aktiv else 100), (ecke+5, 2), (breite-ecke-5, 2))
    return bild


def _rahmen(b, rect, rand, aktiv=False, deaktiviert=False):
    pygame.draw.polygon(b, (3, 10, 28), _ecken(rect.move(0, 3), min(14, rect.h//4)))
    b.blit(_glasrahmen(rect.w, rect.h, rand, aktiv, deaktiviert), rect)


@lru_cache(maxsize=2)
def _hintergrundschatten(breite, hoehe):
    """Lesbare Steuerelemente, ohne den gemalten Stadthafen zu verdecken."""
    bild = pygame.Surface((breite, hoehe), pygame.SRCALPHA)
    for y in range(hoehe):
        alpha = (round(114 * (1-y/140)) if y < 140 else
                 round(90 * (y-550)/(hoehe-550)) if y > 550 else 16)
        pygame.draw.line(bild, (6, 15, 40, 58+alpha), (0, y), (breite, y))
    return bild


@lru_cache(maxsize=16)
def _hero_bild(d, datei, breite, hoehe):
    """Originalillustration proportional, mit erhaltener Kopf-/Aktionspose."""
    original = d._originalbild(datei)
    if original is None:
        return None
    w, h = original.get_size()
    faktor = max(breite / w, hoehe / h)
    skal = pygame.transform.smoothscale(original, (max(breite, round(w*faktor)), max(hoehe, round(h*faktor))))
    ueberschuss = skal.get_height() - hoehe
    # Bei den quadratischen Aktionsillustrationen liegt das Gesicht meist oben.
    ausschnitt = pygame.Rect((skal.get_width()-breite)//2, round(ueberschuss*.18), breite, hoehe)
    flaeche = skal.subsurface(ausschnitt).convert_alpha()
    maske = pygame.Surface((breite, hoehe), pygame.SRCALPHA)
    pygame.draw.polygon(maske, (255, 255, 255, 255), _ecken(maske.get_rect(), 25))
    flaeche.blit(maske, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return flaeche


def _funkeln(b, mitte, radius, farbe):
    x, y = mitte
    pygame.draw.polygon(b, farbe, [(x, y-radius), (x+radius//4, y-radius//4),
                                   (x+radius, y), (x+radius//4, y+radius//4),
                                   (x, y+radius), (x-radius//4, y+radius//4),
                                   (x-radius, y), (x-radius//4, y-radius//4)])


def _icon(b, art, mitte, farbe):
    """Kleine klare Funktionszeichen, unabhängig von installierten Glyphen."""
    x, y = mitte
    if art == "talent":
        punkte = [(x, y-15), (x-16, y), (x+16, y), (x, y+15)]
        for p in punkte:
            pygame.draw.line(b, farbe, mitte, p, 2)
            pygame.draw.polygon(b, farbe, [(p[0], p[1]-5), (p[0]+5, p[1]), (p[0], p[1]+5), (p[0]-5, p[1])])
        pygame.draw.circle(b, farbe, mitte, 5)
    elif art == "buch":
        for seite in (-1, 1):
            pygame.draw.polygon(b, farbe, [(x, y-8), (x+seite*12, y-12),
                                           (x+seite*12, y+8), (x, y+11)], 2)
    elif art == "kostuem":
        pygame.draw.lines(b, farbe, True, [(x-5,y-12),(x-12,y-8),(x-16,y+2),(x-9,y+6),
                                           (x-6,y+1),(x-6,y+12),(x+6,y+12),(x+6,y+1),
                                           (x+9,y+6),(x+16,y+2),(x+12,y-8),(x+5,y-12)],2)
        pygame.draw.arc(b,farbe,(x-6,y-15,12,10),math.pi,math.tau,2)
    elif art == "avatar":
        pygame.draw.circle(b, farbe, (x, y-5), 6, 2)
        pygame.draw.arc(b, farbe, (x-13, y+1, 26, 23), 0, math.pi, 2)
    elif art == "karte":
        pygame.draw.polygon(b, farbe, [(x-12,y-8),(x-4,y-12),(x+5,y-7),
                                       (x+12,y-12),(x+12,y+8),(x+5,y+12),
                                       (x-4,y+7),(x-12,y+11)],2)
        pygame.draw.line(b, farbe, (x-4,y-10), (x-4,y+7),1)
        pygame.draw.line(b, farbe, (x+5,y-7), (x+5,y+10),1)
    elif art == "haken":
        pygame.draw.circle(b, farbe, mitte, 12, 2)
        pygame.draw.lines(b, farbe, False, [(x-6,y),(x-1,y+5),(x+7,y-6)], 3)
    else:
        pygame.draw.lines(b, farbe, False, [(x+5, y-8), (x-4, y), (x+5, y+8)], 3)


def _taste(a, rect, text, icon, akzent=GOLD, primaer=False, deaktiviert=False,
           zweite_zeile=None):
    d, b = a.darstellung, a.zeichenflaeche
    hover = a._hover(rect) and not deaktiviert
    rand = (125, 141, 161) if deaktiviert else CYAN if hover else akzent
    _rahmen(b, rect, rand, primaer or hover, deaktiviert)
    schriftfarbe = (167, 182, 199) if deaktiviert else WEISS
    _icon(b, icon, (rect.x+27, rect.centery), rand)
    if zweite_zeile is None:
        _fit(d, b, text, (rect.x+51, rect.centery-10), rect.width-62, 18, schriftfarbe)
    else:
        _fit(d, b, text, (rect.x+53, rect.y+8), rect.width-92, 24, schriftfarbe)
        _fit(d, b, zweite_zeile, (rect.x+53, rect.y+38), rect.width-92, 15, _MOND)
        pygame.draw.lines(b, rand, False, [(rect.right-26,rect.centery-8),
                                          (rect.right-17,rect.centery),
                                          (rect.right-26,rect.centery+8)],3)


def _grossbild_zeichnen(a, typ, aktiv, farbe):
    d, b = a.darstellung, a.zeichenflaeche
    r = _GROSSBILD
    pygame.draw.polygon(b, _TINTENBLAU, _ecken(r.move(0,3), 27))
    datei = f"kostuem_{typ}.jpg" if aktiv else f"aktion_{typ}.jpg"
    hero = _hero_bild(d, datei, r.w, r.h)
    if hero is None:
        hero = _hero_bild(d, f"aktion_{typ}.jpg", r.w, r.h)
    if hero is not None:
        b.blit(hero, r)
    else:
        portr = pygame.Rect(r.centerx-210, r.centery-210, 420, 420)
        d.portraet(b, portr, typ, reduziert=True)
    pygame.draw.lines(b, farbe, True, _ecken(r, 25), 3)
    pygame.draw.lines(b, GOLD, True, _ecken(r.inflate(-12,-12), 21), 1)
    # Wenige ruhige Lichtpunkte entlang der Kante; bei reduzierter Bewegung
    # bleibt die Illustration einschließlich aller Zierelemente statisch.
    for index, (x, y) in enumerate(((r.x+25, r.y), (r.right-26, r.y),
                                    (r.right-26, r.bottom-1), (r.x+25,r.bottom-1))):
        radius = 7 if a.reduziert else 7 + round(2*math.sin(a.zeit*1.6+index))
        _funkeln(b, (x, y), radius, _GOLDLICHT)


def _gefaehrten_zeichnen(a, fokus):
    d, b, t = a.darstellung, a.zeichenflaeche, a.uebersetzung
    daten = a.speicherung.daten
    for typ, rect in enumerate(SAMMEL_TASTEN):
        xp = daten["figuren_xp"][str(typ)]
        stufe, _, _ = rang(xp, 90)
        farbe = FARBEN_FIGUREN[typ]
        gewaehlt = typ == fokus
        rand = GOLD if gewaehlt else farbe if a._hover(rect) else (122, 160, 197)
        _rahmen(b, rect, rand, gewaehlt)
        # Breitere, engere Ausschnitte wären abgeschnitten; die unveränderten
        # Charakterbilder werden hier quadratisch und mit Namen präsentiert.
        portr = pygame.Rect(rect.centerx-42, rect.y+7, 84, 84)
        d.portraet(b, portr, typ, a.zeit, reduziert=a.reduziert)
        rahmen = (farbe, (160,226,245), GOLD)[rahmen_stufe(xp)]
        pygame.draw.rect(b, rahmen, portr.inflate(4,4), 2, border_radius=4)
        if gewaehlt:
            _funkeln(b, (rect.centerx, rect.y), 7, GOLD)
            pygame.draw.line(b, GOLD, (rect.x+19, rect.bottom-2), (rect.right-20, rect.bottom-2), 3)
        if typ == daten["avatar"]:
            pygame.draw.circle(b, _TINTENBLAU, (rect.right-16, rect.y+16), 12)
            d.stern(b, (rect.right-16, rect.y+16), 9, True)
        _fit(d, b, t(f"figur.{typ}"), (rect.centerx, rect.y+102), rect.w-10, 16, WEISS, True)
        _fit(d, b, t("profil.rang", stufe=stufe), (rect.centerx, rect.y+117), rect.w-10, 12, _MOND, True)


def zeichne_helden(a):
    """Zeichnet das vollständige, mit Maus und Tastatur bedienbare Portal."""
    d, b, t = a.darstellung, a.zeichenflaeche, a.uebersetzung
    daten = a.speicherung.daten
    typ = a.sammlung_fokus
    xp = daten["figuren_xp"][str(typ)]
    stufe, stand, ziel = rang(xp, 90)
    farbe = FARBEN_FIGUREN[typ]
    ist_avatar = daten["avatar"] == typ
    fest = typ in daten["kostueme"]

    # Ein vollständig definierter Untergrund vor dem Bild verhindert, dass
    # minimale Rundungsreste transparenter Skalierungen über Frames fortwirken.
    b.fill(_TINTENBLAU)
    if not d.ausschnitt(b, "stadt.jpg", pygame.Rect(0,0,BREITE,HOEHE)):
        d.hintergrund(b, a.zeit, a.reduziert, "himmel")
    b.blit(_hintergrundschatten(BREITE, HOEHE), (0, 0))
    if not a.reduziert:
        # Der Stadthimmel atmet; die Leseflächen bleiben ruhig.
        for index in range(14):
            x = round((index*101 + 20 + a.zeit*(6+index%4))%BREITE)
            y = round((index*61 + 8 - a.zeit*(3+index%3))%HOEHE)
            pygame.draw.circle(b, (218,244,255), (x,y), 1+index%2)
    titel = _sprache(a, "Astrale Gefährten", "Celestial Companions")
    _fit(d, b, titel, (30,23), 705, 36, _GOLDLICHT)
    _fit(d, b, t("menue.sammlung"), (34,65), 690, 17, WEISS)
    for (rechteck, _), (schluessel, icon) in zip(
            HELDEN_EXTRA, (("menue.weltkarte", "karte"), ("menue.akademie", "buch"))):
        _taste(a, rechteck, t(schluessel), icon, GOLD)
    a._sprache_taste()

    _rahmen(b, _DETAIL, GOLD)
    _grossbild_zeichnen(a, typ, fest, farbe)
    _fit(d,b,t(f"figur.{typ}"),(51,109),480,50,_GOLDLICHT)
    _fit(d,b,t(f"figur.rolle.{typ}"),(54,168),480,22,farbe)
    # Die individuelle Figurzeile dient als kurzer Dialog und nicht als
    # duplizierter Name. Der vorhandene Text stammt aus der Spielwelt.
    d.text_umgebrochen(b, a.narrativ.menuezeile(typ), (54,202), 488, 18, WEISS)
    pygame.draw.line(b, (113,151,179), (56,267), (545,267), 1)
    _fit(d,b,t("sammlung.band",xp=xp),(55,279),345,20,GOLD)
    _fit(d,b,t("profil.rang",stufe=stufe),(490,292),106,20,WEISS,True)
    balken = pygame.Rect(55, 313, 490, 10)
    d.fortschrittsbalken(b,balken,stand/ziel,farbe)
    _fit(d,b,f"{stand}/{ziel} XP",(55,329),196,15,_MOND)
    _fit(d,b,t("sammlung.rahmen",name=t("rahmen."+str(rahmen_stufe(xp)))),(405,338),278,15,_MOND,True)
    _fit(d,b,t("talent.aktiv_hilfe"),(55,351),490,13,_MOND)
    _taste(a, HELDEN_TALENT, t("talent.titel"), "talent", GOLD, True,
           zweite_zeile=t("talent.punkte",punkte=talentpunkte(daten,typ)))
    _taste(a, HELDEN_STORY,t("story.titel"),"buch",(146,196,231))
    kostuem_schluessel = "kostuem.gesperrt" if xp < 90 else "kostuem.standard" if fest else "kostuem.fest"
    _taste(a, HELDEN_KOSTUEM,t(kostuem_schluessel),"kostuem",(146,196,231),deaktiviert=xp<90)
    if ist_avatar:
        # Der aktuelle Avatar ist eine bestätigte Auswahl, keine gesperrte
        # Funktion. Die grüne Rückmeldung bleibt auch ohne Hover sichtbar.
        bestaetigt = (121, 237, 181)
        _rahmen(b, SAMMLUNG_AVATAR, bestaetigt)
        _icon(b, "haken", (SAMMLUNG_AVATAR.x+27,SAMMLUNG_AVATAR.centery),bestaetigt)
        _fit(d,b,t("sammlung.aktiv"),(SAMMLUNG_AVATAR.x+51,SAMMLUNG_AVATAR.centery-10),
             SAMMLUNG_AVATAR.w-62,18,bestaetigt)
    else:
        _taste(a, SAMMLUNG_AVATAR, t("sammlung.avatar"), "avatar", farbe)

    _gefaehrten_zeichnen(a, typ)
    _fit(d,b,_sprache(a,"Pfeiltasten: Auswahl","Arrow keys: select"),(1157,583),188,13,WEISS,True)
    _fit(d,b,_sprache(a,"T: Talente","T: talents"),(1157,605),175,13,_MOND,True)
    _taste(a,HELDEN_ZURUECK,t("menue.zurueck"),"zurueck",GOLD)


# Die bisherigen Aufrufer behalten ihre Bezeichnung und erhalten dasselbe Portal.
zeichne_sammlung = zeichne_helden
