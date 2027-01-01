"""Himmlisches Gefährtenporträt mit echter Bindung, Talenten und Kostümen.

Diese Ansicht liest ausschließlich den bestehenden Spielstand. Die Navigation
und alle Änderungen am Spielstand bleiben in Anwendung / Speicherung.
"""
from functools import lru_cache
import math

import pygame

from spiel.ausbau import talentpunkte
from spiel.bindungen import (GEFAEHRTEN, KOSTUEM_VARIANTEN, aktives_kostuem,
                            kostuem_bilddatei, kostuem_verfuegbar, kostuem_varianten,
                            bindung_stufe, begegnung_verfuegbar, kostuem_frei, kostuem_aktiv)
from spiel.darstellung import BREITE, HOEHE, CYAN, GOLD, WEISS, FARBEN_FIGUREN
from spiel.fortschritt import rang, rahmen_stufe
from spiel.spielmodi import festival_kostuem, festival_fortschritt

# Feste Interaktionsflächen auf der logischen 1280 × 720-Zeichenfläche.
SAMMEL_TASTEN = tuple(pygame.Rect(30 + typ * 147, 568, 137, 128) for typ in range(7))
SAMMLUNG_AVATAR = pygame.Rect(51, 502, 499, 44)
HELDEN_TALENT = pygame.Rect(51, 373, 499, 65)
HELDEN_STORY = pygame.Rect(51, 447, 243, 45)
HELDEN_KOSTUEM = pygame.Rect(307, 447, 243, 45)
HELDEN_BINDUNG = pygame.Rect(607, 472, 621, 67)
HELDEN_ZURUECK = pygame.Rect(1080, 635, 155, 48)
HELDEN_EXTRA = ((pygame.Rect(751, 30, 170, 42), 1),
                (pygame.Rect(931, 30, 170, 42), 10))
# Kostüme werden im selben Charakterportal in einer Auswahl mit Bildvorschau
# angezeigt. Jedes Feld entspricht derselben stabilen Kleidungs-ID im Modell.
GARDEROBE_KARTEN = tuple(pygame.Rect(70 + 386 * i, 151, 368, 460) for i in range(3))
GARDEROBE_ZURUECK = pygame.Rect(1028, 632, 180, 51)
GARDEROBE_SPRACHE = pygame.Rect(1110, 30, 124, 42)
GARDEROBE_SAISON = pygame.Rect(724, 632, 288, 51)
GARDEROBE_SAISON_ANLEGEN = pygame.Rect(565, 535, 625, 55)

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
    elif art == "bindung":
        # Zwei Herzen symbolisieren Freundschaft und Vertrauen.
        for dx in (-5, 5):
            pygame.draw.circle(b,farbe,(x+dx-5,y-4),5,2)
            pygame.draw.circle(b,farbe,(x+dx+5,y-4),5,2)
            pygame.draw.lines(b,farbe,False,[(x+dx-10,y-2),(x+dx,y+12),(x+dx+10,y-2)],2)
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


