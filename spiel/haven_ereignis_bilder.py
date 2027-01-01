"""Original illustrierte Zweier-Aktionen an festen Plätzen in Astral Haven.

Die Ereignisbilder sind getrennt von Dialog, Freischaltung und Eingabesteuerung.
Ein Paar teilt zwei gezeichnete Körperposen mit gemeinsamem Maßstab und festem
Fußanker. Es werden weder zusätzliche Einzelfiguren erzeugt noch Requisiten an
wandernde Chibis angeheftet. Der Aufrufer kann bei fehlenden Medien beide
individuellen Helden wieder normal zeichnen.
"""
from functools import lru_cache
import math

import numpy as np
import pygame


EREIGNIS_DATEIEN = ("haven_ereignisse_wasser_garten.png",
                    "haven_ereignisse_training_laternen.png")
# Logische Bildschirmpixel auf der stabilen Inselbühne, nicht in der Kameraebene.
# 0: Brunnenpromenade, 1: Blütenufer, 2: Rathaus-Vorplatz,
# 3: gepflasterter Mondmarkt-Vorplatz. Alle Fußanker liegen auf der Stadtoberfläche.
EREIGNIS_ANKER = ((570, 390), (520, 365), (640, 227), (390, 469))
_GRUPPE_GROESSE = (98, 60)


def _index_gueltig(index):
    return isinstance(index, int) and 0 <= index < len(EREIGNIS_ANKER)


def ereignis_rechteck(index):
    """Die mit der Szene verknüpfte konstante Klickzone (inkl. Kontaktschatten)."""
    if not _index_gueltig(index):
        return pygame.Rect(0, 0, 0, 0)
    x, y = EREIGNIS_ANKER[index]
    return pygame.Rect(x - 52, y - 62, 104, 68)


