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
ULTIMATE_RUFE = tuple(f"ultimate_{id_}" for id_ in range(7))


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
        self.stimmen: dict[str, pygame.mixer.Sound] = {}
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
            pygame.mixer.set_reserved(5)  # Effekte, Combo, Stimmen, Sterne, Ultimate; Musik separat.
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
        for name in ("combo2","combo3","combo4","spezial","sieg","combo",*ULTIMATE_RUFE):
            for endung in (".ogg",".wav",".mp3"):
                pfad=pfad_zu_ressource("medien","stimmen",name+endung)
                if pfad.is_file():
                    try:
                        self.stimmen[name]=pygame.mixer.Sound(str(pfad))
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
        self._aktualisiere_musik()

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
        kanal.set_volume(self.effekt_lautstaerke)
        kanal.play(ton)

    def _stimmen_hoerbar(self) -> bool:
        return (self.aktiv and not self.stumm and self.stimmen_aktiv
                and self.effekt_lautstaerke > 0)

    def stimmen_zuruecksetzen(self) -> None:
        """Alte Level- oder Vorschau-Rufe bei einem Kontextwechsel entfernen."""
        self._stimmen_warteschlange.clear()
        self._stimmen_vorschau = None
        self._stimmen_pausiert = False
        if self.aktiv:
            try:
                pygame.mixer.Channel(2).stop()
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
                    if pausiert:
                        kanal.pause()
                    else:
                        kanal.unpause()
                except pygame.error as fehler:
                    LOGGER.warning("Sprachkanal nicht verfügbar: %s", fehler)

    def _aktualisiere_stimmen(self) -> None:
        """Den nächsten anstehenden Ruf nur auf dem freien Sprachkanal starten."""
        if not self._stimmen_hoerbar() or self._stimmen_pausiert:
            return
        if not self._stimmen_warteschlange and self._stimmen_vorschau is None:
            return
        try:
            kanal = pygame.mixer.Channel(2)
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

    def stimme(self,name:str,vorschau:bool=False)->None:
        """Jeden tatsächlichen Komboruf behalten und nacheinander wiedergeben."""
        if not self._stimmen_hoerbar():
            return
        ton=self.stimmen.get(name)
        if ton is None and name.startswith("combo"):
            ton=self.stimmen.get("combo") or self.stimmen.get("combo2")
        if ton is None and name in ULTIMATE_RUFE:
            # Fehlende individuelle Rufe bleiben als Spezialruf hörbar.
            ton=self.stimmen.get("spezial") or self.stimmen.get("sieg")
        if ton is None and vorschau and self.stimmen:
            ton=next(iter(self.stimmen.values()))
        if ton is None:
            return
        if vorschau:
            # Mehrfaches Antippen der Vorschau ist kein Spielereignis: nur
            # die jeweils letzte noch nicht gestartete Auswahl vormerken.
            if self._stimmen_kontext == "aus":
                self.stimmen_kontext("vorschau")
            self._stimmen_vorschau = ton
        elif self._stimmen_kontext == "spiel":
            self._stimmen_warteschlange.append(ton)
        else:
            return
        self._aktualisiere_stimmen()
