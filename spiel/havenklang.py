"""Dezenter, separater Umgebungsmix für die Stadt (kein Musiktitelwechsel)."""
import logging
import pygame
from spiel.ressourcen import pfad_zu_ressource

LOGGER=logging.getLogger(__name__)
_AMBIENTE = (("haven_tag.ogg", 7), ("haven_nacht.ogg", 8), ("haven_regen.ogg", 9))


class HavenKlang:
    """Drei loopende Klangflächen, die Tageszeit und Wetter sanft mischen."""
    def __init__(self):
        self.toene = None
        self.staerken = [0.,0.,0.]

    def _laden(self):
        if self.toene is not None:
            return
        self.toene = []
        # Die ersten sieben Kanäle gehören weiterhin den etablierten Effekten
        # und Stimmen. Die Umgebung darf diese nie belegen oder anhalten.
        pygame.mixer.set_reserved(10)
        for datei, kanal in _AMBIENTE:
            try:
                ton = pygame.mixer.Sound(str(pfad_zu_ressource("medien","atmosphaere",datei)))
                self.toene.append((ton,kanal))
            except (OSError, pygame.error) as fehler:
                LOGGER.warning("Haven-Umgebungsklang %s fehlt: %s",datei,fehler)
                self.toene.append((None,kanal))

    def stopp(self):
        if self.toene is not None and pygame.mixer.get_init():
            for ton,kanal in self.toene:
                if ton is not None:
                    pygame.mixer.Channel(kanal).stop()
        self.staerken[:] = [0.,0.,0.]

    def aktualisieren(self, aktiv, atmos, delta, effektlautstaerke):
        if not aktiv or not pygame.mixer.get_init() or effektlautstaerke <= 0.:
            self.stopp()
            return
        self._laden()
        nacht,regen=atmos.nacht,atmos.regen
        # Regen überdeckt die trockenen Naturgeräusche, aber nicht die Musik.
        trocken=1.-.85*regen
        faktor=.51*max(0.,min(1.,effektlautstaerke))
        ziele=((1.-nacht)*trocken*faktor,nacht*trocken*faktor,regen*faktor)
        gleiten = min(1.,max(0.,delta)*2.8)
        for i,((ton,kanal),ziel) in enumerate(zip(self.toene,ziele)):
            if ton is None:
                continue
            self.staerken[i] += (ziel-self.staerken[i])*gleiten
            k=pygame.mixer.Channel(kanal)
            if self.staerken[i]>.003:
                k.set_volume(self.staerken[i])
                if not k.get_busy():
                    k.play(ton, loops=-1)
            else:
                k.stop()
