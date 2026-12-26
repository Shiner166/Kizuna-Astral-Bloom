"""Drei originale Instrumental-Loopstücke für Kizuna 9.

»Starlit Promises«: gefühlvolles Es-Dur, Klavier und weiche Streicher.
»Beneath the Veil«: mysteriöses fis-Moll, Cello, Glasharmonika und Silberharfe.
»A Place to Belong«: ruhiger G-Dur-Walzer für die Akademie, Celesta und Flöte.

Nur zur Entwicklung werden NumPy und FFmpeg benötigt. Die Instrumentmodelle
stammen aus komponiere_weltenmusik.py; alle Melodien, Akkordfolgen und
Arrangements werden hier neu komponiert. Keine Samples, externe MIDI-Dateien,
SoundFonts, verwendete Fremdmusik oder Sprachaufnahmen. Alle OGG-Dateien sind
fertige Musikstücke und im Spiel ohne diese Werkzeuge verwendbar.
"""
from pathlib import Path
import math
import argparse
import tempfile
import wave
import subprocess

import numpy as np
from komponiere_weltenmusik import RATE, instrument

ZIEL = Path(__file__).resolve().parents[1] / "medien" / "musik"

# MIDI-Tonhöhen, Grundton und offen gesetzte Akkordstimmen.
# Jede Melodie besteht aus (Einsatz in Schlägen, Tonhöhe, Dauer in Schlägen).
ROMANTIK_AKKORDE = [
    (39, (55, 58, 62, 65)), (36, (55, 58, 62, 63)),  # Esmaj9, Cm9
    (44, (55, 60, 63, 67)), (46, (53, 58, 62, 65)),  # Asmaj7, B
    (43, (55, 58, 62, 65)), (36, (55, 60, 63, 67)),  # Gm7, Cm
    (41, (56, 60, 63, 67)), (46, (53, 58, 60, 65)),  # Fm9, Bsus
    (44, (55, 60, 63, 70)), (39, (55, 58, 63, 67)),  # Asmaj9, Es
    (43, (55, 58, 62, 65)), (36, (55, 58, 63, 70)),  # Gm7, Cm7
    (41, (56, 60, 63, 67)), (44, (59, 63, 65, 68)),  # Fm9, Asm6
    (46, (53, 58, 63, 65)), (46, (53, 56, 62, 65)),  # Bsus, B7
]
ROMANTIK_MOTIV = [
    [(0., 75, 1.4), (1.5, 79, .78), (2.5, 82, 1.42)],
    [(0., 79, 1.45), (1.5, 77, .77), (2.5, 75, 1.42)],
    [(0., 72, .9), (1., 75, 1.45), (2.5, 79, 1.2)],
    [(0., 77, 2.45), (3., 74, .82)],
    [(0., 70, .9), (1., 74, .85), (2., 77, 1.85)],
    [(0., 79, 1.4), (1.5, 75, .85), (2.5, 72, 1.4)],
    [(0., 68, 1.4), (1.5, 72, .85), (2.5, 75, 1.4)],
    [(0., 77, 2.85)],
    [(0., 84, 1.4), (1.5, 82, .9), (2.5, 79, 1.4)],
    [(0., 82, 1.4), (1.5, 79, .8), (2.5, 75, 1.4)],
    [(0., 77, 1.4), (1.5, 74, .85), (2.5, 79, 1.4)],
    [(0., 75, 2.85), (3., 79, .85)],
    [(0., 80, 1.4), (1.5, 79, .8), (2.5, 77, 1.4)],
    [(0., 75, 1.65), (2., 71, 1.85)],
    [(0., 72, 1.4), (1.5, 75, .85), (2.5, 77, 1.4)],
    [(0., 74, 2.8)],
]

