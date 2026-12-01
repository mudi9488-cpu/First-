import re
SC="/tmp/claude-0/-home-user-First-/019bd92f-2092-5848-8e38-ebf433784b04/scratchpad/v48/"
p="/home/user/First-/videos/48-rules2/build.py"; s=open(p).read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:60],s.count(old)); s=s.replace(old,new)
# 1 KW
s=re.sub(r'\nKW = \{.*?\}\n', '\nKW = {}\nSPKS = [l["spk"] for l in json.loads((HERE / "assets" / "source" / "lines.json").read_text())]\n', s, count=1, flags=re.S)
rep('TITLE = "Zero"','TITLE = "Don’t Look Back"'); rep("TOTAL = 99.8","TOTAL = 107.35")
rep('"""Builds "The Mirror Rule"','"""Video 48 "Don’t Look Back" (Unknown Number Part 2, POV dialogue, 3 voices). Based on "The Mirror Rule"')
# 2 sets
rep("  // ---------- Licht", open(SC+"sets.js").read()+"  // ---------- Licht")
# 3 S block
a=s.index("  // ---------- Einstellungen"); b=s.index("\n  ];\n",a)+len("\n  ];\n")
s=s[:a]+open(SC+"shots.js").read()+s[b:]
# 4 render
rep("    // ---- Video 25:", open(SC+"render.js").read()+"    // ---- Video 25:")
# 5 camera branch
rep("    else if (c.dface) {", "    else if (c.pov) { const r47 = pov47(c.pov, s, i, u, dur, p, t, castPos); P = r47[0]; Tg = r47[1]; c = Object.assign({}, c, { fov: c.pov.fov || 70 }); }\n    else if (c.dface) {")
# 6 filter
rep("    renderer.render(scene, camera);\n    if (s.lab)", "    canvas.style.filter = GRADE47;\n    renderer.render(scene, camera);\n    if (s.lab)")
# 7 modes
rep('m === "void" || m === "wx") m = "shop";','m === "void" || m === "wx" || m === "kh" || m === "khDark" || m === "porch" || m === "clo" || m === "hosp47" || m === "hospN") m = "shop";')
rep("setMode42(m27, s, t);\n","setMode42(m27, s, t); setMode47(m27, s, t);\n")
# 8 shot markers
rep('''SHOT_LINES = [int(x) for x in re.findall(r"/\\* L(\\d+) \\*/", WORLD_JS)]
assert SHOT_LINES == sorted(SHOT_LINES) and SHOT_LINES[0] == 0, SHOT_LINES
LS = [0.0] + [round(LINES[i]["start"] - 0.06, 3) for i in SHOT_LINES[1:]]''',
'''MARKS = re.findall(r"/\\* (L\\d+|T[\\d.]+) \\*/", WORLD_JS)
assert MARKS[0] == "L0", MARKS[:3]
LS = [0.0] + [round(LINES[int(m[1:])]["start"] - 0.06, 3) if m[0] == "L" else float(m[1:]) for m in MARKS[1:]]
assert LS == sorted(LS), [(m, x) for m, x in zip(MARKS, LS)]''')
# 9 DOM overlays
rep('''    #lab {{ position:absolute;''','''    #note47 {{ position:absolute; display:none; left:40px; right:40px; top:70px; background:rgba(16,16,24,0.95); border-radius:36px; padding:26px 36px 32px; border:4px solid rgba(255,210,63,0.75); box-shadow:0 14px 44px rgba(0,0,0,0.6); }}
    #note47.red {{ border-color:#FF4D5E; background:rgba(40,8,12,0.95); }}
    #note47.msg {{ border-color:#2BB673; background:rgba(8,30,18,0.95); }}
    #note47.msg .nr {{ color:#2BB673; }}
    #note47 .nh {{ display:flex; justify-content:space-between; font-family:'DejaVu Sans',sans-serif; font-weight:700; font-size:30px; color:#9AA0B8; letter-spacing:0.04em; }}
    #note47 .nr {{ font-family:'Lilita',sans-serif; font-size:88px; color:#FFD23F; line-height:1.08; margin-top:6px; }}
    #note47.red .nr {{ color:#FF4D5E; }}
    #note47 .nt {{ font-family:'DejaVu Sans',sans-serif; font-weight:700; font-size:46px; color:#FFFFFF; line-height:1.25; }}
    #peep47 {{ position:absolute; inset:0; display:none; background:radial-gradient(circle at 50% 46%, rgba(0,0,0,0) 0, rgba(0,0,0,0.08) 30%, rgba(20,14,6,0.85) 37.5%, #000 41%); }}
    #part47 {{ position:absolute; display:none; left:56px; top:80px; }}
    #part47 .p1 {{ font-family:'Lilita',sans-serif; font-size:110px; color:#FFFFFF; -webkit-text-stroke:14px #000; paint-order:stroke fill; line-height:1; }}
    #part47 .p2 {{ font-family:'Lilita',sans-serif; font-size:50px; color:#FFFFFF; -webkit-text-stroke:10px #000; paint-order:stroke fill; margin-top:10px; }}
    #part47 .p2 b {{ color:#FF4D5E; font-weight:400; }}
    #cho47 {{ position:absolute; inset:0; display:none; align-items:center; justify-content:center; }}
    #cho47 .cc {{ width:900px; text-align:center; }}
    #cho47 .h {{ font-family:'Lilita',sans-serif; font-size:124px; line-height:1.0; color:#FFFFFF; -webkit-text-stroke:16px #000; paint-order:stroke fill; margin-bottom:46px; }}
    #cho47 .b {{ margin:0 auto; width:800px; padding:38px 0 34px; border-radius:30px; font-family:'Lilita',sans-serif; font-size:78px; color:#FFFFFF; -webkit-text-stroke:8px rgba(0,0,0,0.35); paint-order:stroke fill; box-shadow:0 12px 0 rgba(0,0,0,0.4); }}
    #cho47 .g {{ background:#2BB673; }} #cho47 .r {{ background:#E63946; }}
    #cho47 .or {{ font-family:'Lilita',sans-serif; font-size:60px; color:#FFD23F; -webkit-text-stroke:8px #000; paint-order:stroke fill; margin:26px 0; }}
    #cho47 .cm {{ font-family:'Lilita',sans-serif; font-size:66px; color:#FFFFFF; -webkit-text-stroke:10px #000; paint-order:stroke fill; margin-top:56px; }}
    #cho47 .cm b {{ color:#FFD23F; font-weight:400; }}
    #lab {{ position:absolute;''')