@lru_cache(maxsize=16)
def _gruppenbilder(d, index):
    """Importiert genau zwei Alpha-Keyposes der gewählten Zweieraktion.

    Beide Bilder werden nur einmal zugeschnitten, gemeinsam skaliert und an
    derselben Fußlinie ausgerichtet. Das Originalmedium bleibt unverändert.
    """
    if not _index_gueltig(index):
        return None
    atlas = d._originalbild(EREIGNIS_DATEIEN[index // 2])
    if atlas is None or min(atlas.get_size()) < 160 or not atlas.get_masks()[3]:
        return None
    w, h = atlas.get_size()
    zeile = index % 2
    y0, y1 = round(h * zeile / 2), round(h * (zeile + 1) / 2)
    quellen = []
    for spalte in range(2):
        x0, x1 = round(w * spalte / 2), round(w * (spalte + 1) / 2)
        zelle = atlas.subsurface((x0, y0, x1 - x0, y1 - y0))
        rahmen = zelle.get_bounding_rect(min_alpha=96)
        if rahmen.w < 16 or rahmen.h < 16:
            return None
        # Auch eine beschädigte, versehentlich deckende Atlasdatei ist kein
        # Ersatz für die originalen Figuren (keine sichtbaren Bildrechtecke).
        if rahmen.w == zelle.get_width() and rahmen.h == zelle.get_height():
            return None
        r = rahmen.inflate(4, 4).clip(zelle.get_rect())
        bild = zelle.subsurface(r).copy()
        alpha = pygame.surfarray.pixels_alpha(bild)
        alpha[:] = np.clip((alpha.astype(np.int32) - 48) * 255 // 207, 0, 255).astype(np.uint8)
        del alpha
        quellen.append(bild)
    breite, hoehe = _GRUPPE_GROESSE
    faktor = min((breite - 2) / max(b.get_width() for b in quellen),
                 (hoehe - 2) / max(b.get_height() for b in quellen))
    bilder = []
    for quelle in quellen:
        groesse = tuple(max(1, round(n * faktor)) for n in quelle.get_size())
        pose = pygame.transform.smoothscale(quelle, groesse)
        z = pygame.Surface(_GRUPPE_GROESSE, pygame.SRCALPHA)
        z.blit(pose, pose.get_rect(midbottom=(breite // 2, hoehe)))
        bilder.append(z)
    return tuple(bilder)


def ereignis_verfuegbar(d, index):
    """Nur vollständige Original-Posenpaare ersetzen die einzelnen Figuren."""
    return _index_gueltig(index) and _gruppenbilder(d, index) is not None


# Je nach Tätigkeit unterschiedliche Taktung: konzentrierte Magie, längere
# Pflege, kurze freundliche Sparring-Geste und langsames Laternenheben.
_POSE_FENSTER = ((4.8, 2.45, 4.1), (6.2, 3.1, 5.35),
                 (3.4, 1.8, 2.5), (5.9, 3.25, 5.0))


def _pose_index(index, zeit, bewegt):
    if not bewegt:
        return 0
    periode, beginn, ende = _POSE_FENSTER[index]
    phase = max(0., zeit) % periode
    return int(beginn <= phase < ende)


@lru_cache(maxsize=32)
def _pose_maske(bild):
    return pygame.mask.from_surface(bild, 96)


def ereignis_klick(d, index, zeit, maus, bewegt):
    """Nur sichtbare Figurenpixel treffen, nicht freie Teile des Gruppenrects.

    Vor allem auf dem Rathaus-Vorplatz blockiert so kein transparenter
    Randstreifen die reguläre Stadtgebäude-Bedienung.
    """
    if not ereignis_verfuegbar(d, index):
        return False
    bild = _gruppenbilder(d, index)[_pose_index(index, zeit, bewegt)]
    r = bild.get_rect(midbottom=EREIGNIS_ANKER[index])
    if not r.collidepoint(maus):
        return False
    return bool(_pose_maske(bild).get_at((maus[0] - r.x, maus[1] - r.y)))


@lru_cache(maxsize=80)
def _beleuchtete_pose(bild, ton):
    if ton == (255, 255, 255):
        return bild
    kopie = bild.copy()
    kopie.fill(ton, special_flags=pygame.BLEND_RGB_MULT)
    return kopie


@lru_cache(maxsize=4)
def _kontaktschatten(index):
    """Zwei kleine weiche Bodenellipse statt einer schwebenden Gruppenfläche."""
    s = pygame.Surface((_GRUPPE_GROESSE[0], 10), pygame.SRCALPHA)
    for x in (24, 74):
        pygame.draw.ellipse(s, (7, 23, 39, 43), (x - 19, 0, 38, 9))
        pygame.draw.ellipse(s, (7, 23, 39, 70), (x - 15, 2, 30, 6))
    return s


@lru_cache(maxsize=1)
def _effektebene():
    return pygame.Surface((104, 68), pygame.SRCALPHA)


def _glanz(s, x, y, farbe, alpha, radius=2):
    """Ein winziger, weicher Lichtsplitter mit hellem Kern."""
    x, y = round(x), round(y)
    alpha = max(0, min(255, round(alpha)))
    pygame.draw.circle(s, (*farbe, alpha // 3), (x, y), radius + 1)
    pygame.draw.circle(s, (*farbe, alpha), (x, y), 1)


def _aktions_effekte(s, index, phase, pose, bewegung):
    """Gezielte Bewegungsakzente an Händen, sprießender Pflanze oder Laternen.

    Die großen körperlichen Bewegungen kommen aus den Original-Keyposes.
    Mikropartikel verdecken weder Gesichter noch die Silhouetten. Alles bleibt
    innerhalb der Ereignis-Klickzone; keine konkurrierende Vollbildanimation.
    """
    if not bewegung:
        return
    if index == 0:
        # Das Kristallwasser bewegt sich bewusst nur in der Handlücke.
        for i in range(5):
            p = (phase * .73 + i / 5) % 1
            x = 52 + math.sin(p * math.pi) * (10 if i % 2 else -10)
            y = (36 if pose else 42) - p * 13
            _glanz(s, x, y, (158, 238, 255), 170 * math.sin(p * math.pi))
    elif index == 1:
        # Kurze Wassertröpfchen zur real gepflanzten Blume am Boden.
        if pose:
            for i in range(4):
                p = (phase * 1.22 + i / 4) % 1
                x = 43 + p * 12
                y = 44 + p * p * 15
                _glanz(s, x, y, (136, 211, 245), 155 * math.sin(p * math.pi), 1)
        else:
            p = (phase * .7) % 1
            _glanz(s, 54, 53 - p * 6, (200, 247, 176), 130 * math.sin(p * math.pi), 1)
    elif index == 2:
        # Nur ein kurzer, spielerischer Treffpunkt beider Magieelemente.
        # Die beiden bewegen sich in der zweiten Originalpose tatsächlich.
        for i in range(4):
            p = (phase * 1.2 + i / 4) % 1
            richtung = 1 if i % 2 else -1
            x = 52 + richtung * (3 + 9 * p)
            y = 33 - 9 * p + math.sin(p * math.pi * 2 + i) * 2
            farbe = (255, 219, 143) if richtung < 0 else (255, 172, 116)
            staerke = (180 if pose else 90) * math.sin(p * math.pi)
            _glanz(s, x, y, farbe, staerke)
    else:
        # Warme Laternenfünkchen steigen nur wenige Pixel aus den gehaltenen
        # Laternen, nicht als zusätzliche losgelöste Requisiten um die Helden.
        for i in range(6):
            p = (phase * .58 + i / 6) % 1
            x = (36 if i % 2 == 0 else 68) + math.sin(p * math.pi + i) * 4
            y = (33 if pose else 40) - 10 * p
            _glanz(s, x, y, (255, 215, 143), 145 * math.sin(p * math.pi), 1)


def ereignis_zeichnen(d, b, atmos, index, zeit):
    """Zeichnet ein vorhandenes Ereignis und meldet Erfolg, andernfalls False.

    ``zeit`` ist die nicht blockierende lokale Ereigniszeit in Sekunden. Das
    Licht folgt der Stadtatmosphäre, reduzierte Bewegung friert die Pose ein.
    Keine Mutation von Spielzustand oder Profil, keine laufenden Timer.
    """
    if not ereignis_verfuegbar(d, index):
        return False
    x, y = EREIGNIS_ANKER[index]
    pose = _pose_index(index, zeit, atmos.bewegung)
    ton = tuple(min(255, round((c + (255 - c) * .39 * atmos.nacht) / 8) * 8)
                for c in atmos.ton)
    bild = _beleuchtete_pose(_gruppenbilder(d, index)[pose], ton)
    schatten = _kontaktschatten(index)
    b.blit(schatten, schatten.get_rect(midbottom=(x, y + 5)))
    b.blit(bild, bild.get_rect(midbottom=(x, y)))
    if atmos.bewegung:
        s = _effektebene()
        s.fill((0, 0, 0, 0))
        _aktions_effekte(s, index, max(0., zeit), pose, True)
        b.blit(s, ereignis_rechteck(index).topleft)
    return True
