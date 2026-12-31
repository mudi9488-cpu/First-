"""Rechnet alle Einstellungen nacheinander und sichert jede sofort als Clip (assets/clips/<id>.mp4).
Fertige Bilder und Clips werden uebersprungen, ein Abbruch kostet also hoechstens ein Bild.
python3 render_all.py [--spp 14] [--only id,id] [--jobs 2]"""
import os,sys,subprocess,argparse,threading,queue
from story import SHOTS
H=os.path.dirname(os.path.abspath(__file__)); B="/tmp/claude-0/s/771202273759/scratchpad/bl/bin/python"; OUT="/tmp/claude-0/s/771202273759/scratchpad/render"
def encode(i,fps,n):
    d=f"{OUT}/{i}"; os.makedirs(f"{H}/assets/clips",exist_ok=True); o=f"{H}/assets/clips/{i}.mp4"; t=f"{OUT}/{i}.tmp.mp4"
    subprocess.run(["ffmpeg","-v","error","-y","-framerate",str(fps),"-i",f"{d}/%04d.png","-vf","scale=1080:1920:flags=lanczos,unsharp=5:5:0.55:5:5:0,fps=30,format=yuv420p","-c:v","libx264","-preset","medium","-crf","17","-g","15","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-movflags","+faststart",t],check=True); os.replace(t,o)
def main():
    a=argparse.ArgumentParser(); a.add_argument("--spp",default="14"); a.add_argument("--only"); a.add_argument("--jobs",type=int,default=2); a=a.parse_args(); q=queue.Queue(); os.makedirs(OUT,exist_ok=True)
    ids=a.only.split(",") if a.only else [s[0] for s in SHOTS if s[3]]; S={s[0]:s for s in SHOTS}
    for i in ids: q.put(i)
    def work():
        while True:
            try: i=q.get_nowait()
            except queue.Empty: return
            _,t0,t1,fps=S[i]; n=round((t1-t0)*fps)
            if os.path.exists(f"{H}/assets/clips/{i}.mp4"): continue
            r=subprocess.run([B,f"{H}/blender/shots.py",i,"--spp",a.spp,"--threads",str(4//a.jobs),"--out",OUT],stdout=subprocess.DEVNULL,stderr=open(f"{OUT}/{i}.log","w"),cwd=f"{H}/blender")
            ok=all(os.path.exists(f"{OUT}/{i}/{f:04d}.png") for f in range(n))
            if ok: encode(i,fps,n)
            print("OK" if ok else f"FEHLER rc={r.returncode}",i,n,flush=True)
    T=[threading.Thread(target=work) for _ in range(a.jobs)]; [t.start() for t in T]; [t.join() for t in T]
if __name__=="__main__": main()