rep('''    <div id="day45"></div>''','''    <div id="day45"></div>
    <div id="peep47"></div>
    <div id="note47"><div class="nh"><span>&#9679; UNKNOWN NUMBER</span><span>now</span></div><div class="nr">RULE 1</div><div class="nt">text</div></div>
    <div id="part47"><div class="p1">PART 2</div><div class="p2">You chose: <b>TRUST RULE 4</b></div></div>
    <div id="cho47"><div class="cc"><div class="h">WHAT DO YOU DO?</div><div class="b g">OPEN THE DOOR</div><div class="or">OR</div><div class="b r">RUN AGAIN</div><div class="cm">Comment for <b>PART 3</b> &#8595;</div></div></div>''')
# 11 captions colors
rep('''    for l in LINES:
        marks = []''','''    for li, l in enumerate(LINES):
        marks = []''')
rep('''            items.append((w["text"].strip(".,:;!?"), w["start"], w["end"], mk))''','''            items.append((w["text"].strip(".,:;!?\\"'"), w["start"], w["end"], mk, SPKS[li]))''')
rep('''    for i, (txt, s, e, mk) in enumerate(items):''','''    for i, (txt, s, e, mk, sp) in enumerate(items):''')
rep('''        cls = "wd big" if mk else "wd"''','''        cls = ("wd big" if mk else "wd") + " s" + sp''')
rep('''    .wd.big span {{ font-size:122px; }}''','''    .wd.big span {{ font-size:122px; }}
    .wd.sK span {{ color:#5CE1FF; }} .wd.sM span {{ color:#FF7AB8; }}''')
# 12 SFX
a=s.index("# Ton: Whoosh bei Beat-Wechseln"); b=s.index("\ndef write():")
s=s[:a]+'''# Ton: Handy-Pings, Licht-Klick, Karte; Klopfen/Vibration/Klingeln/Regen/Donner kommen als fx47.wav (synthetisch)
SFX = []
for t, f, v in [(29.45, "notification.mp3", 0.09), (46.65, "notification.mp3", 0.09), (100.1, "notification.mp3", 0.1),
                (8.85, "impact-bass-2.mp3", 0.07), (84.6, "glitch-1.mp3", 0.05), (88.9, "impact-bass-1.mp3", 0.05), (103.3, "pop.mp3", 0.08), (103.35, "impact-bass-1.mp3", 0.07)]:
    SFX.append((round(t, 3), f, v))

'''+s[b:]
rep('''    for j, (t, f, vol) in enumerate(sorted(SFX)):''','''    if (HERE / "assets" / "fx47.wav").exists():
        audio.append(f'      <audio id="fx47" class="clip" src="assets/fx47.wav" data-start="0" data-duration="{fmt(TOTAL)}" data-track-index="8" data-volume="1"></audio>')
    for j, (t, f, vol) in enumerate(sorted(SFX)):''')
open(p,"w").write(s); print("ok")
