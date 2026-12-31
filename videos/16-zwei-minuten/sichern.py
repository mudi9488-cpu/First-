"""Sichert fertige Einstellungen klein (Rechengroesse 576x1024) nach assets/sicherung/ und holt sie in einer neuen Sitzung zurueck.
python3 sichern.py            neue oder feinere Clips sichern
python3 sichern.py --alle     alles neu sichern
python3 sichern.py --zurueck  fehlende assets/clips/ aus der Sicherung in 1080x1920 wiederherstellen"""
import glob,os,subprocess,sys
from story import SHOTS
H=os.path.dirname(os.path.abspath(__file__)); C=f"{H}/assets/clips"; B=f"{H}/assets/sicherung"; os.makedirs(B,exist_ok=True); os.makedirs(C,exist_ok=True)
def zahl(d,i): p=f"{d}/{i}.n"; return int(open(p).read()) if os.path.exists(p) and os.path.exists(f"{d}/{i}.mp4") else 0
def kopie(von,nach,i,vf,crf):
    t=f"{nach}/{i}.tmp.mp4"; subprocess.run(["ffmpeg","-v","error","-y","-i",f"{von}/{i}.mp4","-vf",vf,"-c:v","libx264","-preset","slow","-crf",str(crf),"-threads","1","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",t],check=True)
    os.replace(t,f"{nach}/{i}.mp4"); open(f"{nach}/{i}.n","w").write(str(zahl(von,i))); print(i,zahl(nach,i),"Bilder",os.path.getsize(f"{nach}/{i}.mp4")//1024,"KB")
for i,_,_,fps in SHOTS:
    if not fps: continue
    if "--zurueck" in sys.argv:
        if zahl(B,i)>zahl(C,i): kopie(B,C,i,"scale=1080:1920:flags=lanczos",17)
    elif zahl(C,i)>zahl(B,i) or "--alle" in sys.argv and zahl(C,i): kopie(C,B,i,"scale=576:1024:flags=lanczos",18)
