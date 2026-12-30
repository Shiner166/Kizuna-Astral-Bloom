"""Gezeichnete Oberflaeche und eigenstaendige Figurenportraets."""

import math
import pygame
from functools import lru_cache
from spiel.ressourcen import pfad_zu_ressource
from spiel.bindungen import aktives_kostuem, kostuem_bilddatei

from spiel.sprache import Sprache

BREITE = 1280
HOEHE = 720
FARBEN_FIGUREN = (
    (65, 224, 242),
    (161, 220, 255),
    (255, 128, 188),
    (167, 139, 250),
    (255, 212, 119),
    (119, 239, 183),
    (255, 133, 122),
)
HAAR_FARBEN = (
    (32, 90, 150),
    (214, 235, 248),
    (193, 91, 145),
    (90, 67, 151),
    (42, 44, 63),
    (42, 139, 136),
    (176, 54, 65),
)
DUNKEL = (7, 23, 50)
NACHT = (12, 39, 78)
TUERKIS = (25, 200, 197)
CYAN = (96, 231, 255)
GOLD = (255, 212, 119)
WEISS = (238, 249, 255)


class Darstellung:
    """Enthaelt ausschliesslich Funktionen zum Zeichnen und Formatieren."""

    def __init__(self) -> None:
        self.zeit = 0.0
        self.reduziert = False
        self.kostueme=set()
        self.bindungskostueme=set()
        self.festivalkostueme={}
        self._schriften: dict[int, pygame.font.Font] = {}
        self._sterne = [
            (
                (index * 197 + 31) % BREITE,
                (index * 113 + 17) % HOEHE,
                1 + index % 3,
                index * 0.73,
            )
            for index in range(48)
        ]

    def kostueme_aus_spielstand(self, daten: dict) -> None:
        """Avatar, Heldenkarten, Begegnungen und weitere Porträts synchronisieren."""
        aktive = tuple(aktives_kostuem(daten, typ) for typ in range(7))
        self.kostueme = {typ for typ, variante in enumerate(aktive) if variante == "fest"}
        self.bindungskostueme = {typ for typ, variante in enumerate(aktive) if variante == "bindung"}
        self.festivalkostueme = {typ: variante for typ, variante in enumerate(aktive) if variante.startswith("festival_")}

    def portraet_datei(self, typ: int, standardkleidung: bool = False) -> str:
        """Eindeutiges, fehlertolerantes Porträt für die aktuelle Auswahl."""
        variante = "standard"
        if not standardkleidung:
            if typ in self.festivalkostueme:
                variante = self.festivalkostueme[typ]
            elif typ in self.bindungskostueme:
                variante = "bindung"
            elif typ in self.kostueme:
                variante = "fest"
        datei = kostuem_bilddatei(typ, variante)
        return datei if variante == "standard" or self._originalbild(datei) is not None else f"figur_{typ}.jpg"

    def schrift(self, groesse: int) -> pygame.font.Font:
        if groesse not in self._schriften:
            self._schriften[groesse] = pygame.font.SysFont("segoeui,dejavusans,arial", groesse)
        return self._schriften[groesse]

    @lru_cache(maxsize=256)
    def _schriftbild(self, inhalt, groesse, farbe):
        return self.schrift(groesse).render(inhalt, True, farbe)

    @lru_cache(maxsize=128)
    def _originalbild(self, name):
        """Lädt Medien einmalig; fehlende Bilder behalten den gezeichneten Ersatz."""
        # Ein Original-Bildatlas liefert sieben deutlich unterschiedliche Festposen.
        # Eindeutige, feste Zuordnung zu den vorhandenen Figurtypen: keine wechselnden
        # Gesichter während eines Match-3-Zuges; die alten JPGs bleiben als Rückfall.
        if name in tuple(f"kostuem_{typ}.jpg" for typ in range(7)):
            typ = int(name[8])
            atlas = self._originalbild("kostuem_varianten.png")
            if atlas is not None and atlas.get_width() >= 400 and atlas.get_height() >= 200:
                breite, hoehe = atlas.get_size()
                spalte, zeile = typ % 4, typ // 4
                links, rechts = round(spalte*breite/4), round((spalte+1)*breite/4)
                oben, unten = round(zeile*hoehe/2), round((zeile+1)*hoehe/2)
                return atlas.subsurface(pygame.Rect(links, oben, rechts-links, unten-oben)).copy()
        try:
            return pygame.image.load(str(pfad_zu_ressource("medien", "grafiken", name))).convert_alpha()
        except (OSError, pygame.error):
            return None

    @lru_cache(maxsize=256)
    def _bildgroesse(self, name, breite, hoehe):
        original = self._originalbild(name)
        if original is None:
            return None
        if name.startswith("festival_outfit_") and name.endswith(".webp") and abs(breite-hoehe)<=2:
            # Originale Portrait-Kostüme bleiben hochformatig erhalten. In
            # quadratischen Avataren/Kacheln den Kopf- und Schulterbereich
            # rahmen, statt das gesamte Kleid zu stauchen oder zu verkleinern.
            w,h=original.get_size()
            seite=round(min(w,h)*.70)
            ausschnitt=pygame.Rect((w-seite)//2,round(h*.035),seite,seite)
            original=original.subsurface(ausschnitt.clip(original.get_rect()))
        return pygame.transform.smoothscale(original, (breite, hoehe))

    def bild(self, oberflaeche, name, rechteck):
        bild = self._bildgroesse(name, max(1, rechteck.width), max(1, rechteck.height))
        if bild is None:
            return False
        oberflaeche.blit(bild, rechteck)
        return True

    @lru_cache(maxsize=12)
    def _hintergrundbild(self, thema):
        bild = self._bildgroesse(f"{thema}.jpg", BREITE + 24, HOEHE + 24)
        if bild is None:
            return None
        bild = bild.copy()
        abdunklung = pygame.Surface(bild.get_size(), pygame.SRCALPHA)
        abdunklung.fill((4, 17, 48, 65 if thema in ("shop", "kosmos") else 82))
        bild.blit(abdunklung, (0,0))
        return bild

    @lru_cache(maxsize=128)
    def _tastengrund(self, breite, hoehe, aktiv, deaktiviert):
        bild = pygame.Surface((breite, hoehe), pygame.SRCALPHA)
        start = (75, 38, 125) if aktiv else (20, 72, 120)
        ende = (16, 136, 155) if aktiv else (23, 45, 93)
        if deaktiviert:
            start, ende = (45, 52, 70), (25, 30, 48)
        for y in range(hoehe):
            t = y / max(1, hoehe-1)
            farbe = tuple(round(a+(b-a)*t) for a,b in zip(start,ende))
            pygame.draw.line(bild, farbe, (0,y), (breite,y))
        maske = pygame.Surface(bild.get_size(), pygame.SRCALPHA)
        pygame.draw.rect(maske, (255,255,255,255), maske.get_rect(), border_radius=14)
        bild.blit(maske,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
        return bild

    def text(
        self,
        oberflaeche: pygame.Surface,
        inhalt: str,
        position: tuple[int, int],
        groesse: int = 20,
        farbe: tuple[int, int, int] = WEISS,
        zentriert: bool = False,
    ) -> pygame.Rect:
        bild = self._schriftbild(inhalt, groesse, farbe)
        rechteck = bild.get_rect()
        if zentriert:
            rechteck.center = position
        else:
            rechteck.topleft = position
        oberflaeche.blit(bild, rechteck)
        return rechteck

    def text_umgebrochen(
        self,
        oberflaeche: pygame.Surface,
        inhalt: str,
        position: tuple[int, int],
        max_breite: int,
        groesse: int = 20,
        farbe: tuple[int, int, int] = WEISS,
    ) -> list[pygame.Rect]:
        schrift = self.schrift(groesse)
        zeilen: list[str] = []
        zeile = ""
        for wort in inhalt.replace("\n", " \n ").split(" "):
            if wort == "\n":
                zeilen.append(zeile)
                zeile = ""
                continue
            kandidat = f"{zeile} {wort}".strip()
            if zeile and schrift.size(kandidat)[0] > max_breite:
                zeilen.append(zeile)
                zeile = wort
            else:
                zeile = kandidat
        if zeile:
            zeilen.append(zeile)

        rechtecke = []
        for index, textzeile in enumerate(zeilen):
            bild = self._schriftbild(textzeile, groesse, farbe)
            rechteck = bild.get_rect(topleft=(position[0], position[1] + index * (groesse + 4)))
            oberflaeche.blit(bild, rechteck)
            rechtecke.append(rechteck)
        return rechtecke

    @staticmethod
    def panel(
        oberflaeche: pygame.Surface,
        rechteck: pygame.Rect,
        fuellung: tuple[int, int, int] = (13, 43, 82),
        rand: tuple[int, int, int] = (58, 158, 194),
        radius: int = 18,
    ) -> None:
        pygame.draw.rect(oberflaeche, (4, 12, 32), rechteck.move(0, 5), border_radius=radius)
        pygame.draw.rect(oberflaeche, fuellung, rechteck, border_radius=radius)
        pygame.draw.rect(oberflaeche, rand, rechteck, 2, border_radius=radius)

    def taste(
        self,
        oberflaeche: pygame.Surface,
        rechteck: pygame.Rect,
        inhalt: str,
        aktiv: bool = False,
        deaktiviert: bool = False,
        groesse: int = 20,
    ) -> None:
        if deaktiviert:
            hintergrund = (24, 39, 66)
            rand = (64, 82, 111)
            farbe = (142, 157, 177)
        elif aktiv:
            hintergrund = (20, 109, 141)
            rand = CYAN
            farbe = WEISS
        else:
            hintergrund = (18, 62, 105)
            rand = (67, 148, 181)
            farbe = (218, 242, 255)
        ziel = rechteck.inflate(4, 2) if aktiv and not deaktiviert and not self.reduziert else rechteck
        oberflaeche.blit(self._tastengrund(ziel.width, ziel.height, aktiv, deaktiviert), ziel)
        pygame.draw.rect(oberflaeche, rand, ziel, 2, border_radius=14)
        if aktiv and not self.reduziert and not deaktiviert:
            x = ziel.x + 12 + int((self.zeit * 74) % max(1, ziel.width - 24))
            pygame.draw.line(oberflaeche, (175, 249, 246), (x, ziel.y+4), (min(ziel.right-10,x+23), ziel.y+4), 2)
        while groesse > 11 and self.schrift(groesse).size(inhalt)[0] > rechteck.width - 12:
            groesse -= 1
        self.text(
            oberflaeche,
            inhalt,
            rechteck.center,
            groesse,
            farbe,
            zentriert=True,
        )

    def hintergrund(
        self,
        oberflaeche: pygame.Surface,
        zeit: float,
        reduziert: bool = False,
        thema: str = "kosmos",
        saison: str = "",
    ) -> None:
        self.zeit, self.reduziert = zeit, reduziert
        bild = self._hintergrundbild("festival_"+saison) if saison else self._hintergrundbild(thema)
        if bild is None and saison:bild=self._hintergrundbild(thema)
        if bild is not None:
            versatz_x = 0 if reduziert else int(math.sin(zeit * .14)*10)
            versatz_y = 0 if reduziert else int(math.cos(zeit * .11)*8)
            oberflaeche.blit(bild, (-12+versatz_x, -12+versatz_y))
            if not reduziert:
                self.weltatmosphaere(oberflaeche,zeit,thema)
                self.wetter(oberflaeche,zeit,thema,saison)
            return
        paletten = {
            "kirschblueten": ((13, 30, 65), (77, 61, 110), (24, 58, 91)),
            "wald": ((7, 37, 61), (20, 92, 102), (15, 72, 98)),
            "unterwasser": ((4, 31, 72), (16, 97, 137), (14, 77, 120)),
            "himmel": ((13, 32, 75), (63, 117, 171), (26, 83, 134)),
            "kosmos": ((7, 23, 50), (12, 39, 78), (16, 86, 126)),
        }
        startfarbe, endfarbe, landschaft = paletten.get(thema, paletten["kosmos"])
        oberflaeche.fill(startfarbe)
        for index in range(30):
            anteil = index / 29
            farbe = (
                int(startfarbe[0] + (endfarbe[0] - startfarbe[0]) * anteil),
                int(startfarbe[1] + (endfarbe[1] - startfarbe[1]) * anteil),
                int(startfarbe[2] + (endfarbe[2] - startfarbe[2]) * anteil),
            )
            pygame.draw.rect(
                oberflaeche,
                farbe,
                pygame.Rect(0, index * 24, BREITE, 25),
            )
        for index, (x, y, radius, phase) in enumerate(self._sterne):
            bewegung = 0 if reduziert else math.sin(zeit * 0.8 + phase) * 5
            alpha = 115 + int(70 * math.sin(zeit * 1.2 + phase))
            farbe = (80, 196, 224) if index % 3 else (255, 214, 160)
            pygame.draw.circle(
                oberflaeche,
                farbe,
                (int(x), int(y + bewegung)),
                radius,
            )
            if alpha > 165 and radius > 2:
                pygame.draw.circle(
                    oberflaeche, (180, 236, 255), (int(x), int(y + bewegung)), 1
                )
        pygame.draw.ellipse(
            oberflaeche,
            landschaft,
            pygame.Rect(-180, 505, 780, 320),
        )
        pygame.draw.ellipse(
            oberflaeche,
            tuple(min(255, kanal + 7) for kanal in landschaft),
            pygame.Rect(640, 535, 830, 270),
        )
        pygame.draw.arc(
            oberflaeche,
            (41, 141, 174),
            pygame.Rect(180, 40, 920, 600),
            0.2,
            2.8,
            2,
        )
        if not reduziert:
            for index in range(10):
                x = int((index * 149 + zeit * (9 + index % 3)) % BREITE)
                y = int((index * 79 + math.sin(zeit + index) * 25) % HOEHE)
                pygame.draw.circle(oberflaeche, (100, 206, 211), (x, y), 2)

    @lru_cache(maxsize=42)
    def _glasbild(self, breite, hoehe, rand):
        """Leicht transparente, abgestufte Karten mit runden Kanten und Lichtreflex."""
        flaeche=pygame.Surface((breite,hoehe),pygame.SRCALPHA)
        maske=pygame.Surface((breite,hoehe),pygame.SRCALPHA)
        pygame.draw.rect(maske,(255,255,255,255),maske.get_rect(),border_radius=18)
        for y in range(hoehe):
            t=y/max(1,hoehe-1)
            pygame.draw.line(flaeche,(int(17-9*t),int(48-22*t),int(84-25*t),int(218+20*t)),(0,y),(breite,y))
        flaeche.blit(maske,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
        pygame.draw.rect(flaeche,(*rand,183),flaeche.get_rect(),2,border_radius=18)
        pygame.draw.line(flaeche,(*rand,130),(20,2),(breite-22,2),1)
        return flaeche

    def glas(self, ziel, rechteck, rand=CYAN):
        pygame.draw.rect(ziel,(9,24,49),rechteck.move(0,4),2,border_radius=18)
        ziel.blit(self._glasbild(rechteck.width,rechteck.height,rand),rechteck)

    @lru_cache(maxsize=36)
    def _ausschnitt(self, name, breite, hoehe):
        bild=self._originalbild(name)
        if bild is None:return None
        w,h=bild.get_size();faktor=max(breite/w,hoehe/h)
        skal=pygame.transform.smoothscale(bild,(max(breite,round(w*faktor)),max(hoehe,round(h*faktor))))
        r=pygame.Rect((skal.get_width()-breite)//2,(skal.get_height()-hoehe)//2,breite,hoehe)
        return skal.subsurface(r).copy()

    def ausschnitt(self,ziel,name,rect):
        bild=self._ausschnitt(name,rect.width,rect.height)
        if bild is None:return False
        ziel.blit(bild,rect)
        return True

    def fortschrittsbalken(self,ziel,rect,anteil,farbe=CYAN):
        pygame.draw.rect(ziel,(33,55,86),rect,border_radius=7)
        breite=round(rect.width*max(0.,min(1.,anteil)))
        if breite:
            pygame.draw.rect(ziel,farbe,pygame.Rect(rect.x,rect.y,breite,rect.height),border_radius=7)

    def weltatmosphaere(self,ziel,zeit,thema):
        """Eigene, dezente Teilchenphysik je Welt – rein optisch und bewegungsreduziert abschaltbar."""
        if thema=="kirschblueten":
            for i in range(34):
                y=round((i*73+zeit*(15+i%3*9))%HOEHE)
                x=round((i*173+zeit*13+24*math.sin(zeit*.9+i))%BREITE)
                r=2+i%4;wa=math.sin(zeit*1.1+i)*r
                pygame.draw.polygon(ziel,((255,178,211),(255,210,228),(222,157,221))[i%3],
                    [(x-r,y),(x+round(wa),y-r-2),(x+r,y),(x+round(wa),y+r+2)])
        elif thema=="wald":
            for i in range(42):
                x=int((i*173+22*math.sin(zeit*.45+i))%BREITE);y=int((i*91+16*math.cos(zeit*.5+i))%HOEHE)
                p=(1+math.sin(zeit*1.4+i*.7))/2;r=1+int(p*2)
                pygame.draw.circle(ziel,(50+int(70*p),110+int(90*p),70+int(75*p)),(x,y),r+2,1)
                pygame.draw.circle(ziel,(190,248,166),(x,y),r)
        elif thema=="unterwasser":
            for i in range(28):
                x=int((i*197+19*math.sin(zeit*.6+i))%BREITE);y=int((i*113-zeit*(16+i%5*7))%HOEHE)
                r=3+i%6;pygame.draw.circle(ziel,(95,192,218),(x,y),r,1)
                pygame.draw.circle(ziel,(195,243,255),(x-r//2,y-r//2),1)
        elif thema=="himmel":
            # Helle Wolkenfäden gleiten in verschiedenen Geschwindigkeiten über die Kulisse.
            for i in range(20):
                x=int((i*191+zeit*(12+i%3*5))%BREITE);y=round((i*49+9*math.sin(i+zeit*.4))%HOEHE)
                pygame.draw.line(ziel,(156,210,239),(x,y),(min(BREITE,x+18+i%4*10),y),1)
                pygame.draw.circle(ziel,(229,245,255),(x,y),2)
        else:
            for i in range(46):
                x=(i*173)%BREITE;y=(i*91)%HOEHE
                p=(1+math.sin(zeit*1.7+i*.62))/2
                farbe=(int(100+p*150),int(155+p*90),255)
                pygame.draw.circle(ziel,farbe,(x,y),1+int(p*2))
                if i%7==0 and p>.80:
                    pygame.draw.line(ziel,farbe,(x-4,y),(x+4,y),1)
                    pygame.draw.line(ziel,farbe,(x,y-4),(x,y+4),1)
            for i in range(3):
                phase=(zeit*.22+i*.34)%1
                x=int(phase*(BREITE+200)-150);y=80+i*147+int(phase*190)
                pygame.draw.line(ziel,(157,190,244),(x-28,y-12),(x,y),2)

    @lru_cache(maxsize=24)
    def _lichtschicht(self,phase):
        flaeche=pygame.Surface((BREITE,HOEHE),pygame.SRCALPHA)
        farbe=(12,28,93,phase*9) if phase>=0 else (255,171,101,-phase*6)
        flaeche.fill(farbe)
        return flaeche

    def wetter(self,ziel,zeit,thema,saison=""):
        """Langsamer Tageslichtwechsel, Regen, Schneeflocken und Saisonpartikel."""
        phase=round(4*math.sin(zeit/32))
        ziel.blit(self._lichtschicht(phase),(0,0))
        # Kleine wandernde Silhouetten im Hintergrund, immer hinter den Spielkarten.
        if thema=="himmel" or saison=="sommer":
            for i in range(5):
                x=int((i*207+zeit*(10+i%2*4))%(BREITE+60))-30
                y=int(88+i*41+8*math.sin(zeit*.4+i))
                h=3+int((math.sin(zeit*3+i)+1)*3)
                pygame.draw.lines(ziel,(180,222,238),False,[(x-9,y-h),(x,y),(x+9,y-h)],2)
        elif thema=="unterwasser":
            for i in range(6):
                x=int((i*207+zeit*(8+i%2*4))%(BREITE+60))-30
                y=int(80+i*97+9*math.sin(zeit*.7+i))
                pygame.draw.ellipse(ziel,(68,154,194),(x,y,13,6),1)
                pygame.draw.polygon(ziel,(68,154,194),[(x,y+3),(x-5,y),(x-5,y+7)],1)
        if saison=="winter" or (thema=="himmel" and int(zeit//30)%3==1):
            for i in range(47):
                y=round((i*73+zeit*(15+i%3*8))%HOEHE)
                x=round((i*173+18*math.sin(zeit*.4+i))%BREITE)
                pygame.draw.circle(ziel,(218,243,255),(x,y),2+i%3)
        elif saison=="herbst" or (thema=="wald" and int(zeit//30)%3==1):
            for i in range(35):
                x=round((i*129+zeit*24)%BREITE);y=round((i*77+zeit*40)%HOEHE)
                if saison=="herbst":
                    pygame.draw.ellipse(ziel,(241,160+i%4*18,78),(x,y,9,5))
                else:pygame.draw.line(ziel,(129,193,222),(x,y),(x-4,y+11),1)
        elif saison=="sommer":
            for i in range(18):
                x=round((i*123+zeit*9)%BREITE);y=round((i*97-zeit*14)%HOEHE)
                pygame.draw.circle(ziel,(255,234,140),(x,y),2+i%3,1)

    def kristall(self,ziel,rect,schichten,zeit=0.,reduziert=False):
        """Massiver, klar von Figuren unterscheidbarer Siegelkristall mit LP-Punkten."""
        pygame.draw.rect(ziel,(15,47,83),rect,border_radius=9)
        innen=rect.inflate(-4,-4)
        if not self.bild(ziel,"kristall.jpg",innen):
            x,y=rect.center;r=max(8,rect.width//2-5)
            p=[(x,y-r),(x+r*.82,y-r*.38),(x+r*.82,y+r*.45),(x,y+r),(x-r*.82,y+r*.45),(x-r*.82,y-r*.38)]
            pygame.draw.polygon(ziel,(47,155,210),p)
            pygame.draw.polygon(ziel,(207,249,255),p,2)
            pygame.draw.polygon(ziel,(113,225,249),[p[0],p[1],(x,y),(x-r*.82,y-r*.38)])
            pygame.draw.polygon(ziel,(29,94,167),[(x,y),p[2],p[3]])
        farbe=GOLD if schichten==2 else (161,240,255)
        pygame.draw.rect(ziel,farbe,rect,2,border_radius=8)
        pygame.draw.rect(ziel,(8,24,52),pygame.Rect(rect.centerx-15,rect.bottom-14,30,11),border_radius=5)
        for i in range(schichten):
            pygame.draw.circle(ziel,farbe,(rect.centerx+(i-(schichten-1)/2)*10,rect.bottom-9),3)
        if not reduziert and rect.width>32:
            p=(math.sin(zeit*3+rect.x*.07)+1)/2
            x,y=rect.right-9,rect.y+9
            pygame.draw.line(ziel,(200,250,255),(x-3,y),(x+3,y),1)
            pygame.draw.line(ziel,(200,250,255),(x,y-3),(x,y+3),1)

    @staticmethod
    def stern(oberflaeche, mitte, radius, aktiv=True, leuchten=False):
        """Zeichnet einen echten fünfeckigen Stern, unabhängig vom Schriftzeichensatz."""
        radius=max(2,int(radius))
        x,y=mitte
        def kontur(r,phase=-math.pi/2):
            return [(round(x+math.cos(phase+i*math.pi/5)*r*(1 if i%2==0 else .44)),
                     round(y+math.sin(phase+i*math.pi/5)*r*(1 if i%2==0 else .44))) for i in range(10)]
        if aktiv and leuchten:
            pygame.draw.circle(oberflaeche,(54,53,88),mitte,radius+8)
            pygame.draw.circle(oberflaeche,(130,105,66),mitte,radius+4,2)
        punkte=kontur(radius)
        pygame.draw.polygon(oberflaeche,(255,190,57) if aktiv else (36,49,78),punkte)
        pygame.draw.polygon(oberflaeche,(255,239,169) if aktiv else (113,135,166),punkte,max(1,radius//10))
        if aktiv and radius>=9:
            pygame.draw.polygon(oberflaeche,(255,225,129),
            [(x,y),(x,y-radius+3),punkte[1],punkte[2]])

    @staticmethod
    def flagge(oberflaeche, rechteck, sprache):
        """Deutschland und Großbritannien: gezeichnet statt Emoji."""
        r=rechteck
        if sprache=="de":
            for i,farbe in enumerate(((15,18,24),(221,34,48),(255,202,45))):
                oben=r.y+round(i*r.height/3);unten=r.y+round((i+1)*r.height/3)
                pygame.draw.rect(oberflaeche,farbe,pygame.Rect(r.x,oben,r.width,unten-oben))
        else:
            pygame.draw.rect(oberflaeche,(20,41,95),r)
            alt=oberflaeche.get_clip();oberflaeche.set_clip(r)
            pygame.draw.line(oberflaeche,(255,255,255),r.topleft,r.bottomright,max(2,r.height//4))
            pygame.draw.line(oberflaeche,(255,255,255),r.topright,r.bottomleft,max(2,r.height//4))
            pygame.draw.line(oberflaeche,(195,24,49),r.topleft,r.bottomright,max(1,r.height//9))
            pygame.draw.line(oberflaeche,(195,24,49),r.topright,r.bottomleft,max(1,r.height//9))
            pygame.draw.line(oberflaeche,(255,255,255),(r.centerx,r.top),(r.centerx,r.bottom),max(3,r.height//3))
            pygame.draw.line(oberflaeche,(255,255,255),(r.left,r.centery),(r.right,r.centery),max(3,r.height//3))
            pygame.draw.line(oberflaeche,(195,24,49),(r.centerx,r.top),(r.centerx,r.bottom),max(2,r.height//5))
            pygame.draw.line(oberflaeche,(195,24,49),(r.left,r.centery),(r.right,r.centery),max(2,r.height//5))
            oberflaeche.set_clip(alt)
        pygame.draw.rect(oberflaeche,(222,235,248),r,1)

    def spezialsymbol(self, oberflaeche, mitte, radius, spezial):
        """Ein sichtbares Symbol pro Fähigkeit, auch bei fehlenden Schriftzeichen."""
        r=max(3,int(radius));x,y=mitte
        farbe={"linie_h":(88,242,255),"linie_v":(88,242,255),"aura":(255,215,103),"explosion":(255,126,180),"diagonal":(151,251,182),"kreuz":(200,158,255),"nova":(255,144,107)}.get(spezial,GOLD)
        pygame.draw.circle(oberflaeche,(8,22,47),mitte,r)
        pygame.draw.circle(oberflaeche,farbe,mitte,r,max(1,r//5))
        d=max(2,r-3);breite=max(1,r//5)
        if spezial in ("linie_h","linie_v","kreuz","diagonal"):
            linien=[]
            if spezial in ("linie_h","kreuz"): linien.append(((x-d,y),(x+d,y)))
            if spezial in ("linie_v","kreuz"): linien.append(((x,y-d),(x,y+d)))
            if spezial=="diagonal":
                e=max(1,int(d*.70))
                linien=[((x-e,y-e),(x+e,y+e)),((x-e,y+e),(x+e,y-e))]
            for anfang,ende in linien:
                pygame.draw.line(oberflaeche,farbe,anfang,ende,breite+1)
        elif spezial=="aura":
            self.stern(oberflaeche,mitte,d,True)
        elif spezial=="nova":
            pygame.draw.circle(oberflaeche,farbe,mitte,d,1)
            self.stern(oberflaeche,mitte,max(2,d-1),True)
        else:
            punkte=[(round(x+math.cos(i*math.pi/4)*d*(1 if i%2==0 else .4)),round(y+math.sin(i*math.pi/4)*d*(1 if i%2==0 else .4))) for i in range(8)]
            pygame.draw.polygon(oberflaeche,farbe,punkte)
        return farbe

    def portraet(
        self,
        oberflaeche: pygame.Surface,
        rechteck: pygame.Rect,
        typ: int,
        zeit: float = 0.0,
        ausgewaehlt: bool = False,
        spezial: str | None = None,
        reduziert: bool = False,
        standardkleidung: bool = False,
    ) -> None:
        """Zeichnet unterscheidbare, nicht-sexualisierte Fantasy-Gesichter."""
        typ = max(0, min(6, typ))
        farbe = FARBEN_FIGUREN[typ]
        haar = HAAR_FARBEN[typ]
        datei = self.portraet_datei(typ, standardkleidung)
        # Kostümspezifische Bilder dürfen nicht durch den Standard-Blinzelatlas
        # überschrieben werden; dessen Mimik gehört ausschließlich zum Grundlook.
        if not reduziert and rechteck.width>=78 and datei == f"figur_{typ}.jpg" and zeit>0:
            if (zeit+typ*.39)%4.8<.14:datei=f"blinzeln_{typ}.jpg"
        if self.bild(oberflaeche, datei, rechteck):
            # Eine dezente bewegte obere Bildebene simuliert ein leichtes Haarwehen.
            if not reduziert and rechteck.width>=125 and zeit>0:
                oben=pygame.Rect(rechteck.x+4,rechteck.y+4,rechteck.width-8,max(1,rechteck.height//5))
                streifen=oberflaeche.subsurface(oben.clip(oberflaeche.get_rect())).copy() if oberflaeche.get_rect().contains(oben) else None
                if streifen:
                    alt=oberflaeche.get_clip();oberflaeche.set_clip(oben)
                    oberflaeche.blit(streifen,(oben.x+round(math.sin(zeit*1.6+typ)*1.5),oben.y));oberflaeche.set_clip(alt)
            rand = max(1, rechteck.width // 30)
            if ausgewaehlt:
                rand = 3 if reduziert else 3 + int((math.sin(zeit*7)+1)*1.5)
            pygame.draw.rect(oberflaeche, farbe, rechteck, rand, border_radius=3)
            if spezial:
                radius=max(6,rechteck.width//5)
                mitte=(rechteck.right-radius-1,rechteck.y+radius+1)
                farbe=self.spezialsymbol(oberflaeche,mitte,radius,spezial)
                pygame.draw.rect(oberflaeche,farbe,rechteck,max(2,rand),border_radius=3)
                if not reduziert and rechteck.width>=30:
                    pygame.draw.circle(oberflaeche,farbe,(rechteck.x+5,rechteck.bottom-5),2+int((math.sin(zeit*7)+1)*1.3))
            return
        pygame.draw.rect(
            oberflaeche,
            (11, 34, 69),
            rechteck,
            border_radius=max(7, rechteck.width // 5),
        )
        pygame.draw.rect(
            oberflaeche,
            farbe if ausgewaehlt else (47, 105, 150),
            rechteck,
            (
                3
                if reduziert
                else 3 + int((math.sin(zeit * 7) + 1) / 2)
            )
            if ausgewaehlt
            else 1,
            border_radius=max(7, rechteck.width // 5),
        )
        padding = max(4, rechteck.width // 12)
        innen = rechteck.inflate(-padding * 2, -padding * 2)
        mitte_x = innen.centerx
        kopf_breite = int(innen.width * 0.63)
        kopf_hoehe = int(innen.height * 0.71)
        kopf = pygame.Rect(
            mitte_x - kopf_breite // 2,
            innen.y + int(innen.height * 0.17),
            kopf_breite,
            kopf_hoehe,
        )

        pygame.draw.ellipse(
            oberflaeche,
            haar,
            pygame.Rect(
                kopf.x - kopf_breite * 0.08,
                kopf.y - kopf_hoehe * 0.17,
                kopf_breite * 1.16,
                kopf_hoehe * 0.67,
            ),
        )
        pygame.draw.ellipse(oberflaeche, (255, 223, 199), kopf)
        pygame.draw.rect(
            oberflaeche,
            (39, 143, 166),
            pygame.Rect(
                mitte_x - kopf_breite * 0.34,
                kopf.bottom - kopf_hoehe * 0.13,
                kopf_breite * 0.68,
                max(4, kopf_hoehe * 0.18),
            ),
            border_radius=4,
        )

        auge_y = kopf.y + int(kopf.height * 0.52)
        auge_offset = int(kopf.width * 0.22)
        auge_radius = max(2, int(rechteck.width * 0.035))
        for auge_x in (mitte_x - auge_offset, mitte_x + auge_offset):
            pygame.draw.ellipse(
                oberflaeche,
                (42, 68, 96),
                pygame.Rect(
                    auge_x - auge_radius,
                    auge_y - auge_radius,
                    auge_radius * 2,
                    auge_radius * 2,
                ),
            )
            pygame.draw.circle(
                oberflaeche,
                (255, 255, 255),
                (auge_x - 1, auge_y - 1),
                max(1, auge_radius // 3),
            )

        stirn = [
            (kopf.left, kopf.top + kopf.height * 0.42),
            (kopf.left + kopf.width * 0.08, kopf.top + kopf.height * 0.02),
            (kopf.centerx, kopf.top + kopf.height * 0.20),
            (kopf.right - kopf.width * 0.05, kopf.top - kopf.height * 0.02),
            (kopf.right, kopf.top + kopf.height * 0.42),
            (kopf.centerx, kopf.top + kopf.height * 0.35),
        ]
        pygame.draw.polygon(oberflaeche, haar, stirn)
        if typ == 2:
            for versatz in (-1, 1):
                pygame.draw.circle(
                    oberflaeche,
                    haar,
                    (
                        int(kopf.centerx + versatz * kopf.width * 0.54),
                        int(kopf.centery + kopf.height * 0.04),
                    ),
                    max(3, int(kopf.width * 0.22)),
                )
        elif typ == 3:
            pygame.draw.ellipse(
                oberflaeche,
                haar,
                pygame.Rect(kopf.right - 4, kopf.y, kopf.width * 0.4, kopf.height),
            )
        elif typ == 4:
            pygame.draw.polygon(
                oberflaeche,
                farbe,
                [
                    (kopf.left, kopf.y - 2),
                    (kopf.left + kopf.width * 0.36, kopf.y - 7),
                    (kopf.left + kopf.width * 0.50, kopf.y + 3),
                    (kopf.left + kopf.width * 0.63, kopf.y - 5),
                    (kopf.right, kopf.y + 3),
                ],
            )
        elif typ == 5:
            pygame.draw.circle(
                oberflaeche,
                (214, 246, 255),
                (int(mitte_x - kopf.width * 0.23), auge_y),
                max(4, int(kopf.width * 0.16)),
                2,
            )
            pygame.draw.circle(
                oberflaeche,
                (214, 246, 255),
                (int(mitte_x + kopf.width * 0.23), auge_y),
                max(4, int(kopf.width * 0.16)),
                2,
            )
        elif typ == 6:
            pygame.draw.polygon(
                oberflaeche,
                farbe,
                [
                    (kopf.left + kopf.width * 0.2, kopf.bottom - 3),
                    (kopf.right - kopf.width * 0.08, kopf.bottom - 3),
                    (kopf.right + 4, innen.bottom),
                    (kopf.left + kopf.width * 0.2, innen.bottom),
                ],
            )

        if typ == 0:
            pygame.draw.arc(
                oberflaeche,
                CYAN,
                pygame.Rect(kopf.left + 2, kopf.top + 2, kopf.width * 0.28, kopf.height * 0.19),
                0.15,
                2.8,
                max(2, rechteck.width // 18),
            )
        elif typ == 1:
            pygame.draw.polygon(
                oberflaeche,
                (223, 248, 255),
                [
                    (kopf.centerx, kopf.top - 5),
                    (kopf.centerx - 4, kopf.top + 1),
                    (kopf.centerx - 1, kopf.top + 4),
                    (kopf.centerx + 4, kopf.top + 1),
                ],
            )
        elif typ == 2:
            pygame.draw.circle(
                oberflaeche, (255, 203, 222), (kopf.centerx, kopf.top + 4), max(3, rechteck.width // 16)
            )
        elif typ == 3:
            pygame.draw.circle(
                oberflaeche,
                (245, 222, 255),
                (kopf.right - 2, kopf.top + 5),
                max(4, rechteck.width // 13),
                2,
            )

        if spezial:
            radius=max(6,rechteck.width//5)
            self.spezialsymbol(oberflaeche,(rechteck.right-radius-1,rechteck.y+radius+1),radius,spezial)

    def powerup_symbol(
        self, oberflaeche: pygame.Surface, rechteck: pygame.Rect, name: str
    ) -> None:
        if self.bild(oberflaeche, f"{name}.jpg", rechteck):
            return
        zentrum = rechteck.center
        if name == "hammer":
            pygame.draw.line(
                oberflaeche, (207, 151, 94), (zentrum[0] - 8, zentrum[1] + 10), (zentrum[0] + 10, zentrum[1] - 10), 6
            )
            pygame.draw.rect(
                oberflaeche, GOLD, pygame.Rect(zentrum[0] - 11, zentrum[1] - 14, 24, 11), border_radius=4
            )
        elif name == "zeitkristall":
            pygame.draw.polygon(
                oberflaeche, (158, 238, 255), [
                    (zentrum[0], zentrum[1] - 16), (zentrum[0] + 12, zentrum[1]),
                    (zentrum[0], zentrum[1] + 16), (zentrum[0] - 12, zentrum[1]),
                ]
            )
            pygame.draw.line(oberflaeche, WEISS, (zentrum[0], zentrum[1] - 11), (zentrum[0], zentrum[1] + 11), 2)
        elif name == "astralsegen":
            x,y=zentrum
            r=max(4,min(rechteck.w,rechteck.h)//3)
            punkte=[(round(x+math.cos(-math.pi/2+j*math.pi/5)*(r if j%2==0 else r*.43)),
                     round(y+math.sin(-math.pi/2+j*math.pi/5)*(r if j%2==0 else r*.43))) for j in range(10)]
            pygame.draw.circle(oberflaeche,CYAN,zentrum,r+2,1)
            pygame.draw.polygon(oberflaeche,GOLD,punkte)
        else:
            pygame.draw.circle(oberflaeche, GOLD, zentrum, 15, 2)
            pygame.draw.arc(
                oberflaeche, CYAN, pygame.Rect(zentrum[0] - 10, zentrum[1] - 10, 20, 20), 0.4, 5.2, 3
            )
            pygame.draw.circle(oberflaeche, WEISS, (zentrum[0] + 4, zentrum[1] - 4), 3)
