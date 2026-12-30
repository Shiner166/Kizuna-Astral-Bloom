"""Offline-Expeditionen: zwei Gefährten, fünf Routen, sieben Erinnerungsstücke.

Die Dauer wird ausschließlich in gespeicherten Spiel-Siegen gemessen. Keine
Wartezeiten, zufälligen Lootboxen oder Änderungen an der Match-3-Besetzung.
Belohnungen und Geschichten stammen aus unveränderlichen Katalogen; der
Spielstand enthält allein Aufträge, Fortschrittszähler und Andenken-IDs.
"""

from dataclasses import dataclass
from typing import Any

from spiel.ausbau import RESSOURCEN, ressourcen_gutschreiben

Text = tuple[str, str]  # Deutsch, Englisch
MAX_EXPEDITIONEN = 2
HELDEN_NAMEN = ("Aoi", "Yuki", "Hana", "Luna", "Ren", "Kai", "Akio")
# Dieselben Einführungslevel wie die erste Gefährtenbegegnung. Sichtbare
# Porträts im Match-3-Brett machen eine Figur noch nicht zur Expeditionskraft.
HELDEN_AB_LEVEL = (1, 1, 1, 1, 4, 5, 4)


@dataclass(frozen=True)
class Route:
    id: str
    titel: Text
    ort: Text
    bild: str
    ab_level: int
    siege: int
    ressourcen: tuple[int, int, int]
    geschichte: Text


ROUTEN = (
    Route("bluetenpfad", ("Blütenpfad", "Blossom Trail"),
          ("Kirschblütengärten", "Blossom gardens"), "kirschblueten.jpg", 1, 2, (16, 5, 2),
          ("{name} findet eine überwachsene Teestube. Nach dem Aufräumen kehrt der Duft alter Kirschbäume zurück; die Gärtner schenken Holz und Kristalle.",
           "{name} finds an overgrown tea house. After it is tidied, the scent of old cherry trees returns; the gardeners offer timber and crystals.")),
    Route("waldhain", ("Flüsterhain", "Whispering Grove"),
          ("Magischer Wald", "Enchanted Forest"), "wald.jpg", 5, 2, (22, 4, 3),
          ("{name} folgt einem silbernen Pfad aus Glühwürmchen. Verlorene Waldgeister finden zu ihrer Lichtung zurück und zeigen einen Vorrat an gefallenem Holz.",
           "{name} follows a silver trail of fireflies. Lost forest spirits return to their clearing and reveal a supply of fallen timber.")),
    Route("korallenriff", ("Perlenriff", "Pearl Reef"),
          ("Versunkene Welt", "Sunken World"), "unterwasser.jpg", 9, 3, (8, 24, 4),
          ("{name} befreit eine im Tang verfangene Leuchtmuschel. Sie öffnet sich erst in ruhigem Wasser und zeigt einen Weg zu unbewohnten Kristallhöhlen.",
           "{name} frees a glowing shell tangled in kelp. It opens only in calm water, revealing a path to empty crystal caves.")),
    Route("wolkenpass", ("Wolkenpass", "Cloud Pass"),
          ("Himmelsreich", "Sky Kingdom"), "himmel.jpg", 13, 3, (9, 13, 12),
          ("{name} repariert eine Brücke aus Windseilen. Ein Wolkenschiff bringt daraufhin seine Ladung in Sicherheit und teilt die kostbare Himmelsessenz.",
           "{name} repairs a bridge of wind ropes. A cloudship carries its cargo to safety and shares its precious sky essence.")),
    Route("sternenwarte", ("Sternenwarte", "Astral Observatory"),
          ("Sternendimension", "Star Dimension"), "kosmos.jpg", 17, 4, (13, 17, 19),
          ("{name} entziffert einen verstaubten Sternenplan. Die Linsen der alten Warte bündeln das Licht ein letztes Mal und hinterlassen leuchtende Essenz.",
           "{name} deciphers a dusty star chart. The lenses of the old observatory focus the light one last time, leaving luminous essence behind.")),
)
ROUTEN_NACH_ID = {route.id: route for route in ROUTEN}


@dataclass(frozen=True)
class Andenken:
    id: str
    held: int
    route: str
    titel: Text
    geschichte: Text
    bild: str


