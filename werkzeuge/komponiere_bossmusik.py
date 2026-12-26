"""KIZUNA 9.1 — »Eclipse of the Guardians« (Orchester-Rock-Neukomposition).

Originale E-Moll-Komposition mit 168 BPM, zwei breit gedoppelten synthetischen
E-Gitarren, E-Bass, Double-Kick/Drums, Streicher- und Brass-Stimmen.
Die 60 Takte bilden einen zyklisch arrangierten Kampf-Loop.
Keine Fremdmelodien, übernommenen Arrangements, MIDI-Dateien oder Samples.
Nur NumPy und FFmpeg werden zum Erzeugen benötigt; das Spiel nutzt das OGG.
"""
from pathlib import Path
from functools import lru_cache
import argparse
import math
import subprocess
import tempfile
import wave

import numpy as np
from komponiere_weltenmusik import RATE, instrument, huelle

BPM = 168
BEAT = 60. / BPM
TAKT = 4 * BEAT
TAKTE = 60
ANZAHL = round(RATE * TAKT * TAKTE)
TAU = math.tau
ZIEL = Path(__file__).resolve().parents[1] / "medien/musik/eclipse_of_the_guardians.ogg"

# Wechsel zwischen E-Moll, modalem F-Dur, C-Dur und B7 mit D#.
# Bass (MIDI), Dreiklang-, Septim- und Erweiterungstöne für das Orchester.
HARMONIEN = {
    "e": (40, (52, 55, 59, 66)),
    "c": (36, (48, 52, 55, 59)),
    "g": (43, (50, 55, 59, 62)),
    "d": (38, (54, 57, 62, 64)),
    "a": (45, (48, 52, 57, 62)),
    "f": (41, (53, 57, 60, 64)),
    "b": (47, (51, 54, 57, 60)),
    "h": (47, (54, 59, 64, 67)),  # Bsus4 vor der Dominante
}

# 7 Hauptabschnitte und viertaktige Überleitung zum Anfang.
ABLAUF = (
    ("riff", "eeeecefb"),
    ("thema", "ecgda cfb".replace(" ", "")),
    ("jagd", "eecefa hb".replace(" ", "")),
    ("bruecke", "aacefc hb".replace(" ", "")),
    ("antwort", "gecdga hb".replace(" ", "")),
    ("solo", "ecafec hb".replace(" ", "")),
    ("finale", "ecgdae fb".replace(" ", "")),
    ("wende", "ecfb"),
)
assert sum(len(akkorde) for _, akkorde in ABLAUF) == TAKTE

