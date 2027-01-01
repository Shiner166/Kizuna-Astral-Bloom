"""Entspannter Musikloop und eigenständige Effekte; stummer Ersatz bei Audiofehlern."""
from array import array
from collections import deque
from functools import lru_cache
import logging
import math
import random
import pygame
from spiel.ressourcen import pfad_zu_ressource

LOGGER=logging.getLogger(__name__)
WELTMUSIK = {
    "kirschblueten": ("azure_reverie.ogg", "Azure Reverie"),
    "wald": ("verdant_whispers.ogg", "Verdant Whispers"),
    "unterwasser": ("beneath_the_tides.ogg", "Beneath the Tides"),
    "himmel": ("wings_of_daybreak.ogg", "Wings of Daybreak"),
    "kosmos": ("echoes_of_eternity.ogg", "Echoes of Eternity"),
    "boss": ("eclipse_of_the_guardians.ogg", "Eclipse of the Guardians"),
    # Erzählszenen und Akademie verwenden den gleichen überblendenden Musikplayer.
    "story_romantik": ("starlit_promises.ogg", "Starlit Promises"),
    "story_dramatik": ("beneath_the_veil.ogg", "Beneath the Veil"),
    "akademie": ("a_place_to_belong.ogg", "A Place to Belong"),
    # Alle Festtage sind unabhängig von der Kampagnenwelt auswählbar.
    "festival_sakura": ("festival_sakura.ogg", "Lanterns in Bloom"),
    "festival_sommer": ("festival_sommer.ogg", "Sunlit Shores"),
    "festival_herbst": ("festival_herbst.ogg", "Moonlit Masquerade"),
    "festival_winter": ("festival_winter.ogg", "Snowlight Promise"),
}
STARTWELT = "kirschblueten"
# Aoïs filmischer Wassermagie-Effekt läuft getrennt vom eigentlichen
# Ultimate-Treffer (Kanal 4), von den Stimmen (2) und von der Musik.
KINO_AOI_KANAL = 5
# Eigener synchroner Sprachkanal; normale Rufe werden solange pausiert.
ULTIMATE_STIMMKANAL = 6
# Bewusst nur die zwei leisen Luna-Aufnahmen und den konkurrierenden
# Ren-Mix korrigieren. Die freigegebenen WAV-Dateien bleiben unverändert.
LUNA_LAUTHEITS_GAIN_DB = 10.0
LUNA_SPITZENPEGEL = .84  # -1,51 dBFS maximale Laufzeitspitze
# Rens freigegebener Take liegt bereits nahe am digitalen Spitzenpegel.
# Nicht erneut normalisieren oder komprimieren: den getrennten Sprachkanal
# etwas anheben und nur die konkurrierenden Effekte während des Rufs senken.
# Bei Standardlautstärke (.55) ergibt das gegenüber 10.9 rund +1,6 dB
# Sprache bzw. +2,7 bis +3,0 dB Sprachvorsprung vor Blitz/Treffer. Die
# bisherige Spitzenreserve bleibt auch bei maximalem Regler erhalten.
REN_STIMME_GAIN = 1.62
REN_STIMME_MAX = .92
REN_KINO_DUCK = .28
REN_TREFFER_DUCK = .34
FINALE_FIGUREN = ("aoi", "yuki", "hana", "luna", "ren", "kai", "akio")
FINALE_ULTIMATE_DAUERN = (2.026667, 2.037333, 1.728, 2.122667, 1.792, 1.813333, 2.325333)
KINO_AOI_DATEIEN = {
    3.6: "kino_aoi_voll.ogg",
    .92: "kino_aoi_kurz.ogg",
}
# Kanal 5 bleibt für die sämtlichen Cinematics reserviert; die alten
# Aoi-Namen/API bleiben aus Gründen der Abwärtskompatibilität erhalten.
KINO_HELD_DATEIEN = {
    (typ, dauer): f"kino_held_{typ}_{fassung}.ogg"
    for typ in range(1, 7)
    for dauer, fassung in ((3.6, "voll"), (.92, "kurz"))
}
ULTIMATE_RUFE = tuple(f"ultimate_{id_}" for id_ in range(7))
ULTIMATE_VARIANTEN_TYPEN = ("0", "2")
ULTIMATE_VARIANTEN = ("standard", "a", "b")
# Vorhandene, vom Spieler bestätigte japanische HeyGen-Aufnahmen. Mehrere
# Ereignisse können denselben inhaltlich passenden Ausschnitt verwenden.
# Die übrigen Figuren und noch nicht vertonten Ereignisse behalten die
# bisherigen generischen Rufe; es gibt keine vorgetäuschten neuen Takes.
FIGURENSTIMMEN_DATEIEN = {
    0: {
        "gruss": "aoi_gruss", "begegnung": "aoi_gruss",
        "auswahl": "aoi_auswahl", "spezial": "aoi_spezial",
        "boss": "aoi_spezial", "ultimate": "aoi_spezial",
        "combo": "aoi_sieg", "sieg": "aoi_sieg",
    },
    2: {
        "combo": "hana_combo", "spezial": "hana_spezial",
        "auswahl": "hana_spezial", "ultimate": "hana_spezial",
        "niederlage": "hana_niederlage", "sieg": "hana_sieg",
    },
    4: {
        "boss": "ren_boss", "spezial": "ren_spezial",
        "auswahl": "ren_auswahl", "ultimate": "ren_ultimate",
        "gruss": "ren_gruss", "begegnung": "ren_gruss", "sieg": "ren_sieg",
    },
}


