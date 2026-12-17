"""Entspannter Musikloop und eigenständige Effekte; stummer Ersatz bei Audiofehlern."""
from array import array
import logging
import math
import random
import pygame
from spiel.ressourcen import pfad_zu_ressource

LOGGER=logging.getLogger(__name__)

class Audio:
    def __init__(self) -> None:
        self.aktiv = False
        self.musik_verfuegbar = False
        self.musik_lautstaerke = .38
        self.effekt_lautstaerke = .55
        self.stumm = False
        self.stimmen_aktiv = True
        self.toene: dict[str, pygame.mixer.Sound] = {}
        self.stimmen: dict[str, pygame.mixer.Sound] = {}
        self.letzte_stimme = 0
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100,size=-16,channels=2,buffer=512)
            self.rate, formatwert, self.kanaele = pygame.mixer.get_init()
            if formatwert != -16 or self.kanaele not in (1,2):
                pygame.mixer.quit()
                pygame.mixer.init(frequency=44100,size=-16,channels=2,buffer=512)
                self.rate, _, self.kanaele = pygame.mixer.get_init()
            pygame.mixer.set_num_channels(12)
            pygame.mixer.set_reserved(3)  # Effekte, Combo, Stimmen; Streaming-Musik läuft separat.
            self.toene = {
                "auswahl":self._ton((660,),.08),
                "tausch":self._ton((392,523),.15),
                "treffer":self._ton((523,659,784),.24),
                "spezial":self._ton((523,698,880,1047),.38),
                "combo2":self._ton((659,784,1047),.39),
                "combo3":self._ton((587,740,880,1175),.44),
                "combo4":self._ton((659,831,988,1319,1568),.54),
                "stern":self._ton((880,1175,1568),.30),
                "sieg":self._ton((523,659,784,1047),.82),
                "niederlage":self._ton((392,349,294),.50),
            }
            # Eigene Klangfarben für die sieben Kräfte: leises Rauschen plus Arpeggios.
            for art,(start,ende,dauer) in {
                "linie_h":(430,1050,.42),"linie_v":(600,1520,.45),
                "diagonal":(520,1150,.50),"aura":(660,1220,.63),
                "explosion":(350,890,.58),"kreuz":(500,1380,.57),"nova":(170,1680,.79),
            }.items():
                self.toene["magie_"+art]=self._magie(start,ende,dauer)
            self.aktiv=True
        except pygame.error as fehler:
            LOGGER.warning("Audioausgabe nicht verfügbar: %s",fehler)
            return
        try:
            pygame.mixer.music.load(str(pfad_zu_ressource("medien","musik","azure_reverie.ogg")))
            self.musik_verfuegbar=True
        except (pygame.error,OSError) as fehler:
            LOGGER.warning("Musikdatei nicht verfügbar: %s",fehler)
        for name in ("combo2","combo3","combo4","spezial","sieg","combo"):
            for endung in (".ogg",".wav",".mp3"):
                pfad=pfad_zu_ressource("medien","stimmen",name+endung)
                if pfad.is_file():
                    try:
                        self.stimmen[name]=pygame.mixer.Sound(str(pfad))
                        break
                    except (pygame.error,OSError):
                        LOGGER.warning("Stimme %s nicht ladbar.",pfad.name)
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

    def setze_lautstaerken(self,musik:float,effekte:float,stumm:bool,stimmen:bool=True)->None:
        self.musik_lautstaerke=max(0.,min(1.,musik))
        self.effekt_lautstaerke=max(0.,min(1.,effekte))
        self.stumm=stumm
        self.stimmen_aktiv=stimmen
        self._aktualisiere_musik()
        if self.aktiv:
            for i in range(3):
                pygame.mixer.Channel(i).set_volume(0. if stumm or (i==2 and not stimmen) else self.effekt_lautstaerke)
            if not stimmen or stumm:
                pygame.mixer.Channel(2).stop()

    def _aktualisiere_musik(self)->None:
        if not self.aktiv or not self.musik_verfuegbar:
            return
        try:
            pygame.mixer.music.set_volume(0. if self.stumm else self.musik_lautstaerke)
            if not pygame.mixer.music.get_busy():
                pygame.mixer.music.play(loops=-1,fade_ms=1200)
        except pygame.error as fehler:
            self.musik_verfuegbar=False
            LOGGER.warning("Musikstart fehlgeschlagen: %s",fehler)

    def spiele(self,name:str)->None:
        if not self.aktiv or self.stumm:
            return
        ton=self.toene.get(name)
        if ton is None:
            return
        kanal=pygame.mixer.Channel(1 if name.startswith("combo") or name in ("stern","sieg") else 0)
        kanal.set_volume(self.effekt_lautstaerke)
        kanal.play(ton)

    def stimme(self,name:str,vorschau:bool=False)->None:
        """Kurze, stufenabhängige Jubelrufe; kein Überlagern und kein Dauerreden."""
        if not self.aktiv or self.stumm or not self.stimmen_aktiv:
            return
        ton=self.stimmen.get(name)
        if ton is None and name.startswith("combo"):
            ton=self.stimmen.get("combo") or self.stimmen.get("combo2")
        if ton is None and vorschau and self.stimmen:
            ton=next(iter(self.stimmen.values()))
        if ton is None:
            return
        jetzt=pygame.time.get_ticks()
        if not vorschau and self.letzte_stimme and jetzt-self.letzte_stimme<1600:
            return
        kanal=pygame.mixer.Channel(2)
        if kanal.get_busy() and not vorschau:
            return
        kanal.set_volume(min(1.,self.effekt_lautstaerke*1.12))
        kanal.play(ton)
        self.letzte_stimme=jetzt