# Noten: Einsatz in Schlägen, MIDI-Ton, Tondauer in Schlägen.
# Eine eigene synkopierte Hauptmelodie und melodische Gegenstimmen.
HAUPTMOTIV = (
    ((0., 76, .7), (.75, 79, .40), (1.25, 83, .93), (2.5, 81, .43), (3., 79, .84)),
    ((0., 76, 1.37), (1.5, 79, .43), (2., 84, .92), (3., 83, .8)),
    ((0., 81, .65), (.75, 83, .65), (1.5, 86, 1.30), (3., 83, .90)),
    ((0., 81, 1.14), (1.25, 78, .43), (1.75, 76, .66), (2.5, 78, 1.4)),
    ((0., 81, .65), (.75, 84, .42), (1.25, 88, 1.15), (2.5, 86, .42), (3., 84, .84)),
    ((0., 83, 1.25), (1.5, 79, .44), (2., 76, 1.72)),
    ((0., 77, 1.0), (1.25, 81, .65), (2., 84, .95), (3., 81, .85)),
    ((0., 78, .85), (1., 81, .85), (2., 75, 1.81)),
)
SOLOMOTIV = (
    ((0., 76, .45), (.5, 78, .45), (1., 79, .4), (1.5, 83, .42), (2., 86, .4), (2.5, 83, .42), (3., 79, .85)),
    ((0., 76, .9), (1., 79, .4), (1.5, 84, .84), (2.5, 86, .41), (3., 84, .8)),
    ((0., 81, .4), (.5, 83, .4), (1., 84, .8), (2., 88, .8), (3., 84, .82)),
    ((0., 84, .95), (1., 81, .64), (1.75, 77, .62), (2.5, 79, .43), (3., 81, .9)),
    ((0., 83, .42), (.5, 86, .42), (1., 88, .95), (2., 83, .42), (2.5, 81, .42), (3., 79, .8)),
    ((0., 84, 1.5), (1.75, 79, .65), (2.5, 76, 1.34)),
    ((0., 79, .45), (.5, 83, .4), (1., 88, 1.4), (2.75, 83, 1.04)),
    ((0., 81, .9), (1., 78, .9), (2., 75, 1.8)),
)
ANTWORTMOTIV = (
    ((0., 79, 1.4), (1.5, 83, .45), (2., 86, 1.85)),
    ((0., 83, 1.9), (2., 79, 1.85)),
    ((0., 76, .65), (.75, 79, .4), (1.25, 84, 1.0), (2.5, 83, 1.3)),
    ((0., 81, 1.9), (2., 78, 1.85)),
    ((0., 79, .9), (1., 83, .9), (2., 86, 1.85)),
    ((0., 84, 1.45), (1.5, 81, .9), (2.5, 79, 1.35)),
    ((0., 83, 2.3), (2.5, 79, 1.35)),
    ((0., 81, .9), (1., 78, .9), (2., 75, 1.7)),
)

# Rhythmische Gitarrenriffs: eigene Akzentmuster (Schläge, Halbtonabstand,
# Dauer in Schlägen, Lautheit, offene Powerchord-Klangfarbe).
RIFF1 = (
    (0., 0, .46, 1., True), (.5, 0, .22, .79, False), (.75, 0, .22, .66, False),
    (1., 7, .45, .97, True), (1.5, 3, .43, .87, False),
    (2., 0, .22, .9, False), (2.25, 0, .22, .68, False), (2.5, 0, .44, .79, False),
    (3., 2, .42, .87, True), (3.5, 0, .22, .78, False), (3.75, 0, .21, .63, False),
)
RIFF2 = (
    (0., 0, .74, 1., True), (.75, 0, .22, .68, False), (1., 0, .44, .83, False),
    (1.5, 7, .44, .87, True), (2., 0, .72, .96, True),
    (2.75, 0, .20, .70, False), (3., 0, .42, .86, False),
    (3.5, 7, .42, .85, True),
)
RIFF3 = tuple((i / 4., 0 if i not in (3, 7, 11, 14) else (7 if i < 10 else 12),
               .22, (1. if i % 4 == 0 else .64 if i % 2 else .80),
               i in (0, 8, 12)) for i in range(16))
RIFF4 = (
    (0., 0, 1.10, 1., True), (1.25, 0, .43, .78, False),
    (2., 0, 1.34, .98, True), (3.5, 7, .42, .75, False),
)


def frequenz(midi):
    return 440. * 2. ** ((midi - 69) / 12.)


def filter_fft(signal, tief, hoch, betone=0.):
    """Weiche Lautsprecher-/Klangformung ohne externe Impulsantwort."""
    f = np.fft.rfftfreq(len(signal), d=1./RATE)
    # Tief- und Hochpass 2. Ordnung; Gitarren erhalten Präsenz um 1,5 kHz.
    h = (f * f / (f * f + tief * tief)) * (1. / np.sqrt(1. + (f / hoch) ** 6))
    h *= 1. + betone * np.exp(-.5 * ((f - 1500.) / 820.) ** 2)
    return np.fft.irfft(np.fft.rfft(signal) * h, n=len(signal)).astype(np.float32)


