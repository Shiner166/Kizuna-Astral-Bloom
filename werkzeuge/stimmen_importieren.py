"""Installiert ausgewählte OYU-Jubelrufe aus dem offiziell geladenen ZIP.
Keine Downloads, keine Netzwerkverbindung und keine vollständige ZIP-Extraktion.
"""
from pathlib import Path, PurePosixPath
import argparse
import shutil
import zipfile

# Offiziell dokumentierte Namen aus OYU KAWAII VOICE SAMPLE PACK VOL.1.
QUELLEN = {
    "combo2": ("OKVP1_Positive_04_Sugoi","OKVP1_Positive_13_Good"),
    "combo3": ("OKVP1_Reactions_05_WaSugo",),
    "combo4": ("OKVP1_Positive_07_Saikou",),
    "spezial": ("OKVP1_Commands_08_Kirameki","OKVP1_Positive_22_Ei"),
    "sieg": ("OKVP1_Positive_05_Yatta",),
}
ENDUNGEN = (".ogg",".wav",".mp3")
MAX_BYTES = 16*1024*1024
ZIEL = Path(__file__).resolve().parents[1]/"medien"/"stimmen"


def importiere(archiv: Path, ziel: Path = ZIEL):
    """Liest nur bekannte Audiodateien unter festen Zieldateinamen."""
    ziel.mkdir(parents=True,exist_ok=True)
    ergebnis={}
    with zipfile.ZipFile(archiv) as zipdatei:
        index={}
        for eintrag in zipdatei.infolist():
            name=PurePosixPath(eintrag.filename.replace("\\","/"))
            if not eintrag.is_dir() and name.suffix.lower() in ENDUNGEN and 0<eintrag.file_size<=MAX_BYTES:
                index[(name.stem.casefold(),name.suffix.lower())]=eintrag
        for schluessel,moegliche_namen in QUELLEN.items():
            for quelle in moegliche_namen:
                gefunden=next(((endung,index[(quelle.casefold(),endung)]) for endung in ENDUNGEN
                               if (quelle.casefold(),endung) in index),None)
                if gefunden is None:
                    continue
                endung,eintrag=gefunden
                datei=ziel/(schluessel+endung)
                # Absichtlich nicht überschreiben: Nutzer kann eigene Reaktionen behalten.
                vorhandene=next((ziel/(schluessel+e) for e in ENDUNGEN if (ziel/(schluessel+e)).is_file()),None)
                if vorhandene:
                    ergebnis[schluessel]=vorhandene
                    break
                temp=ziel/(schluessel+endung+".tmp")
                try:
                    with zipdatei.open(eintrag) as quelle_datei, temp.open("wb") as aus:
                        shutil.copyfileobj(quelle_datei,aus,length=65536)
                    temp.replace(datei)
                finally:
                    temp.unlink(missing_ok=True)
                ergebnis[schluessel]=datei
                break
    return ergebnis


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip",type=Path,nargs="?",help="Offiziell heruntergeladenes OYU ZIP-Archiv")
    args=parser.parse_args()
    pfad=args.zip
    if pfad is None:
        try:
            from tkinter import Tk, filedialog
            root=Tk();root.withdraw()
            auswahl=filedialog.askopenfilename(title="OYU Kawaii Voice Sample Pack ZIP auswählen",
                                               filetypes=[("ZIP-Archiv","*.zip")])
            root.destroy()
            if not auswahl:
                print("Kein Paket ausgewählt.")
                return
            pfad=Path(auswahl)
        except Exception:
            parser.error("Bitte den Pfad zum ZIP-Archiv als Argument angeben.")
    try:
        ergebnis=importiere(pfad)
    except (OSError,zipfile.BadZipFile,RuntimeError) as fehler:
        parser.exit(1,f"Import fehlgeschlagen: {fehler}\n")
    for schluessel in QUELLEN:
        print(f"{schluessel}: {ergebnis.get(schluessel,'nicht gefunden')}")
    if not ergebnis:
        parser.exit(1,"Keine passenden OYU-Dateien im Archiv gefunden.\n")
    print("Fertig. Starte KIZUNA neu, um die importierten Stimmen zu hören.")

if __name__=="__main__":
    main()