DRAMATIK_AKKORDE = [
    (42, (54, 57, 61, 64)), (38, (54, 57, 61, 62)),  # Fism7, Dmaj7
    (43, (55, 59, 62, 66)), (37, (53, 56, 59, 61)),  # Gmaj7, Cis7
    (42, (54, 57, 61, 66)), (35, (54, 57, 59, 62)),  # Fism, Hm7
    (38, (54, 57, 62, 64)), (40, (52, 56, 59, 64)),  # Dadd9, E
    (45, (52, 57, 61, 64)), (38, (54, 57, 61, 66)),  # A, Dmaj7
    (35, (54, 59, 62, 66)), (37, (53, 56, 59, 61)),  # Hm, Cis7
]
DRAMATIK_MOTIV = [
    [(0., 66, 2.25), (2.5, 69, 1.25)],
    [(0., 73, 1.85), (2., 69, 1.7)],
    [(0., 67, 1.6), (2., 71, 1.8)],
    [(0., 68, 2.7), (3., 65, .75)],
    [(0., 66, 1.4), (1.5, 73, 2.2)],
    [(0., 71, 1.4), (1.5, 74, .85), (2.5, 69, 1.2)],
    [(0., 66, 2.7)],
    [(1., 68, 1.7), (3., 71, .85)],
    [(0., 73, 1.4), (1.5, 76, .9), (2.5, 73, 1.25)],
    [(0., 74, 2.7), (3., 69, .75)],
    [(0., 71, 1.7), (2., 66, 1.7)],
    [(0., 65, 2.8)],
]

AKADEMIE_AKKORDE = [
    (43, (55, 59, 62, 69)), (47, (54, 59, 62, 66)),  # Gadd9, Hm
    (48, (55, 60, 64, 67)), (50, (54, 57, 62, 64)),  # Cmaj7, Dadd9
    (40, (55, 59, 62, 67)), (47, (54, 59, 62, 67)),  # Em7, Hm
    (45, (57, 60, 64, 67)), (50, (54, 57, 60, 64)),  # Am7, D7
    (48, (55, 60, 64, 71)), (43, (55, 59, 62, 67)),  # Cmaj7, G
    (45, (55, 57, 60, 64)), (50, (57, 60, 62, 66)),  # Am7, D7
    (40, (55, 59, 62, 66)), (48, (55, 60, 64, 69)),  # Em9, Cadd9
    (45, (57, 60, 64, 67)), (50, (54, 57, 60, 64)),  # Am7, D9
]
AKADEMIE_MOTIV = [
    [(0., 79, .85), (1., 83, .45), (1.5, 81, .45), (2., 79, .85)],
    [(0., 78, 1.3), (1.5, 74, 1.35)],
    [(0., 76, .9), (1., 79, .9), (2., 84, .9)],
    [(0., 81, 1.9), (2., 78, .85)],
    [(0., 79, .85), (1., 83, .45), (1.5, 86, .45), (2., 83, .85)],
    [(0., 81, 1.35), (1.5, 78, 1.25)],
    [(0., 76, .85), (1., 79, .85), (2., 72, .85)],
    [(0., 74, 2.55)],
    [(0., 84, .85), (1., 88, .45), (1.5, 86, .45), (2., 84, .85)],
    [(0., 83, 1.4), (1.5, 79, 1.35)],
    [(0., 81, .85), (1., 79, .85), (2., 76, .85)],
    [(0., 78, 1.35), (1.5, 81, 1.25)],
    [(0., 83, .9), (1., 81, .45), (1.5, 79, .45), (2., 76, .85)],
    [(0., 79, 1.4), (1.5, 72, 1.27)],
    [(0., 76, .85), (1., 72, .85), (2., 79, .85)],
    [(0., 78, 1.85), (2., 74, .8)],
]

STUECKE = {
    "story_romantik": dict(datei="starlit_promises", titel="Starlit Promises",
                           bpm=72, schlaege=4, bloecke=2, seed=1901,
                           akkorde=ROMANTIK_AKKORDE, motiv=ROMANTIK_MOTIV, raum=.25),
    "story_dramatik": dict(datei="beneath_the_veil", titel="Beneath the Veil",
                           bpm=64, schlaege=4, bloecke=2, seed=1902,
                           akkorde=DRAMATIK_AKKORDE, motiv=DRAMATIK_MOTIV, raum=.42),
    "akademie": dict(datei="a_place_to_belong", titel="A Place to Belong",
                     bpm=84, schlaege=3, bloecke=3, seed=1903,
                     akkorde=AKADEMIE_AKKORDE, motiv=AKADEMIE_MOTIV, raum=.19),
}