def _grossbild_zeichnen(a, typ, farbe):
    d, b = a.darstellung, a.zeichenflaeche
    r = _GROSSBILD
    pygame.draw.polygon(b, _TINTENBLAU, _ecken(r.move(0,3), 27))
    datei = kostuem_bilddatei(typ, aktives_kostuem(a.speicherung.daten, typ), gross=True)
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
    _grossbild_zeichnen(a, typ, farbe)
    bindungsstufe = bindung_stufe(daten,typ)
    hinweis = _sprache(a, f"Bindungsstufe {bindungsstufe}/3", f"Bond rank {bindungsstufe}/3")
    if begegnung_verfuegbar(daten,typ):
        hinweis += _sprache(a," · Neue Begegnung", " · New encounter")
    elif kostuem_aktiv(daten,typ):
        hinweis += _sprache(a," · Individuelles Kostüm aktiv", " · Signature outfit equipped")
    elif kostuem_frei(daten,typ):
        hinweis += _sprache(a," · Kostüm freigeschaltet", " · Outfit unlocked")
    _taste(a, HELDEN_BINDUNG, _sprache(a,"Bindungen & Begegnungen", "Bonds & encounters"),
           "bindung", farbe, True, zweite_zeile=hinweis)
    _fit(d,b,t(f"figur.{typ}"),(51,109),480,50,_GOLDLICHT)
    _fit(d,b,t(f"figur.rolle.{typ}"),(54,168),480,22,farbe)
    # Vertrautheit ist erzählerisch und nicht an Charakter-EP gekoppelt.
    from spiel.haven_gruesse import begruessung
    from spiel.havenatmosphaere import havenatmosphaere
    phase=havenatmosphaere(a.zeit,a.reduziert,getattr(a,"_haven_tageszeit",None)).phase
    d.text_umgebrochen(b, begruessung(daten,typ,a.sprache.sprache,phase,
                       0 if a.reduziert else int(a.zeit//18)%2), (54,202), 488, 18, WEISS)
    pygame.draw.line(b, (113,151,179), (56,267), (545,267), 1)
    # Charakter-EP und die erzählerische Bindungsstufe sind unabhängige Werte.
    _fit(d,b,t("sammlung.band",xp=xp),(55,279),345,20,GOLD)
    _fit(d,b,t("profil.rang",stufe=stufe),(490,292),106,20,WEISS,True)
    balken = pygame.Rect(55, 313, 490, 10)
    d.fortschrittsbalken(b,balken,stand/ziel,farbe)
    _fit(d,b,t("sammlung.rangfortschritt",stand=stand,ziel=ziel),(55,329),242,15,_MOND)
    _fit(d,b,t("sammlung.rahmen",name=t("rahmen."+str(rahmen_stufe(xp)))),(425,338),234,14,_MOND,True)
    _fit(d,b,t("talent.aktiv_hilfe"),(55,351),490,13,_MOND)
    _taste(a, HELDEN_TALENT, t("talent.titel"), "talent", GOLD, True,
           zweite_zeile=t("talent.punkte",punkte=talentpunkte(daten,typ)))
    _taste(a, HELDEN_STORY,t("story.titel"),"buch",(146,196,231))
    varianten = kostuem_varianten(typ)
    anzahl = sum(kostuem_verfuegbar(daten, typ, v) for v in varianten)
    _taste(a, HELDEN_KOSTUEM, _sprache(a, f"Kostüme ({anzahl}/{len(varianten)}) · K", f"Outfits ({anzahl}/{len(varianten)}) · K"),
           "kostuem", (146,196,231))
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
    _fit(d,b,_sprache(a,"T: Talente · B: Bindung","T: Talents · B: Bonds"),(1157,605),190,13,_MOND,True)
    _taste(a,HELDEN_ZURUECK,t("menue.zurueck"),"zurueck",GOLD)


def garderobe_oeffnen(a, rueckkehr="sammlung", saisonal=False):
    """Die aktuell angelegte Kleidung markieren, nie durch Öffnen ändern."""
    aktiv = aktives_kostuem(a.speicherung.daten, a.sammlung_fokus)
    varianten = kostuem_varianten(a.sammlung_fokus)
    a.garderobe_fokus = len(varianten)-1 if saisonal and len(varianten)>3 else varianten.index(aktiv)
    a.garderobe_rueckkehr = rueckkehr
    a.garderobe_status = None
    a.garderobe_wechsel_zeit = None
    a.screen = "garderobe"


def _garderobe_anlegen(a, index):
    """Exakte Auswahl statt Umschaltschalter; gesperrte Vorschauen sind sicher."""
    typ = a.sammlung_fokus
    varianten = kostuem_varianten(typ)
    if not 0 <= index < len(varianten):
        return
    a.garderobe_fokus = index
    variante = varianten[index]
    vorher = aktives_kostuem(a.speicherung.daten, typ)
    try:
        erfolgreich = a.speicherung.kostuem_waehlen(typ, variante)
    except OSError:
        a.garderobe_status = "speicherfehler"
        return
    if not erfolgreich:
        a.garderobe_status = "gesperrt"
        return
    a.darstellung.kostueme_aus_spielstand(a.speicherung.daten)
    a.garderobe_status = "angelegt"
    if vorher != variante:
        a.garderobe_wechsel_zeit = a.zeit
        a.audio.spiele("auswahl")


def garderobe_taste(a, taste):
    """Pfeile zur Auswahl, Eingabe oder Ziffern zum Anlegen, Escape zurück."""
    if taste in (pygame.K_ESCAPE, pygame.K_k):
        a.screen = getattr(a,"garderobe_rueckkehr","sammlung")
    elif taste == pygame.K_TAB:
        a._sprache_wechseln("en" if a.sprache.sprache == "de" else "de")
    elif taste in (pygame.K_LEFT, pygame.K_RIGHT):
        a.garderobe_fokus = (a.garderobe_fokus + (-1 if taste == pygame.K_LEFT else 1)) % len(kostuem_varianten(a.sammlung_fokus))
        a.garderobe_status = None
    elif taste in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
        _garderobe_anlegen(a, a.garderobe_fokus)
    elif taste in (pygame.K_1, pygame.K_2, pygame.K_3):
        _garderobe_anlegen(a, taste - pygame.K_1)
    elif taste == pygame.K_4 and len(kostuem_varianten(a.sammlung_fokus)) > 3:
        if a.garderobe_fokus == 3:
            _garderobe_anlegen(a, 3)
        else:
            a.garderobe_fokus = 3
            a.garderobe_status = None


def garderobe_klick(a, maus):
    if GARDEROBE_ZURUECK.collidepoint(maus):
        a.screen = getattr(a,"garderobe_rueckkehr","sammlung")
    elif GARDEROBE_SPRACHE.collidepoint(maus):
        a._sprache_wechseln("en" if a.sprache.sprache == "de" else "de")
    elif len(kostuem_varianten(a.sammlung_fokus)) > 3 and GARDEROBE_SAISON.collidepoint(maus):
        a.garderobe_fokus = 0 if a.garderobe_fokus == 3 else 3
        a.garderobe_status = None
    elif a.garderobe_fokus == 3:
        if GARDEROBE_SAISON_ANLEGEN.collidepoint(maus):
            _garderobe_anlegen(a, 3)
    else:
        for index, rect in enumerate(GARDEROBE_KARTEN):
            if rect.collidepoint(maus):
                _garderobe_anlegen(a, index)
                return


def _garderobe_name(a, variante):
    if variante == "standard":
        return _sprache(a, "Standardkleidung", "Standard outfit")
    if variante == "fest":
        return _sprache(a, "Festtagskostüm", "Festival outfit")
    if variante.startswith("festival_"):
        return _sprache(a, *festival_kostuem(variante[9:], a.sammlung_fokus)[1])
    return GEFAEHRTEN[a.sammlung_fokus].kostuem[0 if a.sprache.sprache == "de" else 1]


def _garderobe_saison_zeichnen(a, variante):
    """Exklusive, großformatige Vorschau in einer eigenen Garderobenseite."""
    d,b,t = a.darstellung,a.zeichenflaeche,a.uebersetzung
    typ = a.sammlung_fokus
    daten = a.speicherung.daten
    saison = variante[9:]
    aktiv = aktives_kostuem(daten,typ)==variante
    frei = kostuem_verfuegbar(daten,typ,variante)
    stand = festival_fortschritt(daten,saison)
    farbe = FARBEN_FIGUREN[typ]
    rand = (121,237,181) if aktiv else GOLD
    bildr = pygame.Rect(83,155,440,440)
    _rahmen(b,bildr.inflate(14,14),rand,True)
    datei = kostuem_bilddatei(typ,variante,gross=True)
    original = d._originalbild(datei)
    if original is not None and datei.endswith(".webp"):
        # Das neue hochformatige Kostüm vollständig und unverzerrt zeigen.
        bildgroesse = original.get_rect().fit(bildr)
        bildgroesse.center = bildr.center
        d.bild(b,datei,bildgroesse)
    elif not d.ausschnitt(b,datei,bildr):
        d.portraet(b,bildr,typ,reduziert=True,standardkleidung=True)
    pygame.draw.rect(b,rand,bildr,2)
    if not frei:
        schatten = pygame.Surface(bildr.size,pygame.SRCALPHA)
        schatten.fill((7,13,39,65));b.blit(schatten,bildr)
    _rahmen(b,pygame.Rect(550,150,650,460),rand,True)
    _fit(d,b,_sprache(a,"Saisonkollektion · exklusiv", "Seasonal collection · exclusive"),(568,173),614,21,GOLD)
    _fit(d,b,_garderobe_name(a,variante),(568,212),614,36,farbe)
    _fit(d,b,t("saison."+saison),(568,263),614,22,WEISS)
    hinweis = (_sprache(a,"Für dieses Entwicklerprofil kosmetisch freigeschaltet. Die Festetappen und ihre Belohnungen bleiben unverändert.","Cosmetically unlocked for this developer profile. Festival stages and rewards are unchanged.")
               if daten.get("entwickler_designs") and stand < 3 else
               _sprache(a,"Schließe alle drei Etappen dieses Festes ab, um das individuelle Kostüm dauerhaft zu erhalten. Es ist rein kosmetisch und jederzeit wechselbar.","Complete all three stages of this festival to unlock this unique outfit permanently. It is cosmetic only and can be changed anytime."))
    d.text_umgebrochen(b,hinweis,(568,310),613,21,WEISS)
    d.fortschrittsbalken(b,pygame.Rect(568,414,614,13),stand/3,farbe)
    _fit(d,b,_sprache(a,f"Etappen abgeschlossen: {stand}/3",f"Stages completed: {stand}/3"),(568,441),614,18,WEISS)
    status = _sprache(a,"Angelegt","Equipped") if aktiv else _sprache(a,"Freigeschaltet","Unlocked") if frei else _sprache(a,"Noch gesperrt","Still locked")
    _fit(d,b,status,(875,503),614,21,rand if frei else WEISS,True)
    if aktiv and not a.reduziert and a.garderobe_wechsel_zeit is not None:
        vergangen = a.zeit-a.garderobe_wechsel_zeit
        if 0<=vergangen<0.7:
            for i in range(10):
                winkel = i*math.tau/10
                radius=35+135*vergangen
                _funkeln(b,(round(bildr.centerx+math.cos(winkel)*radius),round(bildr.centery+math.sin(winkel)*radius)),max(2,round(10*(1-vergangen/.7))),_GOLDLICHT)
    text = _sprache(a,"Angelegt", "Equipped") if aktiv else _sprache(a,"Jetzt anlegen (Enter)","Equip now (Enter)") if frei else _sprache(a,"Schließe das Festival ab", "Complete the festival")
    d.taste(b,GARDEROBE_SAISON_ANLEGEN,text,a._hover(GARDEROBE_SAISON_ANLEGEN) or frei,not frei,groesse=22)


def zeichne_garderobe(a):
    """Kostüm-Karten direkt über dem Portal; Bilder und Zustände sind live."""
    d, b = a.darstellung, a.zeichenflaeche
    daten = a.speicherung.daten
    typ = a.sammlung_fokus
    farbe = FARBEN_FIGUREN[typ]
    aktiv = aktives_kostuem(daten, typ)
    # Das Portal bleibt als gedimmter Kontext hinter der neuen Auswahl sichtbar.
    zeichne_helden(a)
    schatten = pygame.Surface((BREITE, HOEHE), pygame.SRCALPHA)
    schatten.fill((4, 12, 31, 205))
    b.blit(schatten, (0, 0))
    _rahmen(b, pygame.Rect(45, 80, 1190, 620), GOLD, True)
    a._sprache_taste()
    _fit(d, b, _sprache(a, "Garderobe", "Wardrobe") + " · " + a.uebersetzung(f"figur.{typ}"),
         (70, 96), 795, 33, _GOLDLICHT)
    _fit(d, b, _sprache(a, "Klicke zum Anlegen · Pfeiltasten + Enter", "Click to equip · Arrow keys + Enter"),
         (1003, 117), 410, 16, WEISS, True)
    varianten=kostuem_varianten(typ)
    saisonal=len(varianten)>3
    saisonseite=saisonal and a.garderobe_fokus == 3
    if saisonseite:
        _garderobe_saison_zeichnen(a,varianten[3])
    for index, (variante, rect) in enumerate(zip(KOSTUEM_VARIANTEN, GARDEROBE_KARTEN) if not saisonseite else ()):
        frei = kostuem_verfuegbar(daten, typ, variante)
        angelegt = variante == aktiv
        bestaetigt = (121, 237, 181)
        # Fokus und angelegte Kleidung sind optisch getrennte Zustände.
        rand = bestaetigt if angelegt else GOLD if a.garderobe_fokus == index else CYAN if a._hover(rect) else farbe
        _rahmen(b, rect, rand, angelegt or a.garderobe_fokus == index, not frei)
        bildr = pygame.Rect(rect.x+13, rect.y+13, rect.w-26, 331)
        datei = kostuem_bilddatei(typ, variante, gross=True)
        if not d.ausschnitt(b, datei, bildr):
            d.portraet(b,bildr,typ,reduziert=True,standardkleidung=True)
        pygame.draw.rect(b, rand, bildr, 2, border_radius=4)
        if not frei:
            # Gesperrte Kleidung bleibt als Vorschau sichtbar, aber klar inaktiv.
            dunkler = pygame.Surface(bildr.size, pygame.SRCALPHA)
            dunkler.fill((9,18,40,90))
            b.blit(dunkler, bildr)
        if angelegt:
            badge = pygame.Rect(bildr.x+9, bildr.y+9, 127, 31)
            _rahmen(b, badge, bestaetigt)
            _icon(b,"haken",(badge.x+16,badge.centery),bestaetigt)
            _fit(d,b,_sprache(a,"Angelegt","Equipped"),(badge.x+31,badge.y+7),90,15,bestaetigt)
            # Kurzer Lichtimpuls bei der Auswahl; keine Bewegung bei reduzierten Effekten.
            wechselzeit = a.garderobe_wechsel_zeit
            if not a.reduziert and wechselzeit is not None:
                vergangen = a.zeit-wechselzeit
                if 0 <= vergangen < 0.7:
                    for j in range(10):
                        winkel = j*math.tau/10
                        radius = 30+90*vergangen
                        x = round(bildr.centerx + math.cos(winkel)*radius)
                        y = round(bildr.centery + math.sin(winkel)*radius)
                        _funkeln(b,(x,y),max(2,round(10*(1-vergangen/.7))),_GOLDLICHT)
        _fit(d,b,_garderobe_name(a,variante),(rect.centerx,rect.y+365),rect.w-26,24,WEISS,True)
        if variante == "standard":
            status = _sprache(a,"Immer verfügbar","Always available")
        elif variante == "fest":
            if frei and daten.get("entwickler_designs") and daten["figuren_xp"][str(typ)] < 90:
                status = _sprache(a,"Entwicklerfreigabe","Developer unlock")
            else:
                status = _sprache(a,"Freigeschaltet durch Charakter-EP","Unlocked through character XP") if frei else _sprache(a,"Ab 90 Charakter-EP","Requires 90 character XP")
        else:
            status = _sprache(a,"Individuelles Bindungskostüm","Signature bond outfit") if frei else _sprache(a,"Nach 2 gemeinsamen Momenten","After 2 shared moments")
        _fit(d,b,status,(rect.centerx,rect.y+397),rect.w-28,16,_MOND,True)
        taste = pygame.Rect(rect.x+14,rect.bottom-46,rect.w-28,34)
        text = _sprache(a,"Angelegt","Equipped") if angelegt else _sprache(a,"Anlegen","Equip") if frei else _sprache(a,"Gesperrt","Locked")
        _rahmen(b,taste,bestaetigt if angelegt else CYAN if frei else (125,141,161),frei and not angelegt,not frei)
        _fit(d,b,f"{index+1} · {text}",taste.center,taste.w-20,18,bestaetigt if angelegt else WEISS,True)

    status = getattr(a,"garderobe_status",None)
    if status == "angelegt":
        meldung = _sprache(a,"Kostüm gespeichert. Alle Avatare werden aktualisiert.","Outfit saved. All avatars updated.")
        statusfarbe = (121,237,181)
    elif status == "gesperrt":
        meldung = _sprache(a,"Dieses Kostüm ist noch nicht freigeschaltet.","This outfit has not been unlocked yet.")
        statusfarbe = GOLD
    elif status == "speicherfehler":
        meldung = _sprache(a,"Speichern fehlgeschlagen. Kostüm blieb unverändert.","Save failed. Outfit unchanged.")
        statusfarbe = (255,151,151)
    else:
        meldung = _sprache(a,"Story und Spielfeld behalten die Standardkleidung.","Story and board retain the standard outfit.")
        statusfarbe = _MOND
    _fit(d,b,meldung,(72,650),630 if saisonal else 930,19,statusfarbe)
    if saisonal:
        text = _sprache(a,"Normale Kostüme", "Core outfits") if saisonseite else _sprache(a,"Saisonkostüm ansehen (4)", "View seasonal outfit (4)")
        _taste(a,GARDEROBE_SAISON,text,"kostuem",GOLD,True)
    _taste(a, GARDEROBE_ZURUECK, a.uebersetzung("menue.zurueck"), "zurueck", GOLD, True)


# Die bisherigen Aufrufer behalten ihre Bezeichnung und erhalten dasselbe Portal.
zeichne_sammlung = zeichne_helden
