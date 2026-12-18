"""Erzeugt japanische synthetische Standardrufe mit OpenJTalk/HTS Voice Mei.

Optionales Medienwerkzeug: pyopenjtalk-plus, NumPy und FFmpeg.
Das fertige Spiel benötigt nur die OGG-Dateien.
HTS Voice Mei: Nagoya Institute of Technology / MMDAgent, CC BY 3.0.
"""
from pathlib import Path
import tempfile
import wave
import subprocess
import numpy as np
import pyopenjtalk
ZIEL=Path(__file__).resolve().parents[1]/"medien"/"stimmen"/"standard"
RUFE={"combo2":("すごーい！",.92,3.8),"combo3":("かわいい！",.88,4.2),
      "combo4":("パーフェクト！",.99,3.6),"spezial":("きらめけ！",.95,3.0),"sieg":("やったー！",.91,4.4)}
if __name__=="__main__":
    ZIEL.mkdir(parents=True,exist_ok=True)
    for name,(satz,tempo,tonhoehe) in RUFE.items():
        audio,rate=pyopenjtalk.tts(satz,speed=tempo,half_tone=tonhoehe)
        # Normalisierte kurze Clips; ein leiser Fade verhindert harte Schnittkanten.
        audio=audio/max(1.,np.max(np.abs(audio)))*.74
        aktiv=np.flatnonzero(np.abs(audio)>.0022)
        if len(aktiv):
            audio=audio[max(0,aktiv[0]-int(.05*rate)):min(len(audio),aktiv[-1]+int(.10*rate))]
        f=min(len(audio)//4,int(.025*rate))
        if f:
            audio[:f]*=np.linspace(0,1,f)
            audio[-f:]*=np.linspace(1,0,f)
        with tempfile.TemporaryDirectory() as tmp:
            pfad=Path(tmp)/"sprache.wav"
            with wave.open(str(pfad),"wb") as w:
                w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate)
                w.writeframes((audio*32767).astype("<i2").tobytes())
            subprocess.run(["ffmpeg","-v","error","-y","-i",str(pfad),"-af",
                "highpass=f=110,lowpass=f=9000,acompressor=threshold=-20dB:ratio=2:attack=6:release=90,afade=t=in:st=0:d=0.018",
                "-ar","44100","-ac","1","-c:a","libvorbis","-q:a","6","-metadata","title="+name,
                "-metadata","artist=HTS Voice Mei - MMDAgent / Nagoya Institute of Technology",
                "-metadata","comment=Generated Japanese voice clips, pitch and speed adjusted; CC BY 3.0",
                str(ZIEL/(name+".ogg"))],check=True)