# Je Held ein prägendes Fundstück. Die Geschichten sind optional und verraten
# keine späteren Wendungen der Kampagnenhandlung. Eigene Fundstückgrafiken.
ANDENKEN = (
    Andenken("aois_gezeitenperle", 0, "korallenriff", ("Gezeitenperle", "Tide Pearl"),
             ("Aoi lauscht einer winzigen Perle, die bei Ebbe singt. Ein alter Muschelsammler zeigt ihr, wie man den Ton bewahrt. Sie schenkt ihm ihr Lied zurück und bringt die Perle nach Haven: „Ein bisschen Meer für die, die nicht reisen können.“",
              "Aoi listens to a tiny pearl that sings at low tide. An old shell collector teaches her its tune. She returns his song and takes the pearl to Haven: “A little sea for those who cannot travel.”"), "andenken_0.jpg"),
    Andenken("yukis_wolkenspiegel", 1, "wolkenpass", ("Wolkenspiegel", "Cloud Mirror"),
             ("Yuki findet im Nebel eine zerbrochene Linse. Mit ihrer Kristallmagie sammelt sie die Splitter, ohne das Licht einzusperren. Die geheilte Linse zeigt jede Wolke in einer anderen Farbe. „Nicht alles, was zerbricht, ist verloren.“",
              "Yuki finds a broken lens in the mist. With her crystal magic, she gathers the pieces without trapping the light. The restored lens shows every cloud in a different color. “Not everything that breaks is lost.”"), "andenken_1.jpg"),
    Andenken("hanas_bluetenbrief", 2, "bluetenpfad", ("Blütenbrief", "Petal Letter"),
             ("Hana entdeckt eine Schachtel alter Wunschzettel. Sie verteilt die Briefe im Dorf, bis nur einer übrig ist: ein Dankeschön ohne Namen. Sie presst eine Blüte dazu. „Dieser hier soll in Haven an alle erinnern, die geholfen haben.“",
              "Hana discovers a box of old wish notes. She delivers them through the village until only one remains: an unsigned thank-you. She presses a petal beside it. “This one will remind Haven of everyone who helped.”"), "andenken_2.jpg"),
    Andenken("lunas_mondlinse", 3, "sternenwarte", ("Mondlinse", "Moon Lens"),
             ("In der verlassenen Warte richtet Luna ein Fernrohr nicht auf die Zukunft, sondern auf den gegenwärtigen Himmel. Ein schwacher Stern spiegelt sich in einer kleinen Linse. „Ein Stern muss nichts vorhersagen, um schön zu sein.“",
              "In the abandoned observatory, Luna points a telescope not at the future but at the present sky. A faint star reflects in a small lens. “A star need not predict anything to be beautiful.”"), "andenken_3.jpg"),
    Andenken("rens_windkompass", 4, "wolkenpass", ("Windkompass", "Wind Compass"),
             ("Ren begleitet ein verirrtes Wolkenschiff durch den Pass. Der Kapitän überlässt ihm einen alten Kompass, dessen Nadel auf den Heimathafen zeigt. Ren lächelt: „Eine Wache endet nicht am Sieg, sondern wenn alle sicher zurück sind.“",
              "Ren escorts a lost cloudship through the pass. Its captain gives him an old compass whose needle points home. Ren smiles: “A watch does not end at victory, but when everyone returns safely.”"), "andenken_4.jpg"),
    Andenken("kais_samenkapsel", 5, "waldhain", ("Samenkapsel", "Seed Keepsake"),
             ("Kai entdeckt eine verletzte Baumwurzel. Er wartet, bis das kleine Licht in ihr wieder pulsiert, und sammelt nur eine abgefallene Samenkapsel. „Vielleicht wächst in Haven ein neuer Baum. Wir müssen ihm nur Zeit lassen.“",
              "Kai discovers an injured tree root. He waits until its tiny light pulses again and takes only a fallen seed capsule. “Perhaps a new tree will grow in Haven. We only have to give it time.”"), "andenken_5.jpg"),
    Andenken("akios_sternenglut", 6, "sternenwarte", ("Sternenglut", "Star Ember"),
             ("Akio findet im Schutt eine kalte Sternenlaterne. Statt sie mit einem Feuerball zu entzünden, wärmt er sie langsam, bis ihre eigene Flamme erwacht. „Na also. Sogar Feuer braucht manchmal Geduld.“ Die kleine Glut begleitet ihn nach Haven.",
              "Akio finds a cold star lantern among the ruins. Rather than ignite it with a fireball, he warms it slowly until its own flame returns. “There we go. Even fire needs patience sometimes.” The little ember follows him to Haven."), "andenken_6.jpg"),
)
ANDENKEN_NACH_ID = {a.id: a for a in ANDENKEN}
AFFINITAETEN = tuple(a.route for a in ANDENKEN)


@dataclass(frozen=True)
class Expeditionsfund:
    held: int
    route: str
    ressourcen: dict[str, int]
    andenken: Andenken | None
    geschichte: Text


def standard_expeditionen() -> dict[str, Any]:
    return {"aktiv": [], "andenken": []}


def _held_gueltig(typ) -> bool:
    return type(typ) is int and 0 <= typ < len(ANDENKEN)


def _route_gueltig(route) -> bool:
    return isinstance(route, str) and route in ROUTEN_NACH_ID