@lru_cache(maxsize=1200)
def gitarre(midi, anz, offen, seite, solo=False):
    """Gezupfte Saite, harmonischer Verzerrer und virtuelle Lautsprecherbox.

    Zwei unabhängige Anschlagsmodelle ergeben echtes Stereo-Doubling; leichte
    Verstimmung und unterschiedliche Obertonphasen vermeiden Mono-Verdopplung.
    """
    t = np.arange(anz, dtype=np.float32) / RATE
    d = anz / RATE
    rng = np.random.default_rng(midi * 101 + anz * 3 + seite * 29 + int(offen) * 17 + int(solo) * 53)
    f = frequenz(midi) * (1.0021 if seite else .9979)
    vibrato = (.18 * np.sin(TAU * 5.8 * t) * np.minimum(1., t / .12)) if solo else 0.
    signale = np.zeros(anz, np.float32)
    intervalle = (0, 7, 12) if offen and not solo else (0,)
    for n, halbton in enumerate(intervalle):
        p = TAU * f * 2. ** (halbton / 12.) * t
        for oberton in range(1, 18):
            # Saitenmoden: Anschlagposition und rascherer Abfall hoher Moden.
            amp = (.68 if n else 1.) * (0.68 + .32 * abs(math.sin(oberton * .72))) / oberton ** .87
            abklang = (.45 + oberton * .19 if solo else
                       1.3 + oberton * .31 if offen else 9. + oberton * .95)
            phase = float(rng.uniform(-.25, .25))
            signale += (amp * np.sin(p * oberton + phase + vibrato)
                        * np.exp(-t * abklang)).astype(np.float32)
    # Picking-Geräusch und asymmetrische, gesättigte Verstärker-Kennlinie.
    signale += rng.normal(0., .095, anz).astype(np.float32) * np.exp(-t * 76.)
    signale *= np.minimum(1., t / .0025)
    distortion = np.tanh(2.85 * signale + .11) - math.tanh(.11)
    geformt = filter_fft(distortion, 102. if not solo else 176., 4100. if not solo else 5600., .65)
    geformt *= huelle(t, d, .0035, min(.035, d * .21))
    return geformt / max(.15, float(np.max(np.abs(geformt))))


@lru_cache(maxsize=500)
def bassklang(midi, anz):
    t = np.arange(anz, dtype=np.float32) / RATE
    p = TAU * frequenz(midi) * t
    s = np.sin(p) + .42 * np.sin(2*p) + .24 * np.sin(3*p)*np.exp(-t*3.3) + .09*np.sin(5*p)*np.exp(-t*8.)
    s = np.tanh(s * 1.3) * huelle(t, anz / RATE, .004, min(.05, anz / RATE / 3)) * np.exp(-t * .95)
    return s.astype(np.float32)


@lru_cache(maxsize=30)
def drum(art, variante=0):
    rng = np.random.default_rng(22171 + variante * 53 + sum(ord(x) for x in art))
    d = {"kick": .29, "snare": .29, "hat": .086, "open": .34,
         "crash": 1.10, "ride": .32, "tom": .35, "tief": .48}[art]
    t = np.arange(round(RATE*d), dtype=np.float32) / RATE
    noise = rng.normal(0., 1., len(t)).astype(np.float32)
    if art == "kick":
        p = TAU * (52*t + 96*(1.-np.exp(-45*t))/45.)
        s = .91*np.sin(p)*np.exp(-t*13.) + .16*np.sin(2*p)*np.exp(-t*23.)
        s += .14*filter_fft(noise, 1800., 6200.)*np.exp(-t*130.)
    elif art == "snare":
        body = .55*np.sin(TAU*180*t)*np.exp(-t*23.) + .17*np.sin(TAU*315*t)*np.exp(-t*32.)
        wires = filter_fft(noise, 620., 8500., .17) * np.exp(-t*14.)
        s = body + .80*wires
    elif art in ("hat", "open", "crash", "ride"):
        metal = sum(np.sin(TAU*f*t+float(rng.uniform(0, TAU))) for f in
                    (2217, 3577, 4241, 5369, 6431, 7877, 9277))/7
        decay = {"hat": 56., "open": 13., "crash": 5.5, "ride": 15.2}[art]
        s = (.70 * filter_fft(noise, 3400., 13500.) + .48 * metal)*np.exp(-t*decay)
    else:
        f = 115 if art == "tom" else 76
        p = TAU * (f*t+26*(1.-np.exp(-18*t))/18.)
        s = (.85*np.sin(p)+.25*np.sin(1.98*p))*np.exp(-t*(12. if art=="tom" else 8.))
        s += .12*filter_fft(noise, 680., 5400.)*np.exp(-t*40.)
    s *= huelle(t, d, .0025, .034 if d >= .16 else d / 4.)
    return (s / max(.1, float(np.max(np.abs(s))))).astype(np.float32)


