"""Rechnet alle Einstellungen nacheinander und sichert jede sofort als Clip (assets/clips/<id>.mp4).
Fertige Bilder und Clips werden uebersprungen, ein Abbruch kostet also hoechstens ein Bild.
python3 render_all.py [--spp 14] [--only id,id] [--jobs 2] [--minuten 110]"""
import os,sys,subprocess,argparse,threading,queue,time
from story import SHOTS,bilder
H=os.path.dirname(os.path.abspath(__file__)); B="/tmp/claude-0/s/771202273759/scratchpad/bl/bin/python"; OUT="/tmp/claude-0/s/771202273759/scratchpad/render"
def clip_ist(i):
    """Aus wie vielen gerechneten Bildern der vorhandene Clip besteht."""
    p=f"{H}/assets/clips/{i}.n"; return int(open(p).read()) if os.path.exists(p) else 0
def encode(i,fps,soll):
    """Bilder direkt mit fester Bildrate einspeisen. Nicht ueber den concat-Demuxer: der rechnet Einzelbilder in 1/25 s und verliert so jedes 6. Bild."""
    d=f"{OUT}/{i}"; os.makedirs(f"{H}/assets/clips",exist_ok=True); o=f"{H}/assets/clips/{i}.mp4"; t=f"{OUT}/{i}.tmp.mp4"; k=soll[1]-soll[0]
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","image2pipe","-framerate",str(fps//k),"-c:v","png","-i","-","-vf",f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.55:5:5:0,fps=30,trim=end_frame={len(soll)*k*30//fps},format=yuv420p","-c:v","libx264","-preset","medium","-crf","17","-g","15","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-movflags","+faststart",t],stdin=subprocess.PIPE)
    for f in soll: p.stdin.write(open(f"{d}/{f:04d}.png","rb").read())
    p.stdin.close()
    if p.wait(): raise RuntimeError("ffmpeg "+i)
    os.replace(t,o); open(f"{H}/assets/clips/{i}.n","w").write(str(len(soll)))
def main():
    a=argparse.ArgumentParser(); a.add_argument("--spp",default="8"); a.add_argument("--stufe",type=int,default=1); a.add_argument("--only"); a.add_argument("--jobs",type=int,default=2); a.add_argument("--neu",action="store_true",help="vorhandene Clips nur neu umwandeln, nichts rechnen"); a.add_argument("--minuten",type=float,default=0,help="danach sauber anhalten; erneut starten macht weiter"); a=a.parse_args(); ende=time.time()+60*a.minuten if a.minuten else float('inf'); env=dict(os.environ,RENDER_ENDE=str(ende)); q=queue.Queue(); os.makedirs(OUT,exist_ok=True)
    ids=a.only.split(",") if a.only else [s[0] for s in SHOTS if s[3]]; S={s[0]:s for s in SHOTS}
    for i in ids: q.put(i)
    def work():
        while True:
            if time.time()>ende: return
            try: i=q.get_nowait()
            except queue.Empty: return
            _,t0,t1,fps=S[i]; n=bilder(i)
            k=fps//15; soll=[f for f in range(n) if (f%(6*k)==0 or f==n-1 if a.stufe==0 else f%k==0 if a.stufe==1 else True)]
            if a.neu:
                if all(os.path.exists(f"{OUT}/{i}/{f:04d}.png") for f in soll): encode(i,fps,soll); print("neu",i,flush=True)
                continue
            if a.stufe and os.path.exists(f"{H}/assets/clips/{i}.mp4") and clip_ist(i)>=len(soll): continue
            r=subprocess.run([B,f"{H}/blender/shots.py",i,"--spp",a.spp,"--threads",str(4//a.jobs),"--stufe",str(a.stufe),"--out",OUT],stdout=subprocess.DEVNULL,stderr=open(f"{OUT}/{i}.log","w"),cwd=f"{H}/blender",env=env)
            ok=all(os.path.exists(f"{OUT}/{i}/{f:04d}.png") for f in soll)
            if ok and a.stufe: encode(i,fps,soll)
            print("OK" if ok else "OFFEN (Zeit)" if time.time()>ende and not r.returncode else f"FEHLER rc={r.returncode}",i,n,flush=True)
    T=[threading.Thread(target=work) for _ in range(a.jobs)]; [t.start() for t in T]; [t.join() for t in T]
if __name__=="__main__": main()