def validiere_expeditionen(wert, freigeschaltet: int = 1):
    """Optionale V1-Erweiterung; fehlerhafte Einzelwerte werden sicher verworfen."""
    neu = standard_expeditionen()
    if not isinstance(wert, dict):
        return neu
    gesammelt = wert.get("andenken")
    if isinstance(gesammelt, list):
        neu["andenken"] = sorted({v for v in gesammelt if isinstance(v, str) and v in ANDENKEN_NACH_ID})
    aktiv = wert.get("aktiv")
    gesehen = set()
    if isinstance(aktiv, list):
        for e in aktiv:
            if not isinstance(e, dict):
                continue
            held, route, siege = e.get("held"), e.get("route"), e.get("siege")
            if (not _held_gueltig(held) or held in gesehen or not _route_gueltig(route)
                    or type(siege) is not int or siege < 0):
                continue
            katalog = ROUTEN_NACH_ID[route]
            if freigeschaltet < katalog.ab_level or siege > katalog.siege:
                continue
            neu["aktiv"].append({"held": held, "route": route, "siege": siege})
            gesehen.add(held)
            if len(neu["aktiv"]) >= MAX_EXPEDITIONEN:
                break
    return neu


def aktive_expeditionen(daten):
    return tuple(daten.get("expeditionen", {}).get("aktiv", ()))


def expedition_finden(daten, held):
    if not _held_gueltig(held):
        return None
    return next((e for e in aktive_expeditionen(daten) if e["held"] == held), None)


def held_freigeschaltet(daten, held) -> bool:
    return _held_gueltig(held) and daten.get("freigeschaltet", 1) >= HELDEN_AB_LEVEL[held]


def expedition_status(daten, held, route):
    if not _held_gueltig(held) or not _route_gueltig(route):
        return "ungueltig"
    if expedition_finden(daten, held) is not None:
        return "beschaeftigt"
    if not held_freigeschaltet(daten, held):
        return "held_gesperrt"
    if len(aktive_expeditionen(daten)) >= MAX_EXPEDITIONEN:
        return "voll"
    if daten.get("freigeschaltet", 1) < ROUTEN_NACH_ID[route].ab_level:
        return "gesperrt"
    return "starten"


def expedition_belohnung(held, route):
    """Garantiert und exakt im Voraus sichtbar; Affinität erhöht jede Menge um 25 %."""
    if not _held_gueltig(held) or not _route_gueltig(route):
        return {}
    faktor = 125 if AFFINITAETEN[held] == route else 100
    return {k: v*faktor//100 for k, v in zip(RESSOURCEN, ROUTEN_NACH_ID[route].ressourcen)}


def expedition_geschichte(held, route) -> Text:
    if not _held_gueltig(held) or not _route_gueltig(route):
        return ("", "")
    if AFFINITAETEN[held] == route:
        return ANDENKEN[held].geschichte
    return tuple(s.format(name=HELDEN_NAMEN[held]) for s in ROUTEN_NACH_ID[route].geschichte)


def expedition_andenken(daten, held, route):
    """Nur erstmals bei passender Affinität; erneute Reisen geben Materialien."""
    if not _held_gueltig(held) or AFFINITAETEN[held] != route:
        return None
    a = ANDENKEN[held]
    return None if a.id in daten.get("expeditionen", {}).get("andenken", ()) else a


def gesammelte_andenken(daten) -> tuple[Andenken, ...]:
    ids = daten.get("expeditionen", {}).get("andenken", ())
    return tuple(a for a in ANDENKEN if a.id in ids)


def andenken_fortschritt(daten) -> int:
    return len(gesammelte_andenken(daten))


def expedition_starten(daten, held, route) -> bool:
    if expedition_status(daten, held, route) != "starten":
        return False
    bereich = daten.setdefault("expeditionen", standard_expeditionen())
    bereich["aktiv"].append({"held": held, "route": route, "siege": 0})
    return True


def expedition_voranschreiten(daten) -> int:
    """Genau ein Sieg für alle unterwegs befindlichen Aufträge, nie über Ziel."""
    fortgeschritten = 0
    for e in aktive_expeditionen(daten):
        if e["siege"] < ROUTEN_NACH_ID[e["route"]].siege:
            e["siege"] += 1
            fortgeschritten += 1
    return fortgeschritten


def expedition_bereit(daten, held) -> bool:
    e = expedition_finden(daten, held)
    return bool(e is not None and e["siege"] >= ROUTEN_NACH_ID[e["route"]].siege)


def expedition_abbrechen(daten, held) -> bool:
    e = expedition_finden(daten, held)
    if e is None:
        return False
    daten["expeditionen"]["aktiv"].remove(e)
    return True


def expedition_abholen(daten, held) -> Expeditionsfund | None:
    if not expedition_bereit(daten, held):
        return None
    e = expedition_finden(daten, held)
    route = e["route"]
    vorher = dict(daten["stadt"]["ressourcen"])
    ressourcen_gutschreiben(daten["stadt"], expedition_belohnung(held, route))
    erhalten = {k: daten["stadt"]["ressourcen"][k]-vorher[k] for k in RESSOURCEN}
    andenken = expedition_andenken(daten, held, route)
    if andenken is not None:
        daten["expeditionen"]["andenken"].append(andenken.id)
        daten["expeditionen"]["andenken"].sort()
    expedition_abbrechen(daten, held)
    return Expeditionsfund(held, route, erhalten, andenken, expedition_geschichte(held, route))
