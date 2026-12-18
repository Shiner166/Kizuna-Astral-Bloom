"""Lokale, familienfreundliche Fortschritte ohne Käufe oder Onlinekonto."""
from datetime import date

TAGESZIELE = (("siege", 1, 35),("sterne", 3, 45),("kraefte", 2, 55))
ERFOLGE = (("erster", "siege", 1),("abenteuer", "siege", 5),
           ("kampagne", "siege", 20),("sterne10","sterne",10),
           ("sterne30","sterne",30),("sterne60","sterne",60),
           ("hueter1","hueter",1),("hueter5","hueter",5))


def aktueller_tag() -> str:
    return date.today().isoformat()


def leere_tagesmissionen(tag: str | None = None) -> dict:
    return {"tag":tag or aktueller_tag(),"siege":0,"sterne":0,"kraefte":0,"belohnt":[]}


def tagesstand(daten: dict, tag: str | None = None) -> dict:
    tag=tag or aktueller_tag()
    alt=daten.get("tagesmissionen",{})
    return alt if alt.get("tag")==tag else leere_tagesmissionen(tag)


def statis(daten: dict) -> dict:
    abgeschlossen=len(daten["abgeschlossen"])
    sterne=sum(max(0,min(3,v)) for v in daten["sterne"].values() if type(v) is int)
    hueter=sum(i%4==0 for i in daten["abgeschlossen"])
    return {"siege":abgeschlossen,"sterne":sterne,"hueter":hueter}


def spieler_xp(daten: dict) -> int:
    """Bestwerte statt endloser Wiederholungen bestimmen den Abenteurerrang."""
    stats=statis(daten)
    return 40*stats["siege"]+25*stats["sterne"]+sum(max(0,v)//20 for v in daten["bestwerte"].values() if type(v) is int)


def rang(xp: int, schritt: int = 150) -> tuple[int,int,int]:
    return 1+xp//schritt,xp%schritt,schritt


def rahmen_stufe(xp: int) -> int:
    return 2 if xp>=300 else 1 if xp>=90 else 0