@lru_cache(maxsize=300)
def brass(midi, anz):
    t = np.arange(anz, dtype=np.float32)/RATE
    f = frequenz(midi)
    p = TAU*f*t + .18*np.sin(TAU*4.7*t)
    s = sum(np.sin(h*p + .12*h) * .9 / h**1.17 for h in range(1,12))
    s *= huelle(t, anz/RATE, min(.055, anz/RATE/4), min(.16, anz/RATE/3))
    return (s * (.8+.2*np.sin(TAU*.9*t+.9))).astype(np.float32)


@lru_cache(maxsize=450)
def solostreicher(midi, anz):
    """Kurze, deutliche Legato-/Marcato-Bögen für das schnelle Kampf-Thema."""
    t = np.arange(anz,dtype=np.float32)/RATE
    f = frequenz(midi)
    p = TAU*f*t + .23*np.sin(TAU*5.6*t)*np.minimum(1.,t/.11)
    s = (np.sin(p) + .48*np.sin(2*p+.3) + .26*np.sin(3*p)
         + .14*np.sin(4*p+.2) + .08*np.sin(5*p)
         + .12*np.sin(TAU*f*1.003*t+.5))
    dauer=anz/RATE
    s *= huelle(t,dauer,min(.056,dauer*.24),min(.112,dauer*.32))
    return (s * .78).astype(np.float32)


