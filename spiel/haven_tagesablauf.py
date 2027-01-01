"""Rein visuelle, individuelle Tagesabläufe für Astral Haven.

Die bisherige Tagespose bleibt unverändert. Morgens, abends und nachts
werden alternative transparente Aktionsillustrationen am festen Fußanker
der jeweiligen Figur dargestellt. Ein fehlender oder fehlerhafter Atlas
lässt die bisherigen Originalsprites weiter funktionieren.
"""
from functools import lru_cache
import math

import numpy as np
import pygame

from spiel.havenleben import aktivitaet_text, gefaehrten_aktionsbild, _requisite


TAGESATLANTEN = {
    "morgen": "haven_tagesablauf_morgen.png",
    "abend": "haven_tagesablauf_abend.png",
    "nacht": "haven_tagesablauf_nacht.png",
}
# Die Maße halten Figuren und integrierte Requisiten in der bisherigen
# individuellen Hitbox, auch wenn sie sitzen oder die Arme ausbreiten.
_BREITE, _HOEHE = 58, 60

AKTIVITAETEN = {
    "morgen": (
        ("Am Wasser meditieren", "Meditating by the water"),
        ("Die Morgenlektüre genießen", "Enjoying her morning reading"),
        ("Blumensetzlinge pflanzen", "Planting flower seedlings"),
        ("Eine ruhige Teepause machen", "Taking a quiet tea break"),
        ("Schwerttechniken üben", "Practicing sword techniques"),
        ("Junge Pflanzen bewässern", "Watering young plants"),
        ("Den Phönix auf dem Arm begrüßen", "Greeting the phoenix on his arm"),
    ),
    "abend": (
        ("Den Sonnenuntergang genießen", "Enjoying the sunset"),
        ("Den Abendhimmel beobachten", "Watching the evening sky"),
        ("Eine Festlaterne vorbereiten", "Preparing a festive lantern"),
        ("Ein Mondritual durchführen", "Performing a moon ritual"),
        ("Sich nach dem Training ausruhen", "Resting after training"),
        ("Duftenden Kräutertee zubereiten", "Preparing herbal tea"),
        ("Sich am kleinen Feuer wärmen", "Warming up by a small fire"),
    ),
    "nacht": (
        ("Meereslicht in einer Muschel hüten", "Keeping sea-light in a shell"),
        ("Die Kristallmagie erforschen", "Researching crystal magic"),
        ("Die Blütenlaterne zum Leuchten bringen", "Lighting the blossom lantern"),
        ("Eine Sternkarte lesen", "Reading a star chart"),
        ("Die Nachtwache übernehmen", "Taking the night watch"),
        ("Leuchtende Heilkräuter begutachten", "Inspecting luminous herbs"),
        ("Den kleinen Phönix zur Ruhe bringen", "Settling the little phoenix"),
    ),
}


def tagesablauf_text(typ, sprache, phase):
    """Die Tätigkeitszeile entspricht der gezeigten Tagesphase."""
    if type(typ) is not int or not 0 <= typ < 7:
        return ""
    if phase not in AKTIVITAETEN:
        return aktivitaet_text(typ, sprache, phase)
    return AKTIVITAETEN[phase][typ][0 if sprache == "de" else 1]