def komponiere(key, daten, ausgabe):
    """Instrumentstimmen mit periodischem Ausklingen in ein Stereo-OGG mischen."""
    rng = np.random.default_rng(daten["seed"])
    beat = 60. / daten["bpm"]
    schlaege = daten["schlaege"]
    takt = beat * schlaege
    akkorde = daten["akkorde"]
    anzahl_takte = len(akkorde) * daten["bloecke"]
    anzahl = round(RATE * takt * anzahl_takte)
    mix = np.zeros((anzahl, 2), dtype=np.float32)

    def note(start, pitch, laenge, laut, pan, klang):
        sig = instrument(klang, pitch, max(.055, laenge), rng) * laut
        pos = round(start * RATE) % anzahl
        haelfte = min(len(sig), anzahl - pos)
        # Alle Noten am Looprand vollständig herumführen, nicht abschneiden.
        for kanal, faktor in enumerate((math.cos((pan + 1.) * math.pi / 4.),
                                         math.sin((pan + 1.) * math.pi / 4.))):
            mix[pos:pos + haelfte, kanal] += sig[:haelfte] * faktor
            if haelfte < len(sig):
                mix[:len(sig) - haelfte, kanal] += sig[haelfte:] * faktor

    for i in range(anzahl_takte):
        index = i % len(akkorde)
        block = i // len(akkorde)
        pos = i * takt
        bass, akkord = akkorde[index]
        motiv = daten["motiv"][index]

        if key == "story_romantik":
            # 4/4: zärtliches Klavier mit sanfter Cello-Grundlinie und breiten, warmen Pads.
            for j, pitch in enumerate(akkord[:3]):
                note(pos - .34, pitch, takt + .92, .020, (-.58, .24, .58)[j], "strings")
            note(pos, bass, takt * .95, .037, -.17, "cello")
            note(pos, bass + 12, 2.5 * beat, .047, -.25, "piano")
            muster = (0, 2, 1, 3, 2, 1, 3, 2) if block == 0 else (0, 1, None, 2, 0, 3, 2, None)
            for j, k in enumerate(muster):
                if k is None:
                    continue
                note(pos + (j / 2.) * beat + float(rng.uniform(-.009, .009)),
                     akkord[k], beat * 2.7, .047 if block == 0 else .035,
                     (-.20, .28)[j % 2], "piano" if block == 0 else "harp")
            if index % 4 == 2:
                note(pos + 2.75 * beat, akkord[2] + 12, 2.2 * beat, .019, -.45, "celesta")
            for j, (zeit, pitch, laenge) in enumerate(motiv):
                note(pos + zeit * beat, pitch, laenge * beat + .10,
                     .079 if block == 0 else .058, .06,
                     "piano" if block == 0 else "stringsolo")
                if block == 1 and j == 0 and index in (0, 2, 4, 8, 10, 12):
                    note(pos + zeit * beat + .23, pitch - 12, laenge * beat + .2,
                         .026, -.31, "piano")
        elif key == "story_dramatik":
            # 4/4: Spannung ohne laute Kampfperkussion. Halbtöne, leise Ostinati, lange Pausen.
            note(pos - .18, bass, takt + .55, .058 if block else .046, -.12, "cello")
            for j, pitch in enumerate(akkord[:3]):
                note(pos - .43, pitch, takt + 1.3, .017, (-.62, .32, .62)[j],
                     "space" if block == 0 else "strings")
            muster = (0, None, 1, 2, None, 1, 3, None) if block == 0 else (0, 1, 2, None, 1, 0, 3, 2)
            for j, k in enumerate(muster):
                if k is not None:
                    note(pos + j * beat / 2., akkord[k] + (12 if block == 0 else 0),
                         beat * 2.45, .029 if block == 0 else .040,
                         (-.42, .24)[j % 2], "harp" if block == 0 else "nylon")
            if index in (2, 5, 8, 10):
                note(pos + 3.0 * beat, akkord[1] + 24, 2.3 * beat, .013, .46, "glass")
            for j, (zeit, pitch, laenge) in enumerate(motiv):
                note(pos + zeit * beat + .025, pitch,
                     laenge * beat + .10, .061 if block == 0 else .052,
                     .08, "glass" if block == 0 else "stringsolo")
                if block == 1 and j == 0 and index in (0, 2, 5, 8, 11):
                    note(pos + zeit * beat + .30, pitch - 12, laenge * beat + .18,
                         .036, -.3, "cello")
        else:
            # 3/4: heiterer Akademie-Walzer, ohne Schlagzeug. Drei verschiedene Texturen.
            note(pos, bass, beat * 1.3, .063, -.20, "nylon" if block == 1 else "piano")
            for j, pitch in enumerate(akkord[1:]):
                note(pos - .12, pitch, takt + .66, .012, (-.5, .28, .5)[j],
                     "space" if block == 1 else "strings")
            for j in (1, 2):
                k = j - 1
                for m, pitch in enumerate((akkord[k], akkord[k + 2])):
                    note(pos + j * beat + m * .02, pitch, beat * 1.45,
                         .035 if j == 1 else .027, (-.24, .35)[m],
                         "harp" if block == 1 else "piano")
            if block == 2 and index % 2 == 0:
                note(pos + 2.5 * beat, akkord[2] + 12, beat * 2.25,
                     .021, .43, "celesta")
            for j, (zeit, pitch, laenge) in enumerate(motiv):
                if block == 1 and index % 4 in (1, 3) and j == 1:
                    continue
                note(pos + zeit * beat, pitch - (12 if block == 1 else 0),
                     laenge * beat + .09, .060 if block != 1 else .053, .02,
                     "flute" if block == 1 else "celesta")
                if block == 2 and j == 0 and index % 2 == 0:
                    note(pos + zeit * beat + .04, pitch - 12, laenge * beat + .1,
                         .018, -.33, "flute")

    # Periodischer Stereo-Raum: sämtliche Hallfahnen auch am Loopende erhalten.
    trocken = mix.copy()
    for delay, vol in ((.113, .13), (.179, .10), (.281, .08), (.373, .057),
                       (.541, .043), (.743, .028), (.971, .017), (1.23, .008)):
        mix += np.roll(trocken[:, ::-1], round(delay * RATE), axis=0) * vol * (1. + daten["raum"])
    del trocken
    # Vergleichbar zu den Welt-Loops, mit mehr Headroom für Stimmen und Erzählung.
    rms = float(np.sqrt(np.mean(mix ** 2)))
    peak = float(np.max(np.abs(mix)))
    mix *= min(.101 / max(.001, rms), .73 / max(.001, peak))
    ausgabe.mkdir(parents=True, exist_ok=True)
    datei = ausgabe / (daten["datei"] + ".ogg")
    with tempfile.TemporaryDirectory() as temp:
        wav = Path(temp) / "loop.wav"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes((mix * 32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav),
                        "-c:a", "libvorbis", "-q:a", "5",
                        "-metadata", "title=" + daten["titel"],
                        "-metadata", "artist=Kizuna Original Soundtrack",
                        "-metadata", "album=Kizuna: Chronicles of the Astral Academy",
                        str(datei)], check=True)
    print(f"{daten['titel']}: {anzahl / RATE:.1f} s, {datei.stat().st_size / 1024:.0f} KB", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stuecke", nargs="*", metavar="STUECK")
    parser.add_argument("--ziel", type=Path, default=ZIEL, help="optionaler anderer Ausgabeordner")
    args = parser.parse_args()
    if any(key not in STUECKE for key in args.stuecke):
        parser.error("Verfügbar: " + ", ".join(STUECKE))
    for key in args.stuecke or STUECKE:
        komponiere(key, STUECKE[key], args.ziel)
