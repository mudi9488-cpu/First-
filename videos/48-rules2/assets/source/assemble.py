import json, subprocess, numpy as np, re, sys
P = "/home/user/First-/videos/48-rules2"
SRC = {"T": [
 "In this town, when the rules tell you to run... you run.",
 "Rule four said: Kevin is lying. Run. Now.",
 "So I kicked the closet door open.",
 "She wasn't looking at Kevin. She was looking at me.",
 "The front door was still open.",
 "So I ran. Out into the rain.",
 "Behind me... footsteps. Fast ones.",
 "I didn't turn around. Not once.",
 "Then my phone buzzed again.",
 "Kevin's mom. The real one. At the hospital.",
 "I ran three blocks without stopping.",
 "Someone's in your house. She looks exactly like you.",
 "Kevin's still in there with her!",
 "Kevin? But... you were at the sleepover.",
 "Then who was in the closet with me?",
 "And then... I looked at the glass doors.",
 "My phone buzzed one last time. It was from Kevin."],
 "K": [
 "Bro, wait! Don't go out there!",
 "Townie! You don't understand! Come back!",
 "Bro, just turn around! Just look at me!",
 "Please don't leave me here with her!",
 "Townie? Why are you soaking wet?",
 "What sleepover? I've been here all night.",
 "Townie... who is that?"],
 "M": [
 "There you are, sweetie.",
 "Townie... sweetie... come back inside. It's cold.",
 "Townie? It's one in the morning! What are you doing here?",
 "That's impossible. I've been at work all night.",
 "Townie... what are you talking about? Kevin's right here.",
 "He's been here with me since eight o'clock.",
 "Kevin... get away from the doors."]}
ORDER = [("T",0,0.15,""),("T",1,0.45,""),("T",2,1.5,""),("K",0,0.9,""),("M",0,0.7,"room"),("T",3,0.4,""),
 ("T",4,0.8,""),("K",1,0.3,"far"),("T",5,0.4,""),("T",6,2.4,""),("M",1,3.0,"far"),("K",2,0.8,"far"),("K",3,0.6,"far"),
 ("T",7,0.6,""),("T",8,1.0,""),("T",9,3.0,""),("T",10,0.6,""),
 ("M",2,3.0,""),("T",11,0.4,""),("M",3,0.4,""),("T",12,0.35,""),("M",4,0.5,""),("K",4,1.0,""),("T",13,0.4,""),("K",5,0.4,""),("M",5,0.4,""),
 ("T",14,0.6,""),("T",15,3.0,""),("K",6,2.6,""),("M",6,0.6,""),("T",16,0.9,"")]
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
        n = len(l.replace("...", " ").replace("o'clock", "o clock").split())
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
          "far": "lowpass=f=1300,highpass=f=200,aecho=0.8:0.6:90|160:0.35|0.25,volume=0.75",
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
TOT = t + 7.5
out = out[:int(TOT*SR)]
pk = np.abs(out).max(); out = out / pk * 0.89
subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-b:a","192k",f"{P}/assets/source/voice-a.mp3"],input=out.tobytes(),check=True)
mw = []
for w in words:
    if mw and w["text"].strip().startswith("'"): mw[-1]["text"] = mw[-1]["text"].strip() + w["text"].strip(); mw[-1]["end"] = w["end"]
    else: mw.append(w)
words = mw
json.dump({"words": words}, open(f"{P}/assets/source/words.json","w"), indent=0)
json.dump(script, open(f"{P}/assets/source/lines.json","w"), indent=1)
beats = [{"id": "b0", "label": "all", "lines": [{"show": l["show"]} for l in script]}]
json.dump({"title": "Dont Look Back", "beats": beats}, open(f"{P}/script.json","w"), indent=1)
open(f"{P}/voiceover.txt","w").write("\n".join(f'{l["spk"]}: {l["show"]}' for l in script))
for k, l in enumerate(script): print(k, l["spk"], l["start"], l["end"], l["show"][:40])
print("voice end", t, "total", TOT)