def _zelle(atlas, typ):
    """Importiert einen transparenten 4×2-Atlas ohne Änderung der Quelle."""
    if atlas is None or min(atlas.get_size()) < 128 or not atlas.get_masks()[3]:
        return None
    w, h = atlas.get_size()
    sp, ze = typ % 4, typ // 4
    x0, x1 = round(w * sp / 4), round(w * (sp + 1) / 4)
    y0, y1 = round(h * ze / 2), round(h * (ze + 1) / 2)
    s = atlas.subsurface((x0, y0, x1 - x0, y1 - y0))
    r = s.get_bounding_rect(min_alpha=96)
    if r.w < 16 or r.h < 16 or (r.w == s.get_width() and r.h == s.get_height()):
        return None
    bild = s.subsurface(r.inflate(4, 4).clip(s.get_rect())).copy()
    # Analog zu den bereits bestehenden Haven-Atlasimporten werden fast
    # transparente Außenschatten unterdrückt. Das PNG bleibt original.
    alpha = pygame.surfarray.pixels_alpha(bild)
    alpha[:] = np.clip((alpha.astype(np.int32) - 48) * 255 // 207, 0, 255).astype(np.uint8)
    del alpha
    return bild


def _am_boden(bild, max_w, max_h):
    """Zentriert das Sprite auf festem, transparentem Canvas am Boden."""
    w, h = bild.get_size()
    faktor = min(max_w / w, max_h / h)
    pose = pygame.transform.smoothscale(bild, (max(1, round(w * faktor)), max(1, round(h * faktor))))
    return pose


@lru_cache(maxsize=42)
def _atlaspose(d, typ, phase):
    atlas = d._originalbild(TAGESATLANTEN[phase])
    bild = _zelle(atlas, typ)
    if bild is None:
        return None
    # Sitzende Szenen wirken nicht unnatürlich größer als die stehenden
    # Gefährten. Breite und Höhe bleiben in allen Phasen gleich begrenzt.
    sitzend = (phase == "morgen" and typ in (0, 2, 3, 5)
               or phase == "abend" and typ in (0, 4, 5, 6)
               or phase == "nacht" and typ in (3, 5, 6))
    pose = _am_boden(bild, _BREITE - 4, 48 if sitzend else _HOEHE - 2)
    ziel = pygame.Surface((_BREITE, _HOEHE), pygame.SRCALPHA)
    ziel.blit(pose, pose.get_rect(midbottom=(_BREITE // 2, _HOEHE)))
    return ziel


def _diamant(b, x, y, farbe, r=3):
    pygame.draw.polygon(b, farbe, ((x, y-r), (x+r-1, y), (x, y+r), (x-r+1, y)))


def _laterne(b, x, y, f):
    pygame.draw.rect(b, (104, 67, 45, 255), (x-4, y-6, 8, 11), border_radius=2)
    pygame.draw.rect(b, (*f, 245), (x-3, y-4, 6, 7), border_radius=1)
    pygame.draw.line(b, (255, 227, 154, 255), (x-4, y-6), (x+4, y-6), 2)
    pygame.draw.arc(b, (234, 194, 132, 255), (x-3, y-10, 6, 6), 0, math.pi, 1)


def _tee(b, x, y, f):
    pygame.draw.ellipse(b, (82, 48, 36, 155), (x-12, y-2, 22, 4))
    pygame.draw.ellipse(b, (*f, 255), (x-8, y-8, 12, 8))
    pygame.draw.circle(b, (*f, 255), (x-2, y-9), 2)
    pygame.draw.arc(b, (249, 235, 203, 255), (x+2, y-7, 7, 6), -1.5, 1.5, 2)
    pygame.draw.polygon(b, (*f, 255), [(x-12, y-5), (x-7, y-7), (x-8, y-2)])
    pygame.draw.rect(b, (247, 232, 210, 255), (x+7, y-4, 5, 4), border_radius=1)


@lru_cache(maxsize=42)
def _ersatzpose(d, typ, phase):
    """Ein lesbarer Rückfall aus den vorhandenen Originalsprites.

    Die kleinen Ersatzrequisiten sind reine Runtime-Spielgrafik, kein
    bearbeitetes Illustrationsoriginal. Auch ein älteres Medienpaket
    erhält damit die Tagesabläufe. Bei komplett fehlenden Sprites darf
    der übergeordnete Renderer sein gewöhnliches Porträt beibehalten.
    """
    figur = gefaehrten_aktionsbild(d, typ, 0., False) if typ in (1, 5) else None
    if figur is None:
        figur = _zelle(d._originalbild("haven_chibis.png"), typ)
    if figur is None:
        return None
    bild = pygame.Surface((_BREITE, _HOEHE), pygame.SRCALPHA)
    # Sichtbare Figur seitlich, Requisiten dauerhaft in Bodennähe oder
    # an der Hand. Der Anker verschiebt sich dabei nicht zwischen Frames.
    figur = _am_boden(figur, 40, 54)
    bild.blit(figur, figur.get_rect(midbottom=(24, _HOEHE)))
    f = _FX_FARBEN[typ]
    x, y = 46, 49
    if phase == "abend" and typ in (0, 4) or phase == "morgen" and typ in (0, 3):
        if typ == 3:
            _tee(bild, x, 55, (172, 142, 228))
        else:
            pygame.draw.ellipse(bild, (*f, 180), (x-8, y+5, 15, 3))
            _diamant(bild, x, y+2, (*f, 220), 3)
    elif (phase, typ) in (("abend", 2), ("nacht", 2), ("nacht", 4)):
        _laterne(bild, x, 39, f)
    elif (phase, typ) == ("abend", 5):
        _tee(bild, x, 55, (129, 210, 162))
    elif (phase, typ) == ("abend", 1):
        pygame.draw.line(bild, (177, 108, 65), (x-6, 25), (x+6, 19), 4)
        pygame.draw.circle(bild, (255, 231, 154), (x+6, 19), 3, 1)
    elif (phase, typ) == ("abend", 6):
        pygame.draw.ellipse(bild, (98, 56, 38), (x-7, 54, 13, 5))
        pygame.draw.polygon(bild, (240, 126, 53), [(x, 43), (x+5, 54), (x-5, 54)])
        pygame.draw.polygon(bild, (255, 227, 144), [(x, 47), (x+2, 54), (x-2, 54)])
    elif (phase, typ) in (("nacht", 0), ("nacht", 1), ("abend", 3), ("nacht", 5)):
        _diamant(bild, x, 39, (*f, 255), 6)
        _diamant(bild, x-1, 37, (255, 252, 227, 255), 2)
    else:
        props = _requisite(d, typ)
        if props is not None:
            obj = _am_boden(props, 22, 23)
            bild.blit(obj, obj.get_rect(midbottom=(x, 59 if typ in (2, 5, 6) else 46)))
        else:
            _diamant(bild, x, 44, (*f, 235), 5)
    return bild


def tagesablauf_bild(d, typ, atmos):
    """Alternative Surface oder None für die unveränderte Tagesdarstellung."""
    if type(typ) is not int or not 0 <= typ < 7 or atmos.phase not in TAGESATLANTEN:
        return None
    return _atlaspose(d, typ, atmos.phase) or _ersatzpose(d, typ, atmos.phase)


@lru_cache(maxsize=180)
def _beleuchtet(bild, ton, atem):
    """Nur die obere Körperregion atmet leicht; der Boden bleibt unverändert.

    Die vollständig integrierten Illustrationsrequisiten werden nicht
    separat herumgetragen. Statische Unterkörper und Bodendetails werden
    niemals skaliert oder verschoben. Alle Frames teilen die Fußlinie.
    """
    ergebnis = bild.copy()
    if atem:
        # Seitliche Bewegung von maximal einem Pixel im obersten Bereich.
        # Der Versatz geht stufenlos zur unveränderten unteren Hälfte über.
        ergebnis.fill((0, 0, 0, 0))
        for y in range(_HOEHE):
            dx = round(atem * max(0., 1 - y / 30))
            ergebnis.blit(bild, (dx, y), (0, y, _BREITE, 1))
    if ton != (255, 255, 255):
        ergebnis.fill(ton, special_flags=pygame.BLEND_RGB_MULT)
    return ergebnis


_FX_FARBEN = ((118, 226, 255), (178, 229, 255), (255, 162, 206),
              (214, 175, 255), (255, 227, 150), (154, 238, 180),
              (255, 175, 112))


def _funke(b, x, y, f, r=1):
    x, y = round(x), round(y)
    pygame.draw.circle(b, (*f, 170), (x, y), r+1)
    pygame.draw.circle(b, (255, 247, 220, 245), (x, y), r)


def _aktivitaetseffekt(b, typ, phase, x, fuss, t):
    """Diskrete milieuspezifische Effekte, kein kreisendes Universal-Emoji."""
    f = _FX_FARBEN[typ]
    f2 = (235, 237, 230) if phase == "morgen" and typ == 3 or phase == "abend" and typ == 5 else f
    if (phase, typ) in (("morgen", 0), ("morgen", 5), ("nacht", 0)):
        # Tropfen / Wasserkringel am Boden.
        for i in range(3):
            p = (t*.8 + i/3) % 1
            _funke(b, x+12+8*math.sin(3*p+i), fuss-35+20*p, f)
        pygame.draw.ellipse(b, (*f, 100), (x+7, fuss-6, 19, 5), 1)
    elif (phase, typ) in (("morgen", 3), ("abend", 5), ("abend", 6)):
        # Teeduft bzw. Feuerflimmern steigt über der Requisite auf.
        for i in range(4):
            p = (t*.7+i/4)%1
            _funke(b, x+12+5*math.sin(p*4+i), fuss-14-23*p, f2)
    elif (phase, typ) == ("morgen", 4):
        # Kurzer schmaler Klingenglanz beim Trainingsschwung.
        p = (t*.65)%1
        if p < .65:
            winkel = -2.0+2.7*p
            punkte = [(round(x+math.cos(winkel+j*.16)*29),
                       round(fuss-27+math.sin(winkel+j*.16)*18)) for j in range(8)]
            pygame.draw.aalines(b, (*f, 170), False, punkte)
    elif (phase, typ) in (("morgen", 2), ("abend", 2), ("nacht", 2), ("nacht", 4)):
        # Blüten und einzelne Laternenfunken steigen langsam.
        for i in range(3):
            p=(t*.45+i/3)%1
            dx=12+7*math.sin(p*5+i)
            _funke(b,x+dx,fuss-16-29*p,f)
    elif (phase, typ) in (("morgen", 6), ("nacht", 6)):
        # Sanfte warme Phoenixfunken, kein extra Vogel am Körper.
        for i in range(3):
            p=(t*.72+i/3)%1
            _funke(b,x+14+9*math.sin(p*5+i),fuss-12-24*p,f)
    else:
        # Magie, Sternensuche, Kristalle oder ein ruhiges Funkeln.
        for i in range(3):
            p=t*(.8+typ*.05)+i*math.tau/3
            if math.sin(p*1.7)>-.5:
                _funke(b,x+21*math.cos(p),fuss-26+13*math.sin(p),f)


def tagesablauf_zeichnen(d, b, typ, x, fuss, atmos):
    """Zeichnet alternative Alltagspose, gibt False bei normalem Tag zurück."""
    bild = tagesablauf_bild(d, typ, atmos)
    if bild is None:
        return False
    # Farbquantisierung wie bei bisherigen Gefährten; keine dunklen
    # unlesbaren Figuren bei Nacht. Gecachte Lichtvarianten sind begrenzt.
    ton = tuple(min(255, round((c+(255-c)*.39*atmos.nacht)/8)*8) for c in atmos.ton)
    t = atmos.zeit if atmos.bewegung else 0.
    atem = round(math.sin(t*(.95+typ*.11))) if atmos.bewegung else 0
    pose = _beleuchtet(bild, ton, atem)
    b.blit(pose, pose.get_rect(midbottom=(x, fuss)))
    # Bei reduziertem Bewegungsmodus bleibt die alternative Illustration
    # erhalten, der komplette zeitabhängige Sekundäreffekt entfällt.
    if atmos.bewegung:
        ebene = pygame.Surface((68, 62), pygame.SRCALPHA)
        _aktivitaetseffekt(ebene, typ, atmos.phase, 34, 60, t)
        b.blit(ebene, ebene.get_rect(midbottom=(x, fuss+2)))
    return True