class Audio:
    def __init__(self) -> None:
        self.aktiv = False
        self.musik_verfuegbar = False
        self.musik_wunsch = STARTWELT
        self.musik_aktuell = STARTWELT
        self.musik_faktor = 0.0
        self._musik_wechselt = False
        self.musik_lautstaerke = .38
        self.effekt_lautstaerke = .55
        self.stumm = False
        self.stimmen_aktiv = True
        self.toene: dict[str, pygame.mixer.Sound] = {}
        self.kino_aoi_toene: dict[float, pygame.mixer.Sound] = {}
        self.kino_held_toene: dict[tuple[int, float], pygame.mixer.Sound] = {}
        self._kino_aoi_aktiv = False
        self._kino_aoi_pausiert = False
        self.stimmen: dict[str, pygame.mixer.Sound] = {}
        self.eigene_stimmen: set[str] = set()
        self.figurenstimmen: dict[tuple[int, str], pygame.mixer.Sound] = {}
        self.finale_stimmen: dict[tuple[int, str], pygame.mixer.Sound] = {}
        self._ultimate_stimme_aktiv = False
        self._ren_ultimate_stimme = False
        self._kino_held_typ: int | None = None
        self._ultimate_treffer_typ: int | None = None
        # Wahl und Medien getrennt halten: Eine bereits eingeplante Stimme
        # behält ihren Sound, auch wenn später die gewählte Variante wechselt.
        self.ultimate_varianten = {typ: "standard" for typ in ULTIMATE_VARIANTEN_TYPEN}
        self.ultimate_varianten_stimmen: dict[tuple[str, str], pygame.mixer.Sound] = {}
        # Jede Trefferwelle meldet ihre Stimme einmal. Schnelle Kaskaden
        # werden in Eingangsreihenfolge abgespielt statt durch Cooldowns verworfen.
        self._stimmen_warteschlange: deque[pygame.mixer.Sound] = deque()
        self._stimmen_vorschau: pygame.mixer.Sound | None = None
        self._stimmen_pausiert = False
        self._stimmen_kontext = "spiel"
        self.standardstimmen = set()
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100,size=-16,channels=2,buffer=512)
            self.rate, formatwert, self.kanaele = pygame.mixer.get_init()
            if formatwert != -16 or self.kanaele not in (1,2):
                pygame.mixer.quit()
                pygame.mixer.init(frequency=44100,size=-16,channels=2,buffer=512)
                self.rate, _, self.kanaele = pygame.mixer.get_init()
            pygame.mixer.set_num_channels(12)
            pygame.mixer.set_reserved(7)  # Effekte, normale Rufe, Treffer, Kino, synchrone Ultimate-Stimme.
            self.toene = {
                "auswahl":self._ton((660,),.08),
                "tausch":self._ton((392,523),.15),
                "treffer":self._ton((523,659,784),.24),
                "spezial":self._ton((523,698,880,1047),.38),
                "combo2":self._ton((659,784,1047),.39),
                "combo3":self._ton((587,740,880,1175),.44),
                "combo4":self._ton((659,831,988,1319,1568),.54),
                "stern":self._ton((880,1175,1568),.30),
                "stern1":self._ton((659,880,1175),.30),
                "stern2":self._ton((784,1047,1397),.32),
                "stern3":self._ton((988,1319,1760),.40),
                "sieg":self._ton((523,659,784,1047),.82),
                "niederlage":self._ton((392,349,294),.50),
                "boss_angriff":self._magie(170,55,.95),
                "boss_abwehr":self._ton((440,660,880,1320),.55),
            }
            # Eigene Klangfarben für die sieben Kräfte: leises Rauschen plus Arpeggios.
            for art,(start,ende,dauer) in {
                "linie_h":(430,1050,.42),"linie_v":(600,1520,.45),
                "diagonal":(520,1150,.50),"aura":(660,1220,.63),
                "explosion":(350,890,.58),"kreuz":(500,1380,.57),"nova":(170,1680,.79),
            }.items():
                self.toene["magie_"+art]=self._magie(start,ende,dauer)
            # Jede Figur erhält eine erkennbare Klangsignatur aus einem
            # Energieschweif und einer eigenen Folge von magischen Impulsen.
            for name, parameter in zip(ULTIMATE_RUFE, (
                # Aoi: ansteigende, wellenartige Wasserbewegung.
                (.96, 220., 1050., .14, (330., 440., 660., 880.), .16, 5.),
                # Yuki: hohe, feine Kristallglöckchen.
                (.91, 1450., 520., .04, (1320., 1760., 2093., 2637.), .12, 12.),
                # Hana: aufblühende, weiche Lichtimpulse.
                (1.02, 392., 784., .06, (392., 523., 659., 784., 1047.), .14, 6.),
                # Luna: tiefer, langer Mondschweif.
                (1.15, 520., 130., .12, (220., 277., 330.), .24, 3.),
                # Ren: schneidender kurzer Klingenstoß.
                (.72, 1520., 210., .28, (440., 880.), .13, 14.),
                # Kai: schwere, nacheinander wachsende Wurzeln.
                (1.13, 95., 360., .21, (147., 196., 294., 392.), .19, 4.),
                # Akio: flammender Anstieg und heller Phoenix-Aufschlag.
                (1.19, 130., 1800., .31, (196., 392., 784., 1175.), .18, 8.),
            )):
                self.toene[name] = self._ultimate_klang(*parameter)
            self.aktiv=True
        except pygame.error as fehler:
            LOGGER.warning("Audioausgabe nicht verfügbar: %s",fehler)
            return
        self._musik_laden(STARTWELT)
        # Die beiden vorgeschnittenen Klangfolgen sind rein optional.
        # Fehlende oder beschädigte Medien verhindern kein Ultimate.
        for dauer, name in KINO_AOI_DATEIEN.items():
            pfad = pfad_zu_ressource("medien", "effekte", name)
            if not pfad.is_file():
                continue
            try:
                ton = pygame.mixer.Sound(str(pfad))
                if abs(ton.get_length() - dauer) <= .04:
                    self.kino_aoi_toene[dauer] = ton
                else:
                    LOGGER.warning("Kinoton %s hat eine unpassende Dauer.", name)
            except (pygame.error, OSError):
                LOGGER.warning("Kinoton nicht ladbar: %s", name)
        # Neue optionale Filmsounds: falsche Dauer oder beschädigte Datei
        # unterbindet nur diesen Zusatzklang, niemals den eigentlichen Treffer.
        for (typ, dauer), name in KINO_HELD_DATEIEN.items():
            pfad = pfad_zu_ressource("medien", "effekte", name)
            if not pfad.is_file():
                continue
            try:
                ton = pygame.mixer.Sound(str(pfad))
                if abs(ton.get_length() - dauer) <= .04:
                    self.kino_held_toene[typ, dauer] = ton
                else:
                    LOGGER.warning("Kinoton %s hat eine unpassende Dauer.", name)
            except (pygame.error, OSError):
                LOGGER.warning("Kinoton nicht ladbar: %s", name)
        for name in ("combo2","combo3","combo4","spezial","sieg","combo",*ULTIMATE_RUFE):
            for endung in (".ogg",".wav",".mp3"):
                pfad=pfad_zu_ressource("medien","stimmen",name+endung)
                if pfad.is_file():
                    try:
                        self.stimmen[name]=pygame.mixer.Sound(str(pfad))
                        self.eigene_stimmen.add(name)
                        break
                    except (pygame.error,OSError):
                        LOGGER.warning("Stimme %s nicht ladbar.",pfad.name)
        # Eigene heruntergeladene Stimmen haben immer Vorrang vor den mitgelieferten Ersatzrufen.
        for name in ("combo2","combo3","combo4","spezial","sieg",*ULTIMATE_RUFE):
            if name in self.stimmen or (name.startswith("combo") and "combo" in self.stimmen):
                continue
            pfad=pfad_zu_ressource("medien","stimmen","standard",name+".ogg")
            if pfad.is_file():
                try:
                    self.stimmen[name]=pygame.mixer.Sound(str(pfad))
                    self.standardstimmen.add(name)
                except (pygame.error,OSError):
                    LOGGER.warning("Standardstimme nicht ladbar: %s",name)
        # Die bestätigte Besetzung hat Vorrang vor gebündelten alten
        # Standard-Ultimates. Eigene Nutzerdateien bleiben darüber
        # priorisiert. Die historischen Dateien werden nicht überschrieben.
        geladene_figurenstimmen: dict[str, pygame.mixer.Sound] = {}
        for typ, dateien in FIGURENSTIMMEN_DATEIEN.items():
            for ereignis, name in dateien.items():
                if name not in geladene_figurenstimmen:
                    pfad = pfad_zu_ressource("medien", "stimmen", "heygen", name + ".ogg")
                    if not pfad.is_file():
                        continue
                    try:
                        geladene_figurenstimmen[name] = pygame.mixer.Sound(str(pfad))
                    except (pygame.error, OSError):
                        LOGGER.warning("Figurenstimme nicht ladbar: %s", name)
                        continue
                self.figurenstimmen[typ, ereignis] = geladene_figurenstimmen[name]
            schluessel = f"ultimate_{typ}"
            ton = self.figurenstimmen.get((typ, "ultimate"))
            if ton is not None and schluessel not in self.eigene_stimmen:
                self.stimmen[schluessel] = ton
                self.standardstimmen.add(schluessel)
        # Final bestätigte VOICEVOX-WAVs aller sieben Gefährten. Die gelieferten
        # Originaldaten bleiben unverändert unter manifestkompatiblen Pfaden.
        # Ältere individuelle Rufe dienen nur als Rückfall bei fehlender Datei.
        for typ, figur in enumerate(FINALE_FIGUREN):
            for ereignis, aliases in (
                ("greeting", ("gruss", "begegnung", "auswahl")),
                ("battle_cry", ("combo", "spezial", "boss")),
                ("ultimate", ("ultimate",)),
            ):
                pfad = pfad_zu_ressource("medien", "stimmen", "final", "assets", "audio",
                                         "voices", figur, ereignis + ".wav")
                if not pfad.is_file():
                    continue
                try:
                    ton = pygame.mixer.Sound(str(pfad))
                except (pygame.error, OSError):
                    LOGGER.warning("Finalstimme nicht ladbar: %s/%s", figur, ereignis)
                    continue
                # Pygame-Kanalverstärkung ist auf 1.0 begrenzt. Deshalb
                # ausschließlich Lunas leise Clips in den bereits decodierten
                # PCM-Puffer verstärken; weder Datei noch Zeitachse verändern.
                if typ == 3 and ereignis in ("greeting", "battle_cry"):
                    ton = self._normalisiere_luna(ton)
                self.finale_stimmen[typ, ereignis] = ton
                for alias in aliases:
                    self.figurenstimmen[typ, alias] = ton
                if ereignis == "ultimate":
                    schluessel = f"ultimate_{typ}"
                    if schluessel not in self.eigene_stimmen:
                        self.stimmen[schluessel] = ton
                        self.standardstimmen.add(schluessel)
            # Kein falscher Sieges- oder Niederlagentext aus einer anderen
            # Besetzung. Für diese nicht gelieferten Ereignisse bleiben
            # die sprachlich passenden generischen Reaktionen erhalten.
            if all((typ, ereignis) in self.finale_stimmen
                   for ereignis in ("greeting", "battle_cry", "ultimate")):
                for ereignis in ("sieg", "niederlage"):
                    self.figurenstimmen.pop((typ, ereignis), None)
        # Gebündelte A/B-Proben sind unabhängig von der Standardstimme ladbar.
        for typ in ULTIMATE_VARIANTEN_TYPEN:
            for variante in ("a", "b"):
                pfad = pfad_zu_ressource("medien", "stimmen", "varianten",
                                         f"ultimate_{typ}_{variante}.ogg")
                if pfad.is_file():
                    try:
                        self.ultimate_varianten_stimmen[typ, variante] = pygame.mixer.Sound(str(pfad))
                    except (pygame.error, OSError):
                        LOGGER.warning("Ultimate-Variante nicht ladbar: %s", pfad.name)
        self._aktualisiere_musik()

    @staticmethod
    def _normalisiere_luna(ton: pygame.mixer.Sound) -> pygame.mixer.Sound:
        """10 dB mehr Lautheit mit Spitzenpegelreserve im nativen 16-Bit-Mixer.

        Linearer Gain erhält Ausdruck, Klangfarbe und genaue Abspieldauer.
        Der Grenzwert wird bereits für den gesamten Clip berechnet; es kommt
        nicht zu sampleweisem Clipping oder einer geänderten Dynamik.
        """
        try:
            samples = array("h")
            samples.frombytes(ton.get_raw())
            spitze = max((abs(wert) for wert in samples), default=0)
            if not spitze:
                return ton
            gain = min(10.0 ** (LUNA_LAUTHEITS_GAIN_DB / 20.),
                       LUNA_SPITZENPEGEL * 32767 / spitze)
            if gain <= 1.:
                return ton
            normalisiert = array("h", (round(wert * gain) for wert in samples))
            return pygame.mixer.Sound(buffer=normalisiert.tobytes())
        except (ValueError, pygame.error, OverflowError) as fehler:
            LOGGER.warning("Luna-Laufzeitgain nicht verfügbar: %s", fehler)
            return ton

    def _ultimate_stimmlautstaerke(self):
        if not self._stimmen_hoerbar():
            return 0.
        return (min(REN_STIMME_MAX, self.effekt_lautstaerke * REN_STIMME_GAIN)
                if self._ren_ultimate_stimme else min(1., self.effekt_lautstaerke * 1.12))

    def _ren_mischung_aktualisieren(self):
        """Blitzspitzen nur während Rens tatsächlichem Ruf absenken.

        Bei anderen Helden, Pause, Abbruch, Mute und fehlender Stimme keine
        versehentliche persistente Dämpfung in den nächsten Film übernehmen.
        """
        if not self.aktiv:
            return
        try:
            laut = 0. if self.stumm else self.effekt_lautstaerke
            pygame.mixer.Channel(KINO_AOI_KANAL).set_volume(
                laut * .95 * (REN_KINO_DUCK if self._kino_held_typ == 4 and self._ren_ultimate_stimme else 1.))
            pygame.mixer.Channel(4).set_volume(
                laut * (REN_TREFFER_DUCK if self._ultimate_treffer_typ == 4 and self._ren_ultimate_stimme else 1.))
        except pygame.error as fehler:
            LOGGER.warning("Ren-Mischung nicht verfügbar: %s", fehler)

    def _ton(self, frequenzen: tuple[float,...], dauer: float) -> pygame.mixer.Sound:
        """Sanfte, glockenartige Töne im tatsächlichen Mixerformat erzeugen."""
        samples=array("h")
        n=int(self.rate*dauer)
        abstand=dauer/(len(frequenzen)+1)
        for i in range(n):
            t=i/self.rate
            signal=0.
            for j,f in enumerate(frequenzen):
                d=t-j*abstand
                if d>=0:
                    attack=min(1.,d/.008)
                    env=attack*math.exp(-d*10)*min(1.,(dauer-t)/.035)
                    signal+=(math.sin(math.tau*f*d)+.18*math.sin(math.tau*f*2*d))*env*.23
            wert=int(max(-1.,min(1.,signal))*32767)
            for _ in range(self.kanaele):
                samples.append(wert)
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def _magie(self,start:float,ende:float,dauer:float)->pygame.mixer.Sound:
        """Ein kurzer, sanft einsetzender Energieschweif mit harmonischem Ausklang."""
        samples=array("h")
        zufall=random.Random(int(start))
        phase=0.
        weich=0.
        for i in range(int(self.rate*dauer)):
            t=i/self.rate
            anteil=t/dauer
            frequenz=start+(ende-start)*anteil**.72
            phase+=math.tau*frequenz/self.rate
            weich=.87*weich+.13*zufall.uniform(-1,1)
            envelope=min(1.,t/.035)*max(0.,1.-anteil)**1.5
            signal=(.10*math.sin(phase)+.055*math.sin(phase*1.5)+.035*math.sin(phase*2)+.18*weich)*envelope
            wert=int(max(-1.,min(1.,signal))*32767)
            for _ in range(self.kanaele):
                samples.append(wert)
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def _ultimate_klang(self, dauer: float, start: float, ende: float,
                        rauschen: float, impulse: tuple[float, ...],
                        abstand: float, abklingen: float) -> pygame.mixer.Sound:
        daten = self._ultimate_rohdaten(self.rate, self.kanaele, dauer, start, ende,
                                        rauschen, impulse, abstand, abklingen)
        return pygame.mixer.Sound(buffer=daten)

    @staticmethod
    @lru_cache(maxsize=28)
    def _ultimate_rohdaten(rate: int, kanaele: int, dauer: float, start: float,
                           ende: float, rauschen: float, impulse: tuple[float, ...],
                           abstand: float, abklingen: float) -> bytes:
        """Kombiniert pro Figur eine eigene Tonbewegung mit kurzen Impulsen.

        Der Signalpegel bleibt auch mit mehreren Impulsen begrenzt. Die lokale
        Zufallsquelle sorgt für reproduzierbare Klänge und verändert keine
        Zufallswerte der Spiellogik.
        """
        samples = array("h")
        zufall = random.Random(round(start))
        phase = 0.
        weich = 0.
        for i in range(int(rate * dauer)):
            t = i / rate
            anteil = t / dauer
            phase += math.tau * (start + (ende - start) * anteil ** .68) / rate
            weich = .88 * weich + .12 * zufall.uniform(-1, 1)
            huelle = min(1., t / .025) * (1. - anteil) ** 1.65
            signal = (.105 * math.sin(phase) + .04 * math.sin(phase * 2.)
                      + rauschen * weich) * huelle
            for j, frequenz in enumerate(impulse):
                seit = t - j * abstand
                if seit >= 0.:
                    impuls_huelle = min(1., seit / .006) * math.exp(-seit * abklingen)
                    signal += .12 * impuls_huelle * (math.sin(math.tau * frequenz * seit)
                                                    + .25 * math.sin(math.tau * frequenz * 2. * seit))
            signal *= min(1., max(0., (dauer - t) / .04))
            wert = round(max(-1., min(1., signal)) * 32767)
            for _ in range(kanaele):
                samples.append(wert)
        # Nur PCM-Daten zwischenspeichern, keine mixergebundenen Sound-Objekte.
        return samples.tobytes()

    def setze_lautstaerken(self,musik:float,effekte:float,stumm:bool,stimmen:bool=True)->None:
        self.musik_lautstaerke=max(0.,min(1.,musik))
        self.effekt_lautstaerke=max(0.,min(1.,effekte))
        self.stumm=stumm
        self.stimmen_aktiv=stimmen
        self._aktualisiere_musik()
        if self.aktiv:
            for i in (0,1,3,4):
                pygame.mixer.Channel(i).set_volume(0. if stumm else self.effekt_lautstaerke)
            pygame.mixer.Channel(2).set_volume(min(1., self.effekt_lautstaerke * 1.12)
                                                if self._stimmen_hoerbar() else 0.)
            pygame.mixer.Channel(ULTIMATE_STIMMKANAL).set_volume(self._ultimate_stimmlautstaerke())
            if self.stumm or self.effekt_lautstaerke <= 0.:
                # Nach Entstummen keinen übersprungenen Kinoton nachholen.
                self.kino_aoi_stop()
            self._ren_mischung_aktualisieren()
        # Absichtlich ausgeschaltete Rufe nicht beim Wiedereinschalten nachholen.
        if not self._stimmen_hoerbar():
            self.stimmen_zuruecksetzen()

    @property
    def musiktitel(self) -> str:
        return WELTMUSIK[self.musik_aktuell][1]

    def _musik_laden(self, welt: str) -> None:
        """Spielmusik streamen; fehlende Weltdateien fallen auf das Anfangsstück zurück."""
        if not self.aktiv:
            return
        alternativen = (welt,) if welt == STARTWELT else (welt, STARTWELT)
        self.musik_verfuegbar = False
        for thema in alternativen:
            try:
                pygame.mixer.music.load(str(pfad_zu_ressource("medien","musik",WELTMUSIK[thema][0])))
                self.musik_aktuell = thema
                self.musik_faktor = 0.0
                pygame.mixer.music.set_volume(0.0)
                pygame.mixer.music.play(loops=-1)
                self.musik_verfuegbar = True
                return
            except (pygame.error,OSError) as fehler:
                LOGGER.warning("Weltmusik %s nicht verfügbar: %s", thema, fehler)

    def setze_welt(self, welt: str) -> None:
        """Ein neuer Titel wird weich ausgeblendet und ersetzt, nicht bei jedem Level neu gestartet."""
        welt = welt if welt in WELTMUSIK else STARTWELT
        if welt == self.musik_wunsch:
            return
        self.musik_wunsch = welt
        self._musik_wechselt = not (welt == self.musik_aktuell and self.musik_verfuegbar)

    def update(self, delta: float) -> None:
        """Musiküberblendung und Sprach-Warteschlange ohne blockierendes Warten."""
        if not self.aktiv:
            return
        delta = max(0.0,min(.25,delta))
        if self._musik_wechselt:
            self.musik_faktor=max(0.0,self.musik_faktor-delta/0.55)
            if self.musik_faktor <= 0.001 or not self.musik_verfuegbar:
                self._musik_laden(self.musik_wunsch)
                self._musik_wechselt=False
        else:
            self.musik_faktor=min(1.,self.musik_faktor+delta/.85)
        self._aktualisiere_musik()
        self._aktualisiere_stimmen()

    def _aktualisiere_musik(self)->None:
        if not self.aktiv or not self.musik_verfuegbar:
            return
        try:
            pygame.mixer.music.set_volume(0. if self.stumm else self.musik_lautstaerke*self.musik_faktor)
            if not pygame.mixer.music.get_busy():
                pygame.mixer.music.play(loops=-1)
        except pygame.error as fehler:
            self.musik_verfuegbar=False
            LOGGER.warning("Musikstart fehlgeschlagen: %s",fehler)

    def spiele(self,name:str)->None:
        if not self.aktiv or self.stumm:
            return
        ton=self.toene.get(name)
        if ton is None:
            return
        # Ultimates dürfen nicht durch normale Trefferklänge abgeschnitten werden.
        kanal=pygame.mixer.Channel(4 if name in ULTIMATE_RUFE else 3 if name in ("stern1","stern2","stern3") else 1 if name.startswith("combo") or name in ("stern","sieg") else 0)
        if name in ULTIMATE_RUFE:
            self._ultimate_treffer_typ = int(name.rsplit("_", 1)[1])
            faktor = REN_TREFFER_DUCK if self._ren_ultimate_stimme and self._ultimate_treffer_typ == 4 else 1.
            kanal.set_volume(self.effekt_lautstaerke * faktor)
        else:
            kanal.set_volume(self.effekt_lautstaerke)
        kanal.play(ton)

    def kino_aoi_start(self, dauer: float) -> None:
        """Nur die volle/kurze Aoi-Sequenz vertonen, nicht Instant-Ultimates.

        Der angepasste Effekt enthält Aufbau, Wasserbewegung und magischen
        Ausklang, aber weder Sprache noch den Treffer auf dem Spielfeld.
        Es gibt genau einen nicht wiederholten Sound pro Start.
        """
        self._kino_start(self.kino_aoi_toene.get(dauer), typ=0)

    def kino_held_start(self, typ: int, dauer: float) -> None:
        """Eigenes Geräusch je Held auf demselben exklusiven Filmkanal."""
        self._kino_start(self.kino_held_toene.get((typ, dauer)), typ=typ)

    def _kino_start(self, ton, typ: int | None = None) -> None:
        self.kino_aoi_stop()
        if not self.aktiv or self.stumm or self.effekt_lautstaerke <= 0. or ton is None:
            return
        try:
            kanal = pygame.mixer.Channel(KINO_AOI_KANAL)
            self._kino_held_typ = typ
            faktor = REN_KINO_DUCK if typ == 4 and self._ren_ultimate_stimme else 1.
            kanal.set_volume(self.effekt_lautstaerke * .95 * faktor)
            kanal.play(ton)
            self._kino_aoi_aktiv = True
        except pygame.error as fehler:
            LOGGER.warning("Kinotonstart fehlgeschlagen: %s", fehler)

    def kino_aoi_sync(self, pausiert: bool = False) -> None:
        """Pause und Fortsetzen folgen der filmischen Bildfolge ohne Neustart."""
        if not self._kino_aoi_aktiv or not self.aktiv:
            return
        if self.stumm or self.effekt_lautstaerke <= 0.:
            self.kino_aoi_stop()
            return
        pausiert = bool(pausiert)
        try:
            kanal = pygame.mixer.Channel(KINO_AOI_KANAL)
            if not kanal.get_busy():
                self._kino_aoi_aktiv = self._kino_aoi_pausiert = False
                self._kino_held_typ = None
            elif pausiert != self._kino_aoi_pausiert:
                if pausiert:
                    kanal.pause()
                else:
                    kanal.unpause()
                self._kino_aoi_pausiert = pausiert
        except pygame.error as fehler:
            LOGGER.warning("Kinotonkanal nicht verfügbar: %s", fehler)
            self.kino_aoi_stop()

    def kino_aoi_stop(self) -> None:
        """Beim Ende, Überspringen oder Moduswechsel sofort verstummen."""
        if self.aktiv and self._kino_aoi_aktiv:
            try:
                pygame.mixer.Channel(KINO_AOI_KANAL).stop()
            except pygame.error as fehler:
                LOGGER.warning("Kinoton nicht stoppbar: %s", fehler)
        self._kino_aoi_aktiv = self._kino_aoi_pausiert = False
        self._kino_held_typ = None

    def _stimmen_hoerbar(self) -> bool:
        return (self.aktiv and not self.stumm and self.stimmen_aktiv
                and self.effekt_lautstaerke > 0)

    def stimmen_zuruecksetzen(self) -> None:
        """Alte Level- oder Vorschau-Rufe bei einem Kontextwechsel entfernen."""
        self._stimmen_warteschlange.clear()
        self._stimmen_vorschau = None
        self._stimmen_pausiert = False
        self._ultimate_stimme_aktiv = False
        self._ren_ultimate_stimme = False
        self._ren_mischung_aktualisieren()
        if self.aktiv:
            try:
                pygame.mixer.Channel(2).stop()
                pygame.mixer.Channel(ULTIMATE_STIMMKANAL).stop()
            except pygame.error as fehler:
                LOGGER.warning("Sprachkanal nicht verfügbar: %s", fehler)

    def stimmen_kontext(self, kontext: str, pausiert: bool = False) -> None:
        """Spiel und Ergebnis teilen ihre Rufe; Menüwechsel räumen den Kanal auf.

        Eine Pause desselben Spiels hält den laufenden Ruf und die Warteschlange
        an. Das Verlassen des Spielkontexts verwirft hingegen alle alten Rufe.
        """
        if kontext != self._stimmen_kontext:
            self.stimmen_zuruecksetzen()
            self._stimmen_kontext = kontext
        pausiert = bool(pausiert)
        if pausiert != self._stimmen_pausiert:
            self._stimmen_pausiert = pausiert
            if self.aktiv:
                try:
                    kanal = pygame.mixer.Channel(2)
                    ult = pygame.mixer.Channel(ULTIMATE_STIMMKANAL)
                    if pausiert:
                        kanal.pause()
                        ult.pause()
                    else:
                        ult.unpause()
                        if not self._ultimate_stimme_aktiv:
                            kanal.unpause()
                except pygame.error as fehler:
                    LOGGER.warning("Sprachkanal nicht verfügbar: %s", fehler)

    def _aktualisiere_stimmen(self) -> None:
        """Den nächsten anstehenden Ruf nur auf dem freien Sprachkanal starten."""
        if not self._stimmen_hoerbar() or self._stimmen_pausiert:
            return
        try:
            kanal = pygame.mixer.Channel(2)
            if self._ultimate_stimme_aktiv:
                if pygame.mixer.Channel(ULTIMATE_STIMMKANAL).get_busy():
                    return
                self._ultimate_stimme_aktiv = False
                if self._ren_ultimate_stimme:
                    self._ren_ultimate_stimme = False
                    self._ren_mischung_aktualisieren()
                kanal.unpause()
            if not self._stimmen_warteschlange and self._stimmen_vorschau is None:
                return
            if kanal.get_busy():
                return
            if self._stimmen_warteschlange:
                ton = self._stimmen_warteschlange.popleft()
            else:
                ton = self._stimmen_vorschau
                self._stimmen_vorschau = None
            kanal.set_volume(min(1., self.effekt_lautstaerke * 1.12))
            kanal.play(ton)
        except pygame.error as fehler:
            LOGGER.warning("Sprachausgabe fehlgeschlagen: %s", fehler)
            self.stimmen_zuruecksetzen()

    def setze_ultimate_varianten(self, varianten: dict) -> None:
        """Ungültige oder fehlende Wahlen wieder auf Standard setzen."""
        varianten = varianten if isinstance(varianten, dict) else {}
        for typ in ULTIMATE_VARIANTEN_TYPEN:
            wert = varianten.get(typ, varianten.get(int(typ), "standard"))
            self.ultimate_varianten[typ] = (
                wert if isinstance(wert, str) and wert in ULTIMATE_VARIANTEN else "standard"
            )

    def _ultimate_stimme(self, typ: str, variante: str | None = None,
                         ersatz_erlaubt: bool = True) -> pygame.mixer.Sound | None:
        """Finale Besetzung im Spiel; alte Varianten für Proben oder Rückfall."""
        # Die finale Besetzung ist verbindlich. Alte Profilpräferenzen A/B
        # sind keine neue Freigabe und dürfen sie nicht unbemerkt übersteuern.
        # Explizite A/B-Vorschauen bleiben verfügbar; eigene Nutzerdateien
        # im Stimmen-Hauptordner behalten den Vorrang für die Spielstimme.
        if variante is None and typ in ("0", "1", "2", "3", "4", "5", "6") and (int(typ), "ultimate") in self.finale_stimmen:
            return self.stimmen.get(f"ultimate_{typ}")
        variante = self.ultimate_varianten.get(typ, "standard") if variante is None else variante
        if typ in ULTIMATE_VARIANTEN_TYPEN and variante in ("a", "b"):
            ton = self.ultimate_varianten_stimmen.get((typ, variante))
            if ton is not None or not ersatz_erlaubt:
                return ton
        return self.stimmen.get(f"ultimate_{typ}")

    def ultimate_stimmprobe(self, typ: int | str, variante: str) -> bool:
        """Die gewünschte Probe abspielen, ohne die Spielauswahl zu ändern.

        Fehlende Audiodateien werden nicht als andere Probe ausgegeben;
        das Spiel selbst behält für solche Fälle seinen Standardrückfall.
        """
        typ = str(typ)
        if (typ not in ULTIMATE_VARIANTEN_TYPEN or
                variante not in ULTIMATE_VARIANTEN or not self._stimmen_hoerbar()):
            return False
        ton = self._ultimate_stimme(typ, variante, ersatz_erlaubt=False)
        if ton is None:
            return False
        self._stimme_einreihen(ton, vorschau=True)
        return True

    def figurenstimme(self, typ: int | str, ereignis: str, *, vorschau: bool = False) -> bool:
        """Nur einen geeigneten bestätigten Ausschnitt anfordern.

        Der Aufrufer kann bei False einen generischen Spielruf verwenden.
        Eine fehlende oder stummgeschaltete Stimme löst keine Warteschlange
        außerhalb des passenden Kontexts aus.
        """
        if not self._stimmen_hoerbar():
            return False
        if not vorschau and self._stimmen_kontext not in ("spiel", "figur"):
            return False
        try:
            typ = int(typ)
        except (ValueError, TypeError):
            return False
        ton = self.figurenstimmen.get((typ, ereignis))
        if ton is None:
            return False
        # Direkt angeforderte Ultimates respektieren ebenfalls die
        # explizit gewählte A/B-Variante und eigene Nutzerdateien.
        if ereignis == "ultimate":
            ton = self._ultimate_stimme(str(typ))
            if ton is None:
                return False
        self._stimme_einreihen(ton, vorschau)
        return True

    def stimme(self, name: str, vorschau: bool = False, *, typ: int | str | None = None,
               synchron: bool = False) -> None:
        """Jeden tatsächlichen Komboruf behalten und nacheinander wiedergeben."""
        if not self._stimmen_hoerbar():
            return
        # Nur passende, dem tatsächlichen Ereignis zugeordnete Figurenrufe.
        # Nutzerdateien aus dem Stimmen-Hauptordner behalten ihren Vorrang.
        if (typ is not None and name not in self.eigene_stimmen
                and not (name.startswith("combo") and "combo" in self.eigene_stimmen)):
            ereignis = "combo" if name.startswith("combo") else name
            if ereignis in ("combo", "spezial", "sieg", "niederlage") and self.figurenstimme(
                    typ, ereignis, vorschau=vorschau):
                return
        if name in ULTIMATE_RUFE:
            ton = self._ultimate_stimme(name.rsplit("_", 1)[1])
        else:
            ton = self.stimmen.get(name)
        if ton is None and name.startswith("combo"):
            ton=self.stimmen.get("combo") or self.stimmen.get("combo2")
        if ton is None and name in ULTIMATE_RUFE:
            # Fehlende individuelle Rufe bleiben als Spezialruf hörbar.
            ton=self.stimmen.get("spezial") or self.stimmen.get("sieg")
        if ton is None and vorschau and self.stimmen:
            ton=next(iter(self.stimmen.values()))
        if ton is not None:
            if synchron and not vorschau and name in ULTIMATE_RUFE:
                self._synchroner_ultimate_ruf(ton)
            else:
                self._stimme_einreihen(ton, vorschau)

    def ultimate_sprachdauer(self, typ: int) -> float | None:
        """Laufzeitlänge der wirklich verwendeten Aufnahme (auch bei Nutzerdatei)."""
        ton = self._ultimate_stimme(str(typ))
        if ton is None:
            ton = self.stimmen.get("spezial") or self.stimmen.get("sieg")
        return ton.get_length() if ton is not None else None

    def _synchroner_ultimate_ruf(self, ton) -> None:
        """Filmzeit statt FIFO: normaler Sprachkanal pausiert bis zum Rufende.

        Der separate Trefferkanal und Kinoeffekt dürfen weiterlaufen.
        Quick-Rufe dürfen über den Treffer hinaus erst vollständig ausklingen.
        Ein später bewusst gestartetes neues Ultimate hat Vorrang.
        """
        if not self._stimmen_hoerbar() or self._stimmen_pausiert:
            return
        if self._stimmen_kontext not in ("spiel", "figur"):
            return
        try:
            kanal = pygame.mixer.Channel(ULTIMATE_STIMMKANAL)
            pygame.mixer.Channel(2).pause()
            self._ren_ultimate_stimme = ton is self._ultimate_stimme("4")
            kanal.set_volume(self._ultimate_stimmlautstaerke())
            self._ren_mischung_aktualisieren()
            kanal.play(ton)
            self._ultimate_stimme_aktiv = True
        except pygame.error as fehler:
            LOGGER.warning("Synchroner Ultimate-Ruf fehlgeschlagen: %s", fehler)
            self._ultimate_stimme_aktiv = False
            self._ren_ultimate_stimme = False
            self._ren_mischung_aktualisieren()
            pygame.mixer.Channel(2).unpause()
            self._stimme_einreihen(ton, False)

    def _stimme_einreihen(self, ton: pygame.mixer.Sound, vorschau: bool) -> None:
        if vorschau:
            # Mehrfaches Antippen der Vorschau ist kein Spielereignis: nur
            # die jeweils letzte noch nicht gestartete Auswahl vormerken.
            if self._stimmen_kontext == "aus":
                self.stimmen_kontext("vorschau")
            self._stimmen_vorschau = ton
        elif self._stimmen_kontext in ("spiel", "figur"):
            self._stimmen_warteschlange.append(ton)
        else:
            return
        self._aktualisiere_stimmen()
