"""Setzt die gerechneten Clips bildgenau zu assets/film.mp4 zusammen. Fehlende Clips werden grau, Standbilder liefert das HyperFrames-Overlay."""
import os,subprocess
from story import SHOTS,END
H=os.path.dirname(os.path.abspath(__file__)); I=[];F=[];fehlt=[]
for k,(i,a,b,fps) in enumerate(SHOTS):
    n=round(b*30)-round(a*30); p=f"{H}/assets/clips/{i}.mp4"
    if fps and os.path.exists(p): I+=["-i",p]
    else:
        I+=["-f","lavfi","-i",f"color=c={'0x0b0c0f' if not fps else '0x555555'}:s=1080x1920:r=30:d={n/30+.2:.3f}"]
        if fps: fehlt.append(i)
    F.append(f"[{k}:v]fps=30,format=yuv420p,setsar=1,tpad=stop_mode=clone:stop=12,trim=end_frame={n},setpts=PTS-STARTPTS[v{k}]")
g=";".join(F)+";"+"".join(f"[v{k}]" for k in range(len(SHOTS)))+f"concat=n={len(SHOTS)}:v=1:a=0[o]"
subprocess.run(["ffmpeg","-v","error","-y",*I,"-filter_complex",g,"-map","[o]","-r","30","-c:v","libx264","-preset","fast","-crf","16","-g","15","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-movflags","+faststart",f"{H}/assets/film.mp4"],check=True)
n=subprocess.run(["ffprobe","-v","error","-count_packets","-select_streams","v","-show_entries","stream=nb_read_packets","-of","csv=p=0",f"{H}/assets/film.mp4"],capture_output=True,text=True).stdout.strip()
print("Bilder",n,"soll",round(END*30),"fehlende Clips:",fehlt or "keine")