def komponiere(ziel=ZIEL):
    rng = np.random.default_rng(42191)
    busse = {k: np.zeros((ANZAHL,2), np.float32) for k in ("gitarre", "bass", "drum", "orchester")}

    def mischen(bus, start, signal, staerke, pan=0.):
        pos = round(start*RATE) % ANZAHL
        n = min(len(signal), ANZAHL-pos)
        sig = signal*staerke
        for k, faktor in enumerate((math.cos((pan+1)*math.pi/4),math.sin((pan+1)*math.pi/4))):
            busse[bus][pos:pos+n,k] += sig[:n]*faktor
            if n < len(sig):
                busse[bus][:len(sig)-n,k] += sig[n:]*faktor

    def orch(start, midi, dauer, v, pan, art):
        if art=="brass":
            s=brass(midi,round(dauer*RATE))
        elif art=="stringsolo":
            s=solostreicher(midi,round(dauer*RATE))
        else:
            s=instrument(art,midi,dauer,rng)
        mischen("orchester",start,s,v,pan)

    def riff(start,midi,d,laut,offen):
        # Zeit und Anschlag beider Gitarristen unterscheiden sich leicht.
        anz = max(64, round(d*RATE))
        for seite, pan in ((0,-.78),(1,.78)):
            mischen("gitarre", start+(.006 if seite else 0.),
                    gitarre(midi,anz,offen,seite),laut*(.96 if seite else 1.),pan)

    def lead(start,midi,d,laut):
        s = gitarre(midi,round(d*RATE),True,1,True)
        mischen("gitarre",start,s,laut,.07)

    def schlag(start,art,v,pan=0.):
        mischen("drum",start,drum(art,int(rng.integers(0,3))),v,pan)

    i = 0
    for abschnitt, folge in ABLAUF:
        for idx, akkordname in enumerate(folge):
            pos = i*TAKT
            root, chord = HARMONIEN[akkordname]
            heftig = abschnitt in ("jagd","finale","wende")
            bridge = abschnitt=="bruecke"
            intro = abschnitt=="riff"
            solo = abschnitt=="solo"
            lyrisch = abschnitt=="antwort"
            rhythmus = RIFF4 if bridge else RIFF3 if heftig else RIFF1 if intro else RIFF2
            for j,(einsatz,intervall,d,vol,offen) in enumerate(rhythmus):
                # Mollterz im E-Moll-Riff, bei Dur-Harmonie stattdessen Terz bzw. Quinte.
                if intervall==3 and akkordname!="e":
                    intervall=4 if akkordname in ("c","g","d","f") else 0
                if intervall==2 and akkordname not in ("e","g","d"):
                    intervall=0
                if intervall==12 and j==14 and idx%2==1:
                    intervall=7
                riff(pos+einsatz*BEAT,root+intervall,d*BEAT,vol*(.108 if bridge else .142),offen)
            # Pressender Achtelbass, durch die tiefen Gitarren ergänzte Oktaven.
            for j in range(8):
                if bridge and j in (3,7):
                    continue
                pitch=root-12
                if j in (3,7) and not bridge:
                    pitch += 7 if idx%2==0 else 12
                mischen("bass",pos+j*BEAT/2.,bassklang(pitch,round(BEAT*(.47 if not bridge else .62)*RATE)),
                        (.112 if j%2==0 else .086)*(1.08 if heftig else 1.),0.)

            # Drums: wuchtiger Backbeat, Doppelfußfiguren, Breaks und Toms.
            kicks = ((0.,.48,1.,1.5,2.,2.25,2.5,2.75,3.5,3.75) if heftig else
                     (0.,1.5,2.,3.5) if bridge else
                     (0.,.5,1.,1.75,2.5,3.5))
            if idx%4==3 and not bridge:
                kicks += (3.25,)
            for j,k in enumerate(kicks):
                schlag(pos+k*BEAT,"kick",.228 if j%3==0 else .183)
            for k in (2.,) if bridge else (1.,3.):
                schlag(pos+k*BEAT,"snare",.175)
            for j in range(8):
                art="ride" if abschnitt in ("thema","antwort","solo","finale") else "hat"
                if j==7 and idx%2==1:
                    art="open"
                schlag(pos+j*BEAT/2.,art,.046 if j%2==0 else .032,.47)
            if idx%4==0:
                schlag(pos,"crash",.091,-.50)
            if idx==len(folge)-1 or idx%4==3:
                for j,k in enumerate((3.25,3.50,3.75)):
                    schlag(pos+k*BEAT,"tom" if j<2 else "tief",.106+.014*j,-.44+.44*j)

            # Fließende Harmonie als Klangteppich, kräftige orchestrale Akzente.
            for j,n in enumerate(chord[:3]):
                orch(pos-.13,n,TAKT+.34,.019 if bridge else .023,(-.61,-.08,.60)[j],"strings")
            if intro or heftig or (idx%2==0 and not bridge):
                for j,n in enumerate(chord[:3]):
                    orch(pos,n+12,BEAT*.82,.026 if intro or heftig else .021,(-.45,.06,.43)[j],"brass")
                if heftig:
                    orch(pos+2.5*BEAT,chord[1]+12,.62*BEAT,.018,.30,"brass")

            # Kurze Streicher-Ostinati auf den Offbeats, besonders in der Jagd.
            if heftig or intro:
                for j in range(8):
                    n=chord[(0,2,1,2,0,1,2,3)[j]]+12
                    orch(pos+j*BEAT/2.,n,BEAT*.52,.021 if heftig else .017,
                         (-.31,.32)[j%2],"nylon")

            # Thematische Abwechslung: lyrische Passage, Gitarrensolo und
            # großer Schluss mit eigener Hauptmelodie, nicht nur Riff-Wiederholung.
            if abschnitt in ("thema","finale"):
                motiv = HAUPTMOTIV[idx]
            elif lyrisch:
                motiv = ANTWORTMOTIV[idx]
            elif solo:
                motiv = SOLOMOTIV[idx]
            elif bridge:
                motiv = ((0.,chord[1]+12,1.43),(2.,chord[2]+12,1.74))
            elif heftig and abschnitt=="jagd":
                motiv = ((.25,chord[2]+12,.6),(1.,chord[1]+12,.8),
                         (2.,chord[0]+24,.8),(3.,chord[2]+12,.8))
            elif abschnitt=="wende":
                motiv = ((0.,chord[0]+24,.65),(1.,chord[2]+12,.82),
                         (2.,chord[1]+24,.85),(3.,chord[2]+12,.81))
            else:
                motiv = ((0.,chord[2]+12,1.35),(2.,chord[1]+12,.75),(3.,chord[0]+24,.72))
            for j,(einsatz,pitch,d) in enumerate(motiv):
                t=pos+einsatz*BEAT
                if solo:
                    lead(t,pitch,d*BEAT,.075)
                    if j==0 or j==3:
                        orch(t,pitch-12,d*BEAT+.08,.034,-.28,"cello")
                elif bridge:
                    orch(t,pitch,d*BEAT+.15,.054,.14,"stringsolo")
                else:
                    orch(t,pitch,d*BEAT+.08,.056 if intro else .074,.06,"stringsolo")
                    if abschnitt in ("thema","finale") and j%2==0:
                        lead(t,pitch,d*BEAT,.041 if abschnitt=="thema" else .061)
                    if abschnitt=="finale" and j in (0,2,4):
                        orch(t,pitch-12,d*BEAT+.04,.025,-.20,"brass")
                    if lyrisch:
                        orch(t+.014,pitch-12,d*BEAT+.06,.026,.25,"cello")
            i+=1

    # Kurzer, zyklischer Studio-Raum pro Gruppe. Kick und Bass bleiben trocken;
    # Hallfahnen laufen am Loopende weiter, ohne hörbare abrupte Abblendung.
    mix = busse["bass"] + busse["gitarre"] + busse["orchester"] + busse["drum"]
    for bus, taps in (
        ("gitarre", ((.075,.065),(.139,.04),(.26,.02))),
        ("orchester", ((.095,.13),(.171,.10),(.29,.065),(.473,.041),(.78,.027),(.99,.011))),
        ("drum", ((.048,.035),(.091,.035),(.176,.018)))):
        for delay, staerke in taps:
            mix += np.roll(busse[bus][:, ::-1], round(delay*RATE),axis=0)*staerke
    # Leichte Bussättigung begrenzt scharfe Transienten, keine Verzerrungsclipping-Spitzen.
    mix = np.tanh(mix*1.2)/1.2
    rms=float(np.sqrt(np.mean(mix**2)))
    peak=float(np.max(np.abs(mix)))
    mix*=min(.136/max(.001,rms), .80/max(.001,peak))
    ziel.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        wav=Path(tmp)/"loop.wav"
        with wave.open(str(wav),"wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes((mix*32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(wav),
                        "-c:a","libvorbis","-q:a","5",
                        "-metadata","title=Eclipse of the Guardians",
                        "-metadata","artist=Kizuna Original Soundtrack",
                        "-metadata","album=Kizuna: Astral Bloom — Guardian Eclipse",
                        str(ziel)],check=True)
    print(f"{ziel}: {BPM} bpm, {ANZAHL/RATE:.3f} s, RMS {np.sqrt(np.mean(mix**2)):.3f}, Peak {np.max(np.abs(mix)):.3f}")
    for stem, s in busse.items():
        print(f"  {stem}: RMS {np.sqrt(np.mean(s**2)):.3f}")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ziel",type=Path,default=ZIEL)
    komponiere(parser.parse_args().ziel)
