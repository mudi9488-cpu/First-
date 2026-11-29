import json, subprocess, numpy as np, re, sys
P = "/home/user/First-/videos/47-rules"
SRC = {"T": [
 "In this town, if an unknown number texts you a rule... you follow it.",
 "Mr. Henderson didn't. Now he can only walk backwards.",
 "Mrs. Patel ignored one too. Now her dog is the mayor.",
 "Nobody knows who sends them.",
 "And tonight, at Kevin's sleepover... my phone buzzed.",
 "Kevin. Where's your mom right now?",
 "Read this.",
 "I thought she was at work till six.",
 "Wait! Look through the peephole first.",
 "Ask her something only your real mom would know.",
 "Call her. Call your mom. Right now.",
 "Kevin. Closet. Now.",
 "Who is sending these?",
 "Kevin... why does your phone say sent?",
 "Then the handle... started to turn.",
 "And then... my phone buzzed one more time."],
 "K": [
 "Bro, who's texting you at midnight?",
 "Night shift at the hospital. She's not home till six. Why?",
 "Don't let him open the door... How do they know about me?",
 "Maybe she came home early. I'm opening it.",
 "She's smiling. Why is she smiling like that?",
 "Mom... what's my dog's name?",
 "She didn't answer. Bro, she didn't answer!",
 "Then who is at the door?!",
 "I'm not hiding in a closet!",
 "Okay. Closets are safe. Closets are good.",
 "Bro... I can explain.",
 "It was me. I sent the rules. All of them.",
 "Because she's not here for me.",
 "She's here for you."],
 "M": [
 "Kevin? Sweetie, it's Mom. I forgot my keys.",
 "Open the door, sweetie. It's cold out here.",
 "Just... open the door... sweetie.",
 "Kevin? Honey, I'm still at work. Is everything okay?",
 "Kevin? I know you're home."]}
# (speaker, idx, gap_before, fx)
ORDER = [("T",0,0.15,""),("T",1,0.35,""),("T",2,0.35,""),("T",3,0.35,""),("T",4,0.35,""),
 ("K",0,2.6,""),("T",5,0.3,""),("K",1,0.25,""),("T",6,0.3,""),("K",2,0.3,""),
 ("M",0,1.6,"door"),("T",7,0.4,""),("K",3,0.3,""),("T",8,0.2,""),("K",4,1.0,""),("M",1,0.35,"door"),
 ("T",9,0.3,""),("K",5,0.3,""),("M",2,1.5,"door"),("K",6,0.4,""),("T",10,0.25,""),
 ("M",3,2.2,"phone"),("K",7,1.5,""),("K",8,2.6,""),("T",11,0.2,""),("M",4,1.8,"room"),
 ("K",9,3.4,""),("T",12,0.4,""),("T",13,1.2,""),("K",10,0.35,""),("K",11,0.3,""),("K",12,0.35,""),("K",13,0.4,""),
 ("T",14,1.0,""),("T",15,0.6,"")]
SR = 44100
def load(f):
    r = subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True)
    return np.frombuffer(r.stdout, np.float32).copy()
AUD = {s: load(f"{P}/assets/source/{s.lower()}.mp3") for s in SRC}
WJ = {}
for s in SRC:
    d = json.load(open(f"{P}/assets/source/{s.lower()}.json"))
    WJ[s] = [(w["word"].strip(), w["start"], w["end"]) for sg in d["segments"] for w in sg["words"]]
# split words per line
SEG = {}
for s, lines in SRC.items():
    k = 0; SEG[s] = []
    for i, l in enumerate(lines):
        n = len(l.replace("...", " ").split())
        ws = WJ[s][k:k+n]; k += n
        a = re.sub(r"[^\w]","",l.split()[0].lower()); b = re.sub(r"[^\w]","",ws[0][0].lower())
        if a != b: print("WARN", s, i, a, b)
        SEG[s].append(ws)
    assert k == len(WJ[s]), (s, k, len(WJ[s]))
def bounds(s, i):
    ws = SEG[s][i]; st = ws[0][1] - 0.06; en = ws[-1][2] + 0.12
    if i > 0: st = max(st, SEG[s][i-1][-1][2] + 0.03)
    if i + 1 < len(SEG[s]): en = min(en, SEG[s][i+1][0][1] - 0.04)
    st = max(0, st)
    # trim trailing silence/expand to energy
    return st, en
def fx(x, kind):
    if not kind: return x
    import tempfile, os
    af = {"door": "lowpass=f=1600,highpass=f=180,aecho=0.8:0.6:40:0.25,volume=0.9",
          "phone": "highpass=f=450,lowpass=f=3200,acrusher=bits=10:mix=0.25,volume=1.3",
          "room": "aecho=0.8:0.7:60|110:0.35|0.2,lowpass=f=4500,volume=0.95"}[kind]
    r = subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af",af,"-f","f32le","-"],input=x.astype(np.float32).tobytes(),capture_output=True,check=True)
    y = np.frombuffer(r.stdout,np.float32).copy(); return y[:len(x)] if len(y)>=len(x) else np.pad(y,(0,len(x)-len(y)))
out = np.zeros(SR*200, np.float32); t = 0.0; words = []; script = []
for s, i, gap, kind in ORDER:
    t += gap
    st, en = bounds(s, i)
    seg = AUD[s][int(st*SR):int(en*SR)].copy()
    fl = int(0.015*SR); seg[:fl] *= np.linspace(0,1,fl); seg[-fl:] *= np.linspace(1,0,fl)
    seg = fx(seg, kind)
    p = int(t*SR); out[p:p+len(seg)] += seg
    for w, a, b in SEG[s][i]:
        words.append({"text": w, "start": round(t + a - st, 3), "end": round(t + b - st, 3), "type": "word"})
    script.append({"spk": s, "fx": kind, "show": SRC[s][i], "start": round(t,3), "end": round(t+en-st,3)})
    t += en - st
TOT = t + 6.0
out = out[:int(TOT*SR)]
pk = np.abs(out).max(); out = out / pk * 0.89
subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-b:a","192k",f"{P}/assets/source/voice-a.mp3"],input=out.tobytes(),check=True)
json.dump({"words": words}, open(f"{P}/assets/source/words.json","w"), indent=0)
json.dump(script, open(f"{P}/assets/source/lines.json","w"), indent=1)
beats = [{"id": "b0", "label": "all", "lines": [{"show": l["show"]} for l in script]}]
json.dump({"title": "Unknown Number", "beats": beats}, open(f"{P}/script.json","w"), indent=1)
open(f"{P}/voiceover.txt","w").write("\n".join(f'{l["spk"]}: {l["show"]}' for l in script))
for k, l in enumerate(script): print(k, l["spk"], l["start"], l["end"], l["show"][:40])
print("voice end", t, "total", TOT)
