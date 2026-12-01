#!/usr/bin/env python3
"""Video 48 "Don’t Look Back" (Unknown Number Part 2, POV dialogue, 3 voices). Based on "The Mirror Rule" (English) – blocky-3D storytime in the style of references/storytime.md:
"In this town …" hook, first-person narrator (Leo), a hard cut on every voice line (~85 shots),
one word per caption (neon yellow, Lilita One), diegetic text (billboard, clock, phone), cliffhanger ending.

1. Stimme: python3 ../../tools/tts.py .  (Platzhalter Piper en-us-ryan-high)
   oder eigene Aufnahme: python3 ../../tools/align.py . assets/source/<datei>.mp3
2. python3 build.py
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from simkit import load_timings, fmt, audio_len  # noqa: E402

SFX_ROOT = Path.home() / ".claude/plugins/cache/hyperframes/hyperframes/0.9.25/skills/media-use/audio/assets/sfx"
W, H = 1080, 1920
TITLE = "Don’t Look Back"

T = load_timings(HERE)
LINES = [l for b in T["beats"] for l in b["lines"]]
VOICE_END = T["beats"][-1]["end"]
TOTAL = 107.35
def wt(line, prefix, n=1):
    k = 0
    for w in LINES[line]["words"]:
        if re.sub(r"[^\w']", "", w["text"]).lower().startswith(prefix.lower()):
            k += 1
            if k == n:
                return round(w["start"], 3)
    raise KeyError((line, prefix))


KW = {}
SPKS = [l["spk"] for l in json.loads((HERE / "assets" / "source" / "lines.json").read_text())]

WORLD_JS = r"""
const LS = __LS__, DUR = __DUR__, KW = __KW__;
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady.world = import("./assets/three.module.min.js").then((THREE) => {
  const W = 1080, H = 1920, HX = 200, RX = -200, VZ = 400;
  const canvas = document.getElementById("w-canvas");
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1;

  function mulberry(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const R = mulberry(7);
  const rr = (a, b) => a + (b - a) * R();
  const pick = (arr) => arr[Math.floor(R() * arr.length)];
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const ease = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
  const outBack = (x) => { x = clamp(x, 0, 1); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
  const D2R = Math.PI / 180;

  // ---------- Texturen
  function cv(w, h) { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; }
  function tex(w, h, seed, draw, rep) {
    const c = cv(w, h); const g = c.getContext("2d"); draw(g, mulberry(seed), w, h);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    t.wrapS = t.wrapT = THREE.RepeatWrapping; if (rep) t.repeat.set(rep[0], rep[1]); t.anisotropy = 4; return t;
  }
  const speck = (g, r, w, h, n, cols, s0, s1) => { for (let i = 0; i < n; i++) { g.fillStyle = cols[Math.floor(r() * cols.length)];
    const s = s0 + r() * (s1 - s0); g.fillRect(r() * w, r() * h, s, s); } };
  const grassT = tex(256, 256, 1, (g, r, w, h) => { g.fillStyle = "#5FA83A"; g.fillRect(0, 0, w, h); speck(g, r, w, h, 2500, ["#559C33", "#6BB544", "#4E9030"], 2, 5); }, [30, 30]);
  const roadT = tex(256, 256, 2, (g, r, w, h) => { g.fillStyle = "#3A3F4B"; g.fillRect(0, 0, w, h); speck(g, r, w, h, 1500, ["#343944", "#424854", "#2F333D"], 1, 3);
    g.fillStyle = "#F2C230"; g.fillRect(w / 2 - 4, 0, 8, h * 0.55); }, [1, 20]);
  const walkT = tex(128, 128, 3, (g, r, w, h) => { g.fillStyle = "#C9CCD3"; g.fillRect(0, 0, w, h); speck(g, r, w, h, 400, ["#BFC2C9", "#D3D6DC"], 1, 3);
    g.strokeStyle = "#A9ADB6"; g.lineWidth = 3; g.strokeRect(0, 0, w, h); }, [2, 40]);
  const woodT = tex(256, 128, 4, (g, r, w, h) => { g.fillStyle = "#9A5F2E"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 36; i++) { g.strokeStyle = ["#87512A", "#AE6F3A", "#7A4723"][Math.floor(r() * 3)]; g.lineWidth = 1 + r() * 2;
      const y = r() * h; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + (r() - 0.5) * 8, w * 0.7, y + (r() - 0.5) * 8, w, y); g.stroke(); }
    g.fillStyle = "rgba(50,25,10,0.55)"; for (let y = 0; y < h; y += 32) g.fillRect(0, y, w, 3); }, [1, 1]);
  const floorT = tex(256, 256, 5, (g, r, w, h) => { g.fillStyle = "#C88F55"; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 32) { g.fillStyle = ["#C0854B", "#D29C62", "#B97D45"][Math.floor(r() * 3)]; g.fillRect(0, y, w, 30); g.fillStyle = "rgba(80,45,15,0.5)"; g.fillRect(0, y + 30, w, 2);
      g.fillRect(Math.floor(r() * w), y, 2, 30); } }, [4, 4]);
  const hallFloorT = tex(256, 256, 6, (g, r, w, h) => { for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) {
    g.fillStyle = (x + y) % 2 ? "#2B2350" : "#352C62"; g.fillRect(x * 64, y * 64, 64, 64); } g.strokeStyle = "#C9A23A"; g.lineWidth = 2;
    for (let i = 0; i <= 256; i += 64) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 256); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(256, i); g.stroke(); } }, [8, 8]);
  const sidingT = (col, seed) => tex(128, 128, seed, (g, r, w, h) => { g.fillStyle = col; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 16) { g.fillStyle = "rgba(0,0,0,0.13)"; g.fillRect(0, y + 13, w, 3); g.fillStyle = "rgba(255,255,255,0.08)"; g.fillRect(0, y, w, 3); } }, [3, 3]);
  const brickT = tex(256, 256, 8, (g, r, w, h) => { g.fillStyle = "#D8D2C8"; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 20) for (let x = (y / 20) % 2 * 24; x < w + 48; x += 48) { g.fillStyle = ["#B4553E", "#A84B36", "#BF6249", "#9E4632"][Math.floor(r() * 4)]; g.fillRect(x - 46, y + 2, 44, 16); } }, [3, 3]);
  const roofT = tex(128, 128, 9, (g, r, w, h) => { g.fillStyle = "#4A4F63"; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 16) { g.fillStyle = "rgba(0,0,0,0.22)"; g.fillRect(0, y, w, 3); } }, [4, 4]);
  const wallpT = tex(128, 128, 10, (g, r, w, h) => { g.fillStyle = "#7FB7D8"; g.fillRect(0, 0, w, h);
    for (let x = 0; x < w; x += 32) { g.fillStyle = "rgba(255,255,255,0.18)"; g.fillRect(x, 0, 12, h); } }, [3, 2]);

  // Gesichter (Klötzchen-Decals)
  const FACE = {};
  function faceTex(ex, o) {
    if (ex.startsWith("mask")) { if (FACE[ex]) return FACE[ex]; const c = cv(256, 256), g = c.getContext("2d"); g.strokeStyle = "#F4F4F4"; g.lineWidth = 18; g.lineJoin = "round"; const sh = ex.slice(4); g.beginPath();
      if (sh === "C") g.arc(128, 128, 58, 0, 6.3); if (sh === "T") { g.moveTo(128, 62); g.lineTo(192, 180); g.lineTo(64, 180); g.closePath(); } if (sh === "S") g.rect(72, 72, 112, 112); g.stroke();
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; FACE[ex] = t; return t; }
    const key = ex + "|" + (o.glasses ? 1 : 0) + "|" + (o.stache ? 1 : 0) + "|" + (o.blush ? 1 : 0);
    if (FACE[key]) return FACE[key];
    const c = cv(256, 256), g = c.getContext("2d");
    const ink = "#1B1410"; g.lineCap = "round"; g.lineJoin = "round";
    const eye = (x, y, big) => { if (big) { g.fillStyle = "#FFF"; g.beginPath(); g.ellipse(x, y, 26, 30, 0, 0, 6.3); g.fill(); g.lineWidth = 6; g.strokeStyle = ink; g.stroke();
        g.fillStyle = ink; g.beginPath(); g.arc(x, y + 4, 9, 0, 6.3); g.fill(); }
      else { g.fillStyle = ink; g.beginPath(); g.ellipse(x, y, 15, 22, 0, 0, 6.3); g.fill(); g.fillStyle = "#FFF"; g.beginPath(); g.arc(x - 4, y - 8, 5, 0, 6.3); g.fill(); } };
    const happyEye = (x, y) => { g.strokeStyle = ink; g.lineWidth = 9; g.beginPath(); g.arc(x, y + 8, 16, Math.PI * 1.15, Math.PI * 1.85); g.stroke(); };
    const brow = (x, y, a) => { g.strokeStyle = ink; g.lineWidth = 9; g.beginPath(); g.moveTo(x - 20 * Math.cos(a), y - 20 * Math.sin(a)); g.lineTo(x + 20 * Math.cos(a), y + 20 * Math.sin(a)); g.stroke(); };
    const L = 92, Rr = 164, EY = 112;
    const big = ["shock", "scared", "wide"].includes(ex);
    if (ex === "grin" || ex === "evil" && false) { happyEye(L, EY); happyEye(Rr, EY); }
    else if (ex === "evil") { g.fillStyle = ink; g.fillRect(L - 18, EY - 4, 36, 12); g.fillRect(Rr - 18, EY - 4, 36, 12); }
    else if (ex === "sleep") { happyEye(L, EY - 14); }
    else { eye(L, EY, big); eye(Rr, EY, big); }
    if (ex === "angry" || ex === "evil") { brow(L, EY - 38, 0.45); brow(Rr, EY - 38, -0.45); }
    if (ex === "sad" || ex === "cry" || ex === "scared") { brow(L, EY - 40, -0.35); brow(Rr, EY - 40, 0.35); }
    if (ex === "smirk") { brow(L, EY - 36, 0); brow(Rr, EY - 46, -0.25); }
    if (ex === "serious") { brow(L, EY - 36, 0.15); brow(Rr, EY - 36, -0.15); }
    if (ex === "shock" || ex === "wide") { brow(L, EY - 50, -0.15); brow(Rr, EY - 50, 0.15); }
    g.strokeStyle = ink; g.lineWidth = 8; const MY = 182;
    if (ex === "neutral") { g.beginPath(); g.arc(128, MY - 22, 24, 0.25 * Math.PI, 0.75 * Math.PI); g.stroke(); }
    else if (ex === "smile") { g.beginPath(); g.arc(128, MY - 30, 36, 0.2 * Math.PI, 0.8 * Math.PI); g.stroke(); }
    else if (ex === "grin" || ex === "evil") { g.fillStyle = "#5A1414"; g.beginPath(); g.moveTo(80, MY - 14); g.quadraticCurveTo(128, MY + 44, 176, MY - 14); g.closePath(); g.fill();
      g.fillStyle = "#FFF"; g.fillRect(88, MY - 14, 80, 10); }
    else if (ex === "shock") { g.fillStyle = "#5A1414"; g.beginPath(); g.ellipse(128, MY, 16, 22, 0, 0, 6.3); g.fill(); }
    else if (ex === "wide") { g.fillStyle = "#5A1414"; g.beginPath(); g.ellipse(128, MY + 2, 30, 34, 0, 0, 6.3); g.fill(); }
    else if (ex === "sad" || ex === "cry") { g.beginPath(); g.arc(128, MY + 18, 26, 1.2 * Math.PI, 1.8 * Math.PI); g.stroke(); }
    else if (ex === "scared") { g.beginPath(); g.moveTo(96, MY); for (let i = 0; i <= 8; i++) g.lineTo(96 + i * 8, MY + (i % 2 ? -7 : 7)); g.stroke(); }
    else if (ex === "angry") { g.beginPath(); g.arc(128, MY + 22, 28, 1.2 * Math.PI, 1.8 * Math.PI); g.stroke(); }
    else if (ex === "smirk") { g.beginPath(); g.moveTo(100, MY - 2); g.quadraticCurveTo(140, MY + 6, 166, MY - 18); g.stroke(); }
    else if (ex === "serious") { g.beginPath(); g.moveTo(104, MY - 2); g.lineTo(152, MY - 2); g.stroke(); }
    else if (ex === "sleep") { g.beginPath(); g.moveTo(110, MY - 4); g.lineTo(146, MY - 4); g.stroke(); }
    if (ex === "cry") { g.fillStyle = "rgba(80,170,255,0.9)"; g.fillRect(L - 8, EY + 20, 16, 90); g.fillRect(Rr - 8, EY + 20, 16, 90); }
    if (o.blush) { g.fillStyle = "rgba(255,110,110,0.35)"; g.beginPath(); g.ellipse(58, 160, 20, 12, 0, 0, 6.3); g.ellipse(198, 160, 20, 12, 0, 0, 6.3); g.fill(); }
    if (o.glasses) { g.strokeStyle = "#222"; g.lineWidth = 7; g.strokeRect(L - 32, EY - 30, 64, 58); g.strokeRect(Rr - 32, EY - 30, 64, 58); g.beginPath(); g.moveTo(L + 32, EY - 4); g.lineTo(Rr - 32, EY - 4); g.stroke(); }
    if (o.stache) { g.fillStyle = "#2A1A10"; g.beginPath(); g.ellipse(108, MY - 34, 26, 10, 0.2, 0, 6.3); g.ellipse(148, MY - 34, 26, 10, -0.2, 0, 6.3); g.fill(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; FACE[key] = t; return t;
  }

  const std = (o) => new THREE.MeshStandardMaterial(Object.assign({ roughness: 0.75, metalness: 0 }, o));
  const basic = (o) => new THREE.MeshBasicMaterial(o);
  const scene = new THREE.Scene();
  const add = (m, par, cast = true, recv = true) => { m.castShadow = cast; m.receiveShadow = recv; (par || scene).add(m); return m; };
  const box = (w, h, d, mat, x, y, z, par, cast = true) => { const m = add(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat), par, cast, true); m.position.set(x, y, z); return m; };

  // ---------- Schilder / Bildschirme (Canvas, nur neu zeichnen bei Moduswechsel)
  function screen(w, h, cw, ch, draw, lit = true) {
    const c = cv(cw, ch), g = c.getContext("2d"), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const mat = lit ? basic({ map: t, toneMapped: false }) : std({ map: t, roughness: 0.6 });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); let key = null;
    m.userData.set = (k, extra) => { if (k === key) return; key = k; g.clearRect(0, 0, cw, ch); draw(g, k, cw, ch, extra); t.needsUpdate = true; };
    return m;
  }
  const big = (g, txt, x, y, size, col, stroke) => { g.font = `${size}px Lilita, 'Inter', sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
    if (stroke) { g.lineWidth = size * 0.16; g.strokeStyle = stroke; g.lineJoin = "round"; g.strokeText(txt, x, y); } g.fillStyle = col; g.fillText(txt, x, y); };
  const glowText = (g, txt, x, y, size, col) => { g.save(); g.shadowColor = col; g.shadowBlur = size * 0.35; big(g, txt, x, y, size, col); g.restore(); big(g, txt, x, y, size, "#FFFFFF"); g.globalAlpha = 0.55; big(g, txt, x, y, size, col); g.globalAlpha = 1; };
  function drawMayor(g, cx, cy, s) {
    g.fillStyle = "#1E3A8A"; g.fillRect(cx - 1.1 * s, cy + 0.55 * s, 2.2 * s, 1.2 * s); g.fillStyle = "#C81E3A"; g.beginPath(); g.moveTo(cx - 0.9 * s, cy + 0.55 * s); g.lineTo(cx - 0.6 * s, cy + 0.55 * s); g.lineTo(cx + 0.9 * s, cy + 1.75 * s); g.lineTo(cx + 0.55 * s, cy + 1.75 * s); g.fill();
    g.fillStyle = "#F0C49A"; g.fillRect(cx - 0.55 * s, cy - 0.55 * s, 1.1 * s, 1.1 * s); g.fillStyle = "#D9DDE3"; g.fillRect(cx - 0.6 * s, cy - 0.65 * s, 1.2 * s, 0.25 * s); g.fillRect(cx - 0.6 * s, cy - 0.65 * s, 0.15 * s, 0.6 * s); g.fillRect(cx + 0.45 * s, cy - 0.65 * s, 0.15 * s, 0.6 * s);
    g.fillStyle = "#1B1410"; g.fillRect(cx - 0.3 * s, cy - 0.15 * s, 0.12 * s, 0.18 * s); g.fillRect(cx + 0.18 * s, cy - 0.15 * s, 0.12 * s, 0.18 * s);
    g.strokeStyle = "#1B1410"; g.lineWidth = s * 0.06; g.beginPath(); g.arc(cx, cy + 0.12 * s, 0.22 * s, 0.2 * Math.PI, 0.8 * Math.PI); g.stroke(); }
  let drawBillboard = function (g, k, w, h) {
    const bg = { mayor: "#0E1638", treasure: "#2A1640", x15: "#0F2A1C", odds: "#2A0C14", rule: "#14142A", sold: "#2A0C14", d14: "#10223A", off: "#0A0C12" }[k] || "#0A0C12";
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.fillStyle = "rgba(255,255,255,0.04)"; for (let y = 0; y < h; y += 6) g.fillRect(0, y, w, 2);
    if (k === "mayor") { drawMayor(g, w * 0.3, h * 0.42, h * 0.33); g.fillStyle = "#E11D48"; g.fillRect(w * 0.55, h * 0.18, w * 0.38, h * 0.14); big(g, "LIVE", w * 0.74, h * 0.25, h * 0.11, "#FFF");
      big(g, "BREAKING", w * 0.74, h * 0.5, h * 0.12, "#FFD23F"); big(g, "NEWS", w * 0.74, h * 0.66, h * 0.12, "#FFD23F"); }
    if (k === "treasure") { glowText(g, "TREASURE", w / 2, h * 0.36, h * 0.24, "#FFC531"); glowText(g, "HOUR", w / 2, h * 0.66, h * 0.24, "#FFC531"); }
    if (k === "x15") { glowText(g, "1.5x", w / 2, h * 0.4, h * 0.38, "#3DDC84"); big(g, "CHANCE · 1 HOUR", w / 2, h * 0.78, h * 0.1, "#FFF"); }
    if (k === "odds") { big(g, "YOUR CHANCE", w / 2, h * 0.2, h * 0.1, "#FFF"); glowText(g, "1 IN", w / 2, h * 0.42, h * 0.18, "#FF3B5C"); glowText(g, "137,500", w / 2, h * 0.7, h * 0.24, "#FF3B5C"); }
    if (k === "rule") { big(g, "PIRATE TOKEN", w / 2, h * 0.3, h * 0.12, "#FFD23F"); glowText(g, "RULE #1", w / 2, h * 0.62, h * 0.26, "#FFFFFF"); }
    if (k === "d14") { big(g, "SHOP", w / 2, h * 0.24, h * 0.13, "#FFF"); glowText(g, "FREE", w / 2, h * 0.5, h * 0.24, "#3DDC84"); big(g, "FOR 14 DAYS", w / 2, h * 0.78, h * 0.12, "#FFD23F"); }
    g.strokeStyle = "#FFC531"; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
  }
  function drawPhone(g, k, w, h) {
    g.fillStyle = k === "unlock" || k === "d14" ? "#0B2A1A" : "#11162A"; g.fillRect(0, 0, w, h);
    if (k === "ping") { g.fillStyle = "#FFC531"; g.beginPath(); g.arc(w / 2, h * 0.42, w * 0.26, 0, 6.3); g.fill(); big(g, "!", w / 2, h * 0.43, w * 0.36, "#11162A"); big(g, "NEW ITEM", w / 2, h * 0.72, w * 0.13, "#FFF"); }
    if (k === "unlock") { big(g, "SHOP", w / 2, h * 0.3, w * 0.2, "#FFF"); glowText(g, "UNLOCKED", w / 2, h * 0.46, w * 0.16, "#3DDC84");
      g.strokeStyle = "#3DDC84"; g.lineWidth = 14; g.beginPath(); g.moveTo(w * 0.36, h * 0.66); g.lineTo(w * 0.47, h * 0.75); g.lineTo(w * 0.66, h * 0.58); g.stroke(); }
    if (k === "d14") { big(g, "FREE FOR", w / 2, h * 0.3, w * 0.14, "#FFF"); glowText(g, "14", w / 2, h * 0.5, w * 0.42, "#FFC531"); big(g, "DAYS", w / 2, h * 0.7, w * 0.16, "#FFC531"); }
  }
  function drawClock(g, k, w, h) { g.fillStyle = "#101320"; g.fillRect(0, 0, w, h); glowText(g, k, w / 2, h / 2 + 4, h * 0.62, "#FF6B3D"); g.strokeStyle = "#C9A23A"; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8); }
  let drawShopSign = function (g, k, w, h) { g.fillStyle = "#1A1030"; g.fillRect(0, 0, w, h);
    if (k === "free") { glowText(g, "FREE", w / 2, h / 2, h * 0.6, "#3DDC84"); } else { glowText(g, "$$$", w / 2, h / 2, h * 0.6, "#FF3B9A"); } }
  function drawCount(g, k, w, h) { g.clearRect(0, 0, w, h); g.fillStyle = "rgba(20,0,4,0.75)"; g.fillRect(0, 0, w, h); glowText(g, k, w / 2, h / 2 + 4, h * 0.55, "#FF2A3D"); }
  function drawHead(g, cx, cy, s, skin, hair, shirt, grin) {
    g.fillStyle = shirt; g.fillRect(cx - 1.1 * s, cy + 0.55 * s, 2.2 * s, 1.2 * s);
    g.fillStyle = skin; g.fillRect(cx - 0.55 * s, cy - 0.55 * s, 1.1 * s, 1.1 * s); g.fillStyle = hair; g.fillRect(cx - 0.6 * s, cy - 0.68 * s, 1.2 * s, 0.3 * s);
    g.fillStyle = "#1B1410"; g.fillRect(cx - 0.3 * s, cy - 0.12 * s, 0.12 * s, 0.18 * s); g.fillRect(cx + 0.18 * s, cy - 0.12 * s, 0.12 * s, 0.18 * s);
    g.strokeStyle = "#1B1410"; g.lineWidth = s * 0.06; g.beginPath(); g.arc(cx, cy + 0.14 * s, 0.22 * s, 0.2 * Math.PI, 0.8 * Math.PI); g.stroke(); }
  const drawBillboard0 = drawBillboard;
  drawBillboard = function (g, k, w, h) {
    if (k === "games") { g.fillStyle = "#1A0F3A"; g.fillRect(0, 0, w, h); drawMayor(g, w * 0.2, h * 0.42, h * 0.24); glowText(g, "GIANT", w * 0.64, h * 0.24, h * 0.17, "#FFC531"); glowText(g, "GAMES", w * 0.64, h * 0.44, h * 0.17, "#FFC531");
      big(g, "WINNER GETS", w * 0.64, h * 0.62, h * 0.08, "#FFFFFF"); glowText(g, "$10,000,000", w * 0.62, h * 0.8, h * 0.14, "#5CF08C"); g.strokeStyle = "#FFC531"; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10); return; }
    if (!["h24", "honest", "stay", "mayorTV"].includes(k)) return drawBillboard0(g, k, w, h);
    g.fillStyle = { h24: "#2A0C14", honest: "#10223A", stay: "#2A0C14", mayorTV: "#0E1638" }[k]; g.fillRect(0, 0, w, h);
    g.fillStyle = "rgba(255,255,255,0.04)"; for (let y = 0; y < h; y += 6) g.fillRect(0, y, w, 2);
    if (k === "h24") { g.save(); g.shadowColor = "#FF2A2A"; g.shadowBlur = 60; g.fillStyle = "#FF3B3B"; g.beginPath(); g.arc(w / 2, h * 0.3, h * 0.13, 0, 6.3); g.fill(); g.restore();
      glowText(g, "1 LIE =", w / 2, h * 0.6, h * 0.14, "#FFFFFF"); glowText(g, "24 HOURS", w / 2, h * 0.82, h * 0.2, "#FF3B5C"); }
    if (k === "honest") { drawHead(g, w * 0.27, h * 0.45, h * 0.3, "#F1C27D", "#3A2214", "#3A86FF"); g.fillStyle = "#F2B632"; g.beginPath(); g.arc(w * 0.27, h * 0.85, h * 0.07, 0, 6.3); g.fill();
      big(g, "MOST HONEST", w * 0.68, h * 0.36, h * 0.12, "#FFD23F"); big(g, "KID IN TOWN", w * 0.68, h * 0.54, h * 0.12, "#FFD23F"); glowText(g, "NOAH", w * 0.68, h * 0.76, h * 0.15, "#5CF08C"); }
    if (k === "stay" || k === "mayorTV") { drawMayor(g, w * 0.27, h * 0.42, h * 0.3); g.fillStyle = "#E11D48"; g.fillRect(w * 0.55, h * 0.14, w * 0.38, h * 0.13); big(g, "LIVE", w * 0.74, h * 0.205, h * 0.1, "#FFF");
      if (k === "stay") { glowText(g, "STAY", w * 0.74, h * 0.48, h * 0.2, "#FF3B5C"); glowText(g, "INSIDE", w * 0.74, h * 0.72, h * 0.2, "#FF3B5C"); }
      else { big(g, "MAYOR", w * 0.74, h * 0.5, h * 0.12, "#FFD23F"); big(g, "ADDRESS", w * 0.74, h * 0.68, h * 0.12, "#FFD23F"); } }
    g.strokeStyle = "#FFC531"; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
  };
  const drawShop0 = drawShopSign;
  drawShopSign = function (g, k, w, h) { if (k !== "nolight") return drawShop0(g, k, w, h); g.fillStyle = "#1A1030"; g.fillRect(0, 0, w, h);
    g.save(); g.shadowColor = "#FF2A2A"; g.shadowBlur = 30; g.strokeStyle = "#FF3B3B"; g.lineWidth = 10; g.beginPath(); g.arc(h * 0.6, h / 2, h * 0.32, 0, 6.3); g.stroke();
    g.beginPath(); g.moveTo(h * 0.37, h * 0.27); g.lineTo(h * 0.83, h * 0.73); g.stroke(); g.restore(); glowText(g, "NO RED LIGHTS", w * 0.58, h / 2 + 3, h * 0.36, "#FF3B5C"); };
  function drawRobot(g, cx, cy, s) { g.fillStyle = "#AEB6C2"; g.fillRect(cx - s * 0.5, cy - s * 0.2, s, s * 0.9); g.fillRect(cx - s * 0.4, cy - s * 1.0, s * 0.8, s * 0.72);
    g.fillStyle = "#5CE1FF"; g.fillRect(cx - s * 0.26, cy - s * 0.78, s * 0.16, s * 0.16); g.fillRect(cx + s * 0.1, cy - s * 0.78, s * 0.16, s * 0.16); g.fillStyle = "#1B1410"; g.fillRect(cx - s * 0.2, cy - s * 0.48, s * 0.4, s * 0.07);
    g.fillStyle = "#AEB6C2"; g.fillRect(cx - s * 0.03, cy - s * 1.25, s * 0.06, s * 0.26); g.fillStyle = "#5CE1FF"; g.beginPath(); g.arc(cx, cy - s * 1.28, s * 0.08, 0, 6.3); g.fill(); }
  const drawBillboard21 = drawBillboard;
  drawBillboard = function (g, k, w, h) {
    if (!["free", "banned", "robotTV", "robotday", "static", "game", "game2", "game3"].includes(k)) return drawBillboard21(g, k, w, h);
    if (k === "static") { const r = mulberry(5); g.fillStyle = "#222"; g.fillRect(0, 0, w, h); for (let i = 0; i < 2600; i++) { const v = Math.floor(r() * 255); g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(r() * w, r() * h, 6, 3); } return; }
    if (k.startsWith("game")) { const n = +(k[4] || 1); g.fillStyle = ["#2B1A6E", "#0E4D3A", "#6E1A3A"][n - 1]; g.fillRect(0, 0, w, h); const r = mulberry(9 + n);
      for (let i = 0; i < 6; i++) { g.fillStyle = ["#FFBE0B", "#06D6A0", "#FF4D8D", "#3A86FF"][i % 4]; g.fillRect(r() * w * 0.8, h * 0.45 + r() * h * 0.45, w * 0.18, h * 0.05); }
      g.fillStyle = "#FFFFFF"; g.fillRect(w * 0.45, h * 0.52, w * 0.07, h * 0.14); g.fillStyle = "#E63946"; g.fillRect(w * 0.45, h * 0.47, w * 0.07, h * 0.06);
      big(g, "SCORE 99999", w / 2, h * 0.13, h * 0.11, "#FFFFFF"); g.strokeStyle = "#5CE1FF"; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6); return; }
    g.fillStyle = { free: "#10223A", banned: "#2A0C14", robotTV: "#0E1638", robotday: "#0E1638" }[k]; g.fillRect(0, 0, w, h);
    g.fillStyle = "rgba(255,255,255,0.04)"; for (let y = 0; y < h; y += 6) g.fillRect(0, y, w, 2);
    if (k === "free") { drawMayor(g, w * 0.22, h * 0.42, h * 0.27); drawRobot(g, w * 0.42, h * 0.86, h * 0.24); glowText(g, "FREE", w * 0.7, h * 0.24, h * 0.2, "#FFD23F");
      big(g, "ROBOT TWIN", w * 0.7, h * 0.47, h * 0.13, "#5CE1FF"); big(g, "FOR EVERY KID", w * 0.7, h * 0.64, h * 0.09, "#FFFFFF"); big(g, "HAPPIEST TOWN ON EARTH", w * 0.7, h * 0.82, h * 0.06, "#FFD23F"); }
    if (k === "banned") { drawRobot(g, w * 0.26, h * 0.7, h * 0.36); g.strokeStyle = "#FF2A3A"; g.lineWidth = h * 0.05; g.beginPath(); g.arc(w * 0.26, h * 0.48, h * 0.34, 0, 6.3); g.stroke();
      g.beginPath(); g.moveTo(w * 0.26 - h * 0.24, h * 0.24); g.lineTo(w * 0.26 + h * 0.24, h * 0.72); g.stroke(); glowText(g, "NO ROBOTS", w * 0.68, h * 0.4, h * 0.17, "#FF4D5E"); big(g, "BY ORDER OF THE TOWN", w * 0.68, h * 0.64, h * 0.07, "#FFFFFF"); }
    if (k === "robotTV" || k === "robotday") { drawMayor(g, w * 0.25, h * 0.45, h * 0.3); g.fillStyle = "#E11D48"; g.fillRect(w * 0.55, h * 0.12, w * 0.38, h * 0.13); big(g, "LIVE", w * 0.74, h * 0.185, h * 0.1, "#FFF");
      if (k === "robotTV") { big(g, "MESSAGE TO", w * 0.74, h * 0.47, h * 0.1, "#FFFFFF"); glowText(g, "ALL ROBOTS", w * 0.74, h * 0.66, h * 0.13, "#5CE1FF"); }
      else { big(g, "TOMORROW:", w * 0.74, h * 0.44, h * 0.1, "#FFFFFF"); glowText(g, "ROBOT DAY", w * 0.74, h * 0.66, h * 0.16, "#5CE1FF"); } }
    g.strokeStyle = k === "banned" ? "#FF4D5E" : "#5CE1FF"; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
  };
  const drawShop21 = drawShopSign;
  drawShopSign = function (g, k, w, h) { if (k === "mirrors") { g.fillStyle = "#1A1A22"; g.fillRect(0, 0, w, h); glowText(g, "MIRRORS", w / 2, h / 2 + 3, h * 0.55, "#CFE0FF"); return; } if (k !== "dentist" && k !== "ice") return drawShop21(g, k, w, h);
    g.fillStyle = k === "ice" ? "#FFE3EE" : "#EAF6FF"; g.fillRect(0, 0, w, h); glowText(g, k === "ice" ? "ICE CREAM" : "DENTIST", w * 0.58, h / 2 + 3, h * 0.5, k === "ice" ? "#FF4D8D" : "#2B7BE4");
    g.fillStyle = k === "ice" ? "#D9A05B" : "#FFFFFF"; g.beginPath(); if (k === "ice") { g.moveTo(h * 0.35, h * 0.45); g.lineTo(h * 0.65, h * 0.45); g.lineTo(h * 0.5, h * 0.92); g.fill(); g.fillStyle = "#FF8FB8"; g.beginPath(); g.arc(h * 0.5, h * 0.36, h * 0.18, 0, 6.3); g.fill(); }
    else { g.strokeStyle = "#2B7BE4"; g.lineWidth = 6; g.moveTo(h * 0.28, h * 0.25); g.quadraticCurveTo(h * 0.5, h * 0.12, h * 0.72, h * 0.25); g.lineTo(h * 0.64, h * 0.85); g.lineTo(h * 0.5, h * 0.55); g.lineTo(h * 0.36, h * 0.85); g.closePath(); g.fill(); g.stroke(); } };
  function drawMsg(g, k, w, h) {
    g.fillStyle = "#0F1320"; g.fillRect(0, 0, w, h); big(g, "UNKNOWN", w / 2, h * 0.08, w * 0.11, "#FF5A6A"); big(g, "NUMBER", w / 2, h * 0.15, w * 0.11, "#FF5A6A");
    const n = +k; if (n === 0) { g.fillStyle = "#3A86FF"; g.beginPath(); g.arc(w / 2, h * 0.5, w * 0.18, 0, 6.3); g.fill(); big(g, "1", w / 2, h * 0.505, w * 0.2, "#FFF"); big(g, "NEW MESSAGE", w / 2, h * 0.7, w * 0.09, "#FFF"); return; }
    const msgs = [["Your light", "is off."], ["Don't let", "them see you."]];
    for (let i = 0; i < Math.min(n - 1, 2); i++) { const y = h * (0.26 + i * 0.22); g.fillStyle = "#2A2F45"; g.beginPath(); g.roundRect(w * 0.08, y, w * 0.84, h * 0.17, 18); g.fill();
      big(g, msgs[i][0], w / 2, y + h * 0.055, w * 0.1, i ? "#FF5A6A" : "#FFFFFF"); big(g, msgs[i][1], w / 2, y + h * 0.115, w * 0.1, i ? "#FF5A6A" : "#FFFFFF"); } }

  // ---------- Bauteile
  const woodM = std({ map: woodT }), goldM = std({ color: 0xF2B632, metalness: 0.8, roughness: 0.3, emissive: 0x2A1A00 });
  const darkWin = std({ color: 0x223044, roughness: 0.2, metalness: 0.2 });
  const litWin = std({ color: 0xFFD98A, emissive: 0xFFC060, emissiveIntensity: 0, roughness: 0.4 });
  const nightWins = [];
  function chest(par, x, y, z, ry = 0, s = 1) {
    const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; g.scale.setScalar(s); (par || scene).add(g);
    const bm = woodM.clone(); const lm = goldM.clone();
    box(1.2, 0.62, 0.8, bm, 0, 0.31, 0, g); for (const xx of [-0.45, 0.45]) box(0.12, 0.64, 0.82, lm, xx, 0.31, 0, g, false);
    const glow = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.7), basic({ color: 0xFFD45A, toneMapped: false })); glow.rotation.x = -Math.PI / 2; glow.position.set(0, 0.6, 0); glow.visible = false; g.add(glow);
    const lid = new THREE.Group(); lid.position.set(0, 0.62, -0.4); g.add(lid);
    box(1.2, 0.26, 0.8, bm, 0, 0.13, 0.4, lid); for (const xx of [-0.45, 0.45]) box(0.12, 0.28, 0.82, lm, xx, 0.13, 0.4, lid, false);
    box(0.2, 0.22, 0.06, lm, 0, 0.0, 0.82, lid, false);
    g.userData = { lid, glow, bm, lm }; return g;
  }
  function setChest(c, open, glow, warm) {
    c.userData.lid.rotation.x = -open * 1.95;
    c.userData.glow.visible = open > 0.15 && glow > 0;
    c.userData.lm.emissive.setHex(glow > 0 ? 0xFFB020 : 0x2A1A00); c.userData.lm.emissiveIntensity = glow > 0 ? 0.6 * glow : 1;
    c.userData.bm.emissive.setHex(warm > 0 ? 0xFF4A10 : 0x000000); c.userData.bm.emissiveIntensity = warm;
  }
  function tokenMesh(s = 1) {
    const c = cv(256, 256), g = c.getContext("2d");
    const gr = g.createRadialGradient(128, 128, 20, 128, 128, 128); gr.addColorStop(0, "#2A2A30"); gr.addColorStop(1, "#08080A"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
    g.strokeStyle = "#F2B632"; g.lineWidth = 14; g.beginPath(); g.arc(128, 128, 112, 0, 6.3); g.stroke(); g.lineWidth = 4; g.beginPath(); g.arc(128, 128, 96, 0, 6.3); g.stroke();
    g.fillStyle = "#F2B632"; g.beginPath(); g.ellipse(128, 112, 44, 40, 0, 0, 6.3); g.fill(); g.fillRect(104, 130, 48, 30);
    g.fillStyle = "#0A0A0C"; g.beginPath(); g.ellipse(110, 112, 12, 14, 0, 0, 6.3); g.ellipse(146, 112, 12, 14, 0, 0, 6.3); g.fill();
    g.beginPath(); g.moveTo(128, 124); g.lineTo(121, 136); g.lineTo(135, 136); g.fill(); for (let i = 0; i < 3; i++) g.fillRect(110 + i * 14, 146, 4, 14);
    g.strokeStyle = "#F2B632"; g.lineWidth = 12; g.lineCap = "round"; g.beginPath(); g.moveTo(70, 168); g.lineTo(186, 206); g.moveTo(186, 168); g.lineTo(70, 206); g.stroke();
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const face = std({ map: t, metalness: 0.5, roughness: 0.35, emissive: 0xFFFFFF, emissiveMap: t, emissiveIntensity: 0.25 });
    const rim = std({ color: 0xF2B632, metalness: 0.9, roughness: 0.25, emissive: 0x3A2400 });
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.32 * s, 0.32 * s, 0.07 * s, 40), [rim, face, face]);
    m.rotation.x = Math.PI / 2; const g2 = new THREE.Group(); g2.add(m); m.castShadow = true; g2.userData = { face, rim }; return g2;
  }

  // ---------- Klötzchen-Figuren
  const GLOW = (() => { const c = cv(128, 128), g = c.getContext("2d"); const gr = g.createRadialGradient(64, 64, 4, 64, 64, 64);
    gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.25, "rgba(255,120,120,0.7)"); gr.addColorStop(1, "rgba(255,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
    const t = new THREE.CanvasTexture(c); return t; })();
  const GLOWB = (() => { const c = cv(128, 128), g = c.getContext("2d"); const gr = g.createRadialGradient(64, 64, 2, 64, 64, 64);
    gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.22, "rgba(140,230,255,0.9)"); gr.addColorStop(1, "rgba(0,120,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
  function lampSet(ch, on, at, u) { ch.lamp.visible = on && (at === undefined || u >= at); if (ch.lamp.visible) { const q = at === undefined ? 1 : outBack((u - at) / 0.25);
      ch.lamp.scale.setScalar(Math.max(0.01, q) * (1 + 0.06 * Math.sin(u * 8))); } }
  const SHIRT_IMG = new Image(); const shirtImgReady = new Promise((res) => { SHIRT_IMG.onload = res; SHIRT_IMG.onerror = res; }); SHIRT_IMG.src = "assets/brand/townie-shirt.png";
  function makeChar(o) {
    const root = new THREE.Group(); scene.add(root);
    const sk = std({ color: o.skin || 0xF1C27D }), sh = std({ color: o.shirt }), pa = std({ color: o.pants || 0x2E3A59 }), shoe = std({ color: o.shoe || 0x222222 });
    if (o.dark) { [sk, sh, pa, shoe].forEach((m) => { m.color.setHex(0x0B0B0F); m.roughness = 1; }); }
    // Torso mit Shirt-Design vorn
    const c = cv(128, 128), g = c.getContext("2d"); g.fillStyle = "#" + new THREE.Color(o.dark ? 0x0B0B0F : o.shirt).getHexString(); g.fillRect(0, 0, 128, 128);
    if (o.design === "hoodie") { g.fillStyle = "rgba(255,255,255,0.85)"; g.fillRect(0, 70, 128, 10); g.fillStyle = "rgba(0,0,0,0.18)"; g.fillRect(40, 84, 48, 34); g.strokeStyle = "#FFF"; g.lineWidth = 4; g.beginPath(); g.moveTo(52, 0); g.lineTo(52, 30); g.moveTo(76, 0); g.lineTo(76, 30); g.stroke(); }
    if (o.design === "suit") { g.fillStyle = "#F4F4F4"; g.beginPath(); g.moveTo(44, 0); g.lineTo(84, 0); g.lineTo(64, 60); g.fill(); g.fillStyle = "#C81E3A"; g.fillRect(59, 8, 10, 46); g.strokeStyle = "#F2B632"; g.lineWidth = 6; g.beginPath(); g.arc(64, 30, 34, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); g.fillStyle = "#F2B632"; g.beginPath(); g.arc(64, 66, 8, 0, 6.3); g.fill(); }
    if (o.design === "star") { g.fillStyle = "#FFF"; g.font = "bold 64px sans-serif"; g.textAlign = "center"; g.fillText("★", 64, 86); }
    if (o.design === "stripe") { g.fillStyle = "rgba(255,255,255,0.7)"; for (let y = 20; y < 128; y += 30) g.fillRect(0, y, 128, 10); }
    if (o.design === "track") { g.fillStyle = "#FFFFFF"; g.fillRect(0, 0, 10, 128); g.fillRect(118, 0, 10, 128); g.fillRect(36, 20, 56, 32); g.fillStyle = "#1B1410"; g.font = "bold 28px sans-serif"; g.textAlign = "center"; g.fillText(o.num || "", 64, 46);
      g.strokeStyle = "rgba(255,255,255,0.55)"; g.lineWidth = 3; g.beginPath(); g.moveTo(64, 56); g.lineTo(64, 128); g.stroke(); }
    if (o.design === "zip") { g.strokeStyle = "rgba(0,0,0,0.35)"; g.lineWidth = 4; g.beginPath(); g.moveTo(64, 0); g.lineTo(64, 128); g.stroke(); g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(0, 100, 128, 8); }
    if (o.design === "suitG") { g.fillStyle = "#F4F4F4"; g.beginPath(); g.moveTo(44, 0); g.lineTo(84, 0); g.lineTo(64, 64); g.fill(); g.fillStyle = "#15121C"; g.fillRect(59, 6, 10, 52); }
    if (o.design === "coat") { g.fillStyle = "rgba(255,255,255,0.12)"; g.beginPath(); g.moveTo(40, 0); g.lineTo(64, 70); g.lineTo(88, 0); g.fill(); g.strokeStyle = "rgba(255,255,255,0.25)"; g.lineWidth = 3; g.beginPath(); g.moveTo(64, 70); g.lineTo(64, 128); g.stroke(); }
    if (o.design === "tung") { g.fillStyle = "rgba(0,0,0,0.18)"; g.fillRect(36, 92, 56, 30); g.strokeStyle = "#FFF"; g.lineWidth = 3; g.beginPath(); g.moveTo(52, 0); g.lineTo(52, 22); g.moveTo(76, 0); g.lineTo(76, 22); g.stroke();
      g.fillStyle = "#8A5226"; g.beginPath(); g.roundRect(46, 24, 36, 62, 12); g.fill(); g.strokeStyle = "#5A3216"; g.lineWidth = 2; g.stroke(); g.fillStyle = "#6E3E1A"; g.fillRect(50, 30, 28, 4);
      for (const ex of [57, 71]) { g.fillStyle = "#FFF"; g.beginPath(); g.ellipse(ex, 44, 6, 7, 0, 0, 6.3); g.fill(); g.fillStyle = "#1B1410"; g.beginPath(); g.arc(ex, 45, 3, 0, 6.3); g.fill(); }
      g.fillStyle = "#5A3216"; g.fillRect(62, 48, 4, 10); g.strokeStyle = "#1B1410"; g.lineWidth = 2.5; g.beginPath(); g.arc(64, 62, 9, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke();
      g.strokeStyle = "#C98B3C"; g.lineWidth = 4; g.beginPath(); g.moveTo(84, 40); g.lineTo(100, 74); g.stroke(); g.fillStyle = "#FFD23F"; g.font = "bold 13px sans-serif"; g.textAlign = "center"; g.fillText("TUNG TUNG", 64, 100); g.fillText("SAHUR", 64, 114); }
    let ct = new THREE.CanvasTexture(c);
    if (o.design === "tungimg") { const c2 = cv(512, 512), g2 = c2.getContext("2d"); ct = new THREE.CanvasTexture(c2);
      const paint = () => { g2.fillStyle = "#" + new THREE.Color(o.shirt).getHexString(); g2.fillRect(0, 0, 512, 512); g2.strokeStyle = "#FFF"; g2.lineWidth = 12; g2.beginPath(); g2.moveTo(200, 0); g2.lineTo(200, 70); g2.moveTo(312, 0); g2.lineTo(312, 70); g2.stroke();
        if (SHIRT_IMG.naturalWidth) { const hh = 400, ww = hh * SHIRT_IMG.naturalWidth / SHIRT_IMG.naturalHeight; g2.drawImage(SHIRT_IMG, 256 - ww / 2, 64, ww, hh); } ct.needsUpdate = true; };
      paint(); shirtImgReady.then(paint); }
    ct.colorSpace = THREE.SRGBColorSpace; const front = std({ map: ct });
    const torso = add(new THREE.Mesh(new THREE.BoxGeometry(1, 1, 0.5), [sh, sh, sh, sh, front, sh]), root); torso.position.y = 1.5;
    const limb = (x, y, mats) => { const p = new THREE.Group(); p.position.set(x, y, 0); root.add(p); return p; };
    const armL = limb(0.75, 1.97), armR = limb(-0.75, 1.97), legL = limb(0.25, 1.0), legR = limb(-0.25, 1.0);
    for (const a of [armL, armR]) { box(0.48, 0.62, 0.48, sh, 0, -0.28, 0, a); box(0.46, 0.4, 0.46, sk, 0, -0.78, 0, a); }
    for (const l of [legL, legR]) { box(0.49, 0.86, 0.5, pa, 0, -0.43, 0, l); box(0.5, 0.16, 0.54, shoe, 0, -0.92, 0.02, l); }
    const head = new THREE.Group(); head.position.y = 2.0; root.add(head);
    box(0.62, 0.62, 0.62, sk, 0, 0.31, 0, head);
    const faceM = basic({ map: faceTex("neutral", o), transparent: true }); if (o.dark) faceM.visible = false;
    const face = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.6), faceM); face.position.set(0, 0.31, 0.312); head.add(face);
    const hm = std({ color: o.hairCol || 0x4A2E1A, roughness: 0.9 });
    const hs = o.hair || "short";
    if (hs === "short" || hs === "messy" || hs === "long" || hs === "pony") { box(0.68, 0.18, 0.68, hm, 0, 0.66, -0.01, head); box(0.68, 0.36, 0.14, hm, 0, 0.5, -0.29, head); box(0.12, 0.3, 0.6, hm, 0.31, 0.52, -0.02, head); box(0.12, 0.3, 0.6, hm, -0.31, 0.52, -0.02, head); }
    if (hs === "messy") for (let i = 0; i < 6; i++) { const b = box(0.2, 0.16, 0.2, hm, -0.25 + i * 0.1, 0.76, -0.2 + (i % 3) * 0.17, head); b.rotation.set(rr(-0.5, 0.5), rr(0, 1), rr(-0.5, 0.5)); }
    if (hs === "messy") box(0.5, 0.1, 0.12, hm, -0.06, 0.6, 0.3, head);
    if (hs === "long") { box(0.7, 0.8, 0.16, hm, 0, 0.22, -0.3, head); box(0.14, 0.75, 0.3, hm, 0.32, 0.25, 0.08, head); box(0.14, 0.75, 0.3, hm, -0.32, 0.25, 0.08, head); }
    if (hs === "pony") { box(0.2, 0.55, 0.2, hm, 0, 0.35, -0.42, head); box(0.24, 0.24, 0.24, std({ color: 0xFF5FA2 }), 0, 0.66, -0.36, head); }
    if (hs === "bald") box(0.66, 0.2, 0.66, hm, 0, 0.32, -0.02, head);
    if (hs === "hood") { box(0.7, 0.72, 0.62, hm, 0, 0.34, -0.06, head); }
    if (hs === "tophat") { const hat = std({ color: 0x15121C, roughness: 0.6 }); const c1 = add(new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.05, 24), hat), head); c1.position.y = 0.64;
      const c2 = add(new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.55, 24), hat), head); c2.position.y = 0.92; const band = add(new THREE.Mesh(new THREE.CylinderGeometry(0.325, 0.325, 0.1, 24), std({ color: 0x7C3AED })), head); band.position.y = 0.72; }
    if (hs === "rainbowcap") { const RB = [0xE63946, 0xFB8500, 0xFFD23F, 0x2BB673, 0x3A86FF, 0x8338EC]; RB.forEach((col, k) => box(0.68 / 6 + 0.002, 0.22, 0.68, std({ color: col, roughness: 0.6 }), -0.34 + 0.68 / 12 + k * 0.68 / 6, 0.71, 0, head));
      box(0.6, 0.05, 0.32, std({ color: 0xFFFFFF }), 0, 0.62, 0.44, head); const bt = add(new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), std({ color: 0xFFFFFF })), head); bt.position.y = 0.83; box(0.68, 0.16, 0.14, hm, 0, 0.52, -0.29, head); }
    if (hs === "cap") { const cm = std({ color: o.capCol || 0xD62828 }); box(0.68, 0.2, 0.68, cm, 0, 0.7, 0, head); box(0.6, 0.05, 0.3, cm, 0, 0.62, 0.42, head); }
    if (hs === "bowl") { box(0.76, 0.3, 0.76, hm, 0, 0.66, 0, head); box(0.76, 0.16, 0.12, hm, 0, 0.5, 0.33, head); box(0.12, 0.3, 0.7, hm, 0.35, 0.48, 0, head); box(0.12, 0.3, 0.7, hm, -0.35, 0.48, 0, head);
      for (let i = 0; i < 5; i++) { const b = box(0.12, 0.34, 0.12, hm, -0.24 + i * 0.12, 0.92, -0.05 + (i % 2) * 0.1, head); b.rotation.z = (i - 2) * 0.3; } }
    if (hs === "bun") { box(0.68, 0.16, 0.68, hm, 0, 0.66, -0.01, head); box(0.68, 0.36, 0.14, hm, 0, 0.5, -0.29, head); box(0.12, 0.3, 0.6, hm, 0.31, 0.52, -0.02, head); box(0.12, 0.3, 0.6, hm, -0.31, 0.52, -0.02, head); box(0.3, 0.3, 0.3, hm, 0, 0.82, -0.2, head); }
    if (hs === "chef") { const cm = std({ color: 0xFFFFFF }); box(0.68, 0.16, 0.68, cm, 0, 0.68, 0, head); const c2 = add(new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.32, 0.5, 20), cm), head); c2.position.y = 1.0; }
    if (o.dark) { root.scale.setScalar(1.18); }
    // rotes Licht über dem Kopf
    const lamp = new THREE.Group(); lamp.position.y = hs === "chef" || hs === "tophat" ? 1.62 : 1.18; head.add(lamp);
    const core = new THREE.Mesh(new THREE.SphereGeometry(0.12, 16, 12), basic({ color: 0xFF2A2A, toneMapped: false })); lamp.add(core);
    const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFF3030, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); halo.scale.set(1.1, 1.1, 1); lamp.add(halo);
    lamp.visible = false;
    const ant = new THREE.Group(); ant.position.y = 0.62; head.add(ant); ant.visible = false;
    box(0.06, 0.42, 0.06, std({ color: 0xA8B0BA, metalness: 0.8, roughness: 0.3 }), 0, 0.21, 0, ant, false);
    const antB = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 10), basic({ color: 0x5CE1FF, toneMapped: false })); antB.position.y = 0.46; ant.add(antB);
    const eyeG = [-1, 1].map((sx) => { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOWB, color: 0x9FF0FF, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false }));
      sp.scale.set(0.17, 0.17, 1); sp.position.set(sx * 0.084, 0.35, 0.34); head.add(sp); sp.visible = false; return sp; });
    const neck = box(0.5, 0.06, 0.5, std({ color: 0x8A929C, metalness: 0.8, roughness: 0.3 }), 0, 1.99, 0, root, false); neck.visible = false;
    const spring = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 1, 8), std({ color: 0xB8C0C8, metalness: 0.9, roughness: 0.25 })); root.add(spring); spring.visible = false;
    const hat = new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.55, 14), std({ color: [0xFF4D8D, 0x3A86FF, 0xFFBE0B, 0x06D6A0][Math.floor(R() * 4)] })); hat.position.y = 0.95; head.add(hat); hat.visible = false;
    const blind = box(0.66, 0.15, 0.66, std({ color: 0x15121C }), 0, 0.37, 0, head, false); blind.visible = false;
    const castArm = box(0.5, 0.5, 0.5, std({ color: 0xF4F4F4 }), 0, -0.72, 0, armR, false); castArm.visible = false;
    const ch = { root, armL, armR, legL, legR, head, faceM, o, ex: null, lamp, ant, eyeG, neck, spring, hat, blind, castArm };
    ch.light = (lv, col) => { lamp.visible = lv > 0; if (!(lv > 0)) return; const sc = Math.min(lv, 12); core.material.color.set(col || 0xFFE7A8); halo.material.color.set(col || 0xFFE7A8); halo.material.map = GLOWW; if (halo.material.blending !== THREE.NormalBlending) { halo.material.blending = THREE.NormalBlending; halo.material.needsUpdate = true; } halo.material.opacity = 0.75;
      core.scale.setScalar(0.45 + Math.min(sc, 5) * 0.2); const hs2 = 0.6 + Math.min(sc, 3.5) * 0.85; halo.scale.set(hs2, hs2, 1); lamp.scale.setScalar(1); lamp.position.y = 1.18 + sc * 0.06; };
    ch.robot = (on, glow) => { ant.visible = on; neck.visible = on; eyeG.forEach((e) => (e.visible = !!glow)); };
    ch.setEx = (ex) => { if (ex !== ch.ex) { ch.ex = ex; faceM.map = faceTex(ex, o); faceM.needsUpdate = true; } };
    return ch;
  }
  function pose(ch, p, u) {
    const { armL, armR, legL, legR, head, root } = ch;
    for (const q of [armL, armR, legL, legR, head]) q.rotation.set(0, 0, 0);
    root.rotation.x = 0; root.rotation.z = 0; let bob = 0;
    const sw = Math.sin(u * 2.2) * 0.04;
    armL.rotation.z = 0.06 + sw; armR.rotation.z = -0.06 - sw; head.rotation.y = Math.sin(u * 0.9) * 0.06;
    if (p === "walk" || p === "run") { const sp = p === "run" ? 13 : 8, am = p === "run" ? 0.9 : 0.55, s = Math.sin(u * sp);
      legL.rotation.x = s * am; legR.rotation.x = -s * am; armL.rotation.x = -s * am; armR.rotation.x = s * am; bob = Math.abs(Math.cos(u * sp)) * 0.06; }
    if (p === "cheer") { const s = Math.sin(u * 13); legL.rotation.x = s * 0.8; legR.rotation.x = -s * 0.8; armL.rotation.z = 2.7 + s * 0.2; armR.rotation.z = -2.7 + s * 0.2; bob = Math.abs(Math.cos(u * 13)) * 0.08; }
    if (p === "wave") { armR.rotation.z = -2.5 + Math.sin(u * 9) * 0.35; }
    if (p === "up") { armL.rotation.z = 2.6 + Math.sin(u * 10) * 0.12; armR.rotation.z = -2.6 - Math.sin(u * 10) * 0.12; bob = Math.abs(Math.sin(u * 10)) * 0.12; }
    if (p === "point") { armR.rotation.x = -1.5; armL.rotation.x = -0.4 + Math.sin(u * 14) * 0.15; root.rotation.z = Math.sin(u * 14) * 0.03; }
    if (p === "hold") { armL.rotation.x = -1.35; armR.rotation.x = -1.35; armL.rotation.z = -0.25; armR.rotation.z = 0.25; }
    if (p === "shake") { armL.rotation.x = -1.35 + Math.sin(u * 47) * 0.05; armR.rotation.x = -1.35 + Math.sin(u * 53) * 0.05; armL.rotation.z = -0.25; armR.rotation.z = 0.25; head.rotation.z = Math.sin(u * 31) * 0.03; }
    if (p === "phone") { armR.rotation.x = -1.25; armR.rotation.z = 0.35; armL.rotation.x = -0.5; head.rotation.x = 0.35; }
    if (p === "money") { armR.rotation.x = -1.3; armR.rotation.z = 0.1; }
    if (p === "holdUp") { armR.rotation.x = -2.9 - Math.sin(u * 3) * 0.05; armR.rotation.z = 0.1; armL.rotation.z = 0.5; head.rotation.x = -0.25; }
    if (p === "reach") { armR.rotation.x = -1.0; armL.rotation.x = -1.0; armR.rotation.z = 0.15; armL.rotation.z = -0.15; head.rotation.x = 0.35; }
    if (p === "sad") { head.rotation.x = 0.32; armL.rotation.z = 0.02; armR.rotation.z = -0.02; root.rotation.x = 0.05; }
    if (p === "hands") { armL.rotation.x = -2.6; armR.rotation.x = -2.6; armL.rotation.z = -0.55; armR.rotation.z = 0.55; }
    if (p === "kick") { const k = Math.sin(clamp(u * 3.2, 0, Math.PI)); legR.rotation.x = -1.4 * k; armL.rotation.z = 0.9; armR.rotation.z = -0.9; root.rotation.x = 0.12 * k; }
    if (p === "lean") { root.rotation.x = 0.16; armR.rotation.x = -0.3; head.rotation.x = 0.1; }
    if (p === "knock") { armR.rotation.x = -1.7 + Math.max(0, Math.sin(u * 18)) * 0.35; }
    if (p === "sit") { legL.rotation.x = -1.5; legR.rotation.x = -1.5; bob = -0.5; armL.rotation.x = -0.9; armR.rotation.x = -0.9; }
    if (p === "no") { head.rotation.y = Math.sin(u * 9) * 0.4; head.rotation.x = 0.15; }
    if (p === "lookUp") { head.rotation.x = -0.55; }
    if (p === "sad2") { head.rotation.x = 0.3; armL.rotation.x = -0.2; armR.rotation.x = -0.2; }
    if (p === "bow") { root.rotation.x = 0.5; head.rotation.x = 0.2; armL.rotation.x = 0.25; armR.rotation.x = 0.25; }
    if (p === "sitHold") { legL.rotation.x = -1.5; legR.rotation.x = -1.5; bob = -0.5; armL.rotation.x = -1.2; armR.rotation.x = -1.2; armL.rotation.z = -0.3; armR.rotation.z = 0.3; head.rotation.x = 0.1 + Math.sin(u * 3) * 0.05; }
    if (p === "sitSleep") { legL.rotation.x = -1.5; legR.rotation.x = -1.5; bob = -0.5; armL.rotation.x = -0.3; armR.rotation.x = -0.3; head.rotation.x = 0.45; head.rotation.z = Math.sin(u * 1.5) * 0.08; }
    if (p === "sitEat") { legL.rotation.x = -1.5; legR.rotation.x = -1.5; bob = -0.5; armR.rotation.x = -1.0 - Math.max(0, Math.sin(u * 5)) * 0.6; armL.rotation.x = -0.9; head.rotation.x = 0.2; }
    if (p === "shh") { armR.rotation.x = -2.5; armR.rotation.z = 0.5; head.rotation.x = 0.05; }
    if (p === "sitShh") { legL.rotation.x = -1.5; legR.rotation.x = -1.5; bob = -0.5; armL.rotation.x = -0.9; armR.rotation.x = -2.5; armR.rotation.z = 0.5; }
    if (p === "hug") { armL.rotation.x = -1.4; armR.rotation.x = -1.4; armL.rotation.z = -0.5; armR.rotation.z = 0.5; }
    if (p === "pull") { root.rotation.x = -0.28; armL.rotation.x = -1.3; armR.rotation.x = -1.3; armL.rotation.z = -0.2; armR.rotation.z = 0.2; legL.rotation.x = 0.3; legR.rotation.x = -0.2; }
    if (p === "slap") { const k = Math.max(0, Math.sin(clamp(u * 3.2, 0, Math.PI))); armR.rotation.x = -1.4; armR.rotation.z = -1.0 + 1.8 * k; }
    if (p === "slapped") { head.rotation.y = 0.55; head.rotation.z = 0.12; armL.rotation.x = -0.3; }
    if (p === "lick") { legL.rotation.x = -1.5; legR.rotation.x = -1.5; bob = -0.5; armR.rotation.x = -2.3; armR.rotation.z = 0.45; armL.rotation.x = -1.2; head.rotation.x = 0.05; }
    if (p === "crouch") { legL.rotation.x = -1.25; legR.rotation.x = -1.25; bob = -0.55; root.rotation.x = 0.22; armL.rotation.x = -0.9; armR.rotation.x = -1.1; head.rotation.x = -0.15; }
    if (p === "frozen") { legL.rotation.x = 0.5; legR.rotation.x = -0.5; armL.rotation.x = -0.5; armR.rotation.x = 0.5; }
    if (p === "give") { armR.rotation.x = -1.4; armR.rotation.z = 0.1; }
    if (p === "stiff") { armL.rotation.z = 0.02; armR.rotation.z = -0.02; head.rotation.y = 0; }
    if (p === "clap") { const k = Math.abs(Math.sin(u * 9)); armL.rotation.x = -1.3; armR.rotation.x = -1.3; armL.rotation.z = -0.15 - 0.45 * k; armR.rotation.z = 0.15 + 0.45 * k; head.rotation.x = -0.05; }
    if (p === "dance") { const s2 = Math.sin(u * 7); root.rotation.z = s2 * 0.12; armL.rotation.z = 2.2 + s2 * 0.5; armR.rotation.z = -1.2 + s2 * 0.6; armR.rotation.x = -0.6; legL.rotation.x = Math.max(0, s2) * 0.5; legR.rotation.x = Math.max(0, -s2) * 0.5; head.rotation.z = -s2 * 0.15; bob = Math.abs(Math.cos(u * 7)) * 0.1; }
    if (p === "open") { const k = clamp(u / 0.7, 0, 1); root.rotation.x = 0.35 - 0.25 * k; armL.rotation.x = -0.9 - 1.3 * k; armR.rotation.x = -0.9 - 1.3 * k; armL.rotation.z = -0.2; armR.rotation.z = 0.2; head.rotation.x = 0.3 - 0.2 * k; }
    if (p === "peek") { root.rotation.x = 0.32; armL.rotation.x = -0.9; armR.rotation.x = -0.9; armL.rotation.z = -0.25; armR.rotation.z = 0.25; head.rotation.x = 0.35; }
    if (p === "drink") { armR.rotation.x = -2.2; armR.rotation.z = 0.55; head.rotation.x = -0.35; armL.rotation.z = 0.15; }
    if (p === "lookCup") { armR.rotation.x = -1.35; armR.rotation.z = 0.3; head.rotation.x = 0.45; }
    if (p === "climb") { const s2 = Math.sin(u * 8); armL.rotation.x = -2.6 + s2 * 0.4; armR.rotation.x = -2.6 - s2 * 0.4; legL.rotation.x = -0.6 + s2 * 0.5; legR.rotation.x = -0.6 - s2 * 0.5; root.rotation.x = -0.1; }
    if (p === "swim") { const s2 = Math.sin(u * 5); root.rotation.x = 1.2; armL.rotation.x = -2.8 + s2 * 0.6; armR.rotation.x = -2.8 - s2 * 0.6; armL.rotation.z = -0.4 - s2 * 0.3; armR.rotation.z = 0.4 + s2 * 0.3; legL.rotation.x = s2 * 0.4; legR.rotation.x = -s2 * 0.4; head.rotation.x = -0.9; }
    if (p === "torch") { armR.rotation.x = -1.3; armR.rotation.z = 0.1; head.rotation.y = Math.sin(u * 1.3) * 0.4; }
    if (p === "carry") { armL.rotation.x = -1.1; armR.rotation.x = -1.1; armL.rotation.z = -0.35; armR.rotation.z = 0.35; }
    if (p === "laughBig") { const s2 = Math.sin(u * 18); root.rotation.x = -0.18 + s2 * 0.05; armL.rotation.x = -0.7; armR.rotation.x = -0.7; armL.rotation.z = -0.55; armR.rotation.z = 0.55; head.rotation.x = -0.35 + s2 * 0.08; bob = Math.abs(s2) * 0.06; }
    if (p === "cover") { armR.rotation.x = -2.3; armR.rotation.z = 0.55; armL.rotation.x = -0.6; head.rotation.x = 0.1 + Math.sin(u * 22) * 0.03; root.rotation.z = Math.sin(u * 19) * 0.02; }
    if (p === "giggle") { const s2 = Math.sin(u * 14); armR.rotation.x = -2.1; armR.rotation.z = 0.5; head.rotation.z = s2 * 0.08; bob = Math.abs(s2) * 0.04; }
    if (p === "press") { const k = clamp(u / 0.4, 0, 1); armR.rotation.x = -1.3 + 0.4 * Math.sin(k * Math.PI); root.rotation.x = 0.15; head.rotation.x = 0.25; }
    if (p === "dribble") { const k = Math.abs(Math.sin(u * 9)); armR.rotation.x = -0.7 + k * 0.4; root.rotation.x = 0.12; legL.rotation.x = -0.25; legR.rotation.x = 0.15; head.rotation.x = -0.05; bob = -0.05; }
    if (p === "shoot") { const k = clamp(u / 0.35, 0, 1); armL.rotation.x = -2.9 * k; armR.rotation.x = -2.9 * k; armL.rotation.z = -0.2; armR.rotation.z = 0.2; head.rotation.x = -0.4; bob = Math.sin(clamp(u / 0.7, 0, 1) * Math.PI) * 0.9; }
    if (p === "sleepy") { head.rotation.x = 0.35; armL.rotation.z = 0.02; armR.rotation.z = -0.02; root.rotation.z = Math.sin(u * 2) * 0.03; }
    root.position.y += bob;
  }

  const SKIN = [0xF1C27D, 0xE0AC69, 0xC68642, 0x8D5524, 0xFFDBAC, 0xD8A06A];
  const SHIRT = [0x2B7BE4, 0xE63946, 0x2A9D8F, 0xF4A261, 0x8338EC, 0x06D6A0, 0xFFBE0B, 0xFB5607, 0x3A86FF, 0xEF476F, 0x118AB2, 0x7B2CBF];
  const HAIRC = [0x2B1A10, 0x4A2E1A, 0x1A1A1A, 0xC98B3C, 0x6B3E1E, 0xE8C66A];
  const TEAL = 0x2F8F76, PINKG = 0xE8457F;
  const TRK = (num, extra) => Object.assign({ shirt: TEAL, pants: TEAL, design: "track", num, shoe: 0xF4F4F4 }, extra || {});
  const GUARD = (ex) => ({ shirt: PINKG, pants: PINKG, design: "zip", hair: "hood", hairCol: PINKG, skin: 0x15121C, shoe: 0x111111 });
  const THEO = { shirt: 0xF4A261, pants: 0x22304A, design: "hoodie", hair: "messy", hairCol: 0x4A2E1A, skin: 0xF1C27D };
  const EMMA = { shirt: 0x8338EC, pants: 0x2E3A59, design: "star", hair: "long", hairCol: 0x6B3E1E, skin: 0xF1C27D, blush: true };
  const A = {
    theo: makeChar(THEO), theoR: makeChar(THEO), emma: makeChar(EMMA), emmaF: makeChar(EMMA), emmaR: makeChar(EMMA),
    hale: makeChar({ shirt: 0x5E8C6A, pants: 0x4A4A6A, design: "stripe", hair: "bun", hairCol: 0xD8D8D8, skin: 0xEBC9A4, glasses: true }),
  };
  const CROWD = [];
  for (let i = 0; i < 26; i++) CROWD.push(makeChar({ shirt: pick(SHIRT), pants: pick([0x2E3A59, 0x22304A, 0x3D3D5C, 0x4A4A4A, 0x5C4033]), skin: pick(SKIN),
    hair: pick(["short", "short", "messy", "cap", "long", "pony", "bun"]), hairCol: pick(HAIRC), capCol: pick(SHIRT), design: pick([null, "stripe", "star", null]) }));

  // ---------- STADT (Straße entlang z, Halle am Ende bei z=-40)
  const street = new THREE.Group(); scene.add(street);
  { const g = add(new THREE.Mesh(new THREE.PlaneGeometry(200, 200), std({ map: grassT })), street, false, true); g.rotation.x = -Math.PI / 2; g.position.y = -0.02;
    const rd = add(new THREE.Mesh(new THREE.PlaneGeometry(8, 140), std({ map: roadT, roughness: 0.95 })), street, false, true); rd.rotation.x = -Math.PI / 2; rd.position.set(0, 0, -5);
    for (const s of [-1, 1]) { const w = box(2.5, 0.16, 140, std({ map: walkT }), s * 5.25, 0.08, -5, street, false); } }
  const HOUSES = [];
  function house(side, z, opt) {
    const g = new THREE.Group(); g.position.set(side * 7, 0, z); g.rotation.y = side > 0 ? -Math.PI / 2 : Math.PI / 2; street.add(g);
    const wd = opt.w || 7, ht = opt.h || 5.5, dp = 7;
    const wall = opt.wall || std({ map: sidingT(opt.col || "#E9E2D0", 20 + Math.floor(z)) });
    box(wd, ht, dp, wall, 0, ht / 2, -dp / 2, g);
    if (!opt.flat) { const s = new THREE.Shape(); s.moveTo(-wd / 2 - 0.4, 0); s.lineTo(wd / 2 + 0.4, 0); s.lineTo(0, 2.6); s.lineTo(-wd / 2 - 0.4, 0);
      const rg = new THREE.ExtrudeGeometry(s, { depth: dp + 0.6, bevelEnabled: false }); const roof = add(new THREE.Mesh(rg, opt.roof || std({ map: roofT })), g); roof.position.set(0, ht, -dp - 0.3); }
    else box(wd + 0.3, 0.4, dp + 0.3, std({ color: 0x5A5F73 }), 0, ht + 0.2, -dp / 2, g);
    const door = box(1.2, 2.3, 0.12, std({ color: opt.door || 0x5A3A22 }), opt.doorX || 0, 1.15, 0.05, g); box(0.1, 0.1, 0.1, goldM, (opt.doorX || 0) + 0.42, 1.15, 0.15, g, false);
    box(1.6, 0.2, 0.9, std({ color: 0xBFC2C9 }), opt.doorX || 0, 0.1, 0.5, g);
    const wins = [];
    for (const [x, y] of opt.wins || [[-2.2, 1.6], [2.2, 1.6], [-2.2, 4.0], [2.2, 4.0], [0, 4.0]]) {
      const wm = opt.darkW ? darkWin : litWin.clone(); const w = box(1.3, 1.2, 0.08, wm, x, y, 0.03, g, false); box(1.5, 0.12, 0.2, std({ color: 0xFFFFFF }), x, y - 0.66, 0.08, g, false);
      if (!opt.darkW) nightWins.push(wm); wins.push(w); }
    g.userData = { door, wins }; HOUSES.push(g); return g;
  }
  const leoHouse = house(-1, 10, { col: "#BFD7EA", door: 0x7A2E1E });
  const vanceHouse = house(1, 16, { w: 9, h: 7, wall: std({ color: 0xF5E6B8 }), roof: std({ color: 0xD9A520, metalness: 0.5, roughness: 0.35 }), door: 0x3B1C5A,
    wins: [[-3, 1.8], [3, 1.8], [-3, 4.8], [0, 4.8], [3, 4.8]] });
  for (const xx of [-2, 2]) { const col = add(new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 7, 16), std({ color: 0xFFFFFF })), vanceHouse); col.position.set(xx, 3.5, 0.6); }
  const girlHouse = house(-1, -14, { col: "#F2C6C2", door: 0x3A5A40 });
  const girlWinM = girlHouse.userData.wins.map((w) => w.material);
  house(-1, 1, { col: "#D8E2C6" }); house(-1, 19, { col: "#F3E3B5" }); house(-1, -5, { col: "#C9C3E6" }); house(-1, -23, { col: "#E6D3C3" }); house(1, 25, { col: "#CFE8E0" });
  house(1, 7, { col: "#F0D7A8" }); house(-1, 28, { col: "#E9E2D0" }); house(-1, -32, { col: "#D2DCE8" }); house(1, -32, { col: "#EAD2DC" });
  // Shop (rechts, z = -2)
  const shop = house(1, -2, { w: 8, h: 5, flat: true, wall: std({ map: brickT }), door: 0x2B2B2B, darkW: true, wins: [[-2.6, 1.7], [2.6, 1.7]] });
  const shopSign = screen(4.2, 1.2, 512, 146, drawShopSign); shopSign.position.set(0, 3.9, 0.12); shop.add(shopSign);
  const SHOPNAME = screen(3, 0.8, 384, 102, (g, k, w, h) => { g.fillStyle = "#101320"; g.fillRect(0, 0, w, h); glowText(g, "ITEM SHOP", w / 2, h / 2 + 3, h * 0.6, "#FFC531"); }); SHOPNAME.position.set(0, 5.4, 0.15); shop.add(SHOPNAME); SHOPNAME.userData.set("x");
  for (let i = 0; i < 6; i++) { const it = box(0.4, 0.4, 0.4, std({ color: SHIRT[i], emissive: SHIRT[i], emissiveIntensity: 0.2 }), (i < 3 ? -2.6 : 2.6) + ((i % 3) - 1) * 0.42, 1.5, 0.2, shop, false); it.rotation.y = 0.6; }
  // Billboard (rechts, z = -24)
  const bbB = new THREE.Group(); bbB.position.set(7.2, 0, -24); bbB.rotation.y = -Math.PI / 2; street.add(bbB);
  box(9, 5, 8, std({ map: brickT }), 0, 2.5, -4, bbB); box(9.4, 0.3, 8.4, std({ color: 0x5A5F73 }), 0, 5.15, -4, bbB);
  for (const xx of [-2.5, 2.5]) box(0.3, 2.4, 0.3, std({ color: 0x2B2B33, metalness: 0.6 }), xx, 6.4, -1, bbB);
  box(8.6, 5.3, 0.3, std({ color: 0x1C1C24 }), 0, 9.9, -1.1, bbB);
  const billboard = screen(8.2, 4.9, 820, 490, (g, k, w, h) => drawBillboard(g, k, w, h)); billboard.position.set(0, 9.9, -0.93); bbB.add(billboard);
  // Truhenhalle
  const hallB = new THREE.Group(); hallB.position.set(0, 0, -40); street.add(hallB);
  box(26, 10, 14, std({ color: 0x3B2A6E }), 0, 5, -7, hallB); box(27, 0.8, 15, goldM, 0, 10.2, -7, hallB);
  for (let i = -5; i <= 5; i += 2) { if (Math.abs(i) < 2) continue; const c = add(new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.45, 9.6, 20), std({ color: 0xF4EEDC })), hallB); c.position.set(i * 1.15, 4.8, 0.6); }
  box(6.4, 0.5, 2.6, std({ color: 0xBFC2C9 }), 0, 0.25, 1.2, hallB);
  const doorGlow = box(4.0, 4.6, 0.05, basic({ color: 0xFFC860, toneMapped: false }), 0, 2.55, 0.02, hallB, false);
  const doorL = box(2.0, 4.6, 0.2, std({ color: 0x2A1E4A, metalness: 0.3 }), -1.0, 2.55, 0.12, hallB); const doorR = box(2.0, 4.6, 0.2, std({ color: 0x2A1E4A, metalness: 0.3 }), 1.0, 2.55, 0.12, hallB);
  box(4.6, 0.3, 0.4, goldM, 0, 5.0, 0.2, hallB);
  const hallSign = screen(10, 1.6, 900, 144, (g, k, w, h) => { g.fillStyle = "#151030"; g.fillRect(0, 0, w, h); glowText(g, "TOWN HALL", w / 2, h / 2 + 4, h * 0.62, "#FFC531"); }); hallSign.position.set(0, 8.4, 0.08); hallB.add(hallSign); hallSign.userData.set("x");
  const clock = screen(2.8, 1.1, 336, 132, drawClock); clock.position.set(0, 6.3, 0.08); hallB.add(clock);
  // Laternen, Bäume, Schild "FOR SALE"
  const lampLights = [];
  for (const [x, z] of [[-4.6, 14], [4.6, -11], [-4.6, -6], [4.6, -16], [-4.6, -26], [4.6, -34], [-4.6, 24]]) {
    box(0.18, 4.4, 0.18, std({ color: 0x2B2B33, metalness: 0.5 }), x, 2.2, z, street); box(0.9 * Math.sign(-x), 0.14, 0.14, std({ color: 0x2B2B33 }), x - 0.45 * Math.sign(x), 4.35, z, street);
    const bulb = box(0.4, 0.2, 0.4, litWin.clone(), x - 0.85 * Math.sign(x), 4.2, z, street, false); nightWins.push(bulb.material);
    const pl = new THREE.PointLight(0xFFB566, 0, 14, 1.6); pl.position.set(x - 0.85 * Math.sign(x), 4.0, z); street.add(pl); lampLights.push(pl); }
  const barkM = std({ color: 0x6B4A2F }), leafMs = [0x4E9A3A, 0x5DAF45, 0x438A33].map((c) => std({ color: c, flatShading: true }));
  for (const [x, z, s] of [[-4.4, 17.5, 1], [4.4, 11, 1.1], [-4.4, -10, 0.9], [4.4, -9, 1], [-4.4, -19, 1.1], [4.4, 21, 0.9], [-4.4, 31, 1]]) {
    const t = new THREE.Group(); t.position.set(x, 0, z); t.scale.setScalar(s); street.add(t);
    const tr = add(new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.22, 2.6, 8), barkM), t); tr.position.y = 1.3;
    for (let i = 0; i < 5; i++) { const b = add(new THREE.Mesh(new THREE.IcosahedronGeometry(rr(0.7, 1.0), 1), leafMs[i % 3]), t); b.position.set(rr(-0.6, 0.6), 2.9 + rr(-0.2, 0.7), rr(-0.6, 0.6)); } }
  const porch = new THREE.PointLight(0xFFB566, 0, 7, 1.4); porch.position.set(-5.9, 3.0, 10); street.add(porch);
  const sale = new THREE.Group(); sale.position.set(-5.7, 0, -16.2); sale.rotation.y = Math.PI / 2; street.add(sale);
  box(0.1, 1.5, 0.1, woodM, 0, 0.75, 0, sale); const saleS = screen(1.3, 0.8, 260, 160, (g, k, w, h) => { g.fillStyle = "#F4F1EA"; g.fillRect(0, 0, w, h); g.fillStyle = "#C81E3A"; g.fillRect(0, 0, w, 40);
    big(g, "MOVED", w / 2, 20, 30, "#FFF"); big(g, "FOR SALE", w / 2, 100, 50, "#C81E3A"); }, false); saleS.position.set(0, 1.4, 0.06); sale.add(saleS); saleS.userData.set("x");
  const clouds = [];
  for (const [x, y, z, s] of [[-30, 26, -70, 4], [10, 30, -80, 5], [35, 24, -60, 3.5], [-12, 34, -95, 5]]) {
    const cl = new THREE.Group(); cl.position.set(x, y, z); street.add(cl); clouds.push(cl);
    for (let i = 0; i < 6; i++) { const p = new THREE.Mesh(new THREE.SphereGeometry(s * rr(0.5, 0.9), 12, 10), basic({ color: 0xFFFFFF, fog: false })); p.position.set(rr(-1.5, 1.5) * s, rr(-0.2, 0.4) * s, rr(-0.4, 0.4) * s); cl.add(p); } }
  const moon = new THREE.Mesh(new THREE.SphereGeometry(4, 24, 16), basic({ color: 0xFFF4D6, fog: false })); moon.position.set(-25, 40, -90); street.add(moon);

  // ---------- ZIMMER (x = -200)
  const room = new THREE.Group(); scene.add(room);
  { const f = add(new THREE.Mesh(new THREE.PlaneGeometry(8, 8), std({ map: floorT })), room, false, true); f.rotation.x = -Math.PI / 2; f.position.set(RX, 0, 0);
    const wm = std({ map: wallpT });
    // Rückwand mit Fensteröffnung
    box(8, 1.6, 0.2, wm, RX, 0.8, -4, room); box(8, 1.2, 0.2, wm, RX, 3.4, -4, room); box(3.2, 1.2, 0.2, wm, RX - 2.4, 2.2, -4, room); box(3.2, 1.2, 0.2, wm, RX + 2.4, 2.2, -4, room);
    box(0.2, 4, 8, wm, RX - 4, 2, 0, room); box(0.2, 4, 8, wm, RX + 4, 2, 0, room);
    for (const [w, h, d, x, y, z] of [[8, 0.2, 0.25, RX, 0.1, -3.9], [0.25, 0.2, 8, RX - 3.9, 0.1, 0], [0.25, 0.2, 8, RX + 3.9, 0.1, 0]]) box(w, h, d, std({ color: 0xFFFFFF }), x, y, z, room, false);
    box(1.8, 0.12, 0.3, std({ color: 0xFFFFFF }), RX, 1.55, -3.85, room); }
  const roomDoor = box(0.12, 2.6, 1.3, std({ color: 0xF4F4F4 }), RX - 3.88, 1.3, 1.6, room);
  const winSky = add(new THREE.Mesh(new THREE.PlaneGeometry(3, 2.2), basic({ color: 0x8CC8FF })), room, false, false); winSky.position.set(RX, 2.3, -4.6);
  const winTree = add(new THREE.Mesh(new THREE.IcosahedronGeometry(0.7, 1), leafMs[0]), room, false, false); winTree.position.set(RX + 0.7, 2.0, -5.2);
  { const bed = new THREE.Group(); bed.position.set(RX - 2.4, 0, -2.2); room.add(bed);
    box(1.9, 0.5, 3.0, woodM, 0, 0.25, 0, bed); box(1.8, 0.25, 2.9, std({ color: 0xFFFFFF }), 0, 0.62, 0, bed); box(1.85, 0.2, 1.9, std({ color: 0x3A86FF }), 0, 0.78, 0.5, bed);
    box(1.0, 0.2, 0.5, std({ color: 0xFFFFFF }), 0, 0.85, -1.1, bed); box(1.9, 1.2, 0.15, woodM, 0, 0.6, -1.5, bed); }
  box(0.9, 0.75, 0.7, woodM, RX - 0.8, 0.375, -3.3, room);
  box(1.8, 0.1, 0.9, woodM, RX + 2.8, 1.0, -3.2, room); for (const [x, z] of [[2.0, -3.6], [3.6, -3.6], [2.0, -2.8], [3.6, -2.8]]) box(0.1, 1.0, 0.1, woodM, RX + x, 0.5, z, room, false);
  box(0.9, 0.6, 0.06, std({ color: 0x111111 }), RX + 2.8, 1.4, -3.55, room);
  const poster = screen(1.6, 1.2, 320, 240, (g, k, w, h) => { g.fillStyle = "#FFF7E0"; g.fillRect(0, 0, w, h); g.strokeStyle = "#C9A23A"; g.lineWidth = 10; g.strokeRect(8, 8, w - 16, h - 16);
    big(g, "MOST HONEST", w / 2, h * 0.3, 34, "#1E3A8A"); big(g, "KID IN TOWN", w / 2, h * 0.5, 34, "#1E3A8A"); g.fillStyle = "#F2B632"; g.beginPath(); g.arc(w / 2, h * 0.75, 22, 0, 6.3); g.fill(); }, false);
  poster.position.set(RX + 3.88, 2.3, -1.0); poster.rotation.y = -Math.PI / 2; room.add(poster); poster.userData.set("x");
  const roomLamp = new THREE.PointLight(0xFFE2B0, 0, 12, 1.4); roomLamp.position.set(RX, 3.6, 0.5); room.add(roomLamp);
  const moonL = new THREE.PointLight(0x7A9CFF, 0, 10, 1.2); moonL.position.set(RX, 2.6, -3.2); room.add(moonL);
  const nightLamp = new THREE.PointLight(0xFF3040, 0, 4, 1.5); nightLamp.position.set(RX - 0.8, 1.3, -2.9); room.add(nightLamp);

  // ---------- VOID (Token-Bühne, z = 400)
  const voidG = new THREE.Group(); scene.add(voidG);
  { const f = add(new THREE.Mesh(new THREE.CircleGeometry(6, 48), std({ color: 0x1A1430, roughness: 0.4, metalness: 0.3 })), voidG, false, true); f.rotation.x = -Math.PI / 2; f.position.set(0, 0, VZ);
    const ped = add(new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.85, 1.0, 32), std({ color: 0x2A2148, metalness: 0.4, roughness: 0.4 })), voidG); ped.position.set(0, 0.5, VZ);
    const ring = add(new THREE.Mesh(new THREE.TorusGeometry(0.78, 0.04, 8, 48), basic({ color: 0xFFC531, toneMapped: false })), voidG, false, false); ring.rotation.x = Math.PI / 2; ring.position.set(0, 1.0, VZ); }
  const voidLight = new THREE.SpotLight(0xFFE0A0, 0, 20, 0.5, 0.5, 1.2); voidLight.position.set(0, 7, VZ + 1); voidLight.target.position.set(0, 1, VZ); voidG.add(voidLight); voidG.add(voidLight.target);
  const voidFill = new THREE.PointLight(0xFFC040, 0, 6, 1.5); voidFill.position.set(0, 1.8, VZ + 0.8); voidG.add(voidFill);
  const SPARK = []; for (let i = 0; i < 40; i++) { const s = new THREE.Mesh(new THREE.OctahedronGeometry(0.03, 0), basic({ color: 0xFFD45A, toneMapped: false })); s.userData = { a: R() * 6.3, r: rr(0.5, 2.2), y: rr(0.5, 3.5), o: R() }; voidG.add(s); SPARK.push(s); }

  // ---------- KÜCHE (x = -400)
  const KX = -400;
  const kitchen = new THREE.Group(); scene.add(kitchen);
  const tileT = tex(128, 128, 61, (g, r, w, h) => { for (let y = 0; y < 2; y++) for (let x = 0; x < 2; x++) { g.fillStyle = (x + y) % 2 ? "#E8E2D6" : "#C9C2B4"; g.fillRect(x * 64, y * 64, 64, 64); } }, [6, 6]);
  { const f = add(new THREE.Mesh(new THREE.PlaneGeometry(9, 9), std({ map: tileT })), kitchen, false, true); f.rotation.x = -Math.PI / 2; f.position.set(KX, 0, 0);
    const wm = std({ color: 0xF2E3B8 });
    box(9, 1.6, 0.2, wm, KX, 0.8, -4.5, kitchen); box(9, 1.1, 0.2, wm, KX, 3.45, -4.5, kitchen); box(3.4, 1.3, 0.2, wm, KX - 2.8, 2.25, -4.5, kitchen); box(3.4, 1.3, 0.2, wm, KX + 2.8, 2.25, -4.5, kitchen);
    box(0.2, 4, 9, wm, KX - 4.5, 2, 0, kitchen); box(0.2, 4, 9, wm, KX + 4.5, 2, 0, kitchen);
    box(2.2, 0.12, 0.3, std({ color: 0xFFFFFF }), KX, 1.55, -4.35, kitchen);
    // Küchenzeile, Kühlschrank
    box(4.2, 1.0, 0.8, std({ color: 0x7FB7A0 }), KX + 2.2, 0.5, -4.0, kitchen); box(4.3, 0.08, 0.85, std({ color: 0xEDEDED }), KX + 2.2, 1.04, -4.0, kitchen);
    box(1.1, 2.4, 0.9, std({ color: 0xF4F4F4, roughness: 0.3 }), KX - 3.7, 1.2, -3.8, kitchen); box(0.06, 0.6, 0.06, std({ color: 0x999999 }), KX - 3.3, 1.5, -3.33, kitchen);
    // Tisch + Stühle
    box(2.2, 0.1, 1.3, woodM, KX, 1.0, -0.6, kitchen); for (const [x, z] of [[-1, -1.15], [1, -1.15], [-1, -0.05], [1, -0.05]]) box(0.1, 1.0, 0.1, woodM, KX + x, 0.5, z, kitchen, false);
    for (const z of [-1.75, 0.55]) { box(0.7, 0.08, 0.6, woodM, KX, 0.5, z, kitchen); box(0.7, 0.8, 0.08, woodM, KX, 0.9, z + (z < 0 ? -0.28 : 0.28), kitchen); }
    box(0.5, 0.2, 0.5, std({ color: 0xFFFFFF }), KX - 0.6, 1.15, -0.7, kitchen); }
  const kSky = add(new THREE.Mesh(new THREE.PlaneGeometry(4, 2), basic({ color: 0xA9B1C0 })), kitchen, false, false); kSky.position.set(KX, 2.3, -5.0);
  const kLamp = new THREE.PointLight(0xFFE2B0, 0, 12, 1.4); kLamp.position.set(KX, 3.6, 0); kitchen.add(kLamp);
  const tvB = box(0.1, 1.05, 1.8, std({ color: 0x111111 }), KX - 4.38, 2.2, -0.6, kitchen, false);
  const tv = screen(1.68, 0.95, 640, 362, (g, k, w, h) => drawBillboard(g, k, w, h)); tv.position.set(KX - 4.32, 2.2, -0.6); tv.rotation.y = Math.PI / 2; kitchen.add(tv);
  // Handy auf dem Tisch
  const phoneT = new THREE.Group(); phoneT.position.set(KX + 0.55, 1.07, -0.45); phoneT.rotation.x = -Math.PI / 2; kitchen.add(phoneT);
  box(0.36, 0.64, 0.04, std({ color: 0x111111, roughness: 0.3 }), 0, 0, 0, phoneT, false);
  const phoneS = screen(0.32, 0.58, 320, 580, drawMsg); phoneS.position.z = 0.025; phoneT.add(phoneS);
  const phoneGlow = new THREE.PointLight(0xBFD8FF, 0, 2.5, 1.5); phoneGlow.position.set(0, 0, 0.4); phoneT.add(phoneGlow);

  // ---------- Bus und schwarzes Auto (Straße)
  const bus = new THREE.Group(); street.add(bus);
  { const yb = std({ color: 0xF6C026 }); box(2.4, 2.4, 7, yb, 0, 1.6, 0, bus); box(2.42, 0.7, 6.2, darkWin, 0, 2.25, -0.2, bus, false);
    box(2.5, 0.2, 7.1, std({ color: 0x2B2B33 }), 0, 0.5, 0, bus); box(2.3, 0.9, 0.06, darkWin, 0, 2.2, 3.51, bus, false);
    const sign = screen(1.6, 0.35, 320, 70, (g, k, w, h) => { g.fillStyle = "#111"; g.fillRect(0, 0, w, h); glowText(g, "TOWN LINE 4", w / 2, h / 2 + 2, h * 0.6, "#FFB020"); }); sign.position.set(0, 2.85, 3.52); bus.add(sign); sign.userData.set("x");
    for (const [x, z] of [[-1.15, 2.3], [1.15, 2.3], [-1.15, -2.3], [1.15, -2.3]]) { const w = add(new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.3, 16), std({ color: 0x1A1A1A })), bus); w.rotation.z = Math.PI / 2; w.position.set(x, 0.45, z); } }
  const busDoor = box(0.06, 1.9, 1.0, darkWin, 1.22, 1.35, 2.3, bus, false);
  const car = new THREE.Group(); street.add(car);
  const carDoor = new THREE.Group();
  { const cb = std({ color: 0x0E0F14, metalness: 0.6, roughness: 0.25 }); box(1.9, 0.7, 4.2, cb, 0, 0.75, 0, car); box(1.7, 0.6, 2.2, cb, 0, 1.38, -0.2, car);
    box(1.72, 0.45, 2.0, darkWin, 0, 1.4, -0.2, car, false); box(1.6, 0.2, 0.1, basic({ color: 0xFFF2C0, toneMapped: false }), 0, 0.85, 2.11, car, false);
    for (const [x, z] of [[-0.95, 1.35], [0.95, 1.35], [-0.95, -1.35], [0.95, -1.35]]) { const w = add(new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.28, 16), std({ color: 0x111111 })), car); w.rotation.z = Math.PI / 2; w.position.set(x, 0.38, z); }
    carDoor.position.set(-0.96, 0, 0.5); car.add(carDoor); box(0.06, 1.1, 1.2, cb, 0, 1.0, -0.6, carDoor); }

  // ---------- STADION (x = 600)
  const SX = 600;
  const stadium = new THREE.Group(); scene.add(stadium);
  { const f = add(new THREE.Mesh(new THREE.CircleGeometry(1, 64), std({ map: grassT, color: 0x8FD16A })), stadium, false, true); f.rotation.x = -Math.PI / 2; f.scale.set(26, 18, 1); f.position.set(SX, 0.01, 0);
    const lineM = basic({ color: 0xFFFFFF }); const l1 = add(new THREE.Mesh(new THREE.RingGeometry(4.6, 4.9, 48), lineM), stadium, false, false); l1.rotation.x = -Math.PI / 2; l1.position.set(SX, 0.03, 0);
    box(0.3, 0.02, 34, lineM, SX, 0.03, 0, stadium, false);
    for (let r = 0; r < 14; r++) { const c = add(new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 72, 1, true), std({ color: r % 2 ? 0x6A5ACD : 0x5145A8, side: THREE.DoubleSide })), stadium, false, true);
      const h = 0.9 * (r + 1); c.scale.set(27 + r * 1.3, h, 19 + r * 1.3); c.position.set(SX, h / 2, 0);
      const top = add(new THREE.Mesh(new THREE.RingGeometry(1, 1 + 1.3 / (27 + r * 1.3), 72), std({ color: r % 2 ? 0x7B6CE0 : 0x6155C0, side: THREE.DoubleSide })), stadium, false, true);
      top.rotation.x = -Math.PI / 2; top.scale.set(27 + r * 1.3, 19 + r * 1.3, 1); top.position.set(SX, h + 0.01, 0); } }
  // Publikum (instanziert)
  const NCROWD = 1900, crowdBody = new THREE.InstancedMesh(new THREE.BoxGeometry(0.55, 0.8, 0.35), std({ color: 0xFFFFFF }), NCROWD);
  const crowdHead = new THREE.InstancedMesh(new THREE.BoxGeometry(0.42, 0.42, 0.42), std({ color: 0xF1C27D }), NCROWD);
  const CR = []; { const Rc = mulberry(55); let k = 0; for (let r = 0; r < 14 && k < NCROWD; r++) { const n = Math.floor(120 + r * 6);
      for (let i = 0; i < n && k < NCROWD; i++) { const a = (i + Rc() * 0.5) / n * Math.PI * 2; const rx = 27.6 + r * 1.3, rz = 19.6 + r * 1.3;
        CR.push({ x: SX + Math.cos(a) * rx, z: Math.sin(a) * rz, y: 0.9 * (r + 1), ry: Math.atan2(-Math.cos(a) * rx, -Math.sin(a) * rz), o: Rc() });
        crowdBody.setColorAt(k, new THREE.Color(SHIRT[Math.floor(Rc() * SHIRT.length)])); crowdHead.setColorAt(k, new THREE.Color(SKIN[Math.floor(Rc() * SKIN.length)])); k++; } } }
  stadium.add(crowdBody); stadium.add(crowdHead);
  const dummy = new THREE.Object3D();
  function crowdUpdate(u, cheer) { CR.forEach((c, k) => { const j = cheer ? Math.abs(Math.sin(u * 9 + c.o * 20)) * 0.35 : Math.sin(u * 2 + c.o * 9) * 0.03;
      dummy.position.set(c.x, c.y + 0.4 + j, c.z); dummy.rotation.set(0, c.ry, 0); dummy.updateMatrix(); crowdBody.setMatrixAt(k, dummy.matrix);
      dummy.position.y = c.y + 1.02 + j; dummy.updateMatrix(); crowdHead.setMatrixAt(k, dummy.matrix); });
    crowdBody.instanceMatrix.needsUpdate = true; crowdHead.instanceMatrix.needsUpdate = true; }
  crowdUpdate(0, false);
  // Großbildschirm
  for (const xx of [-7, 7]) box(0.6, 22, 0.6, std({ color: 0x2B2B33 }), SX + xx, 11, -36, stadium);
  box(19, 11, 0.6, std({ color: 0x15121C }), SX, 24, -36.2, stadium);
  const bigScreen = screen(18, 10, 900, 500, (g, k, w, h) => { g.fillStyle = "#0E1638"; g.fillRect(0, 0, w, h);
    if (k.startsWith("$")) { big(g, "SAM'S BANK", w / 2, h * 0.2, h * 0.1, "#FFFFFF"); glowText(g, k, w / 2, h * 0.55, h * (k.length > 9 ? 0.2 : 0.26), "#5CF08C"); }
    else if (k === "final") { glowText(g, "FINAL CHALLENGE", w / 2, h * 0.28, h * 0.12, "#FF4D8D"); big(g, "FIND THE", w / 2, h * 0.5, h * 0.1, "#FFFFFF"); glowText(g, "GOLDEN KEY", w / 2, h * 0.7, h * 0.16, "#FFC531"); }
    else if (k === "robotday") { glowText(g, "ROBOT DAY", w / 2, h * 0.36, h * 0.24, "#5CE1FF"); big(g, "THE FUTURE IS HERE", w / 2, h * 0.68, h * 0.1, "#FFFFFF"); }
    else { glowText(g, "GIANT GAMES", w / 2, h * 0.3, h * 0.18, "#FFC531"); big(g, "GRAND PRIZE", w / 2, h * 0.55, h * 0.09, "#FFFFFF"); glowText(g, "$10,000,000", w / 2, h * 0.75, h * 0.17, "#5CF08C"); }
    g.strokeStyle = "#FFC531"; g.lineWidth = 12; g.strokeRect(6, 6, w - 12, h - 12); });
  bigScreen.position.set(SX, 24, -35.85); stadium.add(bigScreen);
  // Tresor auf Podest
  box(4, 0.8, 4, std({ color: 0xC9A23A, metalness: 0.7, roughness: 0.3 }), SX, 0.4, -6, stadium);
  const safeM = std({ color: 0x8A9099, metalness: 0.8, roughness: 0.35 });
  box(2.6, 3, 2.2, safeM, SX, 2.3, -6, stadium);
  const safeDoor = new THREE.Group(); safeDoor.position.set(SX - 1.2, 2.3, -4.85); stadium.add(safeDoor);
  box(2.3, 2.7, 0.2, std({ color: 0x9AA2AD, metalness: 0.85, roughness: 0.3 }), 1.15, 0, 0, safeDoor);
  { const wh = add(new THREE.Mesh(new THREE.TorusGeometry(0.45, 0.07, 8, 24), goldM), safeDoor, false, false); wh.position.set(1.15, 0.2, 0.15);
    box(0.12, 0.3, 0.05, std({ color: 0x111111 }), 1.15, -0.6, 0.13, safeDoor, false); }
  const safeGlow = add(new THREE.Mesh(new THREE.PlaneGeometry(2.2, 2.5), basic({ color: 0x5CF08C, toneMapped: false })), stadium, false, false); safeGlow.position.set(SX, 2.3, -4.98); safeGlow.visible = false;
  // Riss im Boden mit goldenem Schlüssel
  const crack = new THREE.Group(); crack.position.set(SX + 7, 0.02, 3); crack.rotation.y = 0.5; stadium.add(crack);
  { const s = new THREE.Shape(); s.moveTo(-3, 0); for (let i = 0; i <= 12; i++) s.lineTo(-3 + i * 0.5, (i % 2 ? 0.16 : 0.08)); for (let i = 12; i >= 0; i--) s.lineTo(-3 + i * 0.5, (i % 2 ? -0.1 : -0.18)); s.closePath();
    const m = add(new THREE.Mesh(new THREE.ShapeGeometry(s), basic({ color: 0x0A0705 })), crack, false, false); m.rotation.x = -Math.PI / 2; }
  const keyGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFFD45A, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); keyGlow.scale.set(1.2, 1.2, 1); keyGlow.position.set(0.6, 0.03, 0); crack.add(keyGlow);
  const keyM = new THREE.Group(); { const k1 = add(new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.015, 6, 16), goldM), keyM, false, false); box(0.12, 0.02, 0.02, goldM, 0.1, 0, 0, keyM, false); box(0.02, 0.04, 0.02, goldM, 0.15, -0.02, 0, keyM, false); }
  // Basketballkorb, Seil, Bänke, Auto zum Hochheben
  const hoop = new THREE.Group(); hoop.position.set(SX - 14, 0, -2); stadium.add(hoop);
  box(0.5, 16, 0.5, std({ color: 0x2B2B33 }), 0, 8, 0, hoop); box(6, 4, 0.3, std({ color: 0xFFFFFF }), 0, 16, 1, hoop);
  { const r = add(new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.12, 8, 24), std({ color: 0xFF6A00 })), hoop); r.rotation.x = Math.PI / 2; r.position.set(0, 14.5, 2.6); }
  const ball = add(new THREE.Mesh(new THREE.SphereGeometry(1.1, 20, 16), std({ color: 0xE86A1A })), stadium); ball.visible = false;
  const rope = box(0.25, 0.25, 30, std({ color: 0xC9A06A }), SX, 6, 4, stadium); rope.visible = false;
  const benches = []; for (let i = 0; i < 4; i++) { const b = box(5, 0.5, 1.2, std({ color: 0x3A86FF }), SX - 8 + i * 5, 0.25, 12, stadium); benches.push(b); }
  const liftCar = car.clone(); liftCar.scale.setScalar(1); stadium.add(liftCar); liftCar.visible = false;
  // Konfetti + Geldregen
  const NCF = 500, conf = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.35, 0.22), basic({ color: 0xFFFFFF, side: THREE.DoubleSide }), NCF);
  const CF = []; { const Rr = mulberry(77); for (let i = 0; i < NCF; i++) { CF.push({ x: (Rr() - 0.5) * 30, z: (Rr() - 0.5) * 24, s: 2 + Rr() * 3, o: Rr() * 20, r: Rr() * 6 });
      conf.setColorAt(i, new THREE.Color(i % 3 === 0 ? 0x3DAA5C : [0xFFC531, 0xFF4D8D, 0x3A86FF, 0x5CF08C, 0xFFFFFF][i % 5])); } }
  scene.add(conf); conf.frustumCulled = false; conf.visible = false;
  function confUpdate(u, cx, cy, cz) { CF.forEach((c, i) => { const y = cy + 18 - ((u * c.s + c.o) % 20); dummy.position.set(cx + c.x + Math.sin(u * 2 + c.o) * 0.5, y, cz + c.z);
      dummy.rotation.set(u * 3 + c.r, u * 2 + c.o, c.r); dummy.scale.setScalar(i % 3 === 0 ? 1.6 : 1); dummy.updateMatrix(); conf.setMatrixAt(i, dummy.matrix); }); conf.instanceMatrix.needsUpdate = true; dummy.scale.setScalar(1); }
  // Vögel / Nest / Taube / Flugzeug
  function bird(col, sc) { const g = new THREE.Group(); const m = std({ color: col }); box(0.5, 0.35, 0.8, m, 0, 0, 0, g); box(0.3, 0.3, 0.3, m, 0, 0.2, 0.45, g);
    box(0.12, 0.08, 0.2, std({ color: 0xF2A23A }), 0, 0.18, 0.66, g); const wl = box(0.7, 0.06, 0.4, m, 0.5, 0.05, 0, g), wr = box(0.7, 0.06, 0.4, m, -0.5, 0.05, 0, g);
    g.userData = { wl, wr }; g.scale.setScalar(sc); scene.add(g); return g; }
  const flap = (b, u) => { b.userData.wl.rotation.z = Math.sin(u * 18) * 0.7; b.userData.wr.rotation.z = -Math.sin(u * 18) * 0.7; };
  const birds = [bird(0x8A6E4B, 1), bird(0x5A7FA8, 1), bird(0xC0392B, 1)];
  const nest = add(new THREE.Mesh(new THREE.TorusGeometry(0.45, 0.16, 8, 20), std({ map: woodT, color: 0xA07850 })), scene); nest.rotation.x = Math.PI / 2;
  const pigeon = bird(0x9AA0A8, 1);
  const plane = new THREE.Group(); scene.add(plane);
  { const pm = std({ color: 0xF4F4F4 }); box(1.2, 1.2, 9, pm, 0, 0, 0, plane); box(10, 0.2, 1.8, pm, 0, 0, 0.5, plane); box(3, 0.2, 1, pm, 0, 0, -3.8, plane); box(0.2, 1.8, 1.2, std({ color: 0xE63946 }), 0, 1.0, -3.8, plane);
    box(1.0, 0.4, 0.1, darkWin, 0, 0.3, 4.5, plane, false); }
  // Riesenkrümel, Erdnuss, Münze, Limonadenstand, Lineal
  const crumb = add(new THREE.Mesh(new THREE.DodecahedronGeometry(0.05, 0), std({ color: 0xD9A05B, flatShading: true })), scene);
  const peanut = add(new THREE.Mesh(new THREE.CapsuleGeometry(0.09, 0.14, 4, 8), std({ color: 0xC9A06A })), scene); peanut.rotation.z = Math.PI / 2;
  const coin = add(new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.02, 24), std({ color: 0xC0C4CC, metalness: 0.9, roughness: 0.3 })), scene);
  const stand = new THREE.Group(); scene.add(stand);
  { box(0.5, 0.25, 0.25, woodM, 0, 0.125, 0, stand); box(0.04, 0.3, 0.04, woodM, -0.22, 0.4, 0, stand); box(0.04, 0.3, 0.04, woodM, 0.22, 0.4, 0, stand);
    const sg = screen(0.5, 0.16, 300, 96, (g, k, w, h) => { g.fillStyle = "#FFF3B0"; g.fillRect(0, 0, w, h); big(g, "LEMONADE 20¢", w / 2, h / 2 + 2, h * 0.5, "#E63946"); }, false); sg.position.set(0, 0.55, 0.02); stand.add(sg); sg.userData.set("x"); }
  const ruler = screen(1.2, 12, 120, 1200, (g, k, w, h) => { g.fillStyle = "#FFD23F"; g.fillRect(0, 0, w, h); g.fillStyle = "#1B1410";
    for (let i = 0; i < 60; i++) { const y = h - i * 20; g.fillRect(0, y, i % 5 ? 30 : 60, 3); }
    const marks = [["$10", 0.035], ["$1K", 0.2], ["$100K", 0.45], ["$1M", 0.75]]; marks.forEach(([t, f]) => big(g, t, w * 0.66, h - h * f - 14, 26, "#C81E3A")); }, false);
  scene.add(ruler); ruler.userData.set("x");
  const debris = []; for (let i = 0; i < 24; i++) { const d = box(0.4, 0.15, 0.5, std({ map: roofT }), 0, 0, 0, scene, false); d.userData = { a: R() * 6.3, v: 2 + R() * 4, s: R() }; debris.push(d); }
  // Schule: Riesentreppe + Flur
  const school = new THREE.Group(); scene.add(school); const SCZ = -800;
  { const f = add(new THREE.Mesh(new THREE.PlaneGeometry(14, 14), std({ map: tileT })), school, false, true); f.rotation.x = -Math.PI / 2; f.position.set(0, 0, SCZ);
    for (let i = 0; i < 8; i++) box(5, 0.35 * (i + 1), 0.6, std({ color: 0xBDB5A6 }), 0, 0.175 * (i + 1), SCZ - 2 - i * 0.6, school);
    for (let i = 0; i < 7; i++) { box(1, 3, 0.8, std({ color: [0x3A86FF, 0x2B7BE4][i % 2] }), -6 + i * 1.05, 1.5, SCZ - 6.6, school); }
    box(14, 5, 0.3, std({ color: 0xF2E3B8 }), 0, 2.5, SCZ - 7.2, school);
    box(1.8, 0.08, 1.0, woodM, 3.5, 1.0, SCZ + 2, school); for (const [x, z] of [[2.7, 1.6], [4.3, 1.6], [2.7, 2.4], [4.3, 2.4]]) box(0.08, 1, 0.08, woodM, x, 0.5, SCZ + z, school, false); }

  // =================== FANTASY-DORF (x = 1000) ===================
  const VX = 1000;
  const village = new THREE.Group(); scene.add(village);
  const vAdd = (m, cast = true) => add(m, village, cast, true);
  const cobT = tex(256, 256, 81, (g, r, w, h) => { g.fillStyle = "#9C958A"; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 32) for (let x = (y / 32) % 2 * 20; x < w + 40; x += 40) { g.fillStyle = ["#B3AB9E", "#A39B8F", "#C2BAAD", "#8F887D"][Math.floor(r() * 4)];
      g.beginPath(); g.roundRect(x - 38, y + 2, 36, 28, 7); g.fill(); } }, [2, 14]);
  const timberT = (base, seed) => tex(256, 256, seed, (g, r, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); g.fillStyle = "#5A3A22";
    g.fillRect(0, 0, w, 14); g.fillRect(0, h - 14, w, 14); g.fillRect(0, h / 2 - 7, w, 14); g.fillRect(0, 0, 14, h); g.fillRect(w - 14, 0, 14, h);
    g.save(); g.lineWidth = 12; g.strokeStyle = "#5A3A22"; g.beginPath(); g.moveTo(14, h / 2); g.lineTo(w / 2, 14); g.lineTo(w - 14, h / 2); g.moveTo(w / 2, h / 2); g.lineTo(w / 2, h - 14); g.stroke(); g.restore(); }, [1, 1]);
  const rockT = tex(256, 256, 82, (g, r, w, h) => { g.fillStyle = "#8C8F96"; g.fillRect(0, 0, w, h); speck(g, r, w, h, 1500, ["#7A7D84", "#9EA1A8", "#6E7178", "#B0B3B9"], 3, 9); }, [3, 3]);
  const shingleT = (col, seed) => tex(128, 128, seed, (g, r, w, h) => { g.fillStyle = col; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 16) for (let x = (y / 16) % 2 * 8; x < w; x += 16) { g.fillStyle = "rgba(0,0,0,0.18)"; g.fillRect(x, y + 12, 15, 4); g.fillStyle = "rgba(255,255,255,0.08)"; g.fillRect(x, y, 15, 3); } }, [5, 5]);
  // Boden, Hügel, Berge
  { const g = vAdd(new THREE.Mesh(new THREE.PlaneGeometry(700, 700), std({ map: grassT, color: 0xB5E38A })), false); g.rotation.x = -Math.PI / 2; g.position.set(VX, 0, 0);
    const road = vAdd(new THREE.Mesh(new THREE.PlaneGeometry(6, 120), std({ map: cobT })), false); road.rotation.x = -Math.PI / 2; road.position.set(VX, 0.02, -10);
    const road2 = vAdd(new THREE.Mesh(new THREE.PlaneGeometry(60, 5), std({ map: cobT })), false); road2.rotation.x = -Math.PI / 2; road2.position.set(VX, 0.025, -6); }
  const hillM = [0x7FC45A, 0x8ACF63, 0x74B850].map((c) => std({ color: c, flatShading: true }));
  for (let i = 0; i < 26; i++) { const a = i / 26 * Math.PI * 2, rad = 105 + (i % 3) * 18; const h = vAdd(new THREE.Mesh(new THREE.IcosahedronGeometry(1, 2), hillM[i % 3]), false);
    h.scale.set(28 + (i % 4) * 6, 12 + (i % 5) * 4, 24); h.position.set(VX + Math.cos(a) * rad, -4, Math.sin(a) * rad - 70); }
  const mtnM = std({ color: 0x7D8AA6, flatShading: true }), snowM = std({ color: 0xF4F7FB, flatShading: true });
  for (const [x, z, r, hgt] of [[-120, -230, 70, 120], [-20, -260, 85, 150], [90, -240, 75, 130], [190, -210, 60, 100], [-210, -200, 55, 90], [40, -200, 50, 85]]) {
    const m = vAdd(new THREE.Mesh(new THREE.ConeGeometry(r, hgt, 7), mtnM), false); m.position.set(VX + x, hgt / 2 - 10, z);
    const s = vAdd(new THREE.Mesh(new THREE.ConeGeometry(r * 0.32, hgt * 0.32, 7), snowM), false); s.position.set(VX + x, hgt - 10 - hgt * 0.16 + 0.5, z); }
  // Wasserfall an der Klippe (links hinten)
  const cliff = vAdd(new THREE.Mesh(new THREE.BoxGeometry(30, 34, 16), std({ map: rockT, flatShading: true }))); cliff.position.set(VX - 42, 17, -48);
  const fallT = tex(64, 256, 83, (g, r, w, h) => { g.fillStyle = "#6EC6F0"; g.fillRect(0, 0, w, h); for (let i = 0; i < 70; i++) { g.fillStyle = ["#A9E2FA", "#FFFFFF", "#5AB8E8"][i % 3]; g.fillRect(r() * w, r() * h, 2 + r() * 3, 20 + r() * 40); } }, [3, 2]);
  const fall = vAdd(new THREE.Mesh(new THREE.PlaneGeometry(8, 34), basic({ map: fallT, transparent: true, opacity: 0.92 })), false); fall.position.set(VX - 36, 17, -39.9);
  const pool = vAdd(new THREE.Mesh(new THREE.CircleGeometry(9, 32), std({ color: 0x4FA8D8, roughness: 0.15, metalness: 0.2 })), false); pool.rotation.x = -Math.PI / 2; pool.position.set(VX - 36, 0.05, -34);
  const foam = []; for (let i = 0; i < 14; i++) { const f = vAdd(new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), basic({ color: 0xFFFFFF, transparent: true, opacity: 0.85 })), false); f.userData = { a: R() * 6.3, o: R() }; foam.push(f); }
  // Fluss mit Brücke
  const river = vAdd(new THREE.Mesh(new THREE.PlaneGeometry(200, 7), std({ color: 0x4FA8D8, roughness: 0.15, metalness: 0.2 })), false); river.rotation.x = -Math.PI / 2; river.position.set(VX, 0.04, -30);
  { const br = vAdd(new THREE.Mesh(new THREE.CylinderGeometry(5, 5, 6, 24, 1, false, -Math.PI / 2, Math.PI), std({ map: rockT }))); br.rotation.set(0, 0, 0); br.rotation.z = Math.PI / 2; br.rotation.y = Math.PI / 2;
    br.scale.set(1, 1, 0.35); br.position.set(VX, -3.4, -30); }
  // Fachwerkhäuser entlang der Straße
  const roofCols = ["#C0392B", "#2E6DB4", "#1F8A70", "#8E44AD", "#D35400"];
  const wallCols = ["#F4EBD9", "#F7E3C6", "#EFE6F2", "#E8F1E4"];
  const vHouses = [];
  function vHouse(x, z, ry, sc, k) {
    const g = new THREE.Group(); g.position.set(VX + x, 0, z); g.rotation.y = ry; g.scale.setScalar(sc); village.add(g);
    const wall = std({ map: timberT(wallCols[k % 4], 90 + k) });
    box(5, 3, 4.4, std({ map: rockT }), 0, 1.5, 0, g); box(5.6, 3.2, 5, wall, 0, 4.6, 0, g);
    const s = new THREE.Shape(); s.moveTo(-3.3, 0); s.lineTo(3.3, 0); s.lineTo(0, 3.6); s.lineTo(-3.3, 0);
    const rg = new THREE.ExtrudeGeometry(s, { depth: 5.8, bevelEnabled: false }); const roof = add(new THREE.Mesh(rg, std({ map: shingleT(roofCols[k % 5], 120 + k) })), g); roof.position.set(0, 6.2, -2.9);
    box(0.7, 2.2, 0.7, std({ map: rockT }), 1.5, 8.6, -0.8, g);
    box(1.1, 2.0, 0.12, std({ color: 0x6B3E1E }), 0, 1.0, 2.24, g);
    for (const [wx, wy] of [[-1.6, 1.7], [1.6, 1.7], [-1.4, 4.6], [1.4, 4.6]]) { const wm = litWin.clone(); box(0.95, 0.95, 0.1, wm, wx, wy, wy < 3 ? 2.24 : 2.54, g, false); nightWins.push(wm);
      box(1.15, 0.12, 0.25, std({ color: 0x6B3E1E }), wx, wy - 0.55, wy < 3 ? 2.3 : 2.6, g, false);
      if (wy > 3) for (let f = 0; f < 3; f++) box(0.2, 0.2, 0.2, std({ color: [0xFF5FA2, 0xFFD23F, 0xFF7043][f] }), wx - 0.3 + f * 0.3, wy - 0.42, 2.72, g, false); }
    vHouses.push(g); return g; }
  [[-9, -2, 0.15, 1], [-10, -16, 0.05, 1.05], [-9.5, 10, -0.1, 0.95], [-11, 22, 0.2, 1.1], [9, -3, -0.12, 1], [10, -17, 0.1, 1.1], [9.5, 9, 0.05, 0.95], [11, 21, -0.2, 1.05],
   [-22, -4, 0.6, 1.2], [22, -6, -0.5, 1.15], [-24, 14, 0.3, 1], [24, 12, -0.4, 1.1], [-6, -46, 0, 1], [8, -48, 0.3, 1.1]].forEach(([x, z, r, sc], k) => { const h = vHouse(x, z, (x < 0 ? Math.PI / 2 : -Math.PI / 2) + r, sc, k); });
  const kaiHouse = vHouses[0];
  // Laternen + Wimpelketten
  const vLamps = [];
  for (let i = 0; i < 8; i++) { const x = (i % 2 ? 5.8 : -5.8), z = [28, 21, -14, -27][Math.floor(i / 2)]; box(0.16, 3.6, 0.16, std({ color: 0x2B2B33 }), VX + x, 1.8, z, village);
    const lb = box(0.45, 0.6, 0.45, litWin.clone(), VX + x, 3.8, z, village, false); nightWins.push(lb.material);
    const pl = new THREE.PointLight(0xFFB566, 0, 12, 1.6); pl.position.set(VX + x, 3.6, z); village.add(pl); vLamps.push(pl); }
  const flagCols = [0xFF4D8D, 0xFFD23F, 0x3A86FF, 0x5CF08C, 0xFF7043];
  for (const z of [16, 4, -10]) { for (let i = 0; i < 14; i++) { const x = -6.5 + i; const y = 7.2 - Math.sin(i / 13 * Math.PI) * 1.2;
      const f = vAdd(new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.6, 3), std({ color: flagCols[i % 5] })), false); f.rotation.x = Math.PI; f.position.set(VX + x, y - 0.3, z); } }
  // Bäume (Tannen + runde) und Blumen
  const pineM = [0x2E7D4F, 0x358A57, 0x27704A].map((c) => std({ color: c, flatShading: true }));
  function pine(x, z, s) { const g = new THREE.Group(); g.position.set(VX + x, 0, z); g.scale.setScalar(s); village.add(g);
    box(0.4, 1.4, 0.4, std({ color: 0x6B4A2F }), 0, 0.7, 0, g); for (let k = 0; k < 3; k++) { const c = add(new THREE.Mesh(new THREE.ConeGeometry(1.8 - k * 0.45, 2.2, 7), pineM[k % 3]), g); c.position.y = 2 + k * 1.2; } }
  for (let i = 0; i < 40; i++) { const a = R() * 6.28, r0 = 28 + R() * 30; pine(Math.cos(a) * r0, Math.sin(a) * r0 * 0.8 - 8, rr(1.1, 2.2)); }
  for (let i = 0; i < 70; i++) { const x = rr(-20, 20), z = rr(-25, 30); if (Math.abs(x) < 4) continue; const f = vAdd(new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.25, 0.25), std({ color: [0xFF5FA2, 0xFFD23F, 0xFFFFFF, 0xB06BFF][i % 4] })), false); f.position.set(VX + x, 0.13, z); }
  // Drachenturm auf dem Hügel
  const tower = new THREE.Group(); tower.position.set(VX + 26, 0, -34); village.add(tower);
  { const tm = std({ map: rockT }); const c = add(new THREE.Mesh(new THREE.CylinderGeometry(4, 5, 30, 12), tm), tower); c.position.y = 15;
    const rf = add(new THREE.Mesh(new THREE.ConeGeometry(6, 9, 12), std({ map: shingleT("#2E6DB4", 140) })), tower); rf.position.y = 34.5;
    box(0.2, 5, 0.2, std({ color: 0x333333 }), 0, 41, 0, tower); const fl = box(2.6, 1.4, 0.06, std({ color: 0xFF4D8D }), 1.3, 42.6, 0, tower, false);
    for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2; box(1.2, 1.6, 0.2, litWin.clone(), Math.cos(a) * 4.5, 22, Math.sin(a) * 4.5, tower, false).rotation.y = -a + Math.PI / 2; }
    box(14, 1, 14, tm, 0, 0.5, 0, tower); }
  // Schule oben auf dem Hügel mit endloser Treppe
  const school19 = new THREE.Group(); school19.position.set(VX - 20, 0, 40); village.add(school19);
  { const sm = std({ map: rockT }); for (let i = 0; i < 40; i++) box(4, 0.5, 1.1, sm, 0, 0.25 + i * 0.5, -i * 1.0, school19);
    box(4.4, 20, 40, std({ color: 0x8FC46A }), 0, -0.2, -20, school19).visible = false;
    const top = new THREE.Group(); top.position.set(0, 20, -44); school19.add(top);
    box(16, 7, 10, std({ map: timberT("#F4EBD9", 160) }), 0, 3.5, 0, top); const s = new THREE.Shape(); s.moveTo(-9, 0); s.lineTo(9, 0); s.lineTo(0, 5); s.lineTo(-9, 0);
    const rf = add(new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 11, bevelEnabled: false }), std({ map: shingleT("#C0392B", 161) })), top); rf.position.set(0, 7, -5.5);
  }
  const schoolSign = screen(6, 1.2, 600, 120, (g, k, w, h) => { g.fillStyle = "#3B2A1A"; g.fillRect(0, 0, w, h); big(g, "DRAGON ACADEMY", w / 2, h / 2 + 3, h * 0.55, "#FFD23F"); }, false);
  schoolSign.position.set(VX - 20, 26.5, -3.9 + 40 - 44 + 5.05); village.add(schoolSign); schoolSign.userData.set("x");
  // Drachen-Ampel
  const dLight = new THREE.Group(); dLight.position.set(VX + 4.2, 0, 1); dLight.rotation.y = -Math.PI / 2; village.add(dLight);
  { box(0.25, 6, 0.25, std({ color: 0x2B2B33 }), 0, 3, 0, dLight); box(1.4, 2.6, 0.6, std({ color: 0x1A1A1A }), 0, 6.8, 0, dLight); }
  const dRed = add(new THREE.Mesh(new THREE.CircleGeometry(0.42, 20), basic({ color: 0x551111, toneMapped: false })), dLight, false, false); dRed.position.set(0, 7.5, 0.31);
  const dGreen = add(new THREE.Mesh(new THREE.CircleGeometry(0.42, 20), basic({ color: 0x114411, toneMapped: false })), dLight, false, false); dGreen.position.set(0, 6.2, 0.31);
  const dSign = screen(2.6, 0.8, 300, 92, (g, k, w, h) => { g.fillStyle = "#FFD23F"; g.fillRect(0, 0, w, h); big(g, "DRAGON CROSSING", w / 2, h / 2 + 2, h * 0.38, "#1B1410"); }, false); dSign.position.set(0, 4.6, 0.15); dLight.add(dSign); dSign.userData.set("x");
  // Rennbanner (Start/Ziel)
  const raceArch = new THREE.Group(); raceArch.position.set(VX, 0, -20); village.add(raceArch);
  { for (const x of [-4.5, 4.5]) box(0.5, 9, 0.5, std({ color: 0xC9A23A, metalness: 0.6, roughness: 0.3 }), x, 4.5, 0, raceArch); }
  const raceBanner = screen(9.5, 2.2, 950, 220, (g, k, w, h) => { g.fillStyle = "#2A1640"; g.fillRect(0, 0, w, h); glowText(g, "GREAT DRAGON RACE", w / 2, h * 0.42, h * 0.36, "#FFC531"); big(g, "WIN THE GOLDEN SADDLE", w / 2, h * 0.8, h * 0.16, "#FFFFFF"); });
  raceBanner.position.set(0, 8.2, 0.3); raceArch.add(raceBanner); raceBanner.userData.set("x");
  const saddle = new THREE.Group(); village.add(saddle); { const sg = std({ color: 0xFFC531, metalness: 0.3, roughness: 0.3, emissive: 0x7A4A00, emissiveIntensity: 0.6 }); box(1.4, 0.4, 1.1, sg, 0, 0, 0, saddle); box(0.3, 0.5, 1.1, sg, -0.55, 0.3, 0, saddle); box(0.3, 0.5, 1.1, sg, 0.55, 0.3, 0, saddle); }
  // Blüten/Blätter in der Luft
  const NP = 220, petals = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.16, 0.12), basic({ color: 0xFFFFFF, side: THREE.DoubleSide, transparent: true, opacity: 0.9 }), NP);
  const PT = []; { const Rr = mulberry(91); for (let i = 0; i < NP; i++) { PT.push({ x: (Rr() - 0.5) * 40, y: Rr() * 14, z: (Rr() - 0.5) * 60, o: Rr() * 9, s: 0.4 + Rr() * 0.6 }); petals.setColorAt(i, new THREE.Color([0xFFB7D5, 0xFFFFFF, 0xFFD6E8][i % 3])); } }
  petals.frustumCulled = false; village.add(petals);
  function petalUpdate(t) { PT.forEach((p, i) => { const y = ((p.y - t * p.s) % 14 + 14) % 14; dummy.position.set(VX + p.x + Math.sin(t * 0.7 + p.o) * 1.5, y, p.z + Math.cos(t * 0.5 + p.o) * 1.0);
      dummy.rotation.set(t * 1.3 + p.o, t + p.o, p.o); dummy.scale.setScalar(1); dummy.updateMatrix(); petals.setMatrixAt(i, dummy.matrix); }); petals.instanceMatrix.needsUpdate = true; }
  // Regen + Blitze (Sturm)
  const NRAIN = 900, rainPos = new Float32Array(NRAIN * 6), rainB = [];
  for (let i = 0; i < NRAIN; i++) rainB.push([rr(-30, 30), rr(0, 1), rr(-40, 40), rr(0.9, 1.3)]);
  const rainGeo = new THREE.BufferGeometry(); rainGeo.setAttribute("position", new THREE.BufferAttribute(rainPos, 3));
  const rain = new THREE.LineSegments(rainGeo, new THREE.LineBasicMaterial({ color: 0xBFD0E8, transparent: true, opacity: 0.55 })); rain.frustumCulled = false; scene.add(rain);
  function rainUpdate(t, cx, cz) { for (let i = 0; i < NRAIN; i++) { const [x, o, z, sp] = rainB[i], y = 30 - ((t * 26 * sp + o * 30) % 30);
      rainPos.set([cx + x, y, cz + z, cx + x - 0.15, y - 0.9, cz + z], i * 6); } rainGeo.attributes.position.needsUpdate = true; }
  function makeBolt(seed) { const g = new THREE.Group(); const r0 = mulberry(seed); let x = 0, y = 40; const m = basic({ color: 0xE8F4FF, toneMapped: false });
    while (y > 0) { const nx = x + (r0() - 0.5) * 5, ny = y - 3 - r0() * 3; const len = Math.hypot(nx - x, ny - y); const b = new THREE.Mesh(new THREE.BoxGeometry(0.35, len, 0.35), m);
      b.position.set((x + nx) / 2, (y + ny) / 2, 0); b.rotation.z = Math.atan2(-(nx - x), ny - y) + Math.PI; g.add(b); x = nx; y = ny; }
    const gl = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0x9FCBFF, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); gl.scale.set(30, 50, 1); gl.position.y = 20; g.add(gl);
    g.visible = false; scene.add(g); return g; }
  const bolts = [makeBolt(5), makeBolt(9), makeBolt(13)];
  const flashL = new THREE.PointLight(0xCFE3FF, 0, 200, 1.0); scene.add(flashL);

  // =================== DRACHEN ===================
  function makeDragon(col, belly, o = {}) {
    const root = new THREE.Group(); scene.add(root);
    const bm = std({ color: col, flatShading: true }), lm = std({ color: belly, flatShading: true }), hm = std({ color: 0xF4EBD0 });
    const body = new THREE.Group(); body.position.y = 1.6; root.add(body);
    box(1.6, 1.3, 2.8, bm, 0, 0, 0, body); box(1.3, 0.5, 2.4, lm, 0, -0.55, 0.05, body);
    for (let i = 0; i < 4; i++) { const sp = add(new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.5, 4), lm), body); sp.position.set(0, 0.8, 1.0 - i * 0.7); }
    const neck = new THREE.Group(); neck.position.set(0, 0.4, 1.3); body.add(neck); box(0.8, 0.8, 1.4, bm, 0, 0.5, 0.5, neck).rotation.x = -0.6;
    const head = new THREE.Group(); head.position.set(0, 1.25, 1.2); neck.add(head);
    box(1.1, 0.95, 1.2, bm, 0, 0, 0, head); box(0.85, 0.55, 0.8, bm, 0, -0.15, 0.85, head); box(0.75, 0.15, 0.7, lm, 0, -0.45, 0.85, head);
    for (const sx of [-1, 1]) { box(0.28, 0.28, 0.05, basic({ color: 0xFFFFFF }), sx * 0.32, 0.15, 0.61, head, false); box(0.14, 0.2, 0.06, basic({ color: 0x111111 }), sx * 0.32, 0.13, 0.63, head, false);
      const hr = add(new THREE.Mesh(new THREE.ConeGeometry(0.13, 0.6, 5), hm), head); hr.position.set(sx * 0.32, 0.7, -0.3); hr.rotation.x = -0.5;
      box(0.08, 0.08, 0.05, std({ color: 0x111111 }), sx * 0.18, -0.08, 1.26, head, false); }
    const jaw = new THREE.Group(); jaw.position.set(0, -0.4, 0.5); head.add(jaw); box(0.75, 0.18, 0.75, bm, 0, -0.05, 0.35, jaw);
    const wingShape = new THREE.Shape(); wingShape.moveTo(0, 0); wingShape.lineTo(3.2, 0.6); wingShape.lineTo(3.6, -0.3); wingShape.lineTo(2.6, -0.7); wingShape.lineTo(1.8, -1.6); wingShape.lineTo(0.9, -1.2); wingShape.lineTo(0, -1.4); wingShape.lineTo(0, 0);
    const wg = new THREE.ShapeGeometry(wingShape); const wmM = std({ color: belly, side: THREE.DoubleSide, flatShading: true });
    const wingL = new THREE.Group(); wingL.position.set(0.7, 0.55, 0.4); body.add(wingL); const wl = add(new THREE.Mesh(wg, wmM), wingL); wl.rotation.x = Math.PI / 2;
    const wingR = new THREE.Group(); wingR.position.set(-0.7, 0.55, 0.4); body.add(wingR); const wr = add(new THREE.Mesh(wg, wmM), wingR); wr.rotation.x = Math.PI / 2; wr.scale.x = -1;
    const tail = []; let par = body, tz = -1.4; for (let i = 0; i < 4; i++) { const tg = new THREE.Group(); tg.position.set(0, 0, i === 0 ? -1.4 : -0.9); par.add(tg);
      box(0.7 - i * 0.14, 0.6 - i * 0.12, 1.0, bm, 0, 0, -0.45, tg); tail.push(tg); par = tg; }
    const tip = add(new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.6, 4), lm), tail[3]); tip.rotation.x = -Math.PI / 2; tip.position.z = -1.1;
    const legs = []; for (const [x, z] of [[0.6, 0.9], [-0.6, 0.9], [0.6, -0.9], [-0.6, -0.9]]) { const lg = new THREE.Group(); lg.position.set(x, -0.5, z); body.add(lg); box(0.42, 1.2, 0.5, bm, 0, -0.5, 0, lg); legs.push(lg); }
    const seat = new THREE.Group(); seat.position.set(0, 0.75, 0.1); body.add(seat);
    const d = { root, body, neck, head, jaw, wingL, wingR, tail, legs, seat };
    d.pose = (mode, u) => { const fl = mode === "fly" || mode === "hover"; const sp = mode === "fly" ? 7 : mode === "hover" ? 9 : 2;
      const wa = fl ? Math.sin(u * sp) * 0.75 : 0.15 + Math.sin(u * 1.5) * 0.05;
      wingL.rotation.z = fl ? wa : 0.9; wingR.rotation.z = fl ? -wa : -0.9; wingL.rotation.y = fl ? 0 : -0.6; wingR.rotation.y = fl ? 0 : 0.6;
      tail.forEach((tg, i) => { tg.rotation.y = Math.sin(u * 2.2 - i * 0.7) * 0.18; tg.rotation.x = fl ? 0.05 : 0.12; });
      legs.forEach((lg, i) => { lg.rotation.x = fl ? 0.9 : (mode === "walk" ? Math.sin(u * 7 + i * Math.PI) * 0.5 : 0); });
      body.position.y = fl ? 1.6 + Math.sin(u * sp) * 0.15 : 1.6 + Math.sin(u * 1.5) * 0.04;
      neck.rotation.x = mode === "roar" ? -0.5 : Math.sin(u * 1.2) * 0.05; head.rotation.x = mode === "roar" ? -0.3 : 0; jaw.rotation.x = mode === "roar" || mode === "breath" ? 0.6 : 0.05;
      head.rotation.y = Math.sin(u * 0.8) * 0.15; };
    return d; }
  const D = {
    fire: makeDragon(0xD64545, 0xF2A23A), ice: makeDragon(0x5AB8E8, 0xD8F3FF), bub: makeDragon(0xFF8FC8, 0xFFE0F0), red: makeDragon(0xE63946, 0xFFC531),
    titan: makeDragon(0x2B2D42, 0x8D99AE), storm: makeDragon(0x3A4FD8, 0x8EE3FF), g1: makeDragon(0x2A9D8F, 0xE9C46A), g2: makeDragon(0x8338EC, 0xFFBE0B),
  };
  // Atem-Effekte (Feuer, Eis, Blasen)
  const NB = 60, breath = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.25, 0), basic({ color: 0xFFFFFF, transparent: true, opacity: 0.9, toneMapped: false }), NB); breath.frustumCulled = false; scene.add(breath);
  const breathCol = { fire: [0xFF7A1A, 0xFFD23F, 0xFF3B1A], ice: [0xBFE9FF, 0xFFFFFF, 0x7FD0FF], bub: [0xFFB7E3, 0xBFE9FF, 0xFFFFFF] };
  function breathUpdate(drg, kind, u) { breath.visible = !!kind; if (!kind) return; drg.head.updateWorldMatrix(true, false); const hp = new THREE.Vector3(0, -0.2, 1.3).applyMatrix4(drg.head.matrixWorld);
    const dir = new THREE.Vector3(0, -0.15, 1).transformDirection(drg.head.matrixWorld); const sc = drg.root.scale.x;
    for (let i = 0; i < NB; i++) { const q = ((u * (kind === "bub" ? 0.6 : 1.4) + i / NB) % 1); const spread = q * (kind === "bub" ? 1.2 : 0.8) * sc;
      dummy.position.copy(hp).addScaledVector(dir, q * 6 * sc); dummy.position.x += Math.sin(i * 12.9) * spread; dummy.position.y += Math.cos(i * 7.3) * spread + (kind === "bub" ? q * 2 * sc : 0);
      dummy.rotation.set(i, i * 2, 0); dummy.scale.setScalar(sc * (kind === "bub" ? 0.9 + Math.sin(i) * 0.4 : (0.6 + q * 1.6) * (1 - q * 0.5))); dummy.updateMatrix(); breath.setMatrixAt(i, dummy.matrix);
      breath.setColorAt(i, new THREE.Color(breathCol[kind][i % 3])); } breath.instanceMatrix.needsUpdate = true; breath.instanceColor.needsUpdate = true; }
  breath.setColorAt(0, new THREE.Color(0xFFFFFF));
  // Ei
  const eggTex = tex(256, 256, 95, (g, r, w, h) => { g.fillStyle = "#6C7CE0"; g.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) { g.fillStyle = ["#9DB4FF", "#4A5BC4", "#C9D6FF"][i % 3]; g.beginPath(); g.ellipse(r() * w, r() * h, 6 + r() * 14, 5 + r() * 10, r() * 3, 0, 6.3); g.fill(); }
    g.strokeStyle = "#8EE3FF"; g.lineWidth = 5; g.beginPath(); for (let x = 0; x <= w; x += 16) g.lineTo(x, h * 0.5 + Math.sin(x * 0.2) * 12); g.stroke(); }, [1, 1]);
  const eggMat = std({ map: eggTex, roughness: 0.4, emissive: 0x8EE3FF, emissiveIntensity: 0 });
  const egg = add(new THREE.Mesh(new THREE.SphereGeometry(0.32, 24, 18), eggMat), scene); egg.scale.set(1, 1.3, 1);
  const eggCrack = new THREE.Group(); egg.add(eggCrack); { const cm = basic({ color: 0xFFFFFF, toneMapped: false }); for (let i = 0; i < 6; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.12, 0.02), cm); const a = i / 6 * Math.PI * 2; b.position.set(Math.sin(a) * 0.31, 0.05 + (i % 2) * 0.06, Math.cos(a) * 0.31); b.rotation.set(0, a, (i % 2 ? 0.6 : -0.6)); eggCrack.add(b); } }
  const eggLight = new THREE.PointLight(0x8EE3FF, 0, 6, 1.5); egg.add(eggLight);
  const eggs = []; for (let i = 0; i < 6; i++) { const e = add(new THREE.Mesh(new THREE.SphereGeometry(0.32, 16, 12), std({ color: [0xD64545, 0x5AB8E8, 0xFF8FC8, 0xFFC531, 0x2A9D8F, 0x8338EC][i] })), scene); e.scale.set(1, 1.3, 1); eggs.push(e); }
  const shell = []; for (let i = 0; i < 8; i++) { const s = add(new THREE.Mesh(new THREE.SphereGeometry(0.32, 8, 6, 0, 1.4, 0, 1.2), std({ map: eggTex, side: THREE.DoubleSide })), scene); s.userData = { a: i / 8 * 6.28 }; shell.push(s); }
  // Requisiten: Föhn, Buch, Mikrowelle, Eis, Rucksack, Tisch
  const dryer = new THREE.Group(); scene.add(dryer); { const dm = std({ color: 0xFF5FA2 }); box(0.18, 0.18, 0.5, dm, 0, 0, 0, dryer); box(0.12, 0.35, 0.12, dm, 0, -0.22, -0.12, dryer); }
  const hot = []; for (let i = 0; i < 10; i++) { const h = add(new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.012, 4, 12), basic({ color: 0xFFB070, transparent: true, opacity: 0.7 })), scene, false, false); hot.push(h); }
  const book = new THREE.Group(); scene.add(book); { box(0.5, 0.06, 0.36, std({ color: 0x2E6DB4 }), 0, 0, 0, book); box(0.48, 0.07, 0.34, std({ color: 0xFFFFFF }), 0, 0.01, 0, book); }
  const micro = new THREE.Group(); scene.add(micro); { box(1.2, 0.7, 0.8, std({ color: 0xEDEDED }), 0, 0.35, 0, micro); box(0.75, 0.5, 0.05, darkWin, -0.15, 0.37, 0.41, micro, false); box(0.2, 0.5, 0.05, std({ color: 0x333333 }), 0.45, 0.37, 0.41, micro, false); }
  const microGlow = new THREE.PointLight(0xFFE08A, 0, 2, 1.5); microGlow.position.set(-0.15, 0.37, 0.2); micro.add(microGlow);
  const iceCream = new THREE.Group(); scene.add(iceCream); { const cone = add(new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.35, 10), std({ color: 0xD9A05B })), iceCream); cone.rotation.x = Math.PI; const sc = add(new THREE.Mesh(new THREE.SphereGeometry(0.15, 12, 10), std({ color: 0xFF9FC8 })), iceCream); sc.position.y = 0.22; }
  const backpack = new THREE.Group(); scene.add(backpack); { box(0.5, 0.65, 0.3, std({ color: 0xE63946 }), 0, 0.33, 0, backpack); box(0.42, 0.25, 0.08, std({ color: 0xC62828 }), 0, 0.25, 0.18, backpack); }
  const parkSign = screen(1.1, 0.5, 220, 100, (g, k, w, h) => { g.fillStyle = "#2E6DB4"; g.fillRect(0, 0, w, h); big(g, "P", w * 0.2, h / 2 + 2, h * 0.7, "#FFF"); big(g, "BACKPACK", w * 0.62, h / 2 + 2, h * 0.24, "#FFF"); }, false); scene.add(parkSign); parkSign.userData.set("x");
  const photo = screen(0.5, 0.36, 200, 144, (g, k, w, h) => { g.fillStyle = "#FFF"; g.fillRect(0, 0, w, h); g.fillStyle = "#7EC4F5"; g.fillRect(10, 10, w - 20, h - 20); g.fillStyle = "#D64545"; g.fillRect(70, 50, 70, 40); g.fillRect(130, 40, 30, 30); }, false); scene.add(photo); photo.userData.set("x");
  const bigTable = new THREE.Group(); scene.add(bigTable); { box(2.2, 0.1, 1.3, woodM, 0, 1.0, 0, bigTable); for (const [x, z] of [[-1, -0.55], [1, -0.55], [-1, 0.55], [1, 0.55]]) box(0.1, 1.0, 0.1, woodM, x, 0.5, z, bigTable, false); }
  // Bürgermeister-Plakat am Rathausplatz (Holzbrett)
  const raceBoard = screen(4, 2.6, 600, 390, (g, k, w, h) => { g.fillStyle = "#F4E2B8"; g.fillRect(0, 0, w, h); g.strokeStyle = "#6B3E1E"; g.lineWidth = 14; g.strokeRect(7, 7, w - 14, h - 14);
    big(g, "THE GREAT", w / 2, h * 0.2, h * 0.12, "#6B3E1E"); big(g, "DRAGON RACE", w / 2, h * 0.38, h * 0.15, "#C0392B"); big(g, "TOMORROW!", w / 2, h * 0.58, h * 0.12, "#6B3E1E");
    g.fillStyle = "#F2B632"; g.beginPath(); g.ellipse(w / 2, h * 0.8, 70, 26, 0, 0, 6.3); g.fill(); big(g, "GOLDEN SADDLE", w / 2, h * 0.8, h * 0.06, "#6B3E1E"); }, false);
  const boardG = new THREE.Group(); village.add(boardG); raceBoard.position.set(VX - 3.0, 2.8, 6); raceBoard.rotation.y = Math.PI / 2; boardG.add(raceBoard); raceBoard.userData.set("x");
  box(0.2, 4, 0.2, woodM, VX - 3.1, 2, 4.2, boardG); box(0.2, 4, 0.2, woodM, VX - 3.1, 2, 7.8, boardG);

  // =================== TV-STUDIO (x = 1400) + MASCHINENRAUM ===================
  const SDX = 1400;
  const studio = new THREE.Group(); scene.add(studio);
  const sAdd = (m, c = true) => add(m, studio, c, true);
  { const f = sAdd(new THREE.Mesh(new THREE.PlaneGeometry(24, 30), std({ color: 0x1A1D2B, roughness: 0.25, metalness: 0.3 })), false); f.rotation.x = -Math.PI / 2; f.position.set(SDX, 0, 0);
    const wm = std({ color: 0x232A45 }); box(24, 9, 0.4, wm, SDX, 4.5, -8, studio); box(0.4, 9, 30, wm, SDX - 12, 4.5, 0, studio); box(0.4, 9, 30, wm, SDX + 12, 4.5, 0, studio);
    for (let i = -10; i <= 10; i += 2.5) box(0.25, 9, 0.2, basic({ color: 0x3A86FF, toneMapped: false }), SDX + i, 4.5, -7.75, studio, false);
    box(24, 0.4, 30, std({ color: 0x14161F }), SDX, 9.2, 0, studio, false);
    for (let i = -8; i <= 8; i += 4) { box(0.15, 0.15, 24, std({ color: 0x333333, metalness: 0.6 }), SDX + i, 8.6, 0, studio, false);
      const lh = add(new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.45, 0.7, 12), std({ color: 0x111111 })), studio); lh.position.set(SDX + i, 8.1, 2); lh.rotation.x = 0.6; } }
  const studioBg = screen(14, 5.5, 1120, 440, (g, k, w, h) => { const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, "#0E1A4A"); gr.addColorStop(1, "#2A0C3A"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 18; i++) { g.strokeStyle = "rgba(90,140,255,0.18)"; g.lineWidth = 3; g.beginPath(); g.arc(w * 0.8, h * 0.5, 40 + i * 30, 0, 6.3); g.stroke(); }
    glowText(g, "TOWN TV", w * 0.3, h * 0.42, h * 0.22, "#FFC531"); big(g, "THE TRUTH, ALWAYS", w * 0.3, h * 0.66, h * 0.08, "#FFFFFF"); });
  studioBg.position.set(SDX, 4.4, -7.75); studio.add(studioBg); studioBg.userData.set("x");
  const liveSign = screen(3.4, 1.1, 340, 110, (g, k, w, h) => { g.fillStyle = "#1A0508"; g.fillRect(0, 0, w, h); glowText(g, "● LIVE", w / 2, h / 2 + 3, h * 0.62, k === "on" ? "#FF2A3D" : "#5A1A20"); });
  liveSign.position.set(SDX + 7.5, 7.6, -7.7); studio.add(liveSign);
  // Nachrichtentisch
  const desk = new THREE.Group(); desk.position.set(SDX, 0, -3.2); studio.add(desk);
  { box(5, 1.15, 1.4, std({ color: 0xF2F2F2, roughness: 0.3 }), 0, 0.575, 0, desk); box(5.2, 0.08, 1.6, std({ color: 0x1E3A8A }), 0, 1.19, 0, desk);
    const lg = screen(2.4, 0.6, 480, 120, (g, k, w, h) => { g.fillStyle = "#1E3A8A"; g.fillRect(0, 0, w, h); big(g, "TOWN TV", w / 2, h / 2 + 3, h * 0.6, "#FFC531"); }, false); lg.position.set(0, 0.62, 0.71); desk.add(lg); lg.userData.set("x");
    const mic = add(new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.4, 8), std({ color: 0x222222 })), desk); mic.position.set(0.4, 1.4, 0.2); }
  // Studiokameras
  const tally = [];
  function studioCam(x, z, ry) { const g = new THREE.Group(); g.position.set(SDX + x, 0, z); g.rotation.y = ry; studio.add(g);
    for (let k = 0; k < 3; k++) { const l = box(0.08, 1.5, 0.08, std({ color: 0x333333 }), Math.cos(k * 2.1) * 0.35, 0.72, Math.sin(k * 2.1) * 0.35, g, false); l.rotation.set(Math.sin(k * 2.1) * 0.25, 0, -Math.cos(k * 2.1) * 0.25); }
    box(0.7, 0.6, 1.1, std({ color: 0x2B2B33 }), 0, 1.75, 0, g); const lens = add(new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.26, 0.5, 16), std({ color: 0x111111 })), g); lens.rotation.x = Math.PI / 2; lens.position.set(0, 1.75, -0.75);
    const tl = box(0.16, 0.1, 0.06, basic({ color: 0x551111, toneMapped: false }), 0, 2.12, -0.4, g, false); tally.push(tl.material); return g; }
  studioCam(0, 5.5, 0); studioCam(-4, 5, -0.47); studioCam(4.2, 5.2, 0.47);
  const keyL = new THREE.SpotLight(0xFFF1E0, 0, 30, 0.6, 0.6, 1.2); keyL.position.set(SDX, 8, 4); keyL.target.position.set(SDX, 1.5, -3); studio.add(keyL); studio.add(keyL.target);
  const fillL = new THREE.PointLight(0x7FA0FF, 0, 25, 1.2); fillL.position.set(SDX - 6, 6, 2); studio.add(fillL);
  // Tür "STAFF ONLY" in der linken Wand
  const sDoor = new THREE.Group(); sDoor.position.set(SDX - 11.78, 0, -1.6); studio.add(sDoor);
  box(0.1, 2.6, 1.3, std({ color: 0x8A8F99, metalness: 0.4 }), 0, 1.3, 0.65, sDoor);
  const staffSign = screen(1.1, 0.35, 220, 70, (g, k, w, h) => { g.fillStyle = "#C81E3A"; g.fillRect(0, 0, w, h); big(g, "STAFF ONLY", w / 2, h / 2 + 2, h * 0.5, "#FFF"); }, false);
  staffSign.position.set(0.08, 1.9, 0.65); staffSign.rotation.y = Math.PI / 2; sDoor.add(staffSign); staffSign.userData.set("x");
  const humGlow = add(new THREE.Mesh(new THREE.PlaneGeometry(1.3, 2.6), basic({ color: 0x3DFFB0, toneMapped: false })), studio, false, false); humGlow.position.set(SDX - 11.82, 1.3, -0.95); humGlow.rotation.y = Math.PI / 2;
  // Karte in Noahs Hand (wird an den Arm gehängt)
  const card = screen(0.5, 0.32, 300, 192, (g, k, w, h) => { g.fillStyle = "#FFFFFF"; g.fillRect(0, 0, w, h); g.strokeStyle = "#1E3A8A"; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8);
    big(g, "THE LIGHTS", w / 2, h * 0.38, h * 0.2, "#1E3A8A"); big(g, "NEVER LIE.", w / 2, h * 0.66, h * 0.2, "#C81E3A"); }, false); card.userData.set("x");
  // Maschinenraum (z = -40)
  const MZ = -40, machine = new THREE.Group(); scene.add(machine);
  { const f = add(new THREE.Mesh(new THREE.PlaneGeometry(26, 20), std({ color: 0x14181F, roughness: 0.4, metalness: 0.4 })), machine, false, true); f.rotation.x = -Math.PI / 2; f.position.set(SDX, 0, MZ);
    const wm = std({ color: 0x1B222B, metalness: 0.4 }); box(26, 10, 0.4, wm, SDX, 5, MZ - 8, machine); box(0.4, 10, 20, wm, SDX - 13, 5, MZ, machine); box(0.4, 10, 20, wm, SDX + 13, 5, MZ, machine);
    for (let i = 0; i < 6; i++) { const tb = add(new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 8, 16), basic({ color: 0x3DFFB0, transparent: true, opacity: 0.55, toneMapped: false })), machine, false, false); tb.position.set(SDX - 11 + i * 4.4 + (i > 2 ? 4 : 0), 4.2, MZ - 6.6);
      const cap = box(1.1, 0.5, 1.1, std({ color: 0x555E6B, metalness: 0.7 }), tb.position.x, 8.3, MZ - 6.6, machine); const cap2 = box(1.1, 0.5, 1.1, std({ color: 0x555E6B, metalness: 0.7 }), tb.position.x, 0.25, MZ - 6.6, machine); }
    for (let i = 0; i < 5; i++) box(26, 0.3, 0.3, std({ color: 0x3A4250, metalness: 0.7 }), SDX, 7 + i * 0.5, MZ - 7.6, machine, false); }
  const panelBody = box(12, 6.5, 1.2, std({ color: 0x2E3642, metalness: 0.6, roughness: 0.35 }), SDX, 3.6, MZ - 6, machine);
  const NBTN = 18 * 9, btns = new THREE.InstancedMesh(new THREE.BoxGeometry(0.42, 0.42, 0.18), basic({ color: 0xFFFFFF, toneMapped: false }), NBTN);
  { let k = 0; for (let r = 0; r < 9; r++) for (let c = 0; c < 18; c++) { dummy.position.set(SDX - 5.3 + c * 0.62, 1.0 + r * 0.6, MZ - 5.35); dummy.rotation.set(0, 0, 0); dummy.scale.setScalar(1); dummy.updateMatrix(); btns.setMatrixAt(k, dummy.matrix); btns.setColorAt(k, new THREE.Color(0xFF2A3D)); k++; } }
  machine.add(btns);
  const nameTags = [["TEACHER", -3.4, 4.0], ["BAKER", 0.3, 2.8], ["MOM", 3.0, 4.6]].map(([n, x, y]) => { const sc = screen(1.0, 0.26, 200, 52, (g, k, w, h) => { g.fillStyle = "#F4F1EA"; g.fillRect(0, 0, w, h); big(g, n, w / 2, h / 2 + 2, h * 0.62, "#1B1410"); }, false); sc.position.set(SDX + x, y + 0.42, MZ - 5.25); machine.add(sc); sc.userData.set("x"); return sc; });
  const mayorTag = screen(1.6, 0.4, 320, 80, (g, k, w, h) => { g.fillStyle = "#FFC531"; g.fillRect(0, 0, w, h); big(g, "MAYOR", w / 2, h / 2 + 2, h * 0.62, "#1B1410"); }, false);
  mayorTag.position.set(SDX + 5.0, 6.75, MZ - 5.25); machine.add(mayorTag); mayorTag.userData.set("x");
  const mayorSwitch = new THREE.Group(); mayorSwitch.position.set(SDX + 5.0, 6.1, MZ - 5.3); machine.add(mayorSwitch);
  box(0.6, 0.6, 0.15, std({ color: 0x111111 }), 0, 0, 0, mayorSwitch); const lever = new THREE.Group(); mayorSwitch.add(lever); box(0.12, 0.5, 0.12, std({ color: 0xDDDDDD, metalness: 0.6 }), 0, 0.22, 0.12, lever);
  const swState = screen(0.9, 0.3, 180, 60, (g, k, w, h) => { g.fillStyle = "#0A0C12"; g.fillRect(0, 0, w, h); glowText(g, k, w / 2, h / 2 + 2, h * 0.6, k === "ON" ? "#FF2A3D" : "#5CF08C"); });
  swState.position.set(SDX + 5.9, 6.1, MZ - 5.25); machine.add(swState);
  const ctrlScreen = screen(6, 1.4, 900, 210, (g, k, w, h) => { g.fillStyle = "#06120D"; g.fillRect(0, 0, w, h); glowText(g, "LIGHT CONTROL", w / 2, h * 0.42, h * 0.36, "#3DFFB0"); big(g, "4,812 LIGHTS ACTIVE", w / 2, h * 0.8, h * 0.13, "#3DFFB0"); });
  ctrlScreen.position.set(SDX, 7.6, MZ - 5.35); machine.add(ctrlScreen); ctrlScreen.userData.set("x");
  const core = add(new THREE.Mesh(new THREE.TorusGeometry(1.4, 0.18, 10, 40), basic({ color: 0x3DFFB0, toneMapped: false })), machine, false, false); core.position.set(SDX - 8.5, 3.5, MZ - 4);
  const core2 = add(new THREE.Mesh(new THREE.TorusGeometry(1.0, 0.12, 10, 40), basic({ color: 0x8EFFD8, toneMapped: false })), machine, false, false); core2.position.copy(core.position);
  const mLight = new THREE.PointLight(0x3DFFB0, 0, 30, 1.2); mLight.position.set(SDX, 5, MZ - 1); machine.add(mLight);
  const mRed = new THREE.PointLight(0xFF2A3D, 0, 14, 1.4); mRed.position.set(SDX, 3, MZ - 3.5); machine.add(mRed);
  // Riesiges Bürgermeister-Licht (Ende)
  const bigLamp = new THREE.Group(); scene.add(bigLamp);
  { const c = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), basic({ color: 0xFF2A2A, toneMapped: false })); bigLamp.add(c);
    const h = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFF2020, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false, fog: false })); h.scale.set(9, 9, 1); bigLamp.add(h); }
  const bigLampL = new THREE.PointLight(0xFF2A2A, 0, 80, 1.2); bigLamp.add(bigLampL);

  // =================== STILLE STADT: Mond, Fabrik, Monster ===================
  const vMoon = new THREE.Mesh(new THREE.SphereGeometry(14, 32, 20), basic({ color: 0xF4F1E0, fog: false, toneMapped: false })); vMoon.position.set(VX - 40, 140, -300); village.add(vMoon);
  const vMoonGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xBFD0FF, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false, toneMapped: false })); vMoonGlow.scale.set(110, 110, 1); vMoonGlow.position.copy(vMoon.position); village.add(vMoonGlow);
  const stars = new THREE.Points(new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(Array.from({ length: 900 }, (_, i) => { const r0 = mulberry(i + 3)(); const a = (i % 300) / 300 * 6.28, e = 0.15 + ((i * 7919) % 1000) / 1000 * 1.2;
    return i % 3 === 0 ? VX + Math.cos(a + r0) * 500 * Math.cos(e) : i % 3 === 1 ? 500 * Math.sin(e) : Math.sin(a + r0) * 500 * Math.cos(e) - 100; }), 3)), new THREE.PointsMaterial({ color: 0xFFFFFF, size: 1.6, sizeAttenuation: false, fog: false }));
  village.add(stars);
  // Alte Fabrik hinter dem Rathaus (Turm)
  const factory = new THREE.Group(); factory.position.set(VX + 18, 0, -60); village.add(factory);
  { box(18, 9, 12, std({ map: brickT }), 0, 4.5, 0, factory); box(18.6, 0.6, 12.6, std({ color: 0x3A3F4B }), 0, 9.3, 0, factory);
    const ch = add(new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1.2, 10, 12), std({ map: brickT })), factory); ch.position.set(5, 14, -3);
    for (let i = 0; i < 5; i++) { box(2, 2.2, 0.1, darkWin, -7 + i * 3.5, 5.5, 6.06, factory, false); }
    box(3, 4, 0.12, std({ color: 0x4A3A2A }), 0, 2, 6.06, factory); }
  const keepOut = screen(3.2, 1.1, 320, 110, (g, k, w, h) => { g.fillStyle = "#F4E2B8"; g.fillRect(0, 0, w, h); g.strokeStyle = "#C81E3A"; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10); big(g, "KEEP OUT", w / 2, h / 2 + 3, h * 0.55, "#C81E3A"); }, false);
  keepOut.position.set(0, 4.8, 6.12); factory.add(keepOut); keepOut.userData.set("x");
  const factGlow = new THREE.PointLight(0x7FD8FF, 0, 14, 1.6); factGlow.position.set(0, 2, 7.5); factory.add(factGlow);
  // Plakat "Freier Strom"
  const elecSign = screen(4, 2.6, 600, 390, (g, k, w, h) => { g.fillStyle = "#14223F"; g.fillRect(0, 0, w, h); glowText(g, "FREE", w / 2, h * 0.24, h * 0.18, "#FFD23F"); glowText(g, "ELECTRICITY", w / 2, h * 0.44, h * 0.15, "#FFD23F");
    big(g, "STAY SILENT.", w / 2, h * 0.66, h * 0.1, "#FFFFFF"); big(g, "STAY SAFE.", w / 2, h * 0.82, h * 0.1, "#FF5A6A"); g.strokeStyle = "#FFD23F"; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10); });
  const elecG = new THREE.Group(); village.add(elecG); elecSign.position.set(VX - 3.0, 2.9, 6); elecSign.rotation.y = Math.PI / 2; elecG.add(elecSign); elecSign.userData.set("x");
  box(0.2, 4, 0.2, woodM, VX - 3.1, 2, 4.2, elecG); box(0.2, 4, 0.2, woodM, VX - 3.1, 2, 7.8, elecG);
  // Krallenspuren an Mr. Millers Haus (vHouses[4], rechte Seite)
  const clawT = (() => { const c = cv(256, 256), g = c.getContext("2d"); g.clearRect(0, 0, 256, 256); g.strokeStyle = "rgba(30,15,10,0.9)"; g.lineCap = "round";
    for (let i = 0; i < 4; i++) { g.lineWidth = 14 - i; g.beginPath(); g.moveTo(40 + i * 45, 20); g.bezierCurveTo(60 + i * 45, 90, 50 + i * 45, 160, 80 + i * 45, 236); g.stroke(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const claws = add(new THREE.Mesh(new THREE.PlaneGeometry(4, 4), basic({ map: clawT, transparent: true })), village, false, false); claws.position.set(VX + 6.3, 4.2, -3); claws.rotation.y = -Math.PI / 2;
  // Hund mit Maulkorb
  function makeDog(col) { const g = new THREE.Group(); scene.add(g); const m = std({ color: col });
    box(0.5, 0.45, 1.0, m, 0, 0.55, 0, g); box(0.42, 0.42, 0.42, m, 0, 0.9, 0.55, g); box(0.24, 0.2, 0.26, m, 0, 0.82, 0.86, g);
    box(0.3, 0.26, 0.3, std({ color: 0x2B2B2B }), 0, 0.82, 0.88, g); for (const sx of [-1, 1]) { box(0.1, 0.18, 0.08, m, sx * 0.16, 1.18, 0.5, g); box(0.07, 0.07, 0.02, basic({ color: 0x111111 }), sx * 0.1, 0.98, 0.765, g, false); }
    for (const [x, z] of [[-0.17, 0.35], [0.17, 0.35], [-0.17, -0.35], [0.17, -0.35]]) box(0.14, 0.4, 0.14, m, x, 0.2, z, g); const tl = box(0.08, 0.08, 0.4, m, 0, 0.75, -0.65, g); tl.rotation.x = 0.6; g.userData.tail = tl; return g; }
  const dog = makeDog(0xC98B3C), dog2 = makeDog(0x5A4030);
  // Mülltonne
  const trash = new THREE.Group(); scene.add(trash); { const tm = std({ color: 0x6E7480, metalness: 0.5, roughness: 0.4 }); const b = add(new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.48, 1.3, 16, 1, true), tm), trash); b.position.y = 0.65; b.material.side = THREE.DoubleSide;
    const lid = add(new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.6, 0.08, 16), tm), trash); lid.position.set(0.9, 0.05, 0.3); lid.rotation.z = 1.2; }
  // Handy (lautlos)
  const silentPhone = new THREE.Group(); scene.add(silentPhone); box(0.36, 0.64, 0.05, std({ color: 0x111111, roughness: 0.3 }), 0, 0, 0, silentPhone, false);
  const silentScr = screen(0.32, 0.58, 256, 464, (g, k, w, h) => { g.fillStyle = "#11162A"; g.fillRect(0, 0, w, h); big(g, "22:47", w / 2, h * 0.18, w * 0.2, "#FFFFFF"); g.strokeStyle = "#FF5A6A"; g.lineWidth = 12;
    g.beginPath(); g.arc(w / 2, h * 0.5, w * 0.22, 0, 6.3); g.stroke(); big(g, "🔕", w / 2, h * 0.5, w * 0.24, "#FFFFFF"); big(g, "SILENT", w / 2, h * 0.76, w * 0.14, "#FF5A6A"); });
  silentScr.position.z = 0.03; silentPhone.add(silentScr); silentScr.userData.set("x");
  // Fabrik innen (x = 1800)
  const FX = 1800; const fact = new THREE.Group(); scene.add(fact);
  { const f = add(new THREE.Mesh(new THREE.PlaneGeometry(22, 18), std({ color: 0x2A2D33, roughness: 0.8 })), fact, false, true); f.rotation.x = -Math.PI / 2; f.position.set(FX, 0, 0);
    const wm = std({ map: brickT, color: 0x8A8A8A }); box(22, 9, 0.4, wm, FX, 4.5, -8, fact); box(0.4, 9, 18, wm, FX - 11, 4.5, 0, fact); box(0.4, 9, 18, wm, FX + 11, 4.5, 0, fact);
    for (let i = 0; i < 4; i++) box(1.8, 2.2, 0.1, basic({ color: 0x3A4C7A, transparent: true, opacity: 0.8 }), FX - 7 + i * 4.6, 6.5, -7.78, fact, false);
    for (let i = 0; i < 4; i++) box(0.3, 0.3, 18, std({ color: 0x3A3F4B, metalness: 0.6 }), FX - 9 + i * 6, 8.6, 0, fact, false); }
  // Kabel an den Wänden (leuchtende Impulse)
  const WIRES = []; for (let i = 0; i < 9; i++) { const y = 1.2 + i * 0.75, w = add(new THREE.Mesh(new THREE.BoxGeometry(18, 0.09, 0.09), basic({ color: 0x1E3A55, toneMapped: false })), fact, false, false); w.position.set(FX, y, -7.7); WIRES.push(w); }
  for (let i = 0; i < 6; i++) { const w = add(new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.09, 14), basic({ color: 0x1E3A55, toneMapped: false })), fact, false, false); w.position.set(FX - 10.7, 1.6 + i * 1.0, 0); WIRES.push(w); }
  const pulses = []; for (let i = 0; i < 24; i++) { const pp = add(new THREE.Mesh(new THREE.SphereGeometry(0.08, 8, 6), basic({ color: 0x7FE8FF, toneMapped: false })), fact, false, false); pp.userData = { k: i % 9, o: (i * 0.37) % 1 }; pulses.push(pp); }
  // Käfig + Tränenmaschine
  const cageG = new THREE.Group(); cageG.position.set(FX, 0, -2); fact.add(cageG);
  { const bm = std({ color: 0x8A8F99, metalness: 0.7, roughness: 0.3 }); box(2.6, 0.2, 2.6, bm, 0, 0.1, 0, cageG); box(2.6, 0.2, 2.6, bm, 0, 2.7, 0, cageG);
    for (let i = 0; i < 9; i++) for (const side of [0, 1, 2]) { const a = i / 8 * 2.4 - 1.2; if (side === 0) box(0.07, 2.5, 0.07, bm, a, 1.4, -1.25, cageG, false); if (side === 1) box(0.07, 2.5, 0.07, bm, -1.25, 1.4, a, cageG, false); if (side === 2) box(0.07, 2.5, 0.07, bm, 1.25, 1.4, a, cageG, false); } }
  const cageDoor = new THREE.Group(); cageDoor.position.set(-1.25, 0, 1.25); cageG.add(cageDoor);
  for (let i = 0; i < 9; i++) box(0.07, 2.5, 0.07, std({ color: 0x8A8F99, metalness: 0.7, roughness: 0.3 }), 0.15 + i * 0.28, 1.4, 0, cageDoor, false);
  const cageSign = screen(1.4, 0.7, 280, 140, (g, k, w, h) => { g.fillStyle = "#F4E2B8"; g.fillRect(0, 0, w, h); g.strokeStyle = "#C81E3A"; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8);
    big(g, "PROPERTY OF", w / 2, h * 0.24, h * 0.15, "#1B1410"); big(g, "THE MAYOR", w / 2, h * 0.48, h * 0.2, "#C81E3A"); big(g, "DO NOT OPEN", w / 2, h * 0.78, h * 0.16, "#1B1410"); }, false);
  cageSign.position.set(1.25, 1.9, 0.1); cageDoor.add(cageSign); cageSign.userData.set("x");
  const tearMach = new THREE.Group(); tearMach.position.set(FX + 3.6, 0, -3); fact.add(tearMach);
  { const mm = std({ color: 0x4A5363, metalness: 0.7, roughness: 0.35 }); box(2, 3.4, 2, mm, 0, 1.7, 0, tearMach); const tank = add(new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.6, 2.4, 16), basic({ color: 0x7FE8FF, transparent: true, opacity: 0.6, toneMapped: false })), tearMach, false, false); tank.position.set(0, 4.6, 0);
    const pipe = box(2.6, 0.2, 0.2, mm, -1.9, 0.4, 0, tearMach); }
  const machScreen = screen(1.6, 0.6, 320, 120, (g, k, w, h) => { g.fillStyle = "#06120D"; g.fillRect(0, 0, w, h); glowText(g, "TOWN POWER: 100%", w / 2, h / 2 + 3, h * 0.32, "#7FE8FF"); });
  machScreen.position.set(0, 2.4, 1.01); tearMach.add(machScreen); machScreen.userData.set("x");
  const tears = []; for (let i = 0; i < 16; i++) { const d = add(new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), basic({ color: 0x9FF0FF, toneMapped: false })), fact, false, false); d.userData = { o: i / 16 }; tears.push(d); }
  const factBlue = new THREE.PointLight(0x7FE8FF, 0, 16, 1.4); factBlue.position.set(FX, 3, -1); fact.add(factBlue);
  const factMoon = new THREE.PointLight(0x8FA6FF, 0, 30, 1.2); factMoon.position.set(FX - 4, 7, 3); fact.add(factMoon);
  // =================== MONSTER ===================
  const furT = (base, seed) => tex(128, 128, seed, (g, r, w, h) => { g.fillStyle = typeof base === "number" ? "#" + base.toString(16).padStart(6, "0") : base; g.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { const x = r() * w, y = r() * h; g.strokeStyle = r() > 0.5 ? "rgba(255,255,255,0.18)" : "rgba(0,0,0,0.2)"; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 4, y + 6 + r() * 6); g.stroke(); } }, [2, 2]);
  function makeMonster(col, belly) {
    const root = new THREE.Group(); scene.add(root); const fm = std({ map: furT(col, col % 97) }), bm = std({ map: furT(belly, belly % 89) });
    const body = new THREE.Group(); body.position.y = 1.1; root.add(body);
    box(1.8, 1.6, 1.4, fm, 0, 0, 0, body); box(1.3, 1.1, 0.1, bm, 0, -0.15, 0.71, body);
    const head = new THREE.Group(); head.position.y = 1.35; body.add(head); box(1.9, 1.3, 1.5, fm, 0, 0, 0, head);
    for (const sx of [-1, 1]) { const ear = add(new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.8, 4), fm), head); ear.position.set(sx * 0.7, 0.9, -0.1); ear.rotation.z = -sx * 0.35;
      const horn = add(new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.45, 6), std({ color: 0xF4EBD0 })), head); horn.position.set(sx * 0.35, 0.85, 0.2); }
    const eyes = []; for (const sx of [-1, 1]) { const w = add(new THREE.Mesh(new THREE.SphereGeometry(0.3, 16, 12), std({ color: 0xFFFFFF, emissive: 0xFFF4C0, emissiveIntensity: 0 })), head, false, false); w.position.set(sx * 0.45, 0.12, 0.66); w.scale.z = 0.5;
      const pu = add(new THREE.Mesh(new THREE.SphereGeometry(0.15, 12, 10), basic({ color: 0x111111 })), head, false, false); pu.position.set(sx * 0.45, 0.1, 0.79); pu.scale.z = 0.4;
      const hi = add(new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), basic({ color: 0xFFFFFF })), head, false, false); hi.position.set(sx * 0.45 - 0.06, 0.18, 0.84); eyes.push(w); }
    const mouth = box(0.6, 0.12, 0.05, basic({ color: 0x2A0A10 }), 0, -0.35, 0.76, head, false);
    const teeth = box(0.4, 0.08, 0.05, basic({ color: 0xFFFFFF }), 0, -0.3, 0.78, head, false);
    const arms = []; for (const sx of [-1, 1]) { const a = new THREE.Group(); a.position.set(sx * 1.05, 0.5, 0); body.add(a); box(0.5, 1.3, 0.5, fm, 0, -0.6, 0, a); arms.push(a); }
    const legs = []; for (const sx of [-1, 1]) { const l = new THREE.Group(); l.position.set(sx * 0.5, -0.7, 0); body.add(l); box(0.6, 0.6, 0.6, fm, 0, -0.25, 0.05, l); legs.push(l); }
    const glowE = eyes.map((e) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFFE27A, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); s.scale.set(1.2, 1.2, 1); s.position.copy(e.position); s.position.z += 0.2; head.add(s); s.visible = false; return s; });
    const m = { root, body, head, arms, legs, eyes, glowE, mouth, teeth };
    m.pose = (mode, u) => { arms[0].rotation.set(0, 0, 0.15 + Math.sin(u * 1.6) * 0.05); arms[1].rotation.set(0, 0, -0.15 - Math.sin(u * 1.6) * 0.05); legs.forEach((l) => l.rotation.set(0, 0, 0));
      head.rotation.set(0, Math.sin(u * 0.9) * 0.08, 0); body.position.y = 1.1 + Math.sin(u * 2) * 0.03; mouth.scale.set(1, 1, 1);
      if (mode === "walk") { const s = Math.sin(u * 4); legs[0].rotation.x = s * 0.5; legs[1].rotation.x = -s * 0.5; arms[0].rotation.x = -s * 0.4; arms[1].rotation.x = s * 0.4; body.position.y = 1.1 + Math.abs(Math.cos(u * 4)) * 0.12; body.rotation.z = Math.sin(u * 4) * 0.05; }
      if (mode === "cry") { head.rotation.x = 0.25; body.position.y = 1.1 + Math.sin(u * 18) * 0.02; mouth.scale.set(0.8, 2.2, 1); }
      if (mode === "sneeze") { const q = Math.sin(clamp(u * 2.4, 0, Math.PI)); head.rotation.x = -0.5 * q + (u > 1.2 ? 0.3 : 0); mouth.scale.set(1.4, 3 * q + 1, 1); }
      if (mode === "roar") { head.rotation.x = -0.25; mouth.scale.set(1.6, 4.5, 1); arms[0].rotation.z = 1.2; arms[1].rotation.z = -1.2; body.position.y = 1.1; }
      if (mode === "hold") { arms[0].rotation.x = -1.3; arms[1].rotation.x = -1.3; arms[0].rotation.z = -0.35; arms[1].rotation.z = 0.35; head.rotation.x = 0.35; }
      if (mode === "wave") { arms[1].rotation.z = -2.6 + Math.sin(u * 6) * 0.35; }
      if (mode === "purr") { head.rotation.z = Math.sin(u * 3) * 0.12; head.rotation.x = 0.3; arms[0].rotation.x = -1.3; arms[1].rotation.x = -1.3; arms[0].rotation.z = -0.35; arms[1].rotation.z = 0.35; } };
    return m; }
  const baby = makeMonster(0xA898FF, 0xE4DEFF), mama = makeMonster(0x9C8CFF, 0xDCD4FF);
  const hearts = []; for (let i = 0; i < 10; i++) { const h = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFF6FB0, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); h.userData = { o: i / 10 }; scene.add(h); hearts.push(h); }
  const babyTears = []; for (let i = 0; i < 8; i++) { const d = add(new THREE.Mesh(new THREE.SphereGeometry(0.04, 8, 6), basic({ color: 0x9FF0FF, toneMapped: false })), scene, false, false); d.userData = { o: i / 8, s: i % 2 ? 1 : -1 }; babyTears.push(d); }


  // =================== ROBOTER-ZWILLING (Video 22) ===================
  const ROB = []; for (let i = 0; i < 32; i++) { const c = makeChar({ shirt: pick(SHIRT), pants: pick([0x2E3A59, 0x22304A, 0x3D3D5C, 0x4A4A4A]), skin: pick(SKIN), hair: pick(["short", "messy", "cap", "long", "pony", "bun"]),
    hairCol: pick(HAIRC), capCol: pick(SHIRT), design: pick([null, "stripe", "star", "hoodie"]) }); ROB.push(c); }
  const zT = (() => { const c = cv(128, 128), g = c.getContext("2d"); big(g, "Z", 64, 70, 110, "#FFFFFF", "#1B3A6B"); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const ZZ = []; for (let i = 0; i < 40; i++) { const z = new THREE.Sprite(new THREE.SpriteMaterial({ map: zT, transparent: true, depthWrite: false })); z.userData = { o: (i * 0.37) % 1 }; scene.add(z); z.visible = false; ZZ.push(z); }
  const SPK = []; for (let i = 0; i < 28; i++) { const m = new THREE.Mesh(new THREE.OctahedronGeometry(0.06, 0), basic({ color: i % 2 ? 0x7FE8FF : 0xFFE27A, toneMapped: false })); m.userData = { a: (i * 2.39) % 6.28, v: 1.2 + (i % 5) * 0.45, o: (i * 0.29) % 1 }; scene.add(m); m.visible = false; SPK.push(m); }
  // Küche: Geburtstagstorte, Müsli
  const cake = new THREE.Group(); cake.position.set(KX + 0.3, 1.05, -0.6); kitchen.add(cake);
  { add(new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.32, 24), std({ color: 0xFFF1F5 })), cake).position.y = 0.16;
    add(new THREE.Mesh(new THREE.CylinderGeometry(0.43, 0.43, 0.07, 24), std({ color: 0xFF5FA2 })), cake).position.y = 0.3;
    for (let i = 0; i < 10; i++) { const a = i / 10 * 6.28; box(0.03, 0.16, 0.03, std({ color: [0x3A86FF, 0xFFBE0B, 0x06D6A0][i % 3] }), Math.cos(a) * 0.28, 0.42, Math.sin(a) * 0.28, cake, false);
      const fl = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFFC060, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); fl.scale.set(0.14, 0.18, 1); fl.position.set(Math.cos(a) * 0.28, 0.55, Math.sin(a) * 0.28); cake.add(fl); } }
  for (let i = 0; i < 14; i++) box(0.05, 0.03, 0.05, std({ color: [0xFFBE0B, 0xFB5607, 0x8338EC, 0x06D6A0][i % 4] }), KX - 0.6 + ((i * 37) % 9 - 4) * 0.04, 1.26, -0.7 + ((i * 53) % 9 - 4) * 0.04, kitchen, false);
  // Zimmer: Wecker 3:00
  const clockBox = new THREE.Group(); clockBox.position.set(RX - 0.8, 0.9, -3.05); room.add(clockBox); box(0.56, 0.3, 0.22, std({ color: 0x222222 }), 0, 0, -0.12, clockBox, false);
  const clockR = screen(0.5, 0.26, 256, 132, (g, k, w, h) => { g.fillStyle = "#0A0A0A"; g.fillRect(0, 0, w, h); glowText(g, k === "312" ? "3:12" : k === "1201" ? "12:01" : k === "1159" ? "11:59" : "3:00", w / 2, h / 2 + 4, h * 0.62, "#FF3B3B"); }); clockR.position.z = 0.0; clockBox.add(clockR); clockR.userData.set("x");
  const clockL = new THREE.PointLight(0xFF3030, 0, 3, 1.5); clockL.position.set(0, 0.1, 0.3); clockBox.add(clockL);
  // Handy mit Nachrichten an Mia
  const msgPhone = new THREE.Group(); scene.add(msgPhone); box(0.36, 0.64, 0.05, std({ color: 0x111111, roughness: 0.3 }), 0, 0, 0, msgPhone, false);
  const msgScr = screen(0.32, 0.58, 256, 464, (g, k, w, h) => { g.fillStyle = "#F2F2F7"; g.fillRect(0, 0, w, h); g.fillStyle = "#8338EC"; g.fillRect(0, 0, w, 70); big(g, "MIA", w / 2, 38, 36, "#FFFFFF");
    const bub = (t, y) => { g.fillStyle = "#3A86FF"; g.beginPath(); g.roundRect(w * 0.26, y, w * 0.68, 56, 18); g.fill(); big(g, t, w * 0.6, y + 29, 28, "#FFFFFF"); };
    bub("hey?", 100); bub("you ok??", 172); bub("MIA???", 244); big(g, "Delivered", w * 0.74, 322, 22, "#8A8A99"); big(g, "NO REPLY", w / 2, 404, 34, "#FF4D5E"); });
  msgScr.position.z = 0.03; msgPhone.add(msgScr); msgScr.userData.set("x"); msgPhone.visible = false;
  // Test "A+"
  const testP = screen(0.6, 0.8, 240, 320, (g, k, w, h) => { g.fillStyle = "#FFFFFF"; g.fillRect(0, 0, w, h); g.fillStyle = "#B8C0CC"; for (let y = 90; y < h - 20; y += 26) g.fillRect(20, y, w - 40, 3);
    big(g, "TEST", w / 2, 42, 36, "#1B1410"); glowText(g, "A+", w / 2, h * 0.58, 130, "#E63946"); }, false); scene.add(testP); testP.userData.set("x"); testP.visible = false;
  // Schule: Klassenzimmer
  const chalk = screen(5, 2.2, 600, 264, (g, k, w, h) => { g.fillStyle = "#1F3B2C"; g.fillRect(0, 0, w, h); g.strokeStyle = "#8A5A2B"; g.lineWidth = 16; g.strokeRect(0, 0, w, h);
    big(g, "MATH TEST", w / 2, h * 0.3, 52, "#F4F4F4"); big(g, "2 + 2 = 4", w / 2, h * 0.64, 60, "#FFE27A"); }, false);
  chalk.position.set(-2.5, 2.3, SCZ - 0.9); school.add(chalk); chalk.userData.set("x"); box(5.2, 2.4, 0.1, woodM, -2.5, 2.3, SCZ - 0.97, school, false);
  for (const xx of [-4.6, -0.4]) box(0.12, 1.2, 0.12, woodM, xx, 0.6, SCZ - 0.97, school);
  const DESKS = []; for (const z of [1.2, 3.0, 4.8]) for (const x of [-4.5, -2.5, -0.5]) { box(1.2, 0.08, 0.7, woodM, x, 0.95, SCZ + z, school); box(0.08, 0.95, 0.6, woodM, x - 0.5, 0.47, SCZ + z, school, false);
    box(0.08, 0.95, 0.6, woodM, x + 0.5, 0.47, SCZ + z, school, false); box(0.6, 0.06, 0.5, woodM, x, 0.5, SCZ + z + 0.75, school); DESKS.push([x, SCZ + z + 0.75]); }
  // Stadion: Bühne, Mikrofon, Banner, Ball
  stadium.traverse((o) => { if (o.material === safeM) o.visible = false; }); safeDoor.visible = false; hoop.visible = false; crack.visible = false;
  const mic = new THREE.Group(); mic.position.set(SX, 0.8, -4.6); stadium.add(mic);
  box(0.06, 1.5, 0.06, std({ color: 0x2B2B33, metalness: 0.7 }), 0, 0.75, 0, mic, false); add(new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.32, 0.05, 16), std({ color: 0x2B2B33 })), mic).position.y = 0.03;
  const micHead = new THREE.Group(); micHead.position.y = 1.55; mic.add(micHead); add(new THREE.Mesh(new THREE.SphereGeometry(0.11, 14, 10), std({ color: 0x3A3F4B, metalness: 0.6, roughness: 0.4 })), micHead, false, false);
  box(0.07, 0.28, 0.07, std({ color: 0x111111 }), 0, -0.17, 0, micHead, false);
  const handMic = micHead.clone(); scene.add(handMic); handMic.visible = false;
  const stageBanner = screen(6, 1.2, 600, 120, (g, k, w, h) => { g.fillStyle = "#08122A"; g.fillRect(0, 0, w, h); glowText(g, "ROBOT DAY", w / 2, h / 2 + 4, h * 0.6, "#5CE1FF"); });
  stageBanner.position.set(SX, 2.9, -8.05); stadium.add(stageBanner); stageBanner.userData.set("x"); for (const xx of [-3.1, 3.1]) box(0.15, 3.6, 0.15, std({ color: 0x2B2B33 }), SX + xx, 1.8, -8.15, stadium);
  const sBall = add(new THREE.Mesh(new THREE.IcosahedronGeometry(0.24, 1), std({ color: 0xFFFFFF, flatShading: true })), stadium); sBall.visible = false;
  // Fabrik innen: Riesenbildschirm, Glasraum, Schach, Kisten
  const fScreen = screen(10, 5.6, 1000, 560, (g, k, w, h) => drawBillboard(g, k, w, h)); fScreen.position.set(FX - 3, 4.6, -7.5); fact.add(fScreen);
  box(10.4, 6.0, 0.2, std({ color: 0x15121C }), FX - 3, 4.6, -7.68, fact, false);
  const fsLight = new THREE.PointLight(0x7FD8FF, 0, 22, 1.2); fsLight.position.set(FX - 3, 4, -5.5); fact.add(fsLight);
  const GX = FX + 3.5;
  const glassM = new THREE.MeshPhysicalMaterial({ color: 0xBFEFFF, transparent: true, opacity: 0.16, roughness: 0.05, metalness: 0, depthWrite: false, side: THREE.DoubleSide });
  const glassG = new THREE.Group(); fact.add(glassG);
  { const frameM = std({ color: 0x3A3F4B, metalness: 0.7, roughness: 0.3 });
    const p1 = new THREE.Mesh(new THREE.PlaneGeometry(7.3, 5), glassM); p1.rotation.y = Math.PI / 2; p1.position.set(GX, 2.5, -4.15); glassG.add(p1);
    const p2 = new THREE.Mesh(new THREE.PlaneGeometry(2.5, 5), glassM); p2.rotation.y = Math.PI / 2; p2.position.set(GX, 2.5, 2.75); glassG.add(p2);
    const p3 = new THREE.Mesh(new THREE.PlaneGeometry(7.3, 5), glassM); p3.position.set(GX + 3.65, 2.5, 4); glassG.add(p3);
    for (const z of [-7.8, -4.2, -0.5, 1.5, 4]) box(0.14, 5, 0.14, frameM, GX, 2.5, z, glassG, false);
    box(0.14, 0.14, 11.8, frameM, GX, 5, -1.9, glassG, false); box(0.14, 0.14, 11.8, frameM, GX, 0.07, -1.9, glassG, false);
    for (const x of [GX + 3.65, GX + 7.3]) box(0.14, 5, 0.14, frameM, x, 2.5, 4, glassG, false); box(7.3, 0.14, 0.14, frameM, GX + 3.65, 5, 4, glassG, false);
    const rug = add(new THREE.Mesh(new THREE.PlaneGeometry(7.3, 11.8), std({ color: 0x4A3A8E })), glassG, false, true); rug.rotation.x = -Math.PI / 2; rug.position.set(GX + 3.65, 0.02, -1.9);
    for (const [x, z, c] of [[GX + 2, 0.5, 0xFF4D8D], [GX + 5.2, -0.8, 0x3A86FF], [GX + 6.8, -6.2, 0xFFBE0B]]) { const bb = add(new THREE.Mesh(new THREE.SphereGeometry(0.55, 14, 10), std({ color: c })), glassG); bb.scale.y = 0.6; bb.position.set(x, 0.3, z); } }
  const gDoors = [0, 1].map(() => { const d = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 5), glassM); d.rotation.y = Math.PI / 2; glassG.add(d);
    const fr = box(0.1, 5, 0.1, std({ color: 0x5CE1FF, emissive: 0x2A8AB0 }), 0, 0, 0, glassG, false); d.userData.fr = fr; return d; });
  const TVS = []; for (let i = 0; i < 3; i++) { const tvm = screen(2.0, 1.15, 400, 230, (g, k, w, h) => drawBillboard(g, k, w, h)); tvm.position.set(GX + 1.4 + i * 2.3, 1.7, -7.55); glassG.add(tvm);
    box(2.1, 1.25, 0.12, std({ color: 0x111111 }), GX + 1.4 + i * 2.3, 1.7, -7.66, glassG, false); TVS.push(tvm); }
  const gLight = new THREE.PointLight(0xC8A8FF, 0, 12, 1.3); gLight.position.set(GX + 3.6, 3.8, -2); glassG.add(gLight);
  const tvLight = new THREE.PointLight(0x7FE8FF, 0, 9, 1.4); tvLight.position.set(GX + 3.6, 1.8, -6.0); glassG.add(tvLight);
  const chessG = new THREE.Group(); chessG.position.set(GX + 5.8, 0, 1.9); glassG.add(chessG);
  { const chessT = tex(128, 128, 91, (g) => { for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = (x + y) % 2 ? "#2B1A10" : "#F4E7C8"; g.fillRect(x * 16, y * 16, 16, 16); } });
    box(1.0, 0.7, 1.0, woodM, 0, 0.35, 0, chessG); const brd = add(new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.8), std({ map: chessT })), chessG, false, false); brd.rotation.x = -Math.PI / 2; brd.position.y = 0.711;
    for (let i = 0; i < 10; i++) { const pc = add(new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.05, 0.13, 8), std({ color: i % 2 ? 0x1A1A1A : 0xFFFFFF })), chessG); pc.position.set(-0.3 + (i % 5) * 0.15, 0.78, i < 5 ? -0.25 : 0.25); }
    box(0.6, 0.08, 0.6, woodM, 0.9, 0.5, 0, chessG); box(0.6, 0.08, 0.6, woodM, -0.9, 0.5, 0, chessG); }
  for (const [x, z, sz] of [[FX - 8.2, 6.6, 1.4], [FX - 6.8, 7.4, 1.0], [FX - 8.4, 5.0, 1.0]]) box(sz, sz, sz, std({ map: woodT, color: 0xC09060 }), x, sz / 2, z, fact);
  // Eisdiele (Laden an der Straße)
  const icSign = screen(3, 0.8, 384, 102, (g, k, w, h) => { g.fillStyle = k === "ice" ? "#FFE3EE" : "#EAF6FF"; g.fillRect(0, 0, w, h); glowText(g, k === "ice" ? "ICE CREAM" : k === "mirrors" ? "OLD MIRRORS" : "DR. SMILE", w / 2, h / 2 + 3, h * 0.6, k === "ice" ? "#FF4D8D" : "#2B7BE4"); }); icSign.position.set(0, 5.4, 0.22); shop.add(icSign);
  const counter = new THREE.Group(); shop.add(counter); box(3.2, 1.1, 0.8, std({ color: 0xFFB3CF }), 0, 0.55, 1.9, counter); box(3.4, 0.1, 0.9, std({ color: 0xFFFFFF }), 0, 1.13, 1.9, counter);
  const mkCone = (col) => { const g = new THREE.Group(); const cn = add(new THREE.Mesh(new THREE.ConeGeometry(0.11, 0.32, 10), std({ color: 0xD9A05B })), g); cn.rotation.x = Math.PI; cn.position.y = -0.08;
    add(new THREE.Mesh(new THREE.SphereGeometry(0.13, 12, 10), std({ color: col })), g).position.y = 0.12; return g; };
  for (let i = 0; i < 4; i++) { const cn = mkCone([0xFF8FB8, 0xFFF3C4, 0x7A4A2A, 0x9FE8C8][i]); cn.position.set(-1.1 + i * 0.7, 1.35, 1.9); counter.add(cn); }
  const coneH = mkCone(0xFF8FB8); scene.add(coneH); coneH.visible = false;


  // =================== SPIEL-INSEL (Video 23) ===================
  const SBX = 2400, DMX = 2600, FDX = 2900, TWX = 3250, GBX = 3550, AIR = 3850;
  const PL = []; { const nums = ["101", "199", "212", "240", "278", "322", "069", "070", "111", "250", "333", "377", "390", "402", "418", "123", "286", "305", "344", "429", "011", "040", "096", "151", "187", "222", "262", "300"];
    nums.forEach((n) => PL.push(makeChar(TRK(n, { hair: pick(["short", "messy", "long", "pony", "bun", "bald", "short"]), hairCol: pick([0x15121C, 0x2B1A10, 0x3A2214, 0x15121C, 0x6B6B6B]), skin: pick([0xF0C9A0, 0xE8B98A, 0xF1C27D, 0xE0AC69, 0xD8A06A]) })))); }
  // U-Bahn (x = 2400)
  const subway = new THREE.Group(); scene.add(subway);
  const tileWT = tex(128, 128, 111, (g, r, w, h) => { g.fillStyle = "#E9EEF2"; g.fillRect(0, 0, w, h); g.strokeStyle = "#BFC7CF"; g.lineWidth = 3; for (let i = 0; i <= w; i += 32) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke(); } }, [10, 3]);
  { const f = add(new THREE.Mesh(new THREE.PlaneGeometry(22, 8), std({ color: 0x9AA0A8, roughness: 0.5 })), subway, false, true); f.rotation.x = -Math.PI / 2; f.position.set(SBX, 0, 0);
    box(22, 0.05, 0.4, basic({ color: 0xF2C230 }), SBX, 0.03, 3.5, subway, false);
    const pit = add(new THREE.Mesh(new THREE.PlaneGeometry(22, 7), std({ color: 0x2A2A2E })), subway, false, true); pit.rotation.x = -Math.PI / 2; pit.position.set(SBX, -1.2, 7.5);
    box(22, 1.2, 0.2, std({ color: 0x6A6E76 }), SBX, -0.6, 4, subway); for (const z of [6, 8]) box(22, 0.15, 0.15, std({ color: 0x8A8F99, metalness: 0.8, roughness: 0.3 }), SBX, -1.05, z, subway, false);
    box(22, 5, 0.3, std({ map: tileWT }), SBX, 2.5, -4.1, subway); box(22, 0.3, 12, std({ color: 0x3A3F4B }), SBX, 5, 2, subway, false);
    for (const x of [-7, 0, 7]) { box(0.6, 5, 0.6, std({ color: 0xD8DDE2 }), SBX + x, 2.5, -1.5, subway); box(4, 0.08, 0.3, basic({ color: 0xFFFFFF, toneMapped: false }), SBX + x, 4.82, 1.5, subway, false); }
    box(2.4, 0.12, 0.6, std({ color: 0x8A5A2B }), SBX - 3.2, 0.48, -3.3, subway); for (const x of [-1, 1]) box(0.1, 0.48, 0.5, std({ color: 0x555555 }), SBX - 3.2 + x, 0.24, -3.3, subway, false);
    const ad = screen(4, 1.6, 500, 200, (g, k, w, h) => { g.fillStyle = "#103A6E"; g.fillRect(0, 0, w, h); big(g, "LINE 2", w * 0.25, h * 0.5, h * 0.36, "#5CF08C"); big(g, "→ GANGNAM", w * 0.68, h * 0.5, h * 0.22, "#FFFFFF"); }); ad.position.set(SBX + 3.5, 2.6, -3.94); subway.add(ad); ad.userData.set("x");
    const train = new THREE.Group(); train.position.set(SBX - 4, -0.3, 7); subway.add(train); box(14, 3.2, 3, std({ color: 0xC9CED6, metalness: 0.5, roughness: 0.35 }), 0, 1.6, 0, train); box(14.1, 0.4, 3.05, std({ color: 0x2BA84A }), 0, 1.0, 0, train, false);
    for (let i = 0; i < 5; i++) box(1.6, 1.0, 0.05, darkWin, -5.6 + i * 2.8, 2.2, -1.53, train, false); }
  const subL = new THREE.PointLight(0xFFFFFF, 0, 22, 1.2); subL.position.set(SBX, 4.2, 0.5); subway.add(subL);
  const ddakji = new THREE.Group(); ddakji.position.set(SBX, 0.04, 1.0); subway.add(ddakji); box(0.4, 0.06, 0.4, std({ color: 0x2B6BE4 }), -0.25, 0, 0, ddakji, false); box(0.4, 0.06, 0.4, std({ color: 0xE63946 }), 0.3, 0, 0.15, ddakji, false).rotation.y = 0.5;
  // Karte (Kreis, Dreieck, Quadrat)
  const sqCard = screen(0.56, 0.34, 336, 204, (g, k, w, h) => { g.fillStyle = "#D8C3A0"; g.fillRect(0, 0, w, h); g.strokeStyle = "#1B1410"; g.lineWidth = 9;
    g.beginPath(); g.arc(w * 0.25, h * 0.5, h * 0.2, 0, 6.3); g.stroke(); g.beginPath(); g.moveTo(w * 0.5, h * 0.3); g.lineTo(w * 0.6, h * 0.7); g.lineTo(w * 0.4, h * 0.7); g.closePath(); g.stroke(); g.strokeRect(w * 0.68, h * 0.3, h * 0.4, h * 0.4);
    if (k === "001") { g.fillStyle = "#1B1410"; g.font = "bold 30px sans-serif"; g.textAlign = "center"; g.fillText("001", w / 2, h * 0.93); } }, false);
  scene.add(sqCard); sqCard.visible = false;
  // Schlafsaal mit Stockbetten + Sparschwein (x = 2600)
  const dorm = new THREE.Group(); scene.add(dorm);
  { const f = add(new THREE.Mesh(new THREE.PlaneGeometry(30, 26), std({ color: 0x8E9A93 })), dorm, false, true); f.rotation.x = -Math.PI / 2; f.position.set(DMX, 0, 0);
    const wm = std({ color: 0xB9D2CC }); box(30, 16, 0.3, wm, DMX, 8, -13, dorm); box(0.3, 16, 26, wm, DMX - 15, 8, 0, dorm); box(0.3, 16, 26, wm, DMX + 15, 8, 0, dorm);
    const BEDS = []; for (let c = 0; c < 12; c++) for (let l = 0; l < 5; l++) BEDS.push([DMX - 12.6 + c * 2.3, 0.7 + l * 2.0, -11.6, 0]);
    for (const sx of [-1, 1]) for (let c = 0; c < 7; c++) for (let l = 0; l < 5; l++) BEDS.push([DMX + sx * 13.6, 0.7 + l * 2.0, -7.5 + c * 2.3, 1]);
    const frame = new THREE.InstancedMesh(new THREE.BoxGeometry(1.1, 0.14, 2.1), std({ color: 0xEDEDED }), BEDS.length), matt = new THREE.InstancedMesh(new THREE.BoxGeometry(1.0, 0.16, 1.9), std({ color: 0xF8F4EA }), BEDS.length);
    const post = new THREE.InstancedMesh(new THREE.BoxGeometry(0.09, 10, 0.09), std({ color: 0xDADADA }), 12 * 2 + 14 * 2); let pk = 0; const dm = new THREE.Object3D();
    BEDS.forEach(([x, y, z, rot], i) => { dm.position.set(x, y, z); dm.rotation.set(0, rot ? Math.PI / 2 : 0, 0); dm.updateMatrix(); frame.setMatrixAt(i, dm.matrix); dm.position.y = y + 0.15; dm.updateMatrix(); matt.setMatrixAt(i, dm.matrix);
      if (y < 1) { for (const o of [-0.52, 0.52]) { if (pk >= post.count) break; if (rot) dm.position.set(x + o * 0, 5, z + o); else dm.position.set(x + o, 5, z - 1.0); dm.rotation.set(0, 0, 0); dm.updateMatrix(); post.setMatrixAt(pk++, dm.matrix); } } });
    [frame, matt, post].forEach((m) => { m.castShadow = true; m.receiveShadow = true; dorm.add(m); }); }
  const piggy = new THREE.Group(); piggy.position.set(DMX, 13.5, -2); dorm.add(piggy);
  const pigGlass = new THREE.MeshPhysicalMaterial({ color: 0xFFE7A0, transparent: true, opacity: 0.28, roughness: 0.05, metalness: 0.1, depthWrite: false, side: THREE.DoubleSide });
  { const b = new THREE.Mesh(new THREE.SphereGeometry(2.3, 28, 20), pigGlass); b.scale.set(1.35, 1, 1); piggy.add(b); const sn = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, 0.6, 20), pigGlass); sn.rotation.z = Math.PI / 2; sn.position.set(3.2, 0, 0); piggy.add(sn);
    for (const sz of [-1, 1]) { const e = new THREE.Mesh(new THREE.ConeGeometry(0.5, 0.9, 4), pigGlass); e.position.set(2.0, 1.9, sz * 0.8); piggy.add(e); for (const sx of [-1.4, 1.4]) { const lg = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 1.0, 12), pigGlass); lg.position.set(sx, -2.3, sz * 1.0); piggy.add(lg); } }
    box(0.08, 6, 0.08, std({ color: 0x777777, metalness: 0.8 }), 0, 5.2, 0, piggy, false); }
  const money = box(4.6, 1, 2.8, std({ color: 0x4CAF50, emissive: 0x1F5A20, emissiveIntensity: 0.4 }), 0, 0, 0, piggy, false);
  const pigGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFFD45A, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); pigGlow.scale.set(7, 5, 1); piggy.add(pigGlow);
  const pigL = new THREE.SpotLight(0xFFE0A0, 0, 30, 0.5, 0.5, 1.2); pigL.position.set(DMX, 24, 4); pigL.target.position.set(DMX, 13.5, -2); dorm.add(pigL); dorm.add(pigL.target);
  const dormL = new THREE.PointLight(0xEAF4FF, 0, 40, 1.0); dormL.position.set(DMX, 10, 4); dorm.add(dormL);
  const BILLS = []; for (let i = 0; i < 18; i++) { const b = box(0.36, 0.02, 0.18, basic({ color: 0x7FD67F }), 0, 0, 0, piggy, false); b.userData = { o: i / 18, x: (i * 0.37 % 1 - 0.5) * 3, z: (i * 0.61 % 1 - 0.5) * 1.6 }; BILLS.push(b); }
  // Spielfeld mit Puppe (x = 2900)
  const field = new THREE.Group(); scene.add(field);
  const sandT = tex(256, 256, 121, (g, r, w, h) => { g.fillStyle = "#E3C48A"; g.fillRect(0, 0, w, h); speck(g, r, w, h, 2400, ["#D9B97C", "#EBCF98", "#CFAF72"], 1, 4); }, [14, 30]);
  const muralT = tex(512, 256, 122, (g, r, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#5FA8E8"); gr.addColorStop(1, "#BFE3FA"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 9; i++) { const x = r() * w, y = h * (0.15 + r() * 0.45), s = 20 + r() * 30; g.fillStyle = "#FFFFFF"; for (let k = 0; k < 4; k++) { g.beginPath(); g.arc(x + k * s * 0.7, y + (k % 2) * 6, s * (0.7 + (k % 2) * 0.3), 0, 6.3); g.fill(); } } }, [4, 1]);
  { const f = add(new THREE.Mesh(new THREE.PlaneGeometry(44, 96), std({ map: sandT })), field, false, true); f.rotation.x = -Math.PI / 2; f.position.set(FDX, 0, 0);
    const mm = std({ map: muralT }); box(0.4, 16, 96, mm, FDX - 22, 8, 0, field); box(0.4, 16, 96, mm, FDX + 22, 8, 0, field); box(44, 16, 0.4, mm, FDX, 8, -48, field); box(44, 16, 0.4, mm, FDX, 8, 48, field);
    box(44, 0.04, 0.5, basic({ color: 0xD62828 }), FDX, 0.03, -30, field, false); box(44, 0.04, 0.4, basic({ color: 0xFFFFFF }), FDX, 0.03, 34, field, false);
    const tr = add(new THREE.Mesh(new THREE.CylinderGeometry(0.7, 1.0, 9, 10), std({ color: 0x5A4030 })), field); tr.position.set(FDX, 4.5, -42);
    for (let i = 0; i < 7; i++) { const c = add(new THREE.Mesh(new THREE.IcosahedronGeometry(rr(2.4, 3.4), 1), std({ color: [0x2E6B2A, 0x3A7A33, 0x24581F][i % 3], flatShading: true })), field); c.position.set(FDX + rr(-3.5, 3.5), 10 + rr(-1, 2.5), -42 + rr(-2, 2)); } }
  const doll = new THREE.Group(); doll.position.set(FDX, 0, -36); field.add(doll);
  const dollEyes = [];
  { const orange = std({ color: 0xF28C28 }), yel = std({ color: 0xFFD23F }), sk = std({ color: 0xF6D5B8 }), hr = std({ color: 0x15121C, roughness: 0.6 }), wt = std({ color: 0xFFFFFF }), sh = std({ color: 0x222222 });
    for (const sx of [-0.75, 0.75]) { box(0.7, 2.6, 0.7, sk, sx, 1.3, 0, doll); box(0.76, 0.9, 0.76, wt, sx, 0.55, 0, doll); box(0.8, 0.35, 1.2, sh, sx, 0.18, 0.15, doll); }
    const dr = add(new THREE.Mesh(new THREE.CylinderGeometry(1.5, 2.6, 4.0, 4), orange), doll); dr.rotation.y = Math.PI / 4; dr.position.y = 4.6;
    box(2.3, 1.7, 1.7, yel, 0, 7.4, 0, doll); for (const sx of [-1, 1]) { box(0.8, 0.8, 0.9, yel, sx * 1.45, 7.8, 0, doll); box(0.55, 2.2, 0.55, sk, sx * 1.5, 6.3, 0, doll); box(0.35, 1.8, 0.1, orange, sx * 0.7, 7.4, 0.86, doll, false); }
    const dHead = new THREE.Group(); dHead.position.y = 8.2; doll.add(dHead); doll.userData.head = dHead;
    box(3.0, 3.0, 3.0, sk, 0, 1.5, 0, dHead); box(3.3, 3.3, 1.3, hr, 0, 1.75, -1.0, dHead); box(3.3, 0.6, 3.3, hr, 0, 3.15, 0, dHead); box(3.2, 0.7, 0.3, hr, 0, 2.7, 1.55, dHead);
    for (const sx of [-1, 1]) { box(0.35, 2.4, 3.1, hr, sx * 1.62, 1.9, 0, dHead); const pt = add(new THREE.Mesh(new THREE.SphereGeometry(0.75, 14, 10), hr), dHead); pt.position.set(sx * 2.0, 2.0, -0.6); }
    const fc = cv(256, 256), g = fc.getContext("2d"); g.fillStyle = "#1B1410"; g.beginPath(); g.ellipse(84, 118, 16, 22, 0, 0, 6.3); g.ellipse(172, 118, 16, 22, 0, 0, 6.3); g.fill();
    g.fillStyle = "rgba(255,120,140,0.45)"; g.beginPath(); g.ellipse(56, 168, 22, 12, 0, 0, 6.3); g.ellipse(200, 168, 22, 12, 0, 0, 6.3); g.fill(); g.fillStyle = "#C81E3A"; g.beginPath(); g.ellipse(128, 190, 14, 8, 0, 0, 6.3); g.fill();
    const ft = new THREE.CanvasTexture(fc); ft.colorSpace = THREE.SRGBColorSpace; const face = new THREE.Mesh(new THREE.PlaneGeometry(2.9, 2.9), basic({ map: ft, transparent: true })); face.position.set(0, 1.4, 1.51); dHead.add(face);
    for (const sx of [-1, 1]) { const e = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFF2A2A, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); e.scale.set(1.1, 1.1, 1); e.position.set(sx * 0.5, 1.6, 1.7); dHead.add(e); e.visible = false; dollEyes.push(e); } }
  const squidG = new THREE.Group(); field.add(squidG); { const lm = basic({ color: 0xFFFFFF }); const ring = add(new THREE.Mesh(new THREE.RingGeometry(2.6, 2.85, 40), lm), squidG, false, false); ring.rotation.x = -Math.PI / 2; ring.position.set(FDX, 0.04, -9);
    const tri = [[0, -5.5], [3.2, 0.5], [-3.2, 0.5]]; for (let k = 0; k < 3; k++) { const [x1, z1] = tri[k], [x2, z2] = tri[(k + 1) % 3]; const L = Math.hypot(x2 - x1, z2 - z1); const b = box(0.25, 0.03, L, lm, FDX + (x1 + x2) / 2, 0.04, (z1 + z2) / 2 - 1, squidG, false); b.rotation.y = Math.atan2(x2 - x1, z2 - z1); }
    for (const [w, d, x, z] of [[6, 0.25, 0, 1.5], [6, 0.25, 0, 8.5], [0.25, 7, -3, 5], [0.25, 7, 3, 5]]) box(w, 0.03, d, lm, FDX + x, 0.04, z, squidG, false); }
  const fieldL = new THREE.PointLight(0xFFFFFF, 0, 60, 1.0); fieldL.position.set(FDX, 18, 6); field.add(fieldL);
  const RAIN = new THREE.InstancedMesh(new THREE.BoxGeometry(0.02, 0.6, 0.02), basic({ color: 0xBFD8FF, transparent: true, opacity: 0.55 }), 700); RAIN.frustumCulled = false; scene.add(RAIN); RAIN.visible = false;
  const RD = []; { const q = mulberry(131); for (let i = 0; i < 700; i++) RD.push([(q() - 0.5) * 24, q() * 14, (q() - 0.5) * 24, 9 + q() * 5]); }
  // Zuckerwaben (Dalgona)
  const candyT = (k) => tex(256, 256, 141, (g) => { g.fillStyle = "#C9862E"; g.beginPath(); g.arc(128, 128, 122, 0, 6.3); g.fill(); g.fillStyle = "#B87422"; for (let i = 0; i < 40; i++) { g.beginPath(); g.arc(30 + (i * 53) % 200, 30 + (i * 97) % 200, 4, 0, 6.3); g.fill(); }
    g.strokeStyle = "#7A4A16"; g.lineWidth = 7; g.beginPath(); if (k === "umbrella") { g.arc(128, 120, 58, Math.PI, 0); g.moveTo(70, 120); for (let i = 0; i < 4; i++) g.quadraticCurveTo(84 + i * 29, 106, 99 + i * 29, 120); g.moveTo(128, 120); g.lineTo(128, 186); g.arc(116, 186, 12, 0, Math.PI); }
    else if (k === "star") { for (let i = 0; i < 10; i++) { const a = i / 10 * 6.28 - 1.57, rr2 = i % 2 ? 26 : 62; g.lineTo(128 + Math.cos(a) * rr2, 128 + Math.sin(a) * rr2); } g.closePath(); }
    else if (k === "tri") { g.moveTo(128, 64); g.lineTo(188, 172); g.lineTo(68, 172); g.closePath(); } else g.arc(128, 128, 52, 0, 6.3); g.stroke(); });
  const tins = new THREE.Group(); scene.add(tins); ["umbrella", "star", "tri", "circle"].forEach((k, i) => { const tg = new THREE.Group(); tg.position.set((i % 2 - 0.5) * 0.8, 0, (Math.floor(i / 2) - 0.5) * 0.8); tins.add(tg);
    const tn = add(new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.06, 24), std({ color: 0xC8CDD3, metalness: 0.8, roughness: 0.3 })), tg); tn.position.y = 0.03;
    const c = add(new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.03, 28), [std({ color: 0xC9862E }), std({ map: candyT(k) }), std({ color: 0xC9862E })]), tg); c.position.y = 0.075; });
  tins.visible = false; const bigTin = tins.children[0].clone(); scene.add(bigTin); bigTin.visible = false;
  // Türme (Tauziehen, x = 3250, Oberkante y = 0)
  const towers = new THREE.Group(); scene.add(towers);
  { const tm = std({ color: 0x2C6E62, roughness: 0.6 }); box(6, 16, 8, tm, TWX, -8, -9, towers); box(6, 16, 8, tm, TWX, -8, 9, towers);
    const fl = add(new THREE.Mesh(new THREE.PlaneGeometry(80, 80), std({ color: 0x15121C })), towers, false, true); fl.rotation.x = -Math.PI / 2; fl.position.set(TWX, -16, 0);
    for (const z of [-5, 5]) box(6.2, 0.15, 0.3, basic({ color: 0xFFFFFF }), TWX, 0.02, z, towers, false); }
  const tugRope = box(0.16, 0.16, 26, std({ color: 0xC9A06A }), TWX, 1.0, 0, towers); const ropeFlag = box(0.1, 0.5, 0.3, basic({ color: 0xD62828 }), 0, -0.3, 0, tugRope, false);
  const towL = [new THREE.SpotLight(0xFFF2D8, 0, 40, 0.5, 0.6, 1.0), new THREE.SpotLight(0xFFF2D8, 0, 40, 0.5, 0.6, 1.0)];
  towL.forEach((l, k) => { l.position.set(TWX, 14, k ? 10 : -10); l.target.position.set(TWX, 0, k ? 8 : -8); towers.add(l); towers.add(l.target); });
  // Glasbrücke (x = 3550, Oberkante y = 0)
  const glassB = new THREE.Group(); scene.add(glassB);
  const bridgeM = new THREE.MeshPhysicalMaterial({ color: 0xBFEFFF, transparent: true, opacity: 0.38, roughness: 0.05, metalness: 0.1, side: THREE.DoubleSide });
  const PANELS = [];
  { const sm = std({ color: 0x3A3F4B, metalness: 0.7, roughness: 0.3 }); box(5, 1, 4, std({ color: 0x2C6E62 }), GBX, -0.5, 22, glassB); box(5, 1, 4, std({ color: 0x2C6E62 }), GBX, -0.5, -22, glassB);
    for (const x of [-2.0, 0, 2.0]) box(0.16, 0.16, 40, sm, GBX + x, -0.2, 0, glassB, false);
    for (let k = 0; k < 18; k++) { const z = 18.9 - k * 2.2; PANELS.push([-1, 1].map((sx) => { const p = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.1, 1.6), bridgeM); p.position.set(GBX + sx * 1.0, -0.05, z); glassB.add(p); return p; })); box(4.2, 0.12, 0.12, sm, GBX, -0.2, z + 1.1, glassB, false); }
    const fl = add(new THREE.Mesh(new THREE.PlaneGeometry(120, 120), std({ color: 0x0E0C16 })), glassB, false, true); fl.rotation.x = -Math.PI / 2; fl.position.set(GBX, -30, 0); }
  const brL = [0, 1, 2].map((k) => { const l = new THREE.SpotLight(0xEAF4FF, 0, 50, 0.45, 0.6, 1.0); l.position.set(GBX + (k - 1) * 4, 16, 14 - k * 14); l.target.position.set(GBX, 0, 14 - k * 14); glassB.add(l); glassB.add(l.target); return l; });
  const SHARD = []; for (let i = 0; i < 24; i++) { const sm2 = new THREE.Mesh(new THREE.TetrahedronGeometry(0.14, 0), bridgeM); sm2.userData = { a: i * 2.39, v: 0.6 + (i % 4) * 0.3 }; scene.add(sm2); sm2.visible = false; SHARD.push(sm2); }
  // Murmeln
  const marbles = new THREE.Group(); scene.add(marbles); for (let i = 0; i < 9; i++) { const m = add(new THREE.Mesh(new THREE.SphereGeometry(0.07, 14, 10), std({ color: [0xE63946, 0x3A86FF, 0x06D6A0, 0xFFBE0B][i % 4], roughness: 0.1, metalness: 0.2 })), marbles); m.position.set(((i * 37) % 9 - 4) * 0.12, 0.07, ((i * 53) % 7 - 3) * 0.12); }
  marbles.visible = false; const handMarble = add(new THREE.Mesh(new THREE.SphereGeometry(0.09, 16, 12), std({ color: 0x3A86FF, roughness: 0.05, emissive: 0x1A3A8A, emissiveIntensity: 0.6 })), scene); handMarble.visible = false;
  // Krankenhaus-Ständer
  const ivPole = new THREE.Group(); ivPole.position.set(RX - 0.9, 0, -1.6); room.add(ivPole); box(0.05, 2.4, 0.05, std({ color: 0xCCCCCC, metalness: 0.8 }), 0, 1.2, 0, ivPole, false); box(0.3, 0.45, 0.12, std({ color: 0xDFF2FF, transparent: true, opacity: 0.8 }), 0, 2.2, 0, ivPole, false);
  // Flughafen (x = 3850)
  const airport = new THREE.Group(); scene.add(airport);
  { const f = add(new THREE.Mesh(new THREE.PlaneGeometry(26, 18), std({ color: 0xD8DCE2, roughness: 0.25, metalness: 0.1 })), airport, false, true); f.rotation.x = -Math.PI / 2; f.position.set(AIR, 0, 0);
    const tm = add(new THREE.Mesh(new THREE.PlaneGeometry(200, 200), std({ color: 0x6E7480 })), airport, false, true); tm.rotation.x = -Math.PI / 2; tm.position.set(AIR, -0.05, -60);
    for (let i = 0; i <= 8; i++) box(0.25, 8, 0.25, std({ color: 0x2B2F3A }), AIR - 13 + i * 3.25, 4, -9, airport, false); box(26, 0.3, 0.3, std({ color: 0x2B2F3A }), AIR, 8, -9, airport, false);
    const gw = new THREE.Mesh(new THREE.PlaneGeometry(26, 8), new THREE.MeshPhysicalMaterial({ color: 0xCFEFFF, transparent: true, opacity: 0.15, depthWrite: false })); gw.position.set(AIR, 4, -9); airport.add(gw);
    for (let r2 = 0; r2 < 2; r2++) for (let i = 0; i < 5; i++) box(0.8, 0.5, 0.8, std({ color: 0x2B6BE4 }), AIR - 9 + i * 0.95, 0.45, 2 + r2 * 1.6, airport);
    const brd = screen(5, 1.8, 600, 216, (g, k, w, h) => { g.fillStyle = "#0B0F1A"; g.fillRect(0, 0, w, h); big(g, "GATE 9", w * 0.18, h * 0.3, h * 0.2, "#FFD23F"); big(g, "LOS ANGELES", w * 0.62, h * 0.3, h * 0.2, "#FFFFFF");
      glowText(g, "BOARDING", w * 0.5, h * 0.72, h * 0.26, "#5CF08C"); }); brd.position.set(AIR + 4, 4.2, -2); airport.add(brd); brd.userData.set("x"); box(0.08, 3.6, 0.08, std({ color: 0x2B2F3A }), AIR + 4, 7, -2.05, airport, false); }
  const airL = new THREE.PointLight(0xFFFFFF, 0, 30, 1.0); airL.position.set(AIR, 7, 3); airport.add(airL);
  // Grüne Masse (instanziert)
  const NGC = 260, gcBody = new THREE.InstancedMesh(new THREE.BoxGeometry(0.75, 1.1, 0.42), std({ color: TEAL }), NGC), gcHead = new THREE.InstancedMesh(new THREE.BoxGeometry(0.5, 0.5, 0.5), std({ color: 0xF0C9A0 }), NGC),
    gcLeg = new THREE.InstancedMesh(new THREE.BoxGeometry(0.6, 0.9, 0.4), std({ color: TEAL }), NGC); [gcBody, gcHead, gcLeg].forEach((m) => { m.castShadow = true; m.frustumCulled = false; scene.add(m); m.visible = false; });
  { const q = mulberry(151); for (let i = 0; i < NGC; i++) gcHead.setColorAt(i, new THREE.Color([0xF0C9A0, 0xE8B98A, 0xD8A06A, 0xF1C27D][Math.floor(q() * 4)])); }
  function gcLayout(mode, u, t, camP) { const on = !!mode; [gcBody, gcHead, gcLeg].forEach((m) => (m.visible = on)); if (!on) return; const q = mulberry(161);
    for (let i = 0; i < NGC; i++) { const a = q(), b = q(), c = q(); let x, z, ry = Math.PI, down = false, y = 0;
      if (mode === "dorm") { x = DMX + (a - 0.5) * 24; z = -8 + b * 18; ry = c * 6.28; }
      if (mode === "start") { x = FDX + (a - 0.5) * 38; z = 34.5 + b * 9; }
      if (mode === "run") { x = FDX + (a - 0.5) * 38; z = 30 - b * 50; down = c < 0.45 && z < 26; }
      if (mode === "squad") { x = FDX + (a - 0.5) * 30; z = 8 + b * 20; }
      if (camP && Math.hypot(x - camP[0], 1.6 - camP[1], z - camP[2]) < 4.5) { x = -9999; z = -9999; }
      dummy.rotation.set(down ? -Math.PI / 2 : 0, ry, 0);
      if (down) { dummy.position.set(x, 0.25, z); dummy.updateMatrix(); gcBody.setMatrixAt(i, dummy.matrix); dummy.position.set(x, 0.25, z - 0.85); dummy.updateMatrix(); gcHead.setMatrixAt(i, dummy.matrix); dummy.position.set(x, 0.22, z + 0.95); dummy.updateMatrix(); gcLeg.setMatrixAt(i, dummy.matrix); }
      else { dummy.position.set(x, 1.45, z); dummy.updateMatrix(); gcBody.setMatrixAt(i, dummy.matrix); dummy.position.set(x, 2.25, z); dummy.updateMatrix(); gcHead.setMatrixAt(i, dummy.matrix); dummy.position.set(x, 0.45, z); dummy.updateMatrix(); gcLeg.setMatrixAt(i, dummy.matrix); } }
    [gcBody, gcHead, gcLeg].forEach((m) => (m.instanceMatrix.needsUpdate = true)); }

  const bankPhone = new THREE.Group(); scene.add(bankPhone); box(0.36, 0.64, 0.05, std({ color: 0x111111, roughness: 0.3 }), 0, 0, 0, bankPhone, false);
  const bankScr = screen(0.32, 0.58, 256, 464, (g, k, w, h) => { g.fillStyle = "#0E1A2E"; g.fillRect(0, 0, w, h); big(g, "BANK", w / 2, 56, 44, "#FFD23F"); big(g, "BALANCE", w / 2, 170, 30, "#FFFFFF");
    glowText(g, "₩45,600,", w / 2, 240, 42, "#5CF08C"); glowText(g, "000,000", w / 2, 292, 42, "#5CF08C"); big(g, "DEPOSIT ✓", w / 2, 392, 28, "#9FB3C8"); });
  bankScr.position.z = 0.03; bankPhone.add(bankScr); bankScr.userData.set("x"); bankPhone.visible = false;

  const drawBB23 = drawBillboard; drawBillboard = function (g, k, w, h) { if (k !== "eyesdown") return drawBB23(g, k, w, h); g.fillStyle = "#14102A"; g.fillRect(0, 0, w, h);
    glowText(g, "AFTER 9 PM", w / 2, h * 0.2, h * 0.13, "#FFD23F"); big(g, "EYES ON", w / 2, h * 0.45, h * 0.2, "#FFFFFF"); big(g, "THE GROUND", w / 2, h * 0.68, h * 0.2, "#FFFFFF"); big(g, "DO NOT LOOK UP", w / 2, h * 0.88, h * 0.09, "#FF4D5E");
    g.strokeStyle = "#FFD23F"; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10); };
  const drawShop23 = drawShopSign; drawShopSign = function (g, k, w, h) { if (k !== "mirrors") return drawShop23(g, k, w, h); g.fillStyle = "#1A1A22"; g.fillRect(0, 0, w, h); glowText(g, "MIRRORS", w / 2, h / 2 + 3, h * 0.55, "#CFE0FF"); };

  // =================== MOND-STADT (Video 24) ===================
  const MSX = 4200, RFX = 4500;
  const MOONP = new THREE.Vector3(35, 120, -200), MOONR = new THREE.Vector3(RFX + 35, 120, -200);
  // Skyline (instanziert, leuchtende Fenster)
  const facT = tex(64, 128, 171, (g, r, w, h) => { g.fillStyle = "#1A2236"; g.fillRect(0, 0, w, h); for (let y = 4; y < h - 4; y += 8) for (let x = 4; x < w - 4; x += 8) { const on = r() < 0.45; g.fillStyle = on ? ["#FFD98A", "#FFE9B8", "#FFC870", "#BFE3FF"][Math.floor(r() * 4)] : "#0E1424"; g.fillRect(x, y, 5, 5); } }, [2, 4]);
  const skyMat = std({ map: facT, emissive: 0xFFFFFF, emissiveMap: facT, emissiveIntensity: 1.0, roughness: 0.8 });
  function skyline(cx, cz, r0, r1, n, y0, seed, zr) { const m = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), skyMat, n); const q = mulberry(seed); const d = new THREE.Object3D(); let k = 0;
    while (k < n) { const x = cx + (q() - 0.5) * r1 * 2, z = cz + (q() - 0.5) * r1 * 2; if (Math.abs(x - cx) < r0 && Math.abs(z - cz) < (zr || r0 * 1.6)) continue; const w = 6 + q() * 8, hh = 14 + q() * q() * 70, dd = 6 + q() * 8;
      d.position.set(x, y0 + hh / 2, z); d.scale.set(w, hh, dd); d.updateMatrix(); m.setMatrixAt(k++, d.matrix); } m.receiveShadow = false; scene.add(m); return m; }
  const skyStreet = skyline(0, -10, 17, 95, 170, -0.5, 181, 70), skyRoof = skyline(RFX, 0, 12, 90, 170, -40, 191);
  // Mond mit Gesicht
  function makeMoon(R) { const g = new THREE.Group(); scene.add(g);
    const crT = tex(256, 128, 201, (c, r, w, h) => { c.fillStyle = "#EDE8D2"; c.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) { c.fillStyle = `rgba(150,140,110,${0.15 + r() * 0.25})`; c.beginPath(); c.arc(r() * w, r() * h, 3 + r() * 12, 0, 6.3); c.fill(); } });
    add(new THREE.Mesh(new THREE.SphereGeometry(R, 40, 28), basic({ map: crT, fog: false })), g, false, false);
    const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xCFE0FF, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false, toneMapped: false })); glow.scale.set(R * 4.2, R * 4.2, 1); g.add(glow);
    const face = screen(R * 1.7, R * 1.7, 512, 512, (c, k, w, h) => { c.clearRect(0, 0, w, h); c.lineCap = "round";
      if (k === "sleep") { c.strokeStyle = "#6E6A58"; c.lineWidth = 16; for (const x of [170, 342]) { c.beginPath(); c.arc(x, 210, 62, 0.15 * Math.PI, 0.85 * Math.PI); c.stroke(); } c.beginPath(); c.arc(256, 330, 40, 0.2 * Math.PI, 0.8 * Math.PI); c.stroke(); return; }
      for (const x of [170, 342]) { c.save(); c.shadowColor = "#BFE8FF"; c.shadowBlur = 50; c.fillStyle = "#FFFFFF"; c.beginPath(); c.ellipse(x, 220, k === "scream" ? 64 : 76, k === "scream" ? 48 : 84, 0, 0, 6.3); c.fill(); c.restore();
        c.fillStyle = "#0A0A10"; c.beginPath(); c.arc(x, k === "look" ? 250 : 232, k === "scream" ? 8 : 13, 0, 6.3); c.fill(); c.strokeStyle = "rgba(160,20,30,0.35)"; c.lineWidth = 3; for (let v = 0; v < 6; v++) { const a = v * 1.05; c.beginPath(); c.moveTo(x + Math.cos(a) * 74, 220 + Math.sin(a) * 80); c.lineTo(x + Math.cos(a + 0.2) * 40, 220 + Math.sin(a + 0.2) * 44); c.stroke(); } c.strokeStyle = "#4A4636"; c.lineWidth = 10; c.beginPath(); c.ellipse(x, 220, k === "scream" ? 66 : 80, k === "scream" ? 50 : 88, 0, 0, 6.3); c.stroke(); }
      if (k === "scream") { c.fillStyle = "#0A0A10"; c.beginPath(); c.ellipse(256, 380, 70, 80, 0, 0, 6.3); c.fill(); } else { c.strokeStyle = "#4A4636"; c.lineWidth = 12; c.beginPath(); c.moveTo(210, 370); c.lineTo(302, 370); c.stroke(); } });
    face.material.fog = false; face.material.transparent = true; face.material.depthWrite = false; face.position.z = R * 1.02; g.add(face);
    g.userData = { face, glow, R }; return g; }
  const moonM = makeMoon(30), moon2M = makeMoon(26);
  // Lichtstrahl (Kegel + Lichtkreis + Spot)
  const beamT = tex(16, 128, 211, (c, r, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "rgba(255,255,255,0.15)"); gr.addColorStop(0.6, "rgba(255,255,255,0.7)"); gr.addColorStop(1, "rgba(255,255,255,1)"); c.fillStyle = gr; c.fillRect(0, 0, w, h); });
  function makeBeam(col) { const gm = new THREE.CylinderGeometry(2.0, 8.5, 1, 40, 1, true); gm.translate(0, -0.5, 0); const m = new THREE.Mesh(gm, new THREE.MeshBasicMaterial({ map: beamT, color: col, transparent: true, opacity: 0.42, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false, toneMapped: false }));
    scene.add(m); m.visible = false; const pool = new THREE.Mesh(new THREE.CircleGeometry(8.5, 40), new THREE.MeshBasicMaterial({ map: GLOW, color: col, transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
    pool.rotation.x = -Math.PI / 2; scene.add(pool); pool.visible = false; const sp = new THREE.SpotLight(col, 0, 0, 0.06, 0.4, 0); scene.add(sp); scene.add(sp.target); return { m, pool, sp }; }
  const BEAM = makeBeam(0xD8EEFF), BEAM2 = makeBeam(0xFFFFFF); const vUp = new THREE.Vector3(0, -1, 0), vD = new THREE.Vector3();
  function setBeam(B, on, from, to, k) { B.m.visible = on; B.pool.visible = on && !!k; B.sp.intensity = on ? (k || 0) : 0; if (!on) return; vD.subVectors(to, from); const L = vD.length(); B.m.position.copy(from); B.m.scale.set(1, L, 1);
    B.m.quaternion.setFromUnitVectors(vUp, vD.normalize()); B.pool.position.set(to.x, to.y + 0.06, to.z); B.sp.position.copy(from); B.sp.target.position.copy(to); B.sp.angle = Math.atan(8.5 / L) * 1.15; }
  // Sirenen, Straßenlampen-Glühen, Polizeiautos
  const SIRENS = []; for (const [x, z] of [[-4.9, -1], [4.9, 8]]) { const g = new THREE.Group(); g.position.set(x, 0, z); street.add(g); box(0.2, 6, 0.2, std({ color: 0x3A3F4B, metalness: 0.6 }), 0, 3, 0, g);
    for (const sx of [-1, 1]) { const h = add(new THREE.Mesh(new THREE.ConeGeometry(0.35, 0.8, 12, 1, true), std({ color: 0xC9CED6, metalness: 0.5, side: THREE.DoubleSide })), g); h.rotation.z = sx * Math.PI / 2; h.position.set(sx * 0.45, 5.6, 0); }
    const bulb = add(new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 8), basic({ color: 0xFF2020, toneMapped: false })), g, false, false); bulb.position.y = 6.2;
    const gl = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFF3030, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); gl.position.y = 6.2; gl.scale.set(1.4, 1.4, 1); g.add(gl);
    const pl = new THREE.PointLight(0xFF2020, 0, 16, 1.4); pl.position.y = 6.0; g.add(pl); SIRENS.push({ g, gl, pl }); }
  const LP = [[-4.6, 14], [4.6, -11], [-4.6, -6], [4.6, -16], [-4.6, -26], [4.6, -34], [-4.6, 24]];
  const LGLOW = LP.map(([x, z]) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFFC070, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); s.scale.set(2.6, 2.6, 1); s.position.set(x - 0.85 * Math.sign(x), 4.15, z); street.add(s); return s; });
  function makePolice() { const g = new THREE.Group(); scene.add(g); const wt = std({ color: 0xF4F4F4, roughness: 0.4 }), bk = std({ color: 0x15121C, roughness: 0.4 });
    box(1.9, 0.7, 4.3, bk, 0, 0.75, 0, g); box(1.92, 0.5, 2.0, wt, 0, 0.8, 0, g, false); box(1.7, 0.6, 2.2, wt, 0, 1.38, -0.2, g); box(1.72, 0.45, 2.0, darkWin, 0, 1.4, -0.2, g, false);
    for (const [x, z] of [[-0.95, 1.35], [0.95, 1.35], [-0.95, -1.35], [0.95, -1.35]]) { const w = add(new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.28, 16), std({ color: 0x111111 })), g); w.rotation.z = Math.PI / 2; w.position.set(x, 0.38, z); }
    box(1.6, 0.2, 0.1, basic({ color: 0xFFF2C0, toneMapped: false }), 0, 0.85, 2.16, g, false);
    const r = box(0.6, 0.18, 0.3, basic({ color: 0xFF2020, toneMapped: false }), -0.35, 1.78, -0.2, g, false), b = box(0.6, 0.18, 0.3, basic({ color: 0x2050FF, toneMapped: false }), 0.35, 1.78, -0.2, g, false);
    const lr = new THREE.PointLight(0xFF2020, 0, 14, 1.4), lb = new THREE.PointLight(0x2050FF, 0, 14, 1.4); lr.position.set(-0.4, 2.2, -0.2); lb.position.set(0.4, 2.2, -0.2); g.add(lr); g.add(lb);
    g.userData = { r, b, lr, lb }; g.visible = false; return g; }
  const PC = [makePolice(), makePolice(), makePolice()];
  // Plakat "Vermisst", Uhr 9:00, Brille, Glühbirne, Silhouetten
  const missing = screen(1.2, 1.6, 240, 320, (g, k, w, h) => { g.fillStyle = "#F4F1EA"; g.fillRect(0, 0, w, h); big(g, "MISSING", w / 2, 36, 44, "#C81E3A"); drawHead(g, w / 2, h * 0.45, h * 0.32, "#E6C29A", "#DADADA", "#8A7F70");
    g.strokeStyle = "#222"; g.lineWidth = 4; g.strokeRect(w / 2 - 34, h * 0.4, 28, 20); g.strokeRect(w / 2 + 6, h * 0.4, 28, 20); big(g, "MR. PARK", w / 2, h * 0.8, 36, "#1B1410"); big(g, "LAST SEEN: 9 PM", w / 2, h * 0.92, 18, "#555"); }, false);
  missing.position.set(-4.48, 2.0, -6); missing.rotation.y = Math.PI / 2; street.add(missing); missing.userData.set("x");
  const clock9 = screen(3.2, 1.3, 384, 156, (g, k, w, h) => { g.fillStyle = "#0B0F1A"; g.fillRect(0, 0, w, h); glowText(g, "9:00 PM", w / 2, h / 2 + 4, h * 0.56, "#FF4D5E"); }); clock9.position.set(0, 6.3, -39.75); street.add(clock9); clock9.userData.set("x");
  const glasses = new THREE.Group(); scene.add(glasses); { const gm = std({ color: 0x1B1410, metalness: 0.4 }); for (const sx of [-1, 1]) { const r = add(new THREE.Mesh(new THREE.TorusGeometry(0.07, 0.012, 8, 20), gm), glasses, false, false); r.position.x = sx * 0.09; r.rotation.x = Math.PI / 2; } box(0.05, 0.012, 0.012, gm, 0, 0, 0, glasses, false); }
  glasses.visible = false; const steam = []; for (let i = 0; i < 6; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFFFFFF, transparent: true, opacity: 0.25, depthWrite: false })); s.userData.o = i / 6; scene.add(s); s.visible = false; steam.push(s); }
  const bulbG = add(new THREE.Mesh(new THREE.SphereGeometry(0.16, 16, 12), basic({ color: 0xFFF2C0, toneMapped: false })), room, false, false); bulbG.position.set(RX, 3.55, 0.5); box(0.02, 0.4, 0.02, std({ color: 0x222222 }), RX, 3.85, 0.5, room, false);
  const silT = (() => { const c = cv(128, 128), g = c.getContext("2d"); g.fillStyle = "#0A0810"; g.beginPath(); g.arc(64, 40, 16, 0, 6.3); g.fill(); g.fillRect(44, 56, 40, 60); g.save(); g.translate(44, 60); g.rotate(-0.6); g.fillRect(-10, -40, 12, 44); g.restore(); g.save(); g.translate(84, 60); g.rotate(0.6); g.fillRect(-2, -40, 12, 44); g.restore(); return new THREE.CanvasTexture(c); })();
  const SIL = []; for (const [y, z] of [[1.6, 9.2], [4.0, 4.8], [1.6, 4.8]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.0), basic({ map: silT, transparent: true })); m.position.set(6.86, y, z); m.rotation.y = -Math.PI / 2; street.add(m); m.visible = false; SIL.push(m); }
  const blindH = box(0.36, 0.1, 0.14, std({ color: 0x15121C }), 0, 0, 0, scene, false); blindH.visible = false;
  const mirTex = tex(64, 128, 221, (g, r, w, h) => { const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, "#DDE8F2"); gr.addColorStop(0.5, "#8FA4B8"); gr.addColorStop(1, "#C9D6E2"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = "rgba(255,255,255,0.6)"; g.lineWidth = 6; g.beginPath(); g.moveTo(8, 70); g.lineTo(50, 20); g.moveTo(14, 100); g.lineTo(58, 48); g.stroke(); });
  const mirMat = std({ map: mirTex, emissive: 0x9FB8D0, emissiveIntensity: 0.25, metalness: 0.6, roughness: 0.15 });
  function mirror(par, w, h, fr) { const g = new THREE.Group(); par.add(g); box(w + 0.14, h + 0.14, 0.08, std({ color: fr || 0x8A5A2B, metalness: 0.3 }), 0, 0, -0.03, g, false); const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mirMat); p.position.z = 0.02; g.add(p); return g; }
  const mirH = mirror(scene, 0.7, 1.0, 0xC9A23A); mirH.visible = false;
  // Spiegelladen (x = 4200)
  const shopIn = new THREE.Group(); scene.add(shopIn);
  { const f = add(new THREE.Mesh(new THREE.PlaneGeometry(10, 12), std({ map: floorT, color: 0x6A5040 })), shopIn, false, true); f.rotation.x = -Math.PI / 2; f.position.set(MSX, 0, 0);
    const wm = std({ color: 0x2E3A36 }); box(10, 4.4, 0.2, wm, MSX, 2.2, -6, shopIn); box(0.2, 4.4, 12, wm, MSX - 5, 2.2, 0, shopIn); box(0.2, 4.4, 12, wm, MSX + 5, 2.2, 0, shopIn); box(4.2, 4.4, 0.2, wm, MSX - 2.9, 2.2, 6, shopIn); box(4.2, 4.4, 0.2, wm, MSX + 2.9, 2.2, 6, shopIn); box(1.6, 1.4, 0.2, wm, MSX, 3.7, 6, shopIn);
    const q = mulberry(231); for (let i = 0; i < 22; i++) { let w = 0.7 + q() * 0.9, h = 1.0 + q() * 1.4; const m = mirror(shopIn, w, h, [0x8A5A2B, 0xC9A23A, 0x3A2A1A][i % 3]);
      if (i < 8) { m.position.set(MSX - 4 + i * 1.15, 1.9 + (q() - 0.5) * 0.6, -5.85); } else if (i < 14) { m.position.set(MSX - 4.85, 1.9 + (q() - 0.5) * 0.6, -4.5 + (i - 8) * 1.4); m.rotation.y = Math.PI / 2; }
      else if (i < 19) { m.position.set(MSX + 4.85, 1.9, -4.5 + (i - 14) * 1.6); m.rotation.y = -Math.PI / 2; } else { m.position.set(MSX - 2 + (i - 19) * 1.8, h / 2 + 0.05, -3.2 - (i % 2)); m.rotation.x = -0.12; } } }
  const trickMirror = new THREE.Group(); trickMirror.position.set(MSX + 1.5, 1.35, -1.4); shopIn.add(trickMirror); for (const [w, h, x, y] of [[1.4, 0.12, 0, 1.25], [1.4, 0.12, 0, -1.25], [0.12, 2.6, -0.7, 0], [0.12, 2.6, 0.7, 0]]) box(w, h, 0.12, std({ color: 0xC9A23A, metalness: 0.6, roughness: 0.3 }), x, y, 0, trickMirror, false);
  const shopDoorGlow = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 3.0), new THREE.MeshBasicMaterial({ color: 0xD8EEFF, transparent: true, opacity: 0.0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); shopDoorGlow.position.set(MSX, 1.5, 6.02); shopIn.add(shopDoorGlow);
  const doorSpot = new THREE.SpotLight(0xD8EEFF, 0, 30, 0.6, 0.6, 1.0); doorSpot.position.set(MSX, 2.4, 8.5); doorSpot.target.position.set(MSX, 0, -3); shopIn.add(doorSpot); shopIn.add(doorSpot.target);
  const shopL = new THREE.PointLight(0xFFB070, 0, 14, 1.3); shopL.position.set(MSX - 1, 3.6, -1); shopIn.add(shopL);
  const DUST = []; for (let i = 0; i < 50; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFFE8C0, transparent: true, opacity: 0.6, depthWrite: false, blending: THREE.AdditiveBlending })); const q = mulberry(300 + i); s.userData = { x: (q() - 0.5) * 8, y: 0.4 + q() * 3.4, z: (q() - 0.5) * 10, o: q() }; s.scale.set(0.06, 0.06, 1); shopIn.add(s); DUST.push(s); }
  // Dach (x = 4500, Oberkante y = 0)
  const roofG = new THREE.Group(); scene.add(roofG);
  { const rm = std({ color: 0x4A4F5A, roughness: 0.9 }); box(14, 1.0, 14, rm, RFX, -0.5, 0, roofG); for (const [w, d, x, z] of [[14.2, 0.4, 0, 7], [14.2, 0.4, 0, -7], [0.4, 14.2, 7, 0], [0.4, 14.2, -7, 0]]) box(w, 0.7, d, std({ color: 0x5A606C }), RFX + x, 0.35, z, roofG);
    box(14, 40, 14, std({ color: 0x2A3044 }), RFX, -21, 0, roofG); for (const [x, z] of [[-4, -3], [3.5, -4.5], [5, 3]]) { box(1.3, 2.6, 1.3, std({ map: brickT }), RFX + x, 1.3, z, roofG); box(1.5, 0.2, 1.5, std({ color: 0x3A3F4B }), RFX + x, 2.7, z, roofG); }
    for (const [x, z] of [[-5, 4.5], [1, -6]]) { box(0.1, 5, 0.1, std({ color: 0x9AA0A8, metalness: 0.8 }), RFX + x, 2.5, z, roofG); for (const y of [3.6, 4.4]) box(1.4, 0.06, 0.06, std({ color: 0x9AA0A8, metalness: 0.8 }), RFX + x, y, z, roofG, false); }
    box(1.4, 0.3, 1.4, std({ color: 0x2B2B33 }), RFX - 1, 0.15, 3, roofG); const lid = box(1.4, 0.08, 1.4, std({ color: 0x5A606C }), RFX - 1, 0.9, 2.35, roofG); lid.rotation.x = -1.2; }
  const RMIR = []; { const spots = [[-4, -2.3, 1.8], [-4, -3.7, 1.8], [3.5, -3.8, 1.8], [2.8, -4.5, 1.8], [5, 3.7, 1.8], [4.3, 3, 1.8], [-5, 4.1, 3.0], [-5, 4.9, 2.2], [1, -5.6, 3.0], [1, -6.4, 2.2], [-6.5, -1, 1.0], [6.5, -1, 1.0], [-2, -6.5, 1.0], [3, 6.5, 1.0]];
    spots.forEach(([x, z, y], i) => { const m = mirror(roofG, 0.9, 1.2, 0xC9A23A); m.position.set(RFX + x, y, z); m.rotation.set(-0.45, Math.atan2(MOONR.x - (RFX + x), MOONR.z - z), 0, "YXZ"); m.visible = false; RMIR.push(m); }); }
  const roofL = new THREE.PointLight(0x9FB8FF, 0, 30, 1.2); roofL.position.set(RFX + 4, 8, 4); roofG.add(roofL);
  const roofFlash = new THREE.PointLight(0xFFFFFF, 0, 40, 1.0); roofFlash.position.set(RFX, 4, 0); roofG.add(roofFlash);


  // =================== LIGHTLESS (Video 25) ===================
  const HPX = 4800, HCX = 5100;
  const GLOWW = (() => { const c = cv(128, 128), g = c.getContext("2d"); const gr = g.createRadialGradient(64, 64, 2, 64, 64, 64); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.18, "rgba(255,240,200,0.85)");
    gr.addColorStop(0.5, "rgba(255,210,140,0.25)"); gr.addColorStop(1, "rgba(255,200,120,0)"); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
  // dünner Strahl aus Bens Licht
  const thinG = new THREE.CylinderGeometry(0.06, 0.32, 1, 16, 1, true); thinG.translate(0, -0.5, 0);
  const thinBeam = new THREE.Mesh(thinG, new THREE.MeshBasicMaterial({ map: beamT, color: 0xFFF2D0, transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false })); scene.add(thinBeam); thinBeam.visible = false;
  const benL = new THREE.PointLight(0xFFF0D0, 0, 12, 1.6); scene.add(benL); const benFlare = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOWW, color: 0xFFF2C8, blending: THREE.NormalBlending, depthWrite: false, transparent: true, toneMapped: false })); scene.add(benFlare); benFlare.visible = false;
  // Krankenhaus außen (x = 4800) auf dem Hügel
  const hospOut = new THREE.Group(); scene.add(hospOut);
  { const gT = std({ map: grassT, color: 0x5E7A50 }); const hill = add(new THREE.Mesh(new THREE.CylinderGeometry(26, 40, 8, 40), gT), hospOut, false, true); hill.position.set(HPX, -4, -14);
    const fl = add(new THREE.Mesh(new THREE.PlaneGeometry(220, 220), std({ map: grassT, color: 0x4A6640 })), hospOut, false, true); fl.rotation.x = -Math.PI / 2; fl.position.set(HPX, -8, 0);
    const wallT = tex(128, 128, 241, (g, r, w, h) => { g.fillStyle = "#B9BDB4"; g.fillRect(0, 0, w, h); speck(g, r, w, h, 500, ["#A9ADA4", "#C4C8BE", "#9EA399"], 1, 4); for (let i = 0; i < 6; i++) { g.fillStyle = "rgba(70,60,50,0.25)"; g.fillRect(r() * w, r() * h * 0.3, 3, 20 + r() * 40); } }, [3, 3]);
    box(18, 13, 10, std({ map: wallT }), HPX, 6.5, -20, hospOut); box(18.6, 0.6, 10.6, std({ color: 0x5A5F6A }), HPX, 13.3, -20, hospOut); box(6, 15, 9, std({ map: wallT }), HPX - 8, 7.5, -21, hospOut);
    for (let fl2 = 0; fl2 < 3; fl2++) for (let i = 0; i < 6; i++) box(1.6, 1.8, 0.1, darkWin, HPX - 6.5 + i * 2.6, 2.6 + fl2 * 4, -14.95, hospOut, false);
    box(3, 3.2, 0.2, std({ color: 0x3A2E2A }), HPX + 2, 1.6, -14.9, hospOut); const cross = box(1.2, 0.35, 0.1, basic({ color: 0x8A2A2A }), HPX + 2, 4.0, -14.85, hospOut, false); box(0.35, 1.2, 0.1, basic({ color: 0x8A2A2A }), HPX + 2, 4.0, -14.84, hospOut, false);
    const sg = screen(6, 1.1, 600, 110, (g, k, w, h) => { g.fillStyle = "#2A2E36"; g.fillRect(0, 0, w, h); big(g, "ST. MARY'S HOSPITAL", w / 2, h / 2 + 3, h * 0.5, "#9FA6B0"); }, false); sg.position.set(HPX - 2, 12, -14.85); hospOut.add(sg); sg.userData.set("x");
    for (let i = 0; i < 14; i++) box(0.12, 1.4, 0.12, std({ color: 0x2B2B33, metalness: 0.6 }), HPX - 13 + i * 2, 0.7, -2, hospOut, false); box(26, 0.08, 0.08, std({ color: 0x2B2B33 }), HPX, 1.3, -2, hospOut, false);
    for (const [x, z, s2] of [[-14, -6, 1.2], [12, -8, 1.0], [-10, 4, 0.9], [15, 2, 1.1]]) { const t = new THREE.Group(); t.position.set(HPX + x, 0, z); t.scale.setScalar(s2); hospOut.add(t); const tr = add(new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.3, 5, 6), std({ color: 0x2A2420 })), t); tr.position.y = 2.5;
      for (let k = 0; k < 4; k++) { const b = add(new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.1, 2, 5), std({ color: 0x2A2420 })), t); b.position.set(0, 3.5 + k * 0.4, 0); b.rotation.set(0.8 * (k % 2 ? 1 : -1), k * 1.6, 0.6); } } }
  const win312 = box(1.6, 1.8, 0.12, basic({ color: 0xFFE2A0, toneMapped: false }), HPX + 3.9, 10.6, -14.93, hospOut, false);
  const win312G = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOWW, color: 0xFFD890, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); win312G.position.set(HPX + 3.9, 10.6, -14.6); win312G.scale.set(6, 6, 1); hospOut.add(win312G);
  // Krankenhausflur (x = 5100)
  const hospIn = new THREE.Group(); scene.add(hospIn); const LIGHTS_C = [];
  { const tileF = tex(128, 128, 251, (g) => { for (let y = 0; y < 2; y++) for (let x = 0; x < 2; x++) { g.fillStyle = (x + y) % 2 ? "#C9CFC6" : "#B4BBB2"; g.fillRect(x * 64, y * 64, 64, 64); } }, [3, 20]);
    const f = add(new THREE.Mesh(new THREE.PlaneGeometry(4, 30), std({ map: tileF })), hospIn, false, true); f.rotation.x = -Math.PI / 2; f.position.set(HCX, 0, -10);
    const wm = std({ color: 0x9FB8A8 }); box(0.2, 3.6, 30, wm, HCX - 2, 1.8, -10, hospIn); box(0.2, 3.6, 30, wm, HCX + 2, 1.8, -10, hospIn); box(4, 0.2, 30, std({ color: 0xD8DDD6 }), HCX, 3.6, -10, hospIn, false); box(4, 3.6, 0.2, wm, HCX, 1.8, -25, hospIn);
    for (let i = 0; i < 6; i++) for (const sx of [-1, 1]) { const z = -2 - i * 4 - (sx > 0 ? 2 : 0), num = 308 + i * 2 + (sx > 0 ? 1 : 0); box(0.12, 2.4, 1.2, std({ color: num === 312 ? 0x7A5A3A : 0x6A7A72 }), HCX + sx * 1.92, 1.2, z, hospIn, false);
      const pl = screen(0.5, 0.22, 120, 52, (g, k, w, h) => { g.fillStyle = "#EDEDED"; g.fillRect(0, 0, w, h); big(g, String(num), w / 2, h / 2 + 2, h * 0.7, "#1B1410"); }, false); pl.position.set(HCX + sx * 1.85, 2.65, z); pl.rotation.y = -sx * Math.PI / 2; hospIn.add(pl); pl.userData.set("x"); }
    for (let i = 0; i < 6; i++) { const lm = box(1.2, 0.06, 0.4, basic({ color: 0xEAF4FF, toneMapped: false }), HCX, 3.48, -1 - i * 4, hospIn, false); const pl = new THREE.PointLight(0xEAF4FF, 0, 7, 1.4); pl.position.set(HCX, 3.2, -1 - i * 4); hospIn.add(pl); LIGHTS_C.push([lm, pl]); } }
  const door312 = new THREE.Group(); door312.position.set(HCX + 1.92, 0, -10); hospIn.add(door312);
  // Krankenhauszimmer-Extras (im Zimmer-Set)
  const hospRoom = new THREE.Group(); room.add(hospRoom);
  { box(0.9, 1.4, 0.6, std({ color: 0xD8DDD6 }), RX - 0.9, 0.7, -3.3, hospRoom); box(0.7, 1.8, 0.5, std({ color: 0xC9CED6, metalness: 0.3 }), RX - 3.6, 0.9, -0.6, hospRoom); }
  const ecgScr = screen(0.8, 0.55, 320, 220, (g, k, w, h) => { g.fillStyle = "#04110A"; g.fillRect(0, 0, w, h); const ph = +k; g.strokeStyle = "#3DFF8A"; g.lineWidth = 6; g.shadowColor = "#3DFF8A"; g.shadowBlur = 12; g.beginPath();
    for (let x = 0; x <= w; x += 4) { const q = ((x / w) * 2 + ph) % 1; let y = h * 0.55; if (q > 0.42 && q < 0.46) y = h * 0.62; if (q >= 0.46 && q < 0.5) y = h * 0.12; if (q >= 0.5 && q < 0.54) y = h * 0.82; if (q >= 0.54 && q < 0.58) y = h * 0.5; x === 0 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke();
    g.shadowBlur = 0; big(g, "72", w * 0.86, h * 0.18, h * 0.16, "#3DFF8A"); });
  ecgScr.position.set(RX - 0.9, 1.75, -3.0); hospRoom.add(ecgScr);
  // Nachrichten, Pokal, Gips, Handy-Blitz
  const drawBB24 = drawBillboard; drawBillboard = function (g, k, w, h) { if (k !== "news") return drawBB24(g, k, w, h); g.fillStyle = "#0E1638"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#E11D48"; g.fillRect(0, h * 0.74, w, h * 0.26); big(g, "BREAKING NEWS", w * 0.3, h * 0.87, h * 0.1, "#FFFFFF"); big(g, "BRIGHTEST LIGHT EVER", w * 0.5, h * 0.12, h * 0.1, "#FFD23F");
    const gr = g.createRadialGradient(w * 0.5, h * 0.36, 2, w * 0.5, h * 0.36, h * 0.3); gr.addColorStop(0, "#FFFFFF"); gr.addColorStop(0.3, "rgba(255,230,160,0.9)"); gr.addColorStop(1, "rgba(255,200,100,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    drawHead(g, w * 0.5, h * 0.58, h * 0.22, "#F1C27D", "#3A2214", "#2A9D8F"); };
  const trophy = new THREE.Group(); scene.add(trophy); { const gm = goldM; const cup = add(new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.08, 0.26, 16), gm), trophy); cup.position.y = 0.3; box(0.06, 0.14, 0.06, gm, 0, 0.12, 0, trophy, false); box(0.2, 0.06, 0.2, gm, 0, 0.03, 0, trophy, false); } trophy.visible = false;
  const camFlash = []; for (let i = 0; i < 6; i++) { const s2 = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOWW, color: 0xFFFFFF, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); s2.scale.set(0.6, 0.6, 1); scene.add(s2); s2.visible = false; camFlash.push(s2); }

  // Schulflur (x = 5400)
  const SHX = 5400; const schoolHall = new THREE.Group(); scene.add(schoolHall); const HALLL = [];
  { const tileF = tex(128, 128, 261, (g) => { for (let y = 0; y < 2; y++) for (let x = 0; x < 2; x++) { g.fillStyle = (x + y) % 2 ? "#E6E0D2" : "#CFC7B6"; g.fillRect(x * 64, y * 64, 64, 64); } }, [4, 20]);
    const f = add(new THREE.Mesh(new THREE.PlaneGeometry(7, 34), std({ map: tileF, roughness: 0.4 })), schoolHall, false, true); f.rotation.x = -Math.PI / 2; f.position.set(SHX, 0, -10);
    const wm = std({ color: 0xF2E3B8 }); box(0.2, 4, 34, wm, SHX - 3.5, 2, -10, schoolHall); box(0.2, 4, 34, wm, SHX + 3.5, 2, -10, schoolHall); box(7, 0.2, 34, std({ color: 0xF4F4F4 }), SHX, 4, -10, schoolHall, false); box(7, 4, 0.2, wm, SHX, 2, -27, schoolHall);
    for (const sx of [-1, 1]) for (let i = 0; i < 26; i++) { const z = 4 - i * 1.0; const lc = [0x2B7BE4, 0x3A86FF, 0xE63946][(i + (sx > 0 ? 1 : 0)) % 3]; box(0.5, 2.6, 0.92, std({ color: lc, roughness: 0.5, metalness: 0.3 }), SHX + sx * 3.2, 1.3, z, schoolHall);
      for (let v = 0; v < 3; v++) box(0.02, 0.04, 0.5, std({ color: 0x15121C }), SHX + sx * 2.94, 2.2 + v * 0.1, z, schoolHall, false); }
    const ban = screen(5, 1.0, 600, 120, (g, k, w, h) => { g.fillStyle = "#1E3A8A"; g.fillRect(0, 0, w, h); glowText(g, "GO TIGERS!", w / 2, h / 2 + 4, h * 0.6, "#FFD23F"); }); ban.position.set(SHX, 3.3, -26.85); schoolHall.add(ban); ban.userData.set("x");
    for (let i = 0; i < 7; i++) { const lm = box(1.6, 0.06, 0.5, basic({ color: 0xFFF6E0, toneMapped: false }), SHX, 3.88, 3 - i * 4.4, schoolHall, false); const pl = new THREE.PointLight(0xFFF2D8, 0, 9, 1.3); pl.position.set(SHX, 3.6, 3 - i * 4.4); schoolHall.add(pl); HALLL.push(pl); } }
  // Foto (Mama mit Baby), Gips, zweites rotes Licht
  const photoF = screen(0.8, 0.6, 240, 180, (g, k, w, h) => { g.fillStyle = "#F4E7C8"; g.fillRect(0, 0, w, h); g.fillStyle = "#BFD8EA"; g.fillRect(12, 12, w - 24, h - 24); drawHead(g, w * 0.42, h * 0.5, h * 0.42, "#F2D3B8", "#6B3E1E", "#E07A9B"); drawHead(g, w * 0.7, h * 0.62, h * 0.26, "#F1C27D", "#3A2214", "#FFFFFF"); g.strokeStyle = "#8A5A2B"; g.lineWidth = 12; g.strokeRect(0, 0, w, h); }, false);
  photoF.position.set(KX - 2.8, 2.5, -4.38); kitchen.add(photoF); photoF.userData.set("x");
  const redLamp = new THREE.Group(); scene.add(redLamp); { const c2 = new THREE.Mesh(new THREE.SphereGeometry(0.14, 16, 12), basic({ color: 0xFF2A2A, toneMapped: false })); redLamp.add(c2); const h2 = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFF3030, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); h2.scale.set(1.6, 1.6, 1); redLamp.add(h2); } redLamp.visible = false;
  const houseGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOWW, color: 0xFFFFFF, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); houseGlow.position.set(-7, 9, 10); houseGlow.scale.set(30, 30, 1); street.add(houseGlow); houseGlow.visible = false;
  const houseL = new THREE.PointLight(0xFFF2D8, 0, 50, 1.0); houseL.position.set(-6, 6, 10); street.add(houseL);


  // =================== SPIEGEL-REGEL (Video 26) ===================
  const HWX = 6000, BTX = 6300;
  const glassMat = () => new THREE.MeshPhysicalMaterial({ color: 0xCFE6FF, transparent: true, opacity: 0.14, roughness: 0.05, metalness: 0.2, depthWrite: false, side: THREE.DoubleSide });
  const streakT = tex(128, 256, 271, (g) => { g.clearRect(0, 0, 128, 256); g.strokeStyle = "rgba(255,255,255,0.35)"; g.lineWidth = 10; g.beginPath(); g.moveTo(10, 140); g.lineTo(80, 20); g.moveTo(30, 200); g.lineTo(118, 60); g.stroke(); });
  const crackT = tex(256, 256, 281, (g, r) => { g.clearRect(0, 0, 256, 256); g.strokeStyle = "rgba(255,255,255,0.9)"; g.lineWidth = 3; for (let k = 0; k < 14; k++) { let x = 128, y = 128; const a = k / 14 * 6.28; g.beginPath(); g.moveTo(x, y);
    for (let st = 0; st < 6; st++) { x += Math.cos(a + (r() - 0.5) * 0.8) * 26; y += Math.sin(a + (r() - 0.5) * 0.8) * 26; g.lineTo(x, y); } g.stroke(); } g.strokeStyle = "rgba(255,255,255,0.6)"; g.lineWidth = 2; for (let k = 0; k < 4; k++) { g.beginPath(); g.arc(128, 128, 20 + k * 26, 0, 6.3); g.stroke(); } });
  const fogT = tex(512, 512, 291, (g) => { g.clearRect(0, 0, 512, 512); const gr = g.createRadialGradient(256, 256, 30, 256, 256, 250); gr.addColorStop(0, "rgba(230,240,250,0.75)"); gr.addColorStop(1, "rgba(230,240,250,0)"); g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
    g.save(); g.globalCompositeOperation = "destination-out"; g.font = "bold 74px 'Comic Sans MS', sans-serif"; g.textAlign = "center"; g.fillStyle = "#000"; g.fillText("IT'S", 256, 190); g.fillText("NOT ME", 256, 300); g.restore(); });
  function mirrorPortal(par, x, y, z, w, h, frameCol) { const g = new THREE.Group(); g.position.set(x, y, z); par.add(g);
    const fm = std({ color: frameCol || 0xC9A23A, metalness: 0.6, roughness: 0.3 }); for (const [bw, bh, bx, by] of [[w + 0.3, 0.16, 0, h / 2 + 0.08], [w + 0.3, 0.16, 0, -h / 2 - 0.08], [0.16, h + 0.3, -w / 2 - 0.08, 0], [0.16, h + 0.3, w / 2 + 0.08, 0]]) box(bw, bh, 0.14, fm, bx, by, 0, g, false);
    const glass = new THREE.Mesh(new THREE.PlaneGeometry(w, h), glassMat()); g.add(glass); const streak = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: streakT, transparent: true, depthWrite: false })); streak.position.z = 0.005; g.add(streak);
    const crack = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: crackT, transparent: true, depthWrite: false })); crack.position.z = 0.01; g.add(crack); crack.visible = false;
    const fog = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.95, w * 0.95), new THREE.MeshBasicMaterial({ map: fogT, transparent: true, depthWrite: false })); fog.position.set(0, 0.15, 0.012); g.add(fog); fog.visible = false;
    const cloth = new THREE.Group(); g.add(cloth); { const cm = std({ color: 0x1A1A22, roughness: 1, side: THREE.DoubleSide }); const c1 = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.5, h + 0.4, 8, 8), cm); c1.position.z = 0.12; cloth.add(c1);
      const pa = c1.geometry.attributes.position; for (let i = 0; i < pa.count; i++) pa.setZ(i, Math.sin(pa.getX(i) * 7) * 0.012 + Math.sin(pa.getY(i) * 5) * 0.01); c1.geometry.computeVertexNormals(); }
    const glow = new THREE.PointLight(0x8FB8FF, 0, 6, 1.4); glow.position.set(0, 0, -0.6); g.add(glow);
    g.userData = { glass, crack, fog, cloth, glow, w, h }; return g; }
  // Flur (x = 6000): echte Seite z 2..-12, Spiegelwelt z -12..-26 (blau)
  const hallway = new THREE.Group(); scene.add(hallway); const HWL = [];
  { const wpT = tex(128, 128, 301, (g) => { g.fillStyle = "#C9B79A"; g.fillRect(0, 0, 128, 128); g.fillStyle = "rgba(120,90,60,0.25)"; for (let x = 0; x < 128; x += 16) g.fillRect(x, 0, 4, 128); }, [3, 2]);
    for (const [zA, zB, blue] of [[2, -12, false], [-12, -26, true]]) { const L = zA - zB, zc = (zA + zB) / 2; const tint = blue ? 0x5A6E9A : 0xFFFFFF;
      const f = add(new THREE.Mesh(new THREE.PlaneGeometry(3.4, L), std({ map: floorT, color: blue ? 0x5A6A8A : 0xFFFFFF })), hallway, false, true); f.rotation.x = -Math.PI / 2; f.position.set(HWX, 0, zc);
      const wm = std({ map: wpT, color: tint }); box(0.15, 3.2, L, wm, HWX - 1.7, 1.6, zc, hallway); box(0.15, 3.2, L, wm, HWX + 1.7, 1.6, zc, hallway); box(3.4, 0.15, L, std({ color: blue ? 0x3A4666 : 0xF4EEE2 }), HWX, 3.2, zc, hallway, false);
      for (const z of blue ? [-15, -20] : [-1, -6]) for (const sx of [-1, 1]) { box(0.08, 2.2, 0.95, std({ color: blue ? 0x3A3A5A : 0x8A5A2B }), HWX + sx * 1.62, 1.1, z + (sx > 0 ? -1.2 : 0), hallway, false);
        const pf = box(0.05, 0.5, 0.7, std({ color: 0x8A5A2B }), HWX + sx * 1.64, 2.0, z + 1.4, hallway, false); } }
    box(3.4, 3.2, 0.15, std({ color: 0x3A4666 }), HWX, 1.6, -26, hallway);
    box(0.9, 3.2, 0.2, std({ map: wpT }), HWX - 1.25, 1.6, -12, hallway); box(0.9, 3.2, 0.2, std({ map: wpT }), HWX + 1.25, 1.6, -12, hallway); box(1.6, 0.4, 0.2, std({ map: wpT }), HWX, 3.0, -12, hallway);
    for (let i = 0; i < 3; i++) { const pl = new THREE.PointLight(0xFFD9A0, 0, 7, 1.4); pl.position.set(HWX, 2.9, 1 - i * 5); hallway.add(pl); add(new THREE.Mesh(new THREE.SphereGeometry(0.14, 12, 10), basic({ color: 0xFFF0D0, toneMapped: false })), hallway, false, false).position.set(HWX, 3.0, 1 - i * 5); HWL.push(pl); }
    for (let i = 0; i < 2; i++) { const pl = new THREE.PointLight(0x7FA8FF, 0, 9, 1.3); pl.position.set(HWX, 2.8, -16 - i * 6); hallway.add(pl); HWL.push(pl); } }
  const hallMirror = mirrorPortal(hallway, HWX, 1.4, -12, 1.6, 2.6);
  // Bad (x = 6300): echte Seite z 2..-2, Spiegelwelt z -2..-6
  const bath = new THREE.Group(); scene.add(bath); const BTL = [];
  { const tT = tex(128, 128, 311, (g) => { for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.fillStyle = (x + y) % 2 ? "#CFE8E4" : "#BFDDD8"; g.fillRect(x * 32, y * 32, 32, 32); } g.strokeStyle = "#E8F4F2"; g.lineWidth = 2; for (let i = 0; i <= 128; i += 32) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 128); g.moveTo(0, i); g.lineTo(128, i); g.stroke(); } }, [3, 3]);
    for (const [zA, zB, blue] of [[2.5, -2, false], [-2, -6.5, true]]) { const L = zA - zB, zc = (zA + zB) / 2; const tm = std({ map: tT, color: blue ? 0x6A7EA8 : 0xFFFFFF });
      const f = add(new THREE.Mesh(new THREE.PlaneGeometry(4, L), tm)), fl = f; scene.remove(f); bath.add(fl); fl.rotation.x = -Math.PI / 2; fl.position.set(BTX, 0, zc); fl.receiveShadow = true;
      box(0.15, 3, L, tm, BTX - 2, 1.5, zc, bath); box(0.15, 3, L, tm, BTX + 2, 1.5, zc, bath); box(4, 0.15, L, std({ color: blue ? 0x3A4666 : 0xF4F4F4 }), BTX, 3, zc, bath, false);
      const sz = blue ? -2.5 : -1.5; box(1.4, 0.9, 0.7, std({ color: blue ? 0x8A96B8 : 0xF4F4F4 }), BTX, 0.45, sz, bath); box(1.0, 0.1, 0.5, std({ color: 0xDDE6EA, metalness: 0.4 }), BTX, 0.92, sz, bath, false);
      box(1.6, 0.6, 2.0, std({ color: blue ? 0x8A96B8 : 0xF8F8F8 }), BTX + 1.15, 0.3, zc + (blue ? -0.8 : 0.8), bath); }
    box(4, 3, 0.15, std({ color: 0x3A4666 }), BTX, 1.5, -6.5, bath);
    const wt = std({ map: tT }); box(1.4, 3, 0.2, wt, BTX - 1.3, 1.5, -2, bath); box(1.4, 3, 0.2, wt, BTX + 1.3, 1.5, -2, bath); box(1.2, 1.35, 0.2, wt, BTX, 0.675, -2, bath); box(1.2, 0.6, 0.2, wt, BTX, 2.7, -2, bath);
    const cup = add(new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.05, 0.14, 12), std({ color: 0x3A86FF })), bath); cup.position.set(BTX - 0.45, 1.04, -1.45);
    const lp = new THREE.PointLight(0xFFE8C8, 0, 8, 1.4); lp.position.set(BTX, 2.8, 0.4); bath.add(lp); BTL.push(lp); const lpb = new THREE.PointLight(0x7FA8FF, 0, 7, 1.3); lpb.position.set(BTX, 2.6, -4.5); bath.add(lpb); BTL.push(lpb); }
  const bathMirror = mirrorPortal(bath, BTX, 1.95, -2, 1.2, 1.2, 0xDADADA);
  // Abgedeckte Spiegel im Spiegelladen + Autospiegel
  const shopCloths = []; shopIn.children.forEach((ch) => { if (ch.type === "Group" && ch.children.length === 2) { const c = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 2.6), std({ color: 0x4A4A58, roughness: 1, side: THREE.DoubleSide })); c.position.z = 0.1; ch.add(c); c.visible = false; shopCloths.push(c); } });
  const carCloths = [-1, 1].map((sx) => { const m = box(0.32, 0.28, 0.4, std({ color: 0x1A1A22, roughness: 1 }), sx * 1.1, 1.2, 1.0, car, false); m.visible = false; return m; });
  // Brief, Stift, Toast, Messer
  const pen = box(0.02, 0.02, 0.22, std({ color: 0x1E3A8A }), 0, 0, 0, scene, false); pen.visible = false;
  const knife = box(0.03, 0.01, 0.26, std({ color: 0xDADADA, metalness: 0.8 }), 0, 0, 0, scene, false); knife.visible = false;
  const letter = screen(0.5, 0.36, 250, 180, (g, k, w, h) => { g.fillStyle = "#F7F2E6"; g.fillRect(0, 0, w, h); g.strokeStyle = "#1E3A8A"; g.lineWidth = 3; for (let l = 0; l < 5; l++) { g.beginPath(); g.moveTo(20, 30 + l * 30); for (let x = 20; x < w - 30; x += 12) g.lineTo(x, 30 + l * 30 + Math.sin(x * 0.7 + l) * 5); g.stroke(); } }, false);
  letter.rotation.x = -Math.PI / 2; scene.add(letter); letter.userData.set("x"); letter.visible = false;
  const toast = new THREE.Group(); scene.add(toast); { add(new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.2, 0.03, 20), std({ color: 0xFFFFFF })), toast).position.y = 0.015; box(0.22, 0.04, 0.22, std({ color: 0xD9A05B }), 0, 0.05, 0, toast, false); box(0.18, 0.01, 0.18, std({ color: 0xFFE27A }), 0, 0.075, 0, toast, false); } toast.visible = false;

  // =================== ALMOST ALMOST (Video 27) ===================
  const LKX = 7000, TWX2 = 7400;
  const gold27 = () => std({ color: 0xFFC531, metalness: 0.85, roughness: 0.22, emissive: 0x5A3A00, emissiveIntensity: 0.6 });
  // Uhrturm auf dem Rathaus (Straße, z = -40)
  const ctower = new THREE.Group(); ctower.position.set(0, 0, -46); street.add(ctower);
  { const sm = std({ map: brickT, color: 0xC9B8A8 }); box(6, 16, 6, sm, 0, 18, 0, ctower); box(6.6, 0.6, 6.6, std({ color: 0x5A5F73 }), 0, 26.3, 0, ctower);
    const rf = add(new THREE.Mesh(new THREE.ConeGeometry(4.8, 6, 4), std({ color: 0x3A3F63 })), ctower); rf.position.y = 29.6; rf.rotation.y = Math.PI / 4;
    const cf = add(new THREE.Mesh(new THREE.CircleGeometry(2.1, 40), std({ color: 0xFFF6DC, emissive: 0xFFE8A0, emissiveIntensity: 0.25 })), ctower, false, false); cf.position.set(0, 21.5, 3.02);
    const rim = add(new THREE.Mesh(new THREE.TorusGeometry(2.15, 0.16, 8, 40), gold27()), ctower, false, false); rim.position.set(0, 21.5, 3.05);
    const hh = box(0.16, 1.2, 0.05, std({ color: 0x1B1410 }), 0, 22.05, 3.08, ctower, false); const mh = box(0.12, 1.7, 0.05, std({ color: 0x1B1410 }), 0, 22.3, 3.1, ctower, false);
    ctower.userData = { cf }; }
  // Party-Deko (Straße, nachts)
  const party = new THREE.Group(); street.add(party); const PBULB = [], PLITE = [];
  { const fc = [0xFF4D8D, 0xFFBE0B, 0x3A86FF, 0x06D6A0, 0x8338EC, 0xFB5607];
    for (const z of [-8, -2, 4, 10]) { for (let i = 0; i <= 24; i++) { const x = -6 + i * 0.5, y = 5.2 - Math.sin(i / 24 * Math.PI) * 0.9;
        if (i % 2 === 0) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.18, 0.4, 3), basic({ color: fc[(i / 2 + z) % 6 < 0 ? 0 : ((i / 2) + Math.abs(z)) % 6] })); f.position.set(x, y - 0.25, z); f.rotation.x = Math.PI; party.add(f); }
        else { const b = new THREE.Mesh(new THREE.SphereGeometry(0.08, 8, 6), basic({ color: 0xFFE7A8, toneMapped: false })); b.position.set(x, y - 0.05, z + 0.25); party.add(b); PBULB.push(b); } }
      box(12, 0.03, 0.03, std({ color: 0x222222 }), 0, 5.0, z, party, false); }
    for (const [x, z, c] of [[-3, -5, 0xFF4D8D], [3, 1, 0x3A86FF], [-2, 7, 0xFFBE0B], [2.5, -10, 0x06D6A0]]) { const pl = new THREE.PointLight(c, 0, 14, 1.3); pl.position.set(x, 3.6, z); party.add(pl); PLITE.push(pl); }
    // DJ-Pult + Boxen
    box(2.4, 1.1, 0.9, std({ color: 0x15121C }), 3.2, 0.55, -9, party); for (const sx of [-1, 1]) { box(0.9, 1.8, 0.8, std({ color: 0x1A1A22 }), 3.2 + sx * 1.8, 0.9, -9, party); const cn = add(new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.05, 20), std({ color: 0x444455 })), party); cn.rotation.x = Math.PI / 2; cn.position.set(3.2 + sx * 1.8, 1.1, -8.58); }
    box(2.5, 0.1, 1.0, std({ color: 0x8338EC, emissive: 0x8338EC, emissiveIntensity: 0.6 }), 3.2, 1.12, -9, party, false); }
  // Punsch-Tisch (Straße links, z = 3)
  const punchT = new THREE.Group(); punchT.position.set(-3.2, 0, 3); street.add(punchT);
  box(2.4, 0.08, 1.1, std({ color: 0xFFFFFF }), 0, 1.0, 0, punchT); box(2.5, 0.5, 1.15, std({ color: 0xFF8FB8 }), 0, 0.78, 0, punchT, false); for (const [x, z] of [[-1.1, -0.45], [1.1, -0.45], [-1.1, 0.45], [1.1, 0.45]]) box(0.08, 1.0, 0.08, std({ color: 0xDDDDDD }), x, 0.5, z, punchT, false);
  const bowl = add(new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.3, 0.38, 28, 1, true), new THREE.MeshPhysicalMaterial({ color: 0xDDEEFF, transparent: true, opacity: 0.35, roughness: 0.05, side: THREE.DoubleSide })), punchT, false, false); bowl.position.set(0, 1.23, 0);
  const punchS = add(new THREE.Mesh(new THREE.CircleGeometry(0.46, 28), std({ color: 0xFF3D7F, roughness: 0.2, emissive: 0x5A0A20 })), punchT, false, false); punchS.rotation.x = -Math.PI / 2; punchS.position.set(0, 1.36, 0);
  for (let i = 0; i < 6; i++) { const cp = add(new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.055, 0.16, 12), std({ color: 0xE63946 })), punchT); cp.position.set(0.7 + (i % 3) * 0.17, 1.12, -0.25 + Math.floor(i / 3) * 0.2); }
  // Goldener Token (Stern)
  const gTokT = tex(256, 256, 501, (g) => { const gr = g.createRadialGradient(110, 100, 10, 128, 128, 128); gr.addColorStop(0, "#FFF2A8"); gr.addColorStop(0.6, "#FFC531"); gr.addColorStop(1, "#C98A10"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
    g.strokeStyle = "#A86E08"; g.lineWidth = 10; g.beginPath(); g.arc(128, 128, 108, 0, 6.3); g.stroke(); g.fillStyle = "#FFFBE0"; g.strokeStyle = "#A86E08"; g.lineWidth = 6; g.beginPath();
    for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, r = k % 2 ? 30 : 72; g.lineTo(128 + Math.cos(a) * r, 128 + Math.sin(a) * r); } g.closePath(); g.fill(); g.stroke(); });
  function gTokenMesh(s) { const face = std({ map: gTokT, metalness: 0.6, roughness: 0.25, emissive: 0xFFFFFF, emissiveMap: gTokT, emissiveIntensity: 0.35 });
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.32 * s, 0.32 * s, 0.07 * s, 40), [gold27(), face, face]); m.rotation.x = Math.PI / 2; const g = new THREE.Group(); g.add(m); scene.add(g); return g; }
  const gTok = gTokenMesh(1), gTokSmall = gTokenMesh(0.35); gTok.visible = false; gTokSmall.visible = false;
  // Kiste (Hauptkiste) + Leuchten + Strahlen + Staub
  const ch27 = chest(scene, 0, 0, 0, 0, 1); ch27.visible = false;
  const dustLid = box(1.24, 0.04, 0.84, std({ color: 0x9A9488, roughness: 1 }), 0, 0.28, 0.4, ch27.userData.lid, false);
  const chGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFFC531, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); chGlow.scale.set(3, 3, 1); scene.add(chGlow); chGlow.visible = false;
  const chLight = new THREE.PointLight(0xFFB830, 0, 9, 1.4); scene.add(chLight);
  const rayT = tex(64, 256, 511, (g) => { const gr = g.createLinearGradient(0, 256, 0, 0); gr.addColorStop(0, "rgba(255,220,120,0.9)"); gr.addColorStop(1, "rgba(255,220,120,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 256); });
  const RAYS = []; for (let i = 0; i < 7; i++) { const r = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 3.2), new THREE.MeshBasicMaterial({ map: rayT, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false }));
    r.geometry.translate(0, 1.6, 0); r.userData = { a: i / 9 * 6.28, tilt: 0.25 + (i % 3) * 0.12 }; scene.add(r); r.visible = false; RAYS.push(r); }
  const GSPK = []; for (let i = 0; i < 26; i++) { const sp = new THREE.Mesh(new THREE.OctahedronGeometry(0.035, 0), basic({ color: 0xFFE27A, toneMapped: false })); sp.userData = { a: i * 2.4, r: 0.2 + (i % 5) * 0.12, o: (i * 0.137) % 1 }; scene.add(sp); sp.visible = false; GSPK.push(sp); }
  // Gold-Gegenstände
  const potato = new THREE.Group(); scene.add(potato); { const pm = gold27(); const b = add(new THREE.Mesh(new THREE.IcosahedronGeometry(0.3, 2), pm), potato); b.scale.set(1.25, 0.8, 0.9); for (let i = 0; i < 5; i++) { const d = add(new THREE.Mesh(new THREE.SphereGeometry(0.035, 6, 4), std({ color: 0xA86E08 })), potato); d.position.set(Math.cos(i * 1.3) * 0.3, 0.12 * Math.sin(i * 2.1), Math.sin(i * 1.3) * 0.22); } }
  const duck = new THREE.Group(); scene.add(duck); { const dm = gold27(); add(new THREE.Mesh(new THREE.SphereGeometry(0.28, 18, 14), dm), duck).scale.set(1.2, 0.85, 1); const hd = add(new THREE.Mesh(new THREE.SphereGeometry(0.17, 16, 12), dm), duck); hd.position.set(0, 0.28, 0.18);
    box(0.14, 0.05, 0.14, std({ color: 0xFF8A00, metalness: 0.5, roughness: 0.3 }), 0, 0.26, 0.36, duck, false); for (const sx of [-1, 1]) box(0.04, 0.05, 0.02, basic({ color: 0x111111 }), sx * 0.08, 0.33, 0.33, duck, false); }
  const seat27 = new THREE.Group(); scene.add(seat27); { const sm2 = gold27(); const ring = add(new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.07, 10, 28), sm2), seat27); ring.scale.set(1, 1.25, 1); ring.rotation.x = Math.PI / 2;
    const lidS = add(new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.04, 28), sm2), seat27); lidS.scale.set(1, 1, 1.25); lidS.position.set(0, 0.3, -0.42); lidS.rotation.x = -1.3; }
  const socks = new THREE.Group(); scene.add(socks); { const q = mulberry(521); const sc2 = [0xFF4D8D, 0x3A86FF, 0xFFBE0B, 0x06D6A0, 0xFFFFFF, 0x8338EC, 0xE63946];
    for (let i = 0; i < 70; i++) { const sk = new THREE.Group(); const m = std({ color: sc2[i % 7] }); box(0.14, 0.4, 0.12, m, 0, 0.2, 0, sk); box(0.14, 0.12, 0.26, m, 0, 0.0, 0.07, sk); const r = Math.sqrt(q()) * 1.3, a = q() * 6.28;
      sk.position.set(Math.cos(a) * r, Math.max(0, 0.9 - r * 0.7) * q() + 0.05, Math.sin(a) * r); sk.rotation.set(q() * 3, q() * 3, q() * 3); socks.add(sk); } }
  const nest27 = new THREE.Group(); scene.add(nest27); const NEST = [1, 0.62, 0.38, 0.22].map((s, k) => { const c = chest(nest27, 0, 0, 0, k * 0.25, s); return c; });
  const raccoon = new THREE.Group(); scene.add(raccoon); { const gm = std({ color: 0x8A8A92 }), dk = std({ color: 0x2A2A30 }), wt = std({ color: 0xE8E8E8 });
    box(0.5, 0.42, 0.85, gm, 0, 0.45, 0, raccoon); const hd = new THREE.Group(); hd.position.set(0, 0.78, 0.45); raccoon.add(hd); box(0.46, 0.38, 0.38, gm, 0, 0, 0, hd); box(0.48, 0.12, 0.3, dk, 0, 0.04, 0.06, hd, false);
    box(0.22, 0.14, 0.16, wt, 0, -0.08, 0.22, hd, false); box(0.08, 0.06, 0.04, dk, 0, -0.04, 0.31, hd, false); for (const sx of [-1, 1]) { box(0.12, 0.14, 0.06, gm, sx * 0.17, 0.24, -0.05, hd, false); box(0.06, 0.06, 0.02, basic({ color: 0xFFFFFF }), sx * 0.1, 0.06, 0.2, hd, false); }
    for (const [x, z] of [[-0.17, 0.3], [0.17, 0.3], [-0.17, -0.3], [0.17, -0.3]]) box(0.13, 0.3, 0.13, dk, x, 0.15, z, raccoon);
    const tl = new THREE.Group(); tl.position.set(0, 0.55, -0.42); raccoon.add(tl); for (let k = 0; k < 5; k++) box(0.18, 0.18, 0.16, k % 2 ? dk : gm, 0, k * 0.06, -k * 0.15, tl, false); tl.rotation.x = 0.5; raccoon.userData = { tl, hd }; }
  // Becher mit Token (Kevins Hand)
  const cup27 = new THREE.Group(); scene.add(cup27); { const cp = add(new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.1, 0.3, 16, 1, true), std({ color: 0xE63946, side: THREE.DoubleSide })), cup27); cp.position.y = 0.15;
    const sf = add(new THREE.Mesh(new THREE.CircleGeometry(0.12, 16), std({ color: 0xFF3D7F, emissive: 0x5A0A20 })), cup27, false, false); sf.rotation.x = -Math.PI / 2; sf.position.y = 0.26; }
  // Taschenlampe
  const flash27 = new THREE.Group(); scene.add(flash27); box(0.1, 0.1, 0.34, std({ color: 0x2B2B33, metalness: 0.5 }), 0, 0, 0, flash27, false); const flSpot = new THREE.SpotLight(0xFFF2CC, 0, 14, 0.45, 0.6, 1.2); flash27.add(flSpot); flSpot.position.set(0, 0, 0.2); flSpot.target.position.set(0, -0.6, 3); flash27.add(flSpot.target);
  // Taucherbrille (am Kopf des Erzählers)
  const goggles = new THREE.Group(); scene.add(goggles); box(0.66, 0.2, 0.08, new THREE.MeshPhysicalMaterial({ color: 0x9FE0FF, transparent: true, opacity: 0.45, roughness: 0.05 }), 0, 0, 0, goggles, false); box(0.7, 0.24, 0.04, std({ color: 0xFFBE0B }), 0, 0, -0.03, goggles, false);
  box(0.06, 0.5, 0.06, std({ color: 0xFFBE0B }), 0.36, 0.2, -0.1, goggles, false);
  // SEE (x = 7000): Sandboden, Seegras, Felsen, Blasen, Lichtstrahlen
  const lake = new THREE.Group(); scene.add(lake); const WEED = [], BUB = [];
  { const sT = tex(256, 256, 531, (g, r, w, h) => { g.fillStyle = "#D9C48E"; g.fillRect(0, 0, w, h); speck(g, r, w, h, 2200, ["#CDB57C", "#E3D09C", "#C4AA70"], 2, 4); }, [8, 8]);
    const f = add(new THREE.Mesh(new THREE.PlaneGeometry(60, 60), std({ map: sT, color: 0x9FC7C0 })), lake, false, true); f.rotation.x = -Math.PI / 2; f.position.set(LKX, 0, 0);
    const q = mulberry(541); for (let i = 0; i < 26; i++) { const x = LKX + (q() - 0.5) * 18, z = -2 - q() * 14; if (Math.abs(x - LKX) < 1.6 && z > -6) continue; const wd = new THREE.Group(); wd.position.set(x, 0, z); lake.add(wd);
      let par = wd; for (let k = 0; k < 5; k++) { const holder = new THREE.Group(); holder.position.y = k ? 0.55 : 0; par.add(holder); box(0.16, 0.6, 0.06, std({ color: [0x2F8F46, 0x3BA55C, 0x26773A][k % 3] }), 0, 0.3, 0, holder, false); par = holder; }
      wd.userData = { o: q() * 6 }; WEED.push(wd); }
    for (let i = 0; i < 9; i++) { const rk = add(new THREE.Mesh(new THREE.DodecahedronGeometry(0.3 + q() * 0.6, 0), std({ color: 0x6A7A80, flatShading: true })), lake); rk.position.set(LKX + (q() - 0.5) * 12, 0.1, -6 - q() * 8); }
    for (let i = 0; i < 40; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.04 + q() * 0.05, 8, 6), new THREE.MeshBasicMaterial({ color: 0xDFF6FF, transparent: true, opacity: 0.6 })); b.userData = { x: LKX + (q() - 0.5) * 6, z: -q() * 6 + 1, o: q(), sp: 0.4 + q() * 0.5 }; lake.add(b); BUB.push(b); }
    for (let i = 0; i < 6; i++) { const r = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 14), new THREE.MeshBasicMaterial({ map: rayT, color: 0xBFEFFF, transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); r.position.set(LKX - 5 + i * 2, 7, -6 - (i % 3) * 3); r.rotation.set(0, 0.4, 0.25); r.geometry.translate(0, 0, 0); r.rotation.x = Math.PI; lake.add(r); }
    const fish = []; for (let i = 0; i < 4; i++) { const fg = new THREE.Group(); box(0.3, 0.18, 0.08, std({ color: [0xFFBE0B, 0xFF4D8D, 0x3A86FF, 0x06D6A0][i] }), 0, 0, 0, fg, false); const tl = add(new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.16, 3), std({ color: 0xFF8A00 })), fg); tl.rotation.z = Math.PI / 2; tl.position.x = -0.2; fg.userData = { o: i * 1.7, y: 1.2 + i * 0.6, r: 2.5 + i }; lake.add(fg); fish.push(fg); } lake.userData = { fish }; }
  const lakeL = new THREE.DirectionalLight(0xBFEFFF, 0); lakeL.position.set(LKX + 2, 20, 4); lakeL.target.position.set(LKX, 0, -3); lake.add(lakeL); lake.add(lakeL.target);
  // SCHULDACH: Schild auf dem Dach (roofG wiederverwendet)
  const schoolSign27 = screen(5, 1.1, 600, 132, (g, k, w, h) => { g.fillStyle = "#14204A"; g.fillRect(0, 0, w, h); glowText(g, "TOWN SCHOOL", w / 2, h / 2 + 3, h * 0.6, "#FFD23F"); }); schoolSign27.position.set(RFX, 1.8, -7.3); roofG.add(schoolSign27); schoolSign27.userData.set("x");
  // UHRTURM INNEN (x = 7400)
  const towerIn = new THREE.Group(); scene.add(towerIn); const GEARS = [], TWL = [];
  { const stT = tex(256, 256, 551, (g, r, w, h) => { g.fillStyle = "#7A6E62"; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 32) for (let x = (y / 32) % 2 * 32; x < w + 64; x += 64) { g.fillStyle = ["#857868", "#6E6358", "#7F7366"][Math.floor(r() * 3)]; g.fillRect(x - 62, y + 2, 60, 28); } }, [3, 3]);
    const sm = std({ map: stT }); const f = add(new THREE.Mesh(new THREE.PlaneGeometry(10, 10), std({ map: floorT, color: 0x9A8A78 })), towerIn, false, true); f.rotation.x = -Math.PI / 2; f.position.set(TWX2, 0, 0);
    box(10, 9, 0.3, sm, TWX2, 4.5, 5, towerIn); box(0.3, 9, 10, sm, TWX2 - 5, 4.5, 0, towerIn); box(0.3, 9, 10, sm, TWX2 + 5, 4.5, 0, towerIn); box(10, 0.3, 10, std({ color: 0x3A2E24 }), TWX2, 9, 0, towerIn, false);
    // Rückwand mit runder Öffnung für das Ziffernblatt
    box(10, 2.2, 0.3, sm, TWX2, 1.1, -5, towerIn); box(10, 1.6, 0.3, sm, TWX2, 8.2, -5, towerIn); box(2.6, 5.2, 0.3, sm, TWX2 - 3.7, 4.8, -5, towerIn); box(2.6, 5.2, 0.3, sm, TWX2 + 3.7, 4.8, -5, towerIn);
    const cf = add(new THREE.Mesh(new THREE.CircleGeometry(2.4, 48), new THREE.MeshBasicMaterial({ color: 0xBFD4FF, transparent: true, opacity: 0.85, side: THREE.DoubleSide })), towerIn, false, false); cf.position.set(TWX2, 4.8, -5.05);
    const rim = add(new THREE.Mesh(new THREE.TorusGeometry(2.45, 0.14, 8, 48), std({ color: 0x3A2E24 })), towerIn, false, false); rim.position.set(TWX2, 4.8, -4.98);
    for (let k = 0; k < 12; k++) { const a = k / 12 * 6.28; box(0.12, 0.42, 0.05, basic({ color: 0x1B1410 }), TWX2 + Math.sin(a) * 2.05, 4.8 + Math.cos(a) * 2.05, -4.95, towerIn, false).rotation.z = -a; }
    const hh = box(0.16, 1.3, 0.05, basic({ color: 0x1B1410 }), TWX2, 5.4, -4.93, towerIn, false); const mh = box(0.1, 1.9, 0.05, basic({ color: 0x1B1410 }), TWX2, 5.7, -4.92, towerIn, false);
    // Balken, Zahnräder, Treppe
    for (const x of [-3, 0, 3]) box(0.4, 0.4, 10, std({ map: woodT }), TWX2 + x, 8.6, 0, towerIn, false);
    for (const [x, y, z, r, ry] of [[-4.6, 5.5, -1.5, 1.2, Math.PI / 2], [-4.6, 3.3, 1.2, 0.8, Math.PI / 2], [4.6, 6.0, 0.5, 1.4, Math.PI / 2], [4.6, 3.2, -2.2, 0.7, Math.PI / 2], [-1.6, 7.6, -4.7, 0.9, 0]]) {
      const gg = new THREE.Group(); gg.position.set(TWX2 + x, y, z); gg.rotation.y = ry; towerIn.add(gg); const gm = std({ color: 0xB08A3A, metalness: 0.7, roughness: 0.35 });
      add(new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.18, 24), gm), gg).rotation.x = Math.PI / 2; for (let k = 0; k < 12; k++) { const a = k / 12 * 6.28; const tth = box(0.22, 0.26, 0.18, gm, Math.cos(a) * (r + 0.1), Math.sin(a) * (r + 0.1), 0, gg, false); tth.rotation.z = a; } gg.userData = { sp: (GEARS.length % 2 ? -1 : 1) * 0.6 / r, ry }; GEARS.push(gg); }
    for (let k = 0; k < 8; k++) box(1.6, 0.18, 0.7, std({ map: woodT }), TWX2 + 3.6, 0.3 + k * 0.45, 4.2 - k * 0.6, towerIn);
    box(0.08, 3, 0.08, std({ color: 0x3A2E24 }), TWX2 + 2.8, 1.8, 3.4, towerIn, false);
    const moonIn = new THREE.SpotLight(0x8FB0FF, 0, 22, 0.6, 0.6, 1.0); moonIn.position.set(TWX2, 5, -7); moonIn.target.position.set(TWX2, 0, 1.5); towerIn.add(moonIn); towerIn.add(moonIn.target); TWL.push(moonIn);
    for (const x of [-2.5, 2.5]) { const pl = new THREE.PointLight(0xFFD49A, 0, 14, 1.3); pl.position.set(TWX2 + x, 7.6, 0.5); towerIn.add(pl); TWL.push(pl); const bulb = add(new THREE.Mesh(new THREE.SphereGeometry(0.18, 12, 10), basic({ color: 0x4A4030 })), towerIn, false, false); bulb.position.set(TWX2 + x, 8.0, 0.5); pl.userData.bulb = bulb; box(0.03, 0.8, 0.03, std({ color: 0x222222 }), TWX2 + x, 8.5, 0.5, towerIn, false); }
    towerIn.userData = { hh, mh }; }
  const TDUST = []; for (let i = 0; i < 60; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xCFE0FF, transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending })); const q = mulberry(560 + i);
    s.userData = { x: (q() - 0.5) * 8, y: 0.5 + q() * 7, z: (q() - 0.5) * 8, o: q() }; s.scale.setScalar(0.05 + q() * 0.06); towerIn.add(s); TDUST.push(s); }
  const puff = []; for (let i = 0; i < 14; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xB8B0A0, transparent: true, opacity: 0, depthWrite: false })); s.userData = { a: i / 14 * 6.28, o: (i * 0.31) % 1 }; scene.add(s); s.visible = false; puff.push(s); }
  // Konfetti (Partys)
  const CONF27 = []; for (let i = 0; i < 60; i++) { const c = box(0.08, 0.02, 0.12, basic({ color: [0xFF4D8D, 0xFFBE0B, 0x3A86FF, 0x06D6A0, 0x8338EC][i % 5] }), 0, 0, 0, scene, false); const q = mulberry(600 + i); c.userData = { x: (q() - 0.5) * 9, z: (q() - 0.5) * 12, o: q(), sp: 0.5 + q() * 0.5 }; c.visible = false; CONF27.push(c); }
  // Billboard-Texte für Video 27
  const drawBillboard26 = drawBillboard;
  drawBillboard = function (g, k, w, h) {
    if (k !== "token27" && k !== "left1") return drawBillboard26(g, k, w, h);
    g.fillStyle = k === "left1" ? "#2A0C14" : "#1A1030"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(255,255,255,0.04)"; for (let y = 0; y < h; y += 6) g.fillRect(0, y, w, 2);
    if (k === "token27") { const gr = g.createRadialGradient(w * 0.24, h * 0.5, 10, w * 0.24, h * 0.5, h * 0.36); gr.addColorStop(0, "#FFF2A8"); gr.addColorStop(1, "#C98A10"); g.fillStyle = gr; g.beginPath(); g.arc(w * 0.24, h * 0.5, h * 0.32, 0, 6.3); g.fill();
      g.fillStyle = "#FFFBE0"; g.beginPath(); for (let q = 0; q < 10; q++) { const a = -Math.PI / 2 + q * Math.PI / 5, r = (q % 2 ? 0.08 : 0.2) * h; g.lineTo(w * 0.24 + Math.cos(a) * r, h * 0.5 + Math.sin(a) * r); } g.fill();
      glowText(g, "GOLDEN TOKEN", w * 0.66, h * 0.26, h * 0.13, "#FFC531"); big(g, "FIND IT = 1 WISH", w * 0.66, h * 0.5, h * 0.1, "#FFFFFF"); glowText(g, "UNFOUND: 50 YEARS", w * 0.66, h * 0.74, h * 0.09, "#FF4D5E"); }
    if (k === "left1") { big(g, "CHESTS LEFT", w / 2, h * 0.24, h * 0.13, "#FFFFFF"); glowText(g, "1", w / 2, h * 0.62, h * 0.5, "#FFC531"); }
    g.strokeStyle = "#FFC531"; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
  };
  // Viele Kisten (Layouts)
  const MANY = []; for (let i = 0; i < 16; i++) { const c = chest(scene, 0, 0, 0, 0, 1); c.visible = false; MANY.push(c); }
  const LAY = {
    town: [[-5.6, 22, 30], [5.4, 18, -40], [-5.2, 12, 10], [5.6, 6, -20], [-3.0, 15, 60], [2.6, 9, -70], [-5.4, -2, 20], [5.2, -6, -30], [0.6, 20, 0], [-1.8, 4, 80], [3.6, 26, -10], [-5.8, 30, 40], [5.4, 32, -50], [1.5, -10, 15]],
    linda: [[-4.6, 8.6, 70], [-5.0, 6.4, 30], [-4.2, 4.6, 120], [-2.6, 9.4, -20], [-5.4, 10.4, 160], [-1.8, 4.4, 40]],
    row: [[-3.0, 28, 0], [-1.5, 26, 0], [0, 24, 0], [1.5, 22, 0], [3.0, 20, 0], [-3.0, 18, 0], [-1.5, 16, 0], [0, 14, 0], [1.5, 12, 0], [3.0, 10, 0]],
    pile: [[-1.2, 20.6, 20], [1.1, 20.3, -30], [-0.4, 21.6, 60], [0.6, 21.4, 100], [-1.8, 19.4, -60], [1.9, 19.2, 30], [-0.2, 19.0, 140], [0.0, 20.4, 0, 1.2]],
  };
  const NARR = { shirt: 0x2BB673, pants: 0x22304A, design: "tungimg", hair: "rainbowcap", hairCol: 0x3A2214, skin: 0xE0AC69 }; // Townie – Kanal-Erzähler
  Object.assign(A, {
    me: makeChar(NARR),
    kevin: makeChar({ shirt: 0xE63946, pants: 0x2E3A59, design: "star", hair: "messy", hairCol: 0xE8C66A, skin: 0xFFDBAC }),
    linda: makeChar({ shirt: 0xF4A261, pants: 0x4A4A6A, design: "stripe", hair: "long", hairCol: 0xC98B3C, skin: 0xF1C27D, blush: true }),
    granny: makeChar({ shirt: 0xC77DFF, pants: 0x5C4A7A, design: null, hair: "bun", hairCol: 0xEDEDED, skin: 0xEBC9A4, glasses: true }),
    mayor: makeChar({ shirt: 0x1E1E2A, pants: 0x1E1E2A, design: "suit", hair: "tophat", skin: 0xF0C49A, stache: true, shoe: 0x111111 }),
    seeker: makeChar({ shirt: 0x5E8C6A, pants: 0x3D3D5C, design: "zip", hair: "cap", capCol: 0x3A86FF, skin: 0xC68642 }),
  });

  // =================== LAUGH TAX (Video 28) ===================
  // neue Gesichter: lachen (Augen zu, großer Mund, Tränen) und verkneifen (rote Backen)
  const faceTex27 = faceTex;
  faceTex = function (ex, o) {
    if (ex !== "laugh" && ex !== "holdin" && ex !== "toothless") return faceTex27(ex, o);
    const key = ex + "|" + (o.glasses ? 1 : 0) + "|" + (o.stache ? 1 : 0) + "|28"; if (FACE[key]) return FACE[key];
    const c = cv(256, 256), g = c.getContext("2d"), ink = "#1B1410"; g.lineCap = "round"; g.lineJoin = "round"; const L = 92, Rr = 164, EY = 112, MY = 182;
    if (ex === "laugh" || ex === "toothless") { g.strokeStyle = ink; g.lineWidth = 10; for (const x of [L, Rr]) { g.beginPath(); g.moveTo(x - 20, EY - 10); g.lineTo(x + 2, EY); g.lineTo(x - 20, EY + 10); g.stroke(); }
      g.save(); g.translate(256, 0); g.scale(-1, 1); g.beginPath(); g.moveTo(256 - Rr - 20, EY - 10); g.restore();
      g.fillStyle = "#5A1414"; g.beginPath(); g.moveTo(70, MY - 22); g.quadraticCurveTo(128, MY + 62, 186, MY - 22); g.closePath(); g.fill();
      if (ex === "laugh") { g.fillStyle = "#FFF"; g.fillRect(80, MY - 22, 96, 12); } g.fillStyle = "#FF7A8A"; g.beginPath(); g.ellipse(128, MY + 14, 26, 12, 0, 0, 6.3); g.fill();
      g.fillStyle = "rgba(80,170,255,0.9)"; g.beginPath(); g.ellipse(L - 30, EY + 22, 8, 14, 0, 0, 6.3); g.ellipse(Rr + 30, EY + 22, 8, 14, 0, 0, 6.3); g.fill(); }
    if (ex === "holdin") { g.strokeStyle = ink; g.lineWidth = 10; g.beginPath(); g.moveTo(L - 22, EY - 10); g.lineTo(L + 4, EY); g.lineTo(L - 22, EY + 10); g.moveTo(Rr + 22, EY - 10); g.lineTo(Rr - 4, EY); g.lineTo(Rr + 22, EY + 10); g.stroke();
      g.fillStyle = "rgba(255,60,60,0.55)"; g.beginPath(); g.ellipse(56, 168, 28, 20, 0, 0, 6.3); g.ellipse(200, 168, 28, 20, 0, 0, 6.3); g.fill();
      g.lineWidth = 8; g.beginPath(); g.moveTo(98, MY); for (let i = 0; i <= 6; i++) g.lineTo(98 + i * 10, MY + (i % 2 ? -6 : 6)); g.stroke(); }
    if (o.glasses) { g.strokeStyle = "#222"; g.lineWidth = 7; g.strokeRect(L - 32, EY - 30, 64, 58); g.strokeRect(Rr - 32, EY - 30, 64, 58); }
    if (o.stache) { g.fillStyle = "#2A1A10"; g.beginPath(); g.ellipse(108, MY - 40, 26, 10, 0.2, 0, 6.3); g.ellipse(148, MY - 40, 26, 10, -0.2, 0, 6.3); g.fill(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; FACE[key] = t; return t; };
  // Text-Sprites ("HA!", "-$5", ...)
  const TXT = {}; function txtTex(k) { if (TXT[k]) return TXT[k]; const c = cv(512, 256), g = c.getContext("2d"); const col = k.startsWith("-$") || k.startsWith("$") || k === "BEEP!" ? "#FF3B4E" : k === "FREE" ? "#5CF08C" : "#FFD23F";
    const fs = Math.min(150, 900 / Math.max(3, k.length)); g.font = fs + "px Lilita, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.lineWidth = 26; g.strokeStyle = "#000"; g.lineJoin = "round"; g.strokeText(k, 256, 132); g.fillStyle = col; g.fillText(k, 256, 132);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; TXT[k] = t; return t; }
  const crowdLaughPos = (i) => { const q = mulberry(1200 + i); const a = q(), b = q(); return [-3.4 + (i % 5) * 1.7 + (b - 0.5) * 0.7, 6 - Math.floor(i / 5) * 2.6 + (a - 0.5) * 0.8, (a - 0.5) * 120 + (b > 0.6 ? 180 : 0)]; };
  const POPS = []; for (let i = 0; i < 16; i++) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: txtTex("HA!"), transparent: true, depthWrite: false, toneMapped: false })); sp.visible = false; scene.add(sp); POPS.push(sp); }
  // HA-Meter
  function drawMeter(g, k, w, h) { g.fillStyle = k === "beep" ? "#3A0008" : "#0E2A18"; g.fillRect(0, 0, w, h); big(g, k === "boom" ? "ERR" : "HA", w / 2, h * 0.35, h * 0.32, k === "beep" ? "#FF3B4E" : "#5CF08C");
    g.strokeStyle = "#FFF"; g.lineWidth = 6; g.beginPath(); g.arc(w / 2, h * 0.95, h * 0.42, Math.PI * 1.15, Math.PI * 1.85); g.stroke(); const a = k === "beep" ? -0.25 : k === "boom" ? 0.05 : -0.8;
    g.strokeStyle = k === "beep" ? "#FF3B4E" : "#FFD23F"; g.lineWidth = 8; g.beginPath(); g.moveTo(w / 2, h * 0.95); g.lineTo(w / 2 + Math.sin(a) * h * 0.4, h * 0.95 - Math.cos(a) * h * 0.4); g.stroke(); }
  const meter = new THREE.Group(); scene.add(meter); box(0.34, 0.46, 0.12, std({ color: 0xFFBE0B }), 0, 0.2, 0, meter, false); const meterS = screen(0.26, 0.24, 160, 148, drawMeter); meterS.position.set(0, 0.26, 0.065); meter.add(meterS);
  box(0.04, 0.2, 0.04, std({ color: 0x333333 }), 0.12, 0.52, 0, meter, false); const meterLed = add(new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), basic({ color: 0x3A0008, toneMapped: false })), meter, false, false); meterLed.position.set(0.12, 0.64, 0); meter.visible = false;
  // Handy (Katzenvideo)
  function drawCat(g, cx, cy, s, col) { g.fillStyle = col || "#F4A261"; g.fillRect(cx - s, cy - s * 0.8, s * 2, s * 1.6); g.beginPath(); g.moveTo(cx - s, cy - s * 0.8); g.lineTo(cx - s * 0.6, cy - s * 1.5); g.lineTo(cx - s * 0.2, cy - s * 0.8); g.moveTo(cx + s, cy - s * 0.8); g.lineTo(cx + s * 0.6, cy - s * 1.5); g.lineTo(cx + s * 0.2, cy - s * 0.8); g.fill();
    g.fillStyle = "#1B1410"; g.fillRect(cx - s * 0.5, cy - s * 0.3, s * 0.22, s * 0.3); g.fillRect(cx + s * 0.28, cy - s * 0.3, s * 0.22, s * 0.3); g.fillStyle = "#FF8FB8"; g.fillRect(cx - s * 0.1, cy + s * 0.1, s * 0.2, s * 0.14);
    g.strokeStyle = "#1B1410"; g.lineWidth = s * 0.06; g.beginPath(); g.moveTo(cx - s * 1.3, cy + s * 0.1); g.lineTo(cx - s * 0.6, cy + s * 0.2); g.moveTo(cx + s * 1.3, cy + s * 0.1); g.lineTo(cx + s * 0.6, cy + s * 0.2); g.stroke(); }
  const phone28 = new THREE.Group(); scene.add(phone28); box(0.2, 0.36, 0.03, std({ color: 0x111111, roughness: 0.3 }), 0, 0, 0, phone28, false);
  const phoneCat = screen(0.18, 0.32, 180, 320, (g, k, w, h) => { g.fillStyle = "#8EC9F2"; g.fillRect(0, 0, w, h); drawCat(g, w / 2, h * 0.55, w * 0.3);  }); phoneCat.position.z = -0.018; phoneCat.rotation.y = Math.PI; phoneCat.material.side = THREE.DoubleSide; phone28.add(phoneCat); phoneCat.userData.set("x"); phone28.visible = false;
  // Katze (Kevins Katze)
  const cat = new THREE.Group(); scene.add(cat); { const om = std({ color: 0xF4A261 }), wm = std({ color: 0xFFF4E6 }); box(0.42, 0.36, 0.8, om, 0, 0.42, 0, cat); const hd = new THREE.Group(); hd.position.set(0, 0.72, 0.4); cat.add(hd);
    box(0.44, 0.38, 0.36, om, 0, 0, 0, hd); box(0.24, 0.14, 0.06, wm, 0, -0.08, 0.19, hd, false); for (const sx of [-1, 1]) { const ear = add(new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.18, 4), om), hd); ear.position.set(sx * 0.14, 0.26, 0); ear.rotation.y = Math.PI / 4; box(0.06, 0.09, 0.02, basic({ color: 0x111111 }), sx * 0.1, 0.04, 0.185, hd, false); }
    box(0.06, 0.05, 0.02, basic({ color: 0xFF8FB8 }), 0, -0.04, 0.23, hd, false); for (const [x, z] of [[-0.14, 0.28], [0.14, 0.28], [-0.14, -0.28], [0.14, -0.28]]) box(0.12, 0.26, 0.12, om, x, 0.13, z, cat);
    const tl = box(0.08, 0.08, 0.5, om, 0, 0.72, -0.52, cat, false); tl.rotation.x = -0.9; cat.userData = { hd, tl }; } cat.visible = false;
  const leash = box(0.025, 0.025, 1, std({ color: 0xE63946 }), 0, 0, 0, scene, false); leash.visible = false;
  // Gläser mit Lachgeld
  const jarG = new THREE.Group(); scene.add(jarG); const JARS = []; { const q = mulberry(701); const glassJ = new THREE.MeshPhysicalMaterial({ color: 0xDDF2FF, transparent: true, opacity: 0.3, roughness: 0.05, side: THREE.DoubleSide, depthWrite: false });
    const coinM = std({ color: 0xFFC531, metalness: 0.8, roughness: 0.3, emissive: 0x5A3A00, emissiveIntensity: 0.5 }); const lidM = std({ color: 0xD62828 });
    const labT = tex(128, 64, 711, (g) => { g.fillStyle = "#FFF7E0"; g.fillRect(0, 0, 128, 64); big(g, "HA", 64, 34, 42, "#D62828"); });
    for (let i = 0; i < 18; i++) { const j = new THREE.Group(); const hgt = 0.7 + q() * 0.5; const gl2 = add(new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, hgt, 18, 1, true), glassJ), j, false, false); gl2.position.y = hgt / 2;
      const fill = add(new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, hgt * (0.4 + q() * 0.5), 16), coinM), j, false, false); fill.position.y = fill.geometry.parameters.height / 2; add(new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.08, 18), lidM), j).position.y = hgt + 0.04;
      const lb = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.15), std({ map: labT })); lb.position.set(0, hgt * 0.55, 0.285); j.add(lb); jarG.add(j); JARS.push(j); } } jarG.visible = false;
  // TV-Wand + Sessel + roter Knopf im Turm
  const tvWall = new THREE.Group(); towerIn.add(tvWall); const TVCOL = ["#8EC9F2", "#FFD6E8", "#C9F2C7", "#FFE9A8"]; const TVW = [];
  for (let r = 0; r < 3; r++) for (let k = 0; k < 4; k++) { const sc3 = screen(1.0, 0.7, 200, 140, (g, kk, w, h) => { const n = +kk; g.fillStyle = TVCOL[n % 4]; g.fillRect(0, 0, w, h); drawCat(g, w / 2 + (n % 3 - 1) * 20, h * 0.58, h * 0.24, ["#F4A261", "#9A9AA6", "#2B2B33", "#FFF4E6"][n % 4]); });
    const fr = box(1.12, 0.82, 0.12, std({ color: 0x111111 }), 0, 0, -0.07, null, false); scene.remove(fr); const tvg = new THREE.Group(); tvg.add(fr); tvg.add(sc3); sc3.position.z = 0.0; tvg.position.set(TWX2 - 4.75, 1.6 + r * 1.0, -2.4 + k * 1.2); tvg.rotation.y = Math.PI / 2; tvWall.add(tvg); sc3.userData.set(String(r * 4 + k)); TVW.push(sc3); }
  const tvGlow = new THREE.PointLight(0x9FD8FF, 0, 9, 1.4); tvGlow.position.set(TWX2 - 3.6, 2.6, -0.6); towerIn.add(tvGlow);
  const chair = new THREE.Group(); chair.position.set(TWX2 - 1.4, 0, -0.6); chair.rotation.y = -Math.PI / 2; towerIn.add(chair); { const cm = std({ color: 0x8A1C2B, roughness: 0.6 }); box(1.4, 0.5, 1.1, cm, 0, 0.35, 0, chair); box(1.4, 1.2, 0.3, cm, 0, 0.9, -0.45, chair); box(0.25, 0.75, 1.1, cm, -0.7, 0.55, 0, chair); box(0.25, 0.75, 1.1, cm, 0.7, 0.55, 0, chair); }
  const btnG = new THREE.Group(); btnG.position.set(TWX2 + 2.6, 0, -2.6); towerIn.add(btnG); box(0.7, 1.0, 0.7, std({ color: 0x3A3F4B }), 0, 0.5, 0, btnG); const redBtn = add(new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.25, 0.14, 24), std({ color: 0xE11D2A, emissive: 0x5A0008 })), btnG); redBtn.position.y = 1.06;
  const btnSign = screen(0.9, 0.3, 300, 100, (g, k, w, h) => { g.fillStyle = "#111"; g.fillRect(0, 0, w, h); glowText(g, "TOWN SPEAKERS", w / 2, h / 2 + 2, h * 0.45, "#FFD23F"); }); btnSign.position.set(0, 0.75, 0.36); btnG.add(btnSign); btnSign.userData.set("x");
  const turnTowerExtras = (on) => { tvWall.visible = on; chair.visible = on; btnG.visible = on; };
  // Stadtlautsprecher (Trichter) an Laternen + Uhrturm, Schallringe
  const SPK28 = []; const hornM = std({ color: 0xBFC5CE, metalness: 0.6, roughness: 0.35 });
  for (const [x, y, z, ry] of [[-4.6, 4.9, 14, Math.PI / 2], [4.6, 4.9, -11, -Math.PI / 2], [-4.6, 4.9, -6, Math.PI / 2], [4.6, 4.9, -16, -Math.PI / 2], [0, 25.4, -42.7, 0], [-4.6, 4.9, 24, Math.PI / 2]]) {
    const hg = new THREE.Group(); hg.position.set(x, y, z); hg.rotation.y = ry; street.add(hg); const hn = add(new THREE.Mesh(new THREE.ConeGeometry(y > 20 ? 0.9 : 0.35, y > 20 ? 1.4 : 0.6, 16, 1, true), hornM), hg); hornM.side = THREE.DoubleSide; hn.rotation.x = -Math.PI / 2; hn.position.z = y > 20 ? 0.6 : 0.3; SPK28.push(hg); }
  const RINGS = []; for (let i = 0; i < 12; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(1, 0.04, 6, 32), new THREE.MeshBasicMaterial({ color: 0xFFE27A, transparent: true, depthWrite: false, toneMapped: false })); r.visible = false; scene.add(r); RINGS.push(r); }
  // Zähne
  const teeth = new THREE.Group(); scene.add(teeth); { const pm = std({ color: 0xFF8FA6 }), wm2 = std({ color: 0xFFFFFF }); box(0.34, 0.06, 0.2, pm, 0, 0, 0, teeth, false); for (let k = 0; k < 6; k++) box(0.05, 0.07, 0.04, wm2, -0.13 + k * 0.052, 0.06, 0.08, teeth, false); } teeth.visible = false;
  // Geldberg (Oma) + Rauch/Funken für explodierende Meter
  const cash = new THREE.Group(); scene.add(cash); { const q = mulberry(731); const bm = std({ color: 0x5DAF45 }), bm2 = std({ color: 0x8FD16A }); for (let i = 0; i < 60; i++) { const r = Math.sqrt(q()) * 1.4, a = q() * 6.28; const b = box(0.5, 0.12, 0.26, i % 3 ? bm : bm2, Math.cos(a) * r, Math.max(0, 1.1 - r * 0.8) * (0.4 + q() * 0.6), Math.sin(a) * r, cash); b.rotation.y = q() * 3; }
    const gb = std({ color: 0xFFC531, metalness: 0.8, roughness: 0.3, emissive: 0x3A2400 }); for (let i = 0; i < 8; i++) box(0.4, 0.16, 0.2, gb, (q() - 0.5) * 1.8, 0.1, (q() - 0.5) * 1.8, cash).rotation.y = q() * 3; } cash.visible = false;
  const SMOKE = []; for (let i = 0; i < 10; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0x444444, transparent: true, depthWrite: false })); s.visible = false; scene.add(s); SMOKE.push(s); }
  // Billboard/TV: Lachsteuer
  const drawBillboard27 = drawBillboard;
  drawBillboard = function (g, k, w, h) {
    if (k !== "tax" && k !== "free28") return drawBillboard27(g, k, w, h);
    g.fillStyle = k === "tax" ? "#2A0C14" : "#0F2A1C"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(255,255,255,0.04)"; for (let y = 0; y < h; y += 6) g.fillRect(0, y, w, 2);
    if (k === "tax") { glowText(g, "LAUGH TAX", w / 2, h * 0.17, h * 0.15, "#FFD23F"); const rows = [["HA!", "$5"], ["hehe", "$2.50"], ["SNORT", "$10"]];
      rows.forEach(([a, b], i) => { big(g, a, w * 0.32, h * (0.4 + i * 0.19), h * 0.12, "#FFFFFF"); glowText(g, b, w * 0.7, h * (0.4 + i * 0.19), h * 0.13, "#FF3B4E"); }); }
    else { big(g, "LAUGHING IS NOW", w / 2, h * 0.3, h * 0.11, "#FFFFFF"); glowText(g, "FREE", w / 2, h * 0.62, h * 0.34, "#5CF08C"); }
    g.strokeStyle = "#FFC531"; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
  };
  Object.assign(A, { cop: makeChar({ shirt: 0x1E3A8A, pants: 0x1E2A4A, design: "star", hair: "cap", capCol: 0x1E3A8A, skin: 0xC68642, stache: true }),
    snorter: makeChar({ shirt: 0x06D6A0, pants: 0x3D3D5C, design: "stripe", hair: "bald", hairCol: 0x6B3E1E, skin: 0xF1C27D }) });

  // =================== HUSS vs TUNG (Video 29) ===================
  const CTX = 8200;
  const court = new THREE.Group(); scene.add(court); const FLOOD = [];
  { const cT = tex(512, 1024, 801, (g, r, w, h) => { g.fillStyle = "#2B5FA8"; g.fillRect(0, 0, w, h); speck(g, r, w, h, 1500, ["#2A5AA0", "#3066B2"], 1, 3); g.strokeStyle = "#FFFFFF"; g.lineWidth = 8;
      g.strokeRect(20, 20, w - 40, h - 40); g.beginPath(); g.moveTo(20, h / 2); g.lineTo(w - 20, h / 2); g.stroke(); g.beginPath(); g.arc(w / 2, h / 2, 70, 0, 6.3); g.stroke();
      for (const y0 of [20, h - 20]) { const s = y0 < h / 2 ? 1 : -1; g.fillStyle = "#E8742C"; g.fillRect(w / 2 - 80, s > 0 ? y0 : y0 - 230, 160, 230); g.strokeRect(w / 2 - 80, s > 0 ? y0 : y0 - 230, 160, 230);
        g.beginPath(); g.arc(w / 2, y0 + s * 230, 80, s > 0 ? 0 : Math.PI, s > 0 ? Math.PI : 2 * Math.PI); g.stroke(); g.beginPath(); g.arc(w / 2, y0, 220, s > 0 ? 0 : Math.PI, s > 0 ? Math.PI : 2 * Math.PI); g.stroke(); }
      g.save(); g.translate(w / 2, h / 2); g.rotate(-Math.PI / 2); g.font = "bold 60px Lilita, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "rgba(255,210,63,0.9)"; g.fillText("TOWN COURT", 0, 0); g.restore(); });
    const fl = add(new THREE.Mesh(new THREE.PlaneGeometry(15, 28), std({ map: cT, roughness: 0.55 })), court, false, true); fl.rotation.x = -Math.PI / 2; fl.position.set(CTX, 0.01, 0);
    const gnd = add(new THREE.Mesh(new THREE.PlaneGeometry(90, 90), std({ map: grassT, color: 0x6A8A5A })), court, false, true); gnd.rotation.x = -Math.PI / 2; gnd.position.set(CTX, -0.01, 0);
    const fenceT = tex(64, 64, 811, (g) => { g.clearRect(0, 0, 64, 64); g.strokeStyle = "rgba(200,205,215,0.9)"; g.lineWidth = 3; g.beginPath(); g.moveTo(0, 0); g.lineTo(64, 64); g.moveTo(64, 0); g.lineTo(0, 64); g.stroke(); }, [30, 3]);
    const fm = new THREE.MeshStandardMaterial({ map: fenceT, transparent: true, side: THREE.DoubleSide, alphaTest: 0.3, metalness: 0.5, roughness: 0.4 });
    for (const [w, x, z, ry] of [[17, 0, -15, 0], [17, 0, 15, 0], [30, -8.5, 0, Math.PI / 2]]) { const f = add(new THREE.Mesh(new THREE.PlaneGeometry(w, 3.2), fm), court, false, false); f.position.set(CTX + x, 1.6, z); f.rotation.y = ry; }
    // Körbe
    for (const s of [-1, 1]) { const hg = new THREE.Group(); hg.position.set(CTX, 0, s * 13); hg.rotation.y = s > 0 ? Math.PI : 0; court.add(hg);
      box(0.25, 3.6, 0.25, std({ color: 0x2B2B33, metalness: 0.6 }), 0, 1.8, -0.9, hg); box(0.18, 0.18, 1.0, std({ color: 0x2B2B33 }), 0, 3.5, -0.45, hg);
      const bbT = tex(256, 160, 821, (g) => { g.fillStyle = "#F4F4F4"; g.fillRect(0, 0, 256, 160); g.strokeStyle = "#D62828"; g.lineWidth = 10; g.strokeRect(6, 6, 244, 148); g.strokeRect(84, 70, 88, 70); });
      box(1.8, 1.1, 0.06, std({ map: bbT }), 0, 3.7, 0, hg); const rim = add(new THREE.Mesh(new THREE.TorusGeometry(0.23, 0.025, 8, 24), std({ color: 0xFF6A00, metalness: 0.4 })), hg); rim.rotation.x = Math.PI / 2; rim.position.set(0, 3.05, 0.3);
      const net = add(new THREE.Mesh(new THREE.CylinderGeometry(0.23, 0.15, 0.4, 12, 3, true), new THREE.MeshBasicMaterial({ color: 0xFFFFFF, wireframe: true })), hg, false, false); net.position.set(0, 2.84, 0.3); }
    // Flutlicht
    for (const [x, z] of [[-9.5, -10], [9.5, -10], [-9.5, 10], [9.5, 10]]) { box(0.3, 9, 0.3, std({ color: 0x5A606C, metalness: 0.6 }), CTX + x, 4.5, z, court); box(1.6, 0.8, 0.5, std({ color: 0x333333 }), CTX + x * 0.96, 9.1, z, court);
      const bl = box(1.4, 0.6, 0.06, basic({ color: 0xFFFBE8, toneMapped: false }), CTX + x * 0.96, 9.0, z + (z < 0 ? 0.28 : -0.28), court, false);
      const sp = new THREE.SpotLight(0xFFF4DD, 0, 60, 0.75, 0.5, 1.0); sp.position.set(CTX + x * 0.96, 9, z); sp.target.position.set(CTX + x * 0.2, 0, z * 0.3); court.add(sp); court.add(sp.target); FLOOD.push(sp); }
    // Tribüne (rechte Seite, x + 9..13)
    for (let k = 0; k < 5; k++) box(3.0 - k * 0.0, 0.5, 18, std({ color: k % 2 ? 0x8A929C : 0x9AA2AC }), CTX + 9.8 + k * 0.7, 0.25 + k * 0.5, 0, court); }
  const scoreB = screen(3.2, 1.6, 400, 200, (g, k, w, h) => { g.fillStyle = "#0A0C12"; g.fillRect(0, 0, w, h); big(g, "TOWNIE", w * 0.27, h * 0.22, h * 0.13, "#FFFFFF"); big(g, "TUNG", w * 0.73, h * 0.22, h * 0.13, "#FFFFFF");
    const [a, b] = k.split("-"); glowText(g, a, w * 0.27, h * 0.64, h * 0.5, "#FF3B30"); glowText(g, b, w * 0.73, h * 0.64, h * 0.5, "#FF3B30"); g.strokeStyle = "#FFC531"; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6); });
  scoreB.position.set(CTX - 8.3, 5.2, 0); scoreB.rotation.y = Math.PI / 2; court.add(scoreB); box(0.2, 5, 0.2, std({ color: 0x2B2B33 }), CTX - 8.45, 2.5, 0, court); box(0.1, 1.8, 3.4, std({ color: 0x111111 }), CTX - 8.4, 5.2, 0, court);
  // Ball
  const ballT = tex(128, 64, 831, (g) => { g.fillStyle = "#E8742C"; g.fillRect(0, 0, 128, 64); g.strokeStyle = "#2A1A10"; g.lineWidth = 3; g.beginPath(); g.moveTo(0, 32); g.lineTo(128, 32); g.moveTo(32, 0); g.lineTo(32, 64); g.moveTo(96, 0); g.lineTo(96, 64); g.stroke(); });
  const ball29 = add(new THREE.Mesh(new THREE.SphereGeometry(0.13, 20, 14), std({ map: ballT, roughness: 0.7 })), scene); ball29.visible = false;
  // Tung Tung Tung Sahur
  const tungFaceTex = (ex) => { const c = cv(256, 384), g = c.getContext("2d"); const gr = g.createLinearGradient(0, 0, 256, 0); gr.addColorStop(0, "#7A4520"); gr.addColorStop(0.5, "#A8652E"); gr.addColorStop(1, "#7A4520"); g.fillStyle = gr; g.fillRect(0, 0, 256, 384);
    for (let i = 0; i < 18; i++) { g.strokeStyle = "rgba(60,30,10,0.35)"; g.lineWidth = 2; g.beginPath(); const x = (i * 53) % 256; g.moveTo(x, 0); g.bezierCurveTo(x + 8, 120, x - 8, 260, x + 4, 384); g.stroke(); }
    const ink = "#1B1006"; const EY = 120;
    for (const x of [82, 174]) { g.fillStyle = "#4A2810"; g.beginPath(); g.ellipse(x, EY, 48, 44, 0, 0, 6.3); g.fill(); g.fillStyle = "#FFF6E8"; g.beginPath(); g.ellipse(x, EY, 38, 36, 0, 0, 6.3); g.fill(); g.fillStyle = ink; g.beginPath(); g.arc(x + (ex === "side" ? 12 : 0), EY + 3, ex === "shock" ? 12 : 20, 0, 6.3); g.fill(); g.fillStyle = "#FFF"; g.beginPath(); g.arc(x - 6, EY - 6, 6, 0, 6.3); g.fill(); }
    g.strokeStyle = "#3A1E0A"; g.lineWidth = 12; g.lineCap = "round"; const bA = ex === "cry" ? -0.35 : ex === "angry" ? 0.35 : 0.1; for (const [x, s] of [[82, 1], [174, -1]]) { g.beginPath(); g.moveTo(x - 40, 62 + s * bA * 30); g.lineTo(x + 40, 62 - s * bA * 30); g.stroke(); }
    g.fillStyle = "#8A4E22"; g.beginPath(); g.moveTo(128, 140); g.lineTo(108, 215); g.lineTo(148, 215); g.fill(); g.strokeStyle = ink; g.lineWidth = 9;
    if (ex === "cry") { g.beginPath(); g.arc(128, 300, 46, 1.15 * Math.PI, 1.85 * Math.PI); g.stroke(); g.fillStyle = "rgba(90,180,255,0.95)"; g.fillRect(70, 150, 18, 160); g.fillRect(166, 150, 18, 160); }
    else if (ex === "shock") { g.fillStyle = "#3A0E08"; g.beginPath(); g.ellipse(128, 270, 30, 40, 0, 0, 6.3); g.fill(); }
    else { g.fillStyle = "#3A0E08"; g.beginPath(); g.moveTo(66, 245); g.quadraticCurveTo(128, 330, 190, 245); g.quadraticCurveTo(128, 280, 66, 245); g.fill(); g.fillStyle = "#FFF6E8"; g.beginPath(); g.moveTo(80, 252); g.quadraticCurveTo(128, 276, 176, 252); g.lineTo(176, 258); g.quadraticCurveTo(128, 284, 80, 258); g.fill(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
  const TFACE = { smile: tungFaceTex("smile"), cry: tungFaceTex("cry"), shock: tungFaceTex("shock"), angry: tungFaceTex("angry"), side: tungFaceTex("side") };
  const tung = new THREE.Group(); scene.add(tung); tung.visible = false;
  { const wood = new THREE.MeshStandardMaterial({ color: 0x8E5B2E, roughness: 0.52 }); const woodL = new THREE.MeshStandardMaterial({ color: 0x9E6836, roughness: 0.45 }); const woodD = new THREE.MeshStandardMaterial({ color: 0x6E4020, roughness: 0.6 });
    const groove = std({ color: 0x3E200C, roughness: 0.7 }); const brM = std({ color: 0x24140A, roughness: 0.8 });
    const B0 = 1.95, BH = 3.0, RR = 0.62; const prof = [[0, 0], [RR - 0.03, 0], [RR, 0.04], [RR, BH - 0.2], [RR - 0.03, BH - 0.08], [RR - 0.1, BH - 0.01], [0, BH]].map(([x, y]) => new THREE.Vector2(x, y));
    const bd = add(new THREE.Mesh(new THREE.LatheGeometry(prof, 48), wood), tung); bd.position.y = B0;
    const zs = (x, y) => Math.sqrt(Math.max(0, RR * RR - x * x));   // Oberfläche vorne
    const grainM = new THREE.MeshStandardMaterial({ color: 0x7E4E26, roughness: 0.6 }); for (let i = 0; i < 10; i++) { const a2 = -1.3 + i * 0.29; const L2 = 0.4 + (i % 3) * 0.3; const ln = add(new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, L2, 4), grainM), tung, false, false); ln.position.set(Math.sin(a2) * (RR + 0.001), B0 + 0.3 + L2 / 2 + (i % 4) * 0.25, Math.cos(a2) * (RR + 0.001)); }
    const face = new THREE.Group(); tung.add(face); const FY = B0 + BH - 0.42;  // Höhe Augen
    const pupils = [];
    for (const sx of [-1, 1]) { const ex = sx * 0.26, ez = zs(ex) - 0.07;
      const scl = add(new THREE.Mesh(new THREE.SphereGeometry(0.16, 24, 16), std({ color: 0xF8F2E8, roughness: 0.3 })), face); scl.scale.set(1, 0.95, 0.7); scl.position.set(ex, FY, ez);
      const fz = ez + 0.16 * 0.7;
      const ir = add(new THREE.Mesh(new THREE.CircleGeometry(0.095, 24), std({ color: 0x4A2A14, roughness: 0.35 })), face, false, false); ir.position.set(ex, FY - 0.015, fz + 0.004); ir.rotation.y = sx * 0.25;
      const pu = add(new THREE.Mesh(new THREE.CircleGeometry(0.048, 20), basic({ color: 0x0A0604 })), face, false, false); pu.position.set(ex, FY - 0.015, fz + 0.007); pu.rotation.y = sx * 0.25;
      const hl = add(new THREE.Mesh(new THREE.CircleGeometry(0.02, 12), basic({ color: 0xFFFFFF })), face, false, false); hl.position.set(ex - 0.03, FY + 0.02, fz + 0.01); hl.rotation.y = sx * 0.25; pupils.push([ir, pu, hl, ex]);
      const lid = add(new THREE.Mesh(new THREE.SphereGeometry(0.172, 24, 12, 0, Math.PI * 2, 0, Math.PI * 0.36), woodL), face); lid.scale.set(1.04, 0.95, 0.74); lid.position.set(ex, FY + 0.005, ez); lid.rotation.x = 0.28;
      const bag = add(new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.03, 8, 20, Math.PI * 0.9), woodL), face); bag.position.set(ex, FY - 0.03, ez + 0.08); bag.rotation.set(0.2, 0, Math.PI * 1.05); bag.scale.set(1, 0.75, 1); }
    const tube = (pts, r, m) => new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(([x, y, dz]) => new THREE.Vector3(x, y, zs(x) + (dz || 0)))), 24, r, 8, false), m);
    const brows = [-1, 1].map((sx) => { const g2 = new THREE.Group(); g2.position.set(sx * 0.27, FY + 0.22, 0); face.add(g2); const t2 = tube([[-0.17, -0.03, 0.01], [-0.06, 0.03, 0.02], [0.06, 0.03, 0.02], [0.17, -0.04, 0.01]].map(([x, y, dz]) => [x + sx * 0.27, y, dz]), 0.038, brM);
      t2.position.set(-sx * 0.27, 0, 0); g2.add(t2); return g2; });
    // Nase
    const nb = add(new THREE.Mesh(new THREE.CapsuleGeometry(0.07, 0.26, 6, 12), wood), face); nb.position.set(0, FY - 0.1, zs(0) + 0.04); nb.rotation.x = 0.25;
    const nt = add(new THREE.Mesh(new THREE.SphereGeometry(0.15, 24, 16), woodL), face); nt.scale.set(1.3, 0.95, 0.8); nt.position.set(0, FY - 0.33, zs(0) + 0.06);
    for (const sx of [-1, 1]) { const wg = add(new THREE.Mesh(new THREE.SphereGeometry(0.085, 16, 12), wood), face); wg.position.set(sx * 0.13, FY - 0.38, zs(0.13) + 0.02); wg.scale.set(1, 0.85, 0.9);
      const ns = add(new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8), groove), face, false, false); ns.position.set(sx * 0.07, FY - 0.43, zs(0.07) + 0.1); ns.scale.set(1.2, 0.6, 0.6); }
    // Wangen, Lachfalten, Mund, Kinn
    for (const sx of [-1, 1]) { const ch = add(new THREE.Mesh(new THREE.SphereGeometry(0.17, 18, 14), woodL), face); ch.scale.set(1, 0.85, 0.35); ch.position.set(sx * 0.3, FY - 0.4, zs(0.3) - 0.03);
      face.add(tube([[sx * 0.17, FY - 0.36, 0.03], [sx * 0.26, FY - 0.5, 0.025], [sx * 0.36, FY - 0.62, 0.015]], 0.016, woodD)); }
    const mSmile = tube([[-0.42, FY - 0.5, 0.02], [-0.3, FY - 0.64, 0.025], [-0.12, FY - 0.72, 0.03], [0.12, FY - 0.72, 0.03], [0.3, FY - 0.64, 0.025], [0.42, FY - 0.5, 0.02]], 0.026, groove);
    const mSad = tube([[-0.3, FY - 0.76, 0.012], [0, FY - 0.64, 0.02], [0.3, FY - 0.76, 0.012]], 0.022, groove); face.add(mSmile); face.add(mSad);
    const lip = add(new THREE.Mesh(new THREE.SphereGeometry(0.2, 18, 10), woodL), face); lip.scale.set(1.6, 0.35, 0.3); lip.position.set(0, FY - 0.8, zs(0) - 0.06);
    const chin = add(new THREE.Mesh(new THREE.SphereGeometry(0.15, 16, 12), woodL), face); chin.visible = false;
    const mO = add(new THREE.Mesh(new THREE.CircleGeometry(0.1, 20), basic({ color: 0x2A0E06 })), face, false, false); mO.scale.set(1.1, 1.3, 1); mO.position.set(0, FY - 0.72, zs(0) + 0.045);
    const tearM = new THREE.MeshBasicMaterial({ color: 0x5AB4FF, transparent: true, opacity: 0.9 }); const tears = new THREE.Group(); face.add(tears); for (const sx of [-1, 1]) { const tr = new THREE.Mesh(new THREE.CapsuleGeometry(0.035, 0.8, 4, 8), tearM); tr.position.set(sx * 0.3, FY - 0.55, zs(0.3) + 0.04); tears.add(tr); }
    // Arme / Beine
    const seg = (len, r1, r2, m) => { const g2 = new THREE.Group(); const mm = add(new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, len, 14), m || wood), g2); mm.position.y = -len / 2; return g2; };
    const mkArm = (sx) => { const sh2 = new THREE.Group(); sh2.position.set(sx * 0.66, B0 + 1.55, 0); tung.add(sh2); add(new THREE.Mesh(new THREE.SphereGeometry(0.08, 12, 10), wood), sh2);
      const up = seg(1.0, 0.07, 0.06); sh2.add(up); const el = new THREE.Group(); el.position.y = -1.0; up.add(el); add(new THREE.Mesh(new THREE.SphereGeometry(0.062, 10, 8), wood), el);
      const lo = seg(0.95, 0.06, 0.05); el.add(lo); const hd = new THREE.Group(); hd.position.y = -0.95; lo.add(hd); const pm = add(new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 10), wood), hd); pm.scale.set(0.8, 1.3, 0.6); pm.position.y = -0.08;
      for (let k = 0; k < 4; k++) { const fg = add(new THREE.Mesh(new THREE.CapsuleGeometry(0.02, 0.14, 3, 6), wood), hd); fg.position.set(-0.045 + k * 0.03, -0.24, 0.02); }
      const th = add(new THREE.Mesh(new THREE.CapsuleGeometry(0.022, 0.1, 3, 6), wood), hd); th.position.set(sx * -0.06, -0.12, 0.05); th.rotation.z = sx * 0.6;
      sh2.userData = { el, hd }; return sh2; };
    const armL = mkArm(1), armR = mkArm(-1);
    const mkLeg = (sx) => { const hp = new THREE.Group(); hp.position.set(sx * 0.27, B0 + 0.05, 0); tung.add(hp); const th = seg(1.0, 0.1, 0.08); hp.add(th); const kn = new THREE.Group(); kn.position.y = -1.0; th.add(kn);
      const kc = add(new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 10), wood), kn); kc.scale.set(1, 1, 1.1); const sn = seg(0.88, 0.08, 0.065); kn.add(sn); const ft = new THREE.Group(); ft.position.y = -0.88; sn.add(ft);
      const fb = add(new THREE.Mesh(new THREE.SphereGeometry(0.17, 18, 12), wood), ft); fb.scale.set(1.0, 0.42, 2.0); fb.position.set(0, -0.06, 0.16);
      for (let k = 0; k < 5; k++) { const big2 = sx > 0 ? k === 0 : k === 4; const to = add(new THREE.Mesh(new THREE.SphereGeometry(big2 ? 0.055 : 0.04, 10, 8), wood), ft); to.position.set(-0.12 + k * 0.06, -0.08, 0.48 - Math.abs(k - 2) * 0.035); to.scale.set(1, 0.8, 1.2); }
      hp.userData = { kn }; return hp; };
    const legL = mkLeg(1), legR = mkLeg(-1);
    const bat = new THREE.Group(); armR.userData.hd.add(bat); bat.position.set(0, -0.15, 0.02); const bmat = new THREE.MeshStandardMaterial({ color: 0x9A5E2C, roughness: 0.45 });
    const bm = add(new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.035, 1.8, 16), bmat), bat); bm.position.y = -0.8; const knob = add(new THREE.Mesh(new THREE.SphereGeometry(0.055, 10, 8), bmat), bat); knob.position.y = 0.12; const cap = add(new THREE.Mesh(new THREE.SphereGeometry(0.11, 14, 8, 0, 6.3, 0, Math.PI / 2), bmat), bat); cap.position.y = -1.7; cap.rotation.x = Math.PI;
    tung.userData = { armL, armR, legL, legR, bat, bd, tears, brows, pupils, mSmile, mSad, mO, lip, FY }; }
  const looseBat = add(new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.045, 1.5, 12), std({ color: 0xD8A86A, roughness: 0.6 })), scene); looseBat.visible = false;
  function tungPose(p, u, ex) { const d = tung.userData; ex = ex || "smile";
    d.tears.visible = ex === "cry"; d.mSmile.visible = ex === "smile" || ex === "side" || ex === "angry"; d.mSad.visible = ex === "cry"; d.mO.visible = ex === "shock";
    d.lip.visible = false; const bA = ex === "cry" ? 0.3 : ex === "angry" ? -0.35 : ex === "shock" ? 0.05 : 0; d.brows.forEach((br, k) => { const sx = k ? 1 : -1; br.rotation.z = sx * bA; br.position.y = d.FY + 0.22 + (ex === "shock" ? 0.06 : 0); });
    d.pupils.forEach(([ir, pu, hl, ex0]) => { const dx = ex === "side" ? 0.045 : 0; ir.position.x = ex0 + dx; pu.position.x = ex0 + dx; hl.position.x = ex0 - 0.03 + dx; });
    [d.armL, d.armR, d.legL, d.legR].forEach((q) => { q.rotation.set(0, 0, 0); }); [d.armL, d.armR].forEach((q) => q.userData.el.rotation.set(0, 0, 0)); [d.legL, d.legR].forEach((q) => q.userData.kn.rotation.set(0, 0, 0));
    d.armL.rotation.z = 0.12; d.armR.rotation.z = -0.12; d.armL.userData.el.rotation.x = -0.25; d.armR.userData.el.rotation.x = -0.35; d.bat.visible = true; d.bat.rotation.set(0.3, 0, 0); tung.rotation.x = 0; tung.rotation.z = 0; let bob = 0;
    if (p === "tap") { const k = Math.pow(Math.max(0, Math.sin(u * 7.5)), 3); d.armR.rotation.x = -0.5 + k * 0.4; d.armR.userData.el.rotation.x = -0.6 + k * 0.5; d.bat.rotation.x = 0.9 - k * 0.6; }
    if (p === "walk") { const s2 = Math.sin(u * 6); d.legL.rotation.x = s2 * 0.45; d.legR.rotation.x = -s2 * 0.45; d.legL.userData.kn.rotation.x = Math.max(0, -s2) * 0.6; d.legR.userData.kn.rotation.x = Math.max(0, s2) * 0.6; d.armL.rotation.x = -s2 * 0.35; d.armR.rotation.x = s2 * 0.25 - 0.2; bob = Math.abs(Math.cos(u * 6)) * 0.08; }
    if (p === "block") { d.armL.rotation.z = 2.7; d.armR.rotation.z = -2.7; d.armL.userData.el.rotation.x = 0; d.armR.userData.el.rotation.x = 0; d.bat.visible = false; const s2 = Math.sin(u * 5); bob = Math.max(0, s2) * 0.3; d.legL.userData.kn.rotation.x = 0.2; d.legR.userData.kn.rotation.x = 0.2; }
    if (p === "cry") { d.bat.visible = false; d.armL.rotation.x = -1.2; d.armR.rotation.x = -1.2; d.armL.rotation.z = -0.35; d.armR.rotation.z = 0.35; d.armL.userData.el.rotation.x = -1.9; d.armR.userData.el.rotation.x = -1.9; tung.rotation.z = Math.sin(u * 14) * 0.02; }
    if (p === "drop") { d.bat.visible = false; d.armL.rotation.z = 0.15; d.armR.rotation.z = -0.15; tung.rotation.x = 0.06; }
    if (p === "play") { d.bat.visible = false; const s2 = Math.sin(u * 7); d.armR.rotation.x = -0.8 - Math.max(0, s2) * 0.4; d.legL.rotation.x = s2 * 0.25; d.legR.rotation.x = -s2 * 0.25; bob = Math.abs(s2) * 0.05; }
    if (p === "watch") { d.armR.rotation.x = -0.25; }
    tung.position.y = bob; }
  // Schnee/Regen + Partyhut-Publikum
  const FALL = []; for (let i = 0; i < 320; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.9, 0.07), new THREE.MeshBasicMaterial({ color: 0xBFD8FF, transparent: true, opacity: 0.6 })); const q = mulberry(850 + i); m.userData = { x: (q() - 0.5) * 16, z: (q() - 0.5) * 16, o: q(), sp: 0.6 + q() * 0.6 }; m.visible = false; scene.add(m); FALL.push(m); }

  // =================== GRAVITY OFF (Video 30) ===================
  const ISX = 9200;
  // Himmel: Wolken-Puffs (für Flug) + Vögel
  const skyG = new THREE.Group(); scene.add(skyG); const SKYCL = [];
  { const cm = new THREE.MeshStandardMaterial({ color: 0xFFFFFF, roughness: 0.95, emissive: 0xE8F2FF, emissiveIntensity: 0.25 }); const q = mulberry(901);
    for (let i = 0; i < 40; i++) { const cl = new THREE.Group(); const n = 4 + Math.floor(q() * 4); for (let k = 0; k < n; k++) { const p = add(new THREE.Mesh(new THREE.SphereGeometry(1, 14, 10), cm), cl, false, false); p.scale.setScalar(1.2 + q() * 1.6); p.position.set((q() - 0.5) * 4, (q() - 0.5) * 0.8, (q() - 0.5) * 2.5); }
      cl.position.set(ISX + (q() - 0.5) * 40, -40 + q() * 80, -10 - q() * 30); skyG.add(cl); SKYCL.push(cl); } }
  const BIRDS = []; { const bm = std({ color: 0x2B2B33 }); for (let i = 0; i < 7; i++) { const b = new THREE.Group(); const w1 = box(0.6, 0.04, 0.2, bm, -0.3, 0, 0, b, false), w2 = box(0.6, 0.04, 0.2, bm, 0.3, 0, 0, b, false); box(0.16, 0.12, 0.3, bm, 0, 0, 0, b, false); b.userData = { w1, w2, o: i * 0.9 }; skyG.add(b); BIRDS.push(b); } }
  // Wolkeninsel (y = 0 Boden)
  const island = new THREE.Group(); scene.add(island);
  { const cm = new THREE.MeshStandardMaterial({ color: 0xFFFFFF, roughness: 0.95, emissive: 0xEAF2FF, emissiveIntensity: 0.2 }); const q = mulberry(911);
    const top = add(new THREE.Mesh(new THREE.CylinderGeometry(16, 13, 1.2, 40), cm), island, false, true); top.position.set(ISX, -0.6, 0);
    for (let i = 0; i < 70; i++) { const a = q() * 6.28, r = 10 + q() * 7; const p = add(new THREE.Mesh(new THREE.SphereGeometry(1, 14, 10), cm), island, false, true); p.scale.setScalar(1.4 + q() * 2.2); p.position.set(ISX + Math.cos(a) * r, -1.2 - q() * 2.5, Math.sin(a) * r); }
    for (let i = 0; i < 26; i++) { const p = add(new THREE.Mesh(new THREE.SphereGeometry(1, 12, 8), cm), island, false, false); p.scale.setScalar(0.8 + q() * 1.2); p.position.set(ISX + (q() - 0.5) * 30, -4 - q() * 4, (q() - 0.5) * 30); }
    // Sockenberge
    const sc2 = [0xFF4D8D, 0x3A86FF, 0xFFBE0B, 0x06D6A0, 0xFFFFFF, 0x8338EC, 0xE63946]; for (const [cx, cz, n] of [[-7, -5, 90], [7, -6, 70], [-6, 6, 50]]) for (let i = 0; i < n; i++) { const sk = new THREE.Group(); const m = std({ color: sc2[i % 7] }); box(0.18, 0.5, 0.15, m, 0, 0.25, 0, sk, false); box(0.18, 0.15, 0.32, m, 0, 0, 0.08, sk, false); const r = Math.sqrt(q()) * 2.4, a = q() * 6.28;
      sk.position.set(ISX + cx + Math.cos(a) * r, Math.max(0, 1.8 - r * 0.75) * q() + 0.05, cz + Math.sin(a) * r); sk.rotation.set(q() * 3, q() * 3, q() * 3); island.add(sk); }
    // Gebiss-Haufen
    const pm = std({ color: 0xFF8FA6 }), wm = std({ color: 0xFFFFFF }); for (let i = 0; i < 40; i++) { const t = new THREE.Group(); box(0.34, 0.06, 0.2, pm, 0, 0, 0, t, false); for (let k = 0; k < 6; k++) box(0.05, 0.07, 0.04, wm, -0.13 + k * 0.052, 0.06, 0.08, t, false); const r = Math.sqrt(q()) * 1.6, a = q() * 6.28; t.position.set(ISX + 6 + Math.cos(a) * r, 0.05 + Math.max(0, 0.9 - r * 0.5) * q(), 4 + Math.sin(a) * r); t.rotation.set(q() * 3, q() * 3, q() * 3); island.add(t); }
    // Ballons
    for (let i = 0; i < 30; i++) { const bg = new THREE.Group(); const col = sc2[i % 7]; const b = add(new THREE.Mesh(new THREE.SphereGeometry(0.45, 16, 12), std({ color: col, roughness: 0.3 })), bg, false, false); b.scale.set(1, 1.2, 1); b.position.y = 0;
      box(0.01, 1.6, 0.01, std({ color: 0xDDDDDD }), 0, -1.3, 0, bg, false); bg.position.set(ISX + (q() - 0.5) * 24, 4 + q() * 5, (q() - 0.5) * 20); bg.userData = { o: q() * 6 }; island.add(bg); }
    // Wimpel / Party-Lichter am Rand
    for (let i = 0; i < 18; i++) { const a = i / 18 * 6.28; const f = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.6, 3), basic({ color: sc2[i % 7] })); f.position.set(ISX + Math.cos(a) * 9, 3.2, Math.sin(a) * 9); f.rotation.x = Math.PI; island.add(f); } }
  // Riesenglocke
  const bell = new THREE.Group(); bell.position.set(ISX, 0, -6); island.add(bell);
  { const wm = std({ map: woodT }); box(0.5, 9, 0.5, wm, -3.2, 4.5, 0, bell); box(0.5, 9, 0.5, wm, 3.2, 4.5, 0, bell); box(7.4, 0.6, 0.6, wm, 0, 9, 0, bell);
    const pts = []; for (let i = 0; i <= 20; i++) { const t = i / 20; pts.push(new THREE.Vector2(0.4 + Math.pow(t, 2.2) * 2.2 + (t > 0.9 ? (t - 0.9) * 3 : 0), 4 - t * 4)); }
    const bm = new THREE.MeshStandardMaterial({ color: 0xC99A3A, metalness: 0.85, roughness: 0.28, side: THREE.DoubleSide }); const bb = add(new THREE.Mesh(new THREE.LatheGeometry(pts, 40), bm), bell); bb.position.y = 4.6; bell.userData = { bb };
    const clap = add(new THREE.Mesh(new THREE.SphereGeometry(0.4, 14, 10), std({ color: 0x6A4A20, metalness: 0.6 })), bell); clap.position.y = 4.9; }
  const bellRings = []; for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(1, 0.06, 6, 40), new THREE.MeshBasicMaterial({ color: 0xFFE27A, transparent: true, depthWrite: false, toneMapped: false })); r.visible = false; scene.add(r); bellRings.push(r); }
  // Müsli-Schüssel + schwebende Milch / Flakes
  const cereal = new THREE.Group(); scene.add(cereal); { const bw = add(new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.18, 0.18, 20, 1, true), std({ color: 0x3A86FF, side: THREE.DoubleSide })), cereal); bw.position.y = 0.09;
    add(new THREE.Mesh(new THREE.CircleGeometry(0.18, 16), std({ color: 0x3A86FF })), cereal).rotation.x = -Math.PI / 2; }
  const MILK = []; for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.05 + (i % 3) * 0.03, 10, 8), std({ color: 0xFFFFFF, roughness: 0.2 })); m.userData = { o: i * 0.37, a: i * 2.1 }; scene.add(m); m.visible = false; MILK.push(m); }
  const FLAKES = []; for (let i = 0; i < 18; i++) { const f = box(0.08, 0.015, 0.08, std({ color: 0xE8A93C }), 0, 0, 0, scene, false); f.userData = { o: i * 0.29, a: i * 1.7 }; f.visible = false; FLAKES.push(f); }
  // schwebende Straßen-Objekte (Mülltonnen, Briefkasten, Hut, Ball)
  const FLOATS = []; { const ms = [std({ color: 0x2E8B57 }), std({ color: 0x3A86FF }), std({ color: 0xE63946 }), std({ color: 0xFFBE0B })]; for (let i = 0; i < 12; i++) { const q = mulberry(940 + i); const g2 = new THREE.Group(); const k = i % 4;
      if (k === 0) { add(new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.3, 0.9, 14), ms[0]), g2); } else if (k === 1) { box(0.5, 0.5, 0.5, ms[1], 0, 0, 0, g2); } else if (k === 2) { add(new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.6, 10), ms[2]), g2); } else { add(new THREE.Mesh(new THREE.SphereGeometry(0.3, 12, 10), ms[3]), g2); }
      g2.userData = { x: (q() - 0.5) * 9, z: 12 - q() * 26, y: 1.5 + q() * 6, o: q() * 6 }; g2.visible = false; scene.add(g2); FLOATS.push(g2); } }

  const kCeil = box(9, 0.15, 9, std({ color: 0xF2E3B8 }), KX, 4.05, 0, kitchen, false);

  // =================== TWO TOWNIES (Video 31) ===================
  const PDX = 9600;
  const pond = new THREE.Group(); scene.add(pond);
  { const g = add(new THREE.Mesh(new THREE.PlaneGeometry(80, 80), std({ map: grassT })), pond, false, true); g.rotation.x = -Math.PI / 2; g.position.set(PDX, -0.02, 0);
    const wT = tex(256, 256, 1001, (g2, r, w, h) => { g2.fillStyle = "#3C8DC8"; g2.fillRect(0, 0, w, h); for (let i = 0; i < 60; i++) { g2.strokeStyle = "rgba(255,255,255,0.18)"; g2.lineWidth = 2; const x = r() * w, y = r() * h; g2.beginPath(); g2.moveTo(x, y); g2.lineTo(x + 18, y); g2.stroke(); } }, [4, 4]);
    const water = add(new THREE.Mesh(new THREE.CircleGeometry(9, 48), new THREE.MeshStandardMaterial({ map: wT, color: 0x9FD4F5, roughness: 0.15, metalness: 0.2 })), pond, false, true); water.rotation.x = -Math.PI / 2; water.position.set(PDX, 0.02, -8); pond.userData.water = water;
    const sand = add(new THREE.Mesh(new THREE.RingGeometry(9, 10.2, 48), std({ color: 0xD9C48E })), pond, false, true); sand.rotation.x = -Math.PI / 2; sand.position.set(PDX, 0.015, -8);
    const q = mulberry(1011); for (let i = 0; i < 26; i++) { const a = q() * 6.28; const rk = add(new THREE.Mesh(new THREE.DodecahedronGeometry(0.2 + q() * 0.3, 0), std({ color: 0x8A8F96, flatShading: true })), pond); rk.position.set(PDX + Math.cos(a) * (9.3 + q() * 0.8), 0.1, -8 + Math.sin(a) * (9.3 + q() * 0.8)); }
    for (let i = 0; i < 30; i++) { const a = 1.6 + q() * 2.8; const ct = new THREE.Group(); ct.position.set(PDX + Math.cos(a) * (8.6 + q() * 0.6), 0, -8 + Math.sin(a) * (8.6 + q() * 0.6)); pond.add(ct); box(0.04, 1.4, 0.04, std({ color: 0x4E8A3A }), 0, 0.7, 0, ct, false); box(0.1, 0.35, 0.1, std({ color: 0x6B3E1E }), 0, 1.35, 0, ct, false); }
    const wm = std({ map: woodT }); box(1.6, 0.15, 6, wm, PDX + 1.5, 0.35, -1.5, pond); for (const [x, z] of [[0.8, 1], [2.2, 1], [0.8, -1.5], [2.2, -1.5], [0.8, -4], [2.2, -4]]) box(0.15, 0.8, 0.15, wm, PDX + x, 0.1, z, pond, false);
    for (const [x, z, s] of [[-8, -2, 1.3], [7, 3, 1.1], [-10, -14, 1.4], [9, -16, 1.2], [-4, 6, 1.0]]) { const t = new THREE.Group(); t.position.set(PDX + x, 0, z); t.scale.setScalar(s); pond.add(t); const tr = add(new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.22, 2.6, 8), barkM), t); tr.position.y = 1.3;
      for (let i = 0; i < 5; i++) { const b = add(new THREE.Mesh(new THREE.IcosahedronGeometry(0.7 + q() * 0.3, 1), leafMs[i % 3]), t); b.position.set((q() - 0.5) * 1.2, 2.9 + (q() - 0.2) * 0.9, (q() - 0.5) * 1.2); } }
    const sign = screen(1.6, 0.9, 320, 180, (g2) => { g2.fillStyle = "#F4E9D0"; g2.fillRect(0, 0, 320, 180); g2.strokeStyle = "#6B3E1E"; g2.lineWidth = 10; g2.strokeRect(5, 5, 310, 170); big(g2, "DON'T", 160, 55, 50, "#C81E3A"); big(g2, "FALL IN", 160, 120, 54, "#C81E3A"); }, false);
    sign.position.set(PDX - 2.4, 1.5, 1.6); sign.rotation.y = 0.4; pond.add(sign); sign.userData.set("x"); box(0.12, 1.5, 0.12, wm, PDX - 2.4, 0.75, 1.55, pond, false); }
  // Splash + Steine + Wellenringe
  const SPL = []; for (let i = 0; i < 30; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.07, 8, 6), new THREE.MeshBasicMaterial({ color: 0xDDF2FF, transparent: true })); d.userData = { a: i * 0.7, v: 1.5 + (i % 5) * 0.5, up: 3 + (i % 4) }; d.visible = false; scene.add(d); SPL.push(d); }
  const RIP = []; for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(1, 0.03, 6, 40), new THREE.MeshBasicMaterial({ color: 0xFFFFFF, transparent: true })); r.rotation.x = Math.PI / 2; r.visible = false; scene.add(r); RIP.push(r); }
  const stone = add(new THREE.Mesh(new THREE.SphereGeometry(0.09, 10, 8), std({ color: 0x8A8F96 })), scene); stone.scale.set(1, 0.4, 1); stone.visible = false;
  // Papierstapel + Zettel
  const paperM = std({ color: 0xF7F4EC }); const piles = [0, 1].map(() => { const g2 = new THREE.Group(); scene.add(g2); for (let i = 0; i < 14; i++) { const p = box(0.3, 0.012, 0.4, paperM, (i % 3 - 1) * 0.01, i * 0.014, (i % 2) * 0.01, g2, false); p.rotation.y = (i % 5 - 2) * 0.04; } g2.visible = false; return g2; });
  const noteS = screen(0.5, 0.35, 300, 210, (g2, k, w, h) => { g2.fillStyle = "#FFF6B8"; g2.fillRect(0, 0, w, h); const L = { take: ["PLEASE TAKE", "HIM BACK"], ret: ["SORRY,", "NO RETURNS"], jump: ["HE JUMPED", "IN TOO"] }[k] || ["", ""];
    big(g2, L[0], w / 2, h * 0.36, h * 0.2, "#1E3A8A"); big(g2, L[1], w / 2, h * 0.68, h * 0.2, "#1E3A8A"); }); scene.add(noteS); noteS.visible = false;
  const noteS2 = screen(0.5, 0.35, 300, 210, (g2, k, w, h) => { g2.fillStyle = "#FFF6B8"; g2.fillRect(0, 0, w, h); const L = { ret: ["SORRY,", "NO RETURNS"], jump: ["HE JUMPED", "IN TOO"] }[k] || ["", ""]; big(g2, L[0], w / 2, h * 0.36, h * 0.2, "#1E3A8A"); big(g2, L[1], w / 2, h * 0.68, h * 0.2, "#1E3A8A"); }); scene.add(noteS2); noteS2.visible = false;
  const cat2 = cat.clone(true); scene.add(cat2); cat2.visible = false; const teeth2 = teeth.clone(true); scene.add(teeth2); teeth2.visible = false;
  Object.assign(A, { me2: makeChar(NARR), me3: makeChar(NARR), mom: makeChar({ shirt: 0xE76F51, pants: 0x3D405B, design: "stripe", hair: "long", hairCol: 0x3A2214, skin: 0xE0AC69, blush: true }) });

  // =================== SHADOW NIGHT (Video 32) ===================
  const eyeWM = basic({ color: 0xFFFFFF, toneMapped: false });
  const addEyes = (ch) => { for (const sx of [-1, 1]) { const e = box(0.1, 0.06, 0.02, eyeWM, sx * 0.12, 0.36, 0.32, ch.head, false); } return ch; };
  const dk = (o) => addEyes(makeChar(Object.assign({ shirt: 0x111111, dark: true }, o)));
  Object.assign(A, { shMe: dk(NARR), shKev: dk({ hair: "messy" }), shLin: dk({ hair: "long" }), shGran: dk({ hair: "bun" }), shMay: dk({ hair: "tophat" }) });
  const SHC = []; for (let i = 0; i < 16; i++) SHC.push(dk({ hair: ["short", "messy", "cap", "long", "bun", "pony"][i % 6] }));

  // =================== MUSTACHE MAYOR (Video 33) ===================
  const stage = new THREE.Group(); scene.add(stage); stage.position.set(0, 0, -9);
  { const wm = std({ color: 0xC81E3A }); box(7, 1.0, 3.4, wm, 0, 0.5, 0, stage); box(7.2, 0.08, 3.6, std({ color: 0xFFD23F }), 0, 1.04, 0, stage, false); for (let k = 0; k < 3; k++) box(1.6, 0.33 * (k + 1), 0.4, std({ color: 0x8A1C2B }), 0, 0.165 * (k + 1), 1.9 + (2 - k) * 0.4, stage);
    box(0.9, 1.2, 0.6, std({ map: woodT }), 0, 1.6, 0.6, stage); box(0.15, 4.5, 0.15, std({ color: 0x5A606C }), -3.3, 2.25, -1.4, stage); box(0.15, 4.5, 0.15, std({ color: 0x5A606C }), 3.3, 2.25, -1.4, stage);
    const ban = screen(6.4, 1.3, 800, 160, (g) => { g.fillStyle = "#1E3A8A"; g.fillRect(0, 0, 800, 160); glowText(g, "TOWN RULES", 400, 84, 92, "#FFD23F"); g.strokeStyle = "#FFD23F"; g.lineWidth = 8; g.strokeRect(4, 4, 792, 152); }); ban.position.set(0, 3.9, -1.38); stage.add(ban); ban.userData.set("x");
    const fc = [0xFF4D8D, 0xFFBE0B, 0x3A86FF, 0x06D6A0]; for (let i = 0; i < 14; i++) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.45, 3), basic({ color: fc[i % 4] })); f.position.set(-3.2 + i * 0.49, 4.75, -1.3); f.rotation.x = Math.PI; stage.add(f); } }
  const stM = std({ color: 0x15100C, roughness: 0.8 });
  function mkStache(sc, col) { const g = new THREE.Group(); scene.add(g); const m = col ? std({ color: col, roughness: 0.9 }) : stM;
    for (const sx of [-1, 1]) { const arc = add(new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.09, 8, 16, Math.PI * 1.1), m), g); arc.position.set(sx * 0.2, 0.05, 0); arc.rotation.set(0, 0, sx > 0 ? Math.PI * 0.95 : -Math.PI * 0.05); arc.scale.set(1, 0.7, 1);
      const curl = add(new THREE.Mesh(new THREE.TorusGeometry(0.08, 0.04, 6, 12), m), g); curl.position.set(sx * 0.46, 0.14, 0); }
    g.scale.setScalar(sc); g.visible = false; return g; }
  const bigSt = mkStache(1.8), grSt = mkStache(0.8, 0xDADADA);
  const birdsSt = [0, 1, 2].map((k) => { const b = new THREE.Group(); const bm = std({ color: [0xFFD23F, 0x3A86FF, 0xFF4D8D][k] }); add(new THREE.Mesh(new THREE.SphereGeometry(0.09, 10, 8), bm), b); const hd = add(new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), bm), b); hd.position.set(0, 0.08, 0.05);
    box(0.04, 0.03, 0.05, std({ color: 0xFF8A00 }), 0, 0.07, 0.11, b, false); scene.add(b); b.visible = false; return b; });
  const broom = new THREE.Group(); scene.add(broom); { box(0.9, 0.05, 0.05, std({ color: 0x8A5A2B }), 0, 0, 0, broom, false); const br = box(0.5, 0.24, 0.08, std({ color: 0xE8C66A }), 0.62, -0.08, 0, broom, false); br.rotation.z = -0.2; } broom.visible = false;
  const beard = new THREE.Group(); scene.add(beard); { const bm2 = std({ color: 0xE6E6E6, roughness: 1 }); box(0.6, 0.5, 0.14, bm2, 0, -0.2, 0, beard, false); add(new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.6, 4), bm2), beard).position.set(0, -0.65, 0); beard.children[1].rotation.x = Math.PI; } beard.visible = false;
  const crown33 = add(new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.3, 0.22, 8, 1, true), std({ color: 0xFFC531, metalness: 0.8, roughness: 0.3, side: THREE.DoubleSide })), scene); crown33.visible = false;
  Object.assign(A, { lindaM: makeChar({ shirt: 0xF4A261, pants: 0x4A4A6A, design: "stripe", hair: "long", hairCol: 0xC98B3C, skin: 0xF1C27D, blush: true, stache: true }),
    grannyM: makeChar({ shirt: 0xC77DFF, pants: 0x5C4A7A, design: null, hair: "bun", hairCol: 0xEDEDED, skin: 0xEBC9A4, glasses: true }) });
  A.mayorN = makeChar({ shirt: 0x1E1E2A, pants: 0x1E1E2A, design: "suit", hair: "tophat", skin: 0xF0C49A, shoe: 0x111111 });

  // =================== SNEEZE SWAP (Video 34) ===================
  const PEP = []; for (let i = 0; i < 40; i++) { const p = new THREE.Mesh(new THREE.SphereGeometry(0.025, 6, 4), basic({ color: i % 3 ? 0x2A2A2A : 0x8A5A2B })); p.userData = { a: i * 2.4, o: (i * 0.137) % 1 }; p.visible = false; scene.add(p); PEP.push(p); }
  const SNZ = []; for (let i = 0; i < 30; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xEAF6FF, transparent: true, depthWrite: false })); s.userData = { a: (i / 30 - 0.5) * 1.4, v: 2 + (i % 5) * 0.6, up: (i % 7 - 3) * 0.15 }; s.visible = false; scene.add(s); SNZ.push(s); }
  const capT = new THREE.Group(); scene.add(capT); { const RB = [0xE63946, 0xFB8500, 0xFFD23F, 0x2BB673, 0x3A86FF, 0x8338EC]; RB.forEach((col, k) => box(1.3 / 6 + 0.004, 0.35, 1.3, std({ color: col, roughness: 0.6 }), -0.65 + 1.3 / 12 + k * 1.3 / 6, 0.17, 0, capT, false)); box(1.1, 0.07, 0.6, std({ color: 0xFFFFFF }), 0, 0.02, 0.85, capT, false); } capT.visible = false;
  const tuft = new THREE.Group(); scene.add(tuft); for (let i = 0; i < 5; i++) { const b = box(0.12, 0.1, 0.12, std({ color: 0xE8C66A }), -0.12 + i * 0.06, 0.04 + (i % 2) * 0.04, (i % 3) * 0.04, tuft, false); b.rotation.set(0.3 * i, 0.5, 0.2); } tuft.visible = false;

  // =================== PIZZA MOON (Video 35) ===================
  const pizzaTex = (missing) => { const c = cv(512, 512), g = c.getContext("2d"); g.clearRect(0, 0, 512, 512); const q = mulberry(1501);
    g.save(); g.beginPath(); g.moveTo(256, 256); g.arc(256, 256, 250, -Math.PI / 2 + missing * Math.PI / 4, Math.PI * 1.5); g.closePath(); g.clip();
    g.fillStyle = "#D9963A"; g.beginPath(); g.arc(256, 256, 250, 0, 6.3); g.fill(); g.fillStyle = "#FFCC4D"; g.beginPath(); g.arc(256, 256, 215, 0, 6.3); g.fill();
    for (let i = 0; i < 40; i++) { g.fillStyle = "rgba(255,240,170,0.6)"; g.beginPath(); g.arc(256 + (q() - 0.5) * 380, 256 + (q() - 0.5) * 380, 10 + q() * 20, 0, 6.3); g.fill(); }
    for (let i = 0; i < 16; i++) { const a = q() * 6.28, r = q() * 180; g.fillStyle = "#C0392B"; g.beginPath(); g.arc(256 + Math.cos(a) * r, 256 + Math.sin(a) * r, 22, 0, 6.3); g.fill(); g.fillStyle = "rgba(0,0,0,0.15)"; g.beginPath(); g.arc(256 + Math.cos(a) * r + 5, 256 + Math.sin(a) * r + 5, 8, 0, 6.3); g.fill(); }
    g.strokeStyle = "rgba(150,90,30,0.6)"; g.lineWidth = 4; for (let k = 0; k < 8; k++) { const a = -Math.PI / 2 + k * Math.PI / 4; g.beginPath(); g.moveTo(256, 256); g.lineTo(256 + Math.cos(a) * 250, 256 + Math.sin(a) * 250); g.stroke(); } g.restore();
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
  const PZT = [0, 1, 8].reduce((o, k) => (o[k] = pizzaTex(k), o), {});
  const pizzaM = new THREE.Mesh(new THREE.CircleGeometry(6, 48), new THREE.MeshBasicMaterial({ map: PZT[0], transparent: true, fog: false, toneMapped: false, side: THREE.DoubleSide })); pizzaM.position.set(-25, 40, -90); scene.add(pizzaM); pizzaM.visible = false;
  const pzGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFFD27A, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, toneMapped: false })); pzGlow.scale.set(26, 26, 1); scene.add(pzGlow); pzGlow.visible = false;
  const donutM = new THREE.Group(); scene.add(donutM); { const d = new THREE.Mesh(new THREE.TorusGeometry(4, 2, 16, 40), new THREE.MeshBasicMaterial({ color: 0xE8A25A, fog: false })); donutM.add(d); const ic = new THREE.Mesh(new THREE.TorusGeometry(4, 1.6, 12, 40, Math.PI * 2), new THREE.MeshBasicMaterial({ color: 0xFF6FA8, fog: false })); ic.position.z = 1.2; ic.scale.set(1, 1, 0.6); donutM.add(ic);
    const q = mulberry(1511); for (let i = 0; i < 40; i++) { const a = q() * 6.28, r = 3 + q() * 2; const sp = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.14, 0.14), new THREE.MeshBasicMaterial({ color: [0xFFFFFF, 0x3A86FF, 0xFFD23F, 0x06D6A0][i % 4], fog: false })); sp.position.set(Math.cos(a) * r, Math.sin(a) * r, 1.8); sp.rotation.z = q() * 3; donutM.add(sp); } } donutM.position.set(-25, 40, -90); donutM.visible = false;
  // Handy-Bestellung
  const phone35 = new THREE.Group(); scene.add(phone35); box(0.2, 0.36, 0.03, std({ color: 0x111111, roughness: 0.3 }), 0, 0, 0, phone35, false);
  const phS = screen(0.18, 0.32, 180, 320, (g, k, w, h) => { g.fillStyle = k === "ok" ? "#0B2A1A" : "#1A1030"; g.fillRect(0, 0, w, h); big(g, "MOON PIZZA", w / 2, h * 0.1, w * 0.12, "#FFD23F");
    if (k === "ok") { glowText(g, "ORDER", w / 2, h * 0.42, w * 0.16, "#5CF08C"); glowText(g, "CONFIRMED", w / 2, h * 0.55, w * 0.13, "#5CF08C"); big(g, "WHOLE MOON", w / 2, h * 0.78, w * 0.12, "#FF3B4E"); }
    else { g.fillStyle = "#3A86FF"; g.fillRect(w * 0.1, h * 0.3, w * 0.8, h * 0.16); big(g, "1 SLICE", w / 2, h * 0.38, w * 0.13, "#FFF"); g.fillStyle = "#E11D48"; g.fillRect(w * 0.1, h * 0.56, w * 0.8, h * 0.16); big(g, "WHOLE MOON", w / 2, h * 0.64, w * 0.11, "#FFF"); } });
  phS.position.z = 0.018; phone35.add(phS); phS.userData.set("menu"); phone35.visible = false;
  // Riesen-Pizzakarton
  const pbox = new THREE.Group(); scene.add(pbox); { const cm = std({ color: 0xC8A06A, roughness: 0.9 }); box(5, 0.6, 5, cm, 0, 0.3, 0, pbox); const lid = new THREE.Group(); lid.position.set(0, 0.6, -2.5); pbox.add(lid); box(5, 0.1, 5, cm, 0, 0.05, 2.5, lid);
    const lab = screen(3, 1.2, 300, 120, (g) => { g.fillStyle = "#C81E3A"; g.fillRect(0, 0, 300, 120); big(g, "MOON PIZZA", 150, 62, 44, "#FFF"); }); lab.position.set(0, 0.11, 2.5); lab.rotation.x = -Math.PI / 2; lid.add(lab); lab.userData.set("x"); pbox.userData = { lid };
    const inner = new THREE.Mesh(new THREE.CircleGeometry(2.3, 40), new THREE.MeshBasicMaterial({ map: PZT[0], transparent: true, toneMapped: false })); inner.rotation.x = -Math.PI / 2; inner.position.y = 0.62; pbox.add(inner); pbox.userData.inner = inner;
    const ig = new THREE.PointLight(0xFFD27A, 0, 12, 1.4); ig.position.set(0, 2, 0); pbox.add(ig); pbox.userData.ig = ig; } pbox.visible = false;
  const slice = new THREE.Mesh(new THREE.CircleGeometry(0.35, 12, -0.4, 0.8), new THREE.MeshStandardMaterial({ map: PZT[0], side: THREE.DoubleSide })); scene.add(slice); slice.visible = false;

  // =================== BIRTHDAY PET (Video 36) ===================
  const gift = new THREE.Group(); scene.add(gift); { const gm = std({ color: 0x3A86FF }), rb = std({ color: 0xFFD23F }); box(0.9, 0.7, 0.9, gm, 0, 0.35, 0, gift); box(0.92, 0.72, 0.15, rb, 0, 0.35, 0, gift, false); box(0.15, 0.72, 0.92, rb, 0, 0.35, 0, gift, false);
    const lid = new THREE.Group(); lid.position.y = 0.7; gift.add(lid); box(0.98, 0.16, 0.98, gm, 0, 0.08, 0, lid); box(1.0, 0.17, 0.15, rb, 0, 0.08, 0, lid, false); box(0.15, 0.17, 1.0, rb, 0, 0.08, 0, lid, false);
    for (const sx of [-1, 1]) { const bw = add(new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.05, 8, 16), rb), lid); bw.position.set(sx * 0.12, 0.26, 0); bw.rotation.y = Math.PI / 2; } gift.userData = { lid }; } gift.visible = false;
  const fishBowl = new THREE.Group(); scene.add(fishBowl); { add(new THREE.Mesh(new THREE.SphereGeometry(0.35, 20, 16), new THREE.MeshPhysicalMaterial({ color: 0xCFEFFF, transparent: true, opacity: 0.35, roughness: 0.05, depthWrite: false })), fishBowl, false, false);
    const fish = new THREE.Group(); fishBowl.add(fish); box(0.16, 0.1, 0.05, std({ color: 0xFF8A00 }), 0, 0, 0, fish, false); fish.scale.setScalar(1.8); const ft = add(new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.08, 3), std({ color: 0xFF8A00 })), fish); ft.rotation.z = Math.PI / 2; ft.position.x = -0.1;
    box(0.06, 0.03, 0.02, std({ color: 0xEDEDED }), 0.02, 0.07, 0, fish, false); fishBowl.userData = { fish }; } fishBowl.visible = false;
  const confB = []; for (let i = 0; i < 30; i++) { const cfm = box(0.06, 0.015, 0.09, basic({ color: [0xFF4D8D, 0xFFBE0B, 0x3A86FF, 0x06D6A0][i % 4] }), 0, 0, 0, scene, false); cfm.userData = { a: i * 2.1, o: (i * 0.137) % 1 }; cfm.visible = false; confB.push(cfm); }
  const bullies = [0, 1, 2].map((k) => makeChar({ shirt: [0x2B2B33, 0x4A4A6A, 0x6A2E2E][k], pants: 0x1E2A4A, design: "zip", hair: ["cap", "short", "messy"][k], capCol: 0xE63946, skin: [0xC68642, 0xF1C27D, 0x8D5524][k] }));
  Object.assign(A, { bully1: bullies[0], bully2: bullies[1], bully3: bullies[2] });

  // =================== HONEST (Video 37) ===================
  const shoebox = new THREE.Group(); scene.add(shoebox); { const cm = std({ color: 0xC89B6A }); box(1.0, 0.04, 0.6, cm, 0, 0.02, 0, shoebox); box(1.0, 0.45, 0.04, cm, 0, 0.225, -0.3, shoebox); box(1.0, 0.45, 0.04, cm, 0, 0.225, 0.3, shoebox); box(0.04, 0.45, 0.6, cm, -0.5, 0.225, 0, shoebox); box(0.04, 0.45, 0.6, cm, 0.5, 0.225, 0, shoebox);
    const lid = box(1.04, 0.06, 0.64, std({ color: 0xE63946 }), 0.75, 0.03, 0.1, shoebox); lid.rotation.y = 0.4; box(0.25, 0.08, 0.18, std({ color: 0xF2E3B8 }), -0.25, 0.08, 0.1, shoebox); } shoebox.visible = false;
  const sweaterTex = (() => { const c = document.createElement("canvas"); c.width = 512; c.height = 460; const g = c.getContext("2d");
    g.fillStyle = "#7FDB2A"; g.beginPath(); g.moveTo(150, 20); g.lineTo(362, 20); g.lineTo(500, 120); g.lineTo(470, 230); g.lineTo(400, 190); g.lineTo(400, 450); g.lineTo(112, 450); g.lineTo(112, 190); g.lineTo(42, 230); g.lineTo(12, 120); g.closePath(); g.fill(); g.save(); g.clip();
    for (let y = 60; y < 460; y += 70) { g.strokeStyle = y % 140 ? "#FF3EA5" : "#7B2CFF"; g.lineWidth = 16; g.beginPath(); for (let x = 0; x <= 512; x += 32) g.lineTo(x, y + ((x / 32) % 2 ? 18 : -18)); g.stroke(); }
    g.fillStyle = "#8B4A1E"; g.beginPath(); g.ellipse(256, 270, 70, 55, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(256, 205, 42, 40, 0, 0, 7); g.fill(); g.fillStyle = "#FF1A1A"; g.beginPath(); g.arc(256, 222, 16, 0, 7); g.fill();
    g.strokeStyle = "#5A2E0E"; g.lineWidth = 10; g.beginPath(); g.moveTo(225, 175); g.lineTo(200, 120); g.moveTo(287, 175); g.lineTo(312, 120); g.stroke(); g.fillStyle = "#000"; g.beginPath(); g.arc(240, 196, 7, 0, 7); g.arc(272, 196, 7, 0, 7); g.fill();
    g.fillStyle = "#FFE600"; for (let i = 0; i < 26; i++) { g.beginPath(); g.arc((i * 97) % 480 + 16, (i * 61) % 420 + 30, 9, 0, 7); g.fill(); } g.restore();
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; return tx; })();
  const sweater = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.9), new THREE.MeshStandardMaterial({ map: sweaterTex, transparent: true, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.9 })); scene.add(sweater); sweater.visible = false;
  const cookie = new THREE.Group(); scene.add(cookie); { const ck = add(new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.04, 20), std({ color: 0xD9A25B })), cookie); ck.rotation.x = Math.PI / 2; for (let i = 0; i < 6; i++) box(0.035, 0.035, 0.02, std({ color: 0x3B2210 }), Math.cos(i * 1.7) * 0.08, Math.sin(i * 1.7) * 0.08, 0.02, cookie, false); } cookie.visible = false;

  // =================== NOPE (Video 38) ===================
  const arch38 = new THREE.Group(); scene.add(arch38); { const am = std({ color: 0xFFFFFF }); const tor = add(new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.1, 8, 32, Math.PI), am), arch38); tor.position.y = 1.6; box(0.2, 1.6, 0.2, am, -1.5, 0.8, 0, arch38); box(0.2, 1.6, 0.2, am, 1.5, 0.8, 0, arch38);
    for (let i = 0; i <= 12; i++) { const a = Math.PI * i / 12; const fl = add(new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), std({ color: [0xFF4D8D, 0xFFFFFF, 0xFFBE0B][i % 3] })), arch38); fl.position.set(Math.cos(a) * 1.5, 1.6 + Math.sin(a) * 1.5, 0.05); } } arch38.visible = false;
  const book38 = new THREE.Group(); scene.add(book38); { const cv = std({ color: 0x8A1C2B }); const pg = (txt) => { const c = document.createElement("canvas"); c.width = 256; c.height = 320; const g = c.getContext("2d"); g.fillStyle = "#FFF6DD"; g.fillRect(0, 0, 256, 320); g.fillStyle = "#2B2B33"; g.font = "bold 34px Lilita"; g.textAlign = "center"; txt.forEach((l, i) => g.fillText(l, 128, 60 + i * 52)); const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; return std({ map: tx }); };
    box(0.52, 0.03, 0.66, cv, -0.27, 0, 0, book38); box(0.52, 0.03, 0.66, cv, 0.27, 0, 0, book38);
    const L = new THREE.Mesh(new THREE.PlaneGeometry(0.48, 0.62), pg(["RULES", "", "NO \"NO\"", "NO \"NAH\"", "NO \"NEVER\""])); L.rotation.x = -Math.PI / 2; L.position.set(-0.26, 0.02, 0); book38.add(L);
    const R = new THREE.Mesh(new THREE.PlaneGeometry(0.48, 0.62), pg(["", "NO \"NOPE\"?", "", "...", ""])); R.rotation.x = -Math.PI / 2; R.position.set(0.26, 0.02, 0); book38.add(R); } book38.visible = false;
  const coins38 = []; for (let i = 0; i < 14; i++) { const cn = add(new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.02, 14), std({ color: 0xFFC83D, metalness: 0.6, roughness: 0.3 })), scene); cn.visible = false; cn.userData = { a: i * 2.4, o: (i * 0.29) % 1 }; coins38.push(cn); }

  // ---- Video 38 Teil 2: Müllberg ----
  const trash38 = new THREE.Group(); scene.add(trash38); { const cols = [0x2B2B33, 0x3A3A44, 0x4A5A3A, 0x6A4A2A, 0x22304A, 0x8A8A8A, 0xC89B6A]; for (let i = 0; i < 260; i++) { const q = mulberry(7700 + i); const h = Math.pow(q(), 0.7); const r = (1 - h) * 6 * q() + 0.3, a = q() * 6.28; const sz = 0.6 + q() * 0.9;
    const b = i % 3 ? add(new THREE.Mesh(new THREE.SphereGeometry(sz * 0.6, 8, 6), std({ color: cols[i % 3 === 1 ? 0 : 1], roughness: 0.6 })), trash38) : box(sz, sz * 0.8, sz, std({ color: cols[2 + (i % 5)] }), 0, 0, 0, trash38); b.position.set(Math.cos(a) * r, h * 14, Math.sin(a) * r); b.rotation.set(q() * 3, q() * 3, 0); } } trash38.visible = false;

  // =================== GIANT BABY (Video 39) ===================
  const BZ = -150, PLY = 45; // Tafelberg hinter der Stadt
  const babyW = new THREE.Group(); street.add(babyW);
  const mesa = add(new THREE.Mesh(new THREE.CylinderGeometry(28, 80, PLY, 12, 3), std({ color: 0x6FAE4A, flatShading: true, roughness: 0.95 })), babyW, false, true); mesa.position.set(0, PLY / 2, BZ);
  { const rockM = std({ color: 0x8E8A80, flatShading: true }); for (let i = 0; i < 26; i++) { const q = mulberry(3900 + i); const a = -Math.PI / 2 + (q() - 0.5) * 2.4, hh = q() * 0.8; const r = 80 - hh * 52 + 1; const rk = add(new THREE.Mesh(new THREE.DodecahedronGeometry(2 + q() * 3, 0), rockM), babyW, false, true); rk.position.set(Math.cos(a) * r, hh * PLY, BZ + Math.sin(a) * r); }
    const pineM = std({ color: 0x3E7A34, flatShading: true }); for (let i = 0; i < 70; i++) { const q = mulberry(4100 + i); const a = -Math.PI / 2 + (q() - 0.5) * 2.8, hh = q() * 0.55; const r = 80 - hh * 52 + 2; const tr = add(new THREE.Mesh(new THREE.ConeGeometry(1.6, 5 + q() * 3, 6), pineM), babyW, true, false); tr.position.set(Math.cos(a) * r, hh * PLY + 2.5, BZ + Math.sin(a) * r); }
    const plat = add(new THREE.Mesh(new THREE.CylinderGeometry(28.2, 28.2, 0.6, 12), std({ color: 0x7FC055, flatShading: true })), babyW, false, true); plat.position.set(0, PLY, BZ); }
  // Baby
  const skinB = std({ color: 0xF6C9A8, roughness: 0.6 }), pinkB = std({ color: 0xF7A8C8, roughness: 0.8 }), darkB = std({ color: 0x2A1A20 }), whiteB = std({ color: 0xFFFFFF, roughness: 0.3 });
  const bb39 = new THREE.Group(); babyW.add(bb39); const BS = 16; bb39.scale.setScalar(BS); bb39.position.set(0, PLY + 0.95 * BS, BZ - 6);
  const bHead = add(new THREE.Mesh(new THREE.SphereGeometry(1, 40, 30), skinB), bb39); bHead.scale.set(1.08, 0.98, 1.0);
  for (const sx of [-1, 1]) { const e = add(new THREE.Mesh(new THREE.SphereGeometry(0.2, 16, 12), skinB), bb39); e.position.set(sx * 1.05, 0.02, -0.05); e.scale.set(0.6, 1, 1); }
  { const curl = add(new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.05, 8, 20, Math.PI * 1.6), std({ color: 0x8A5A30 })), bb39); curl.position.set(0.05, 1.0, 0.25); curl.rotation.set(0.3, 0, 0.6);
    const bowM = std({ color: 0xFF4D8D }); for (const sx of [-1, 1]) { const c = add(new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.3, 12), bowM), bb39); c.position.set(0.42 + sx * 0.16, 0.88, 0.2); c.rotation.z = sx * Math.PI / 2; } const k = add(new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), bowM), bb39); k.position.set(0.42, 0.88, 0.2); }
  const bEyes = []; for (const sx of [-1, 1]) { const g = new THREE.Group(); g.position.set(sx * 0.36, 0.1, 0.86); g.rotation.y = sx * 0.38; bb39.add(g);
    const closed = add(new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.025, 8, 18, Math.PI), darkB), g); closed.rotation.z = Math.PI; closed.position.z = 0.06;
    const open = new THREE.Group(); g.add(open); const wh = add(new THREE.Mesh(new THREE.SphereGeometry(0.2, 20, 16), whiteB), open); wh.scale.set(1, 1.1, 0.5);
    const iris = add(new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 12), std({ color: 0x3A6FD8, roughness: 0.2 })), open); iris.position.z = 0.07; iris.scale.set(1, 1.1, 0.5);
    const pup = add(new THREE.Mesh(new THREE.SphereGeometry(0.075, 12, 10), std({ color: 0x0A0A12, roughness: 0.1 })), open); pup.position.z = 0.11; pup.scale.z = 0.5;
    const hl = add(new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), basic({ color: 0xFFFFFF })), open); hl.position.set(0.05, 0.06, 0.135);
    const happy = add(new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.03, 8, 18, Math.PI), darkB), g); happy.position.z = 0.06;
    const lid = add(new THREE.Mesh(new THREE.SphereGeometry(0.205, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.45), skinB), g); lid.scale.set(1, 1.1, 0.55); lid.rotation.x = 0.35;
    const brow = add(new THREE.Mesh(new THREE.CapsuleGeometry(0.025, 0.16, 4, 8), std({ color: 0xA0703C })), g); brow.position.set(0, 0.3, 0.02); brow.rotation.z = Math.PI / 2;
    const tear = add(new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.08, 0.9, 10), new THREE.MeshPhysicalMaterial({ color: 0x7FD0FF, transparent: true, opacity: 0.8, roughness: 0.05 })), g); tear.position.set(sx * 0.03, -0.55, 0.06);
    bEyes.push({ g, closed, open, happy, lid, brow, tear, iris, pup, sx }); }
  for (const sx of [-1, 1]) { const c = add(new THREE.Mesh(new THREE.SphereGeometry(0.17, 16, 12), std({ color: 0xF59AA8, roughness: 0.7 })), bb39); c.position.set(sx * 0.58, -0.2, 0.74); c.scale.z = 0.4; c.rotation.y = sx * 0.6; }
  { const n = add(new THREE.Mesh(new THREE.SphereGeometry(0.08, 12, 10), skinB), bb39); n.position.set(0, -0.08, 0.99); }
  const bMouth = {}; { const g = new THREE.Group(); g.position.set(0, -0.4, 0.92); bb39.add(g);
    const paci = new THREE.Group(); g.add(paci); add(new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.05, 20), std({ color: 0x8FD3FF })), paci).rotation.x = Math.PI / 2; const ring = add(new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.03, 8, 18), std({ color: 0xFF7EB3 })), paci); ring.position.z = 0.08; paci.position.z = 0.04;
    const cry = add(new THREE.Mesh(new THREE.SphereGeometry(0.22, 20, 14), std({ color: 0x5A1420 })), g); cry.scale.set(1.2, 0.8, 0.35);
    const smile = add(new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.03, 8, 20, Math.PI), darkB), g); smile.rotation.z = Math.PI; smile.position.y = 0.06;
    const laugh = new THREE.Group(); g.add(laugh); const lm = add(new THREE.Mesh(new THREE.SphereGeometry(0.24, 20, 14, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), std({ color: 0x5A1420, side: THREE.DoubleSide })), laugh); lm.scale.set(1.2, 1.2, 0.35); const tg = add(new THREE.Mesh(new THREE.SphereGeometry(0.12, 12, 10), std({ color: 0xF06A7A })), laugh); tg.position.set(0, -0.18, 0.02); tg.scale.set(1.3, 0.6, 0.3);
    const pout = add(new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.03, 8, 20, Math.PI), darkB), g); pout.position.y = -0.04;
    Object.assign(bMouth, { paci, cry, smile, laugh, pout }); }
  // Körper + Arme + Teddy
  { const body = add(new THREE.Mesh(new THREE.SphereGeometry(1, 24, 18), pinkB), bb39); body.position.set(0, -0.95, -1.5); body.scale.set(1.3, 0.85, 1.6); }
  const bArms = []; for (const sx of [-1, 1]) { const a = new THREE.Group(); a.position.set(sx * 0.95, -0.82, 0.1); bb39.add(a); const sl = add(new THREE.Mesh(new THREE.CapsuleGeometry(0.28, 0.9, 6, 12), pinkB), a); sl.rotation.x = Math.PI / 2; sl.position.z = 0.3;
    const hd = add(new THREE.Mesh(new THREE.SphereGeometry(0.27, 16, 12), skinB), a); hd.position.set(-sx * 0.12, 0, 0.95); a.rotation.y = -sx * 0.45; bArms.push(a); }
  const mkTeddy = (col, broken) => { const g = new THREE.Group(); const m = std({ color: col, roughness: 0.95 }); const b = add(new THREE.Mesh(new THREE.SphereGeometry(0.5, 16, 12), m), g); b.scale.set(1, 1.1, 0.85); b.position.y = 0.5;
    const h = add(new THREE.Mesh(new THREE.SphereGeometry(0.38, 16, 12), m), g); h.position.y = 1.25; const mz = add(new THREE.Mesh(new THREE.SphereGeometry(0.16, 12, 8), std({ color: 0xE8C9A0 })), g); mz.position.set(0, 1.18, 0.32);
    add(new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), darkB), g).position.set(0, 1.24, 0.46); for (const sx of [-1, 1]) { add(new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), darkB), g).position.set(sx * 0.13, 1.36, 0.33); if (!(broken && sx > 0)) add(new THREE.Mesh(new THREE.SphereGeometry(0.14, 10, 8), m), g).position.set(sx * 0.3, 1.55, 0); const ar = add(new THREE.Mesh(new THREE.CapsuleGeometry(0.13, 0.35, 4, 8), m), g); ar.position.set(sx * 0.55, 0.7, 0.1); ar.rotation.z = sx * 0.9; const lg = add(new THREE.Mesh(new THREE.CapsuleGeometry(0.15, 0.25, 4, 8), m), g); lg.position.set(sx * 0.28, 0.12, 0.25); lg.rotation.x = Math.PI / 2; }
    if (broken) { const pm = std({ color: 0xFF8FB3 }); const p1 = box(0.22, 0.22, 0.02, pm, -0.15, 0.6, 0.43, g, false); p1.rotation.z = 0.5; const st = std({ color: 0x222222 }); for (let i = 0; i < 4; i++) { const s1 = box(0.02, 0.12, 0.02, st, 0.12, 0.42 + i * 0.1, 0.44, g, false); s1.rotation.z = 0.7; } } return g; };
  const bigTeddy = mkTeddy(0xA87A50, true); bb39.add(bigTeddy); bigTeddy.scale.setScalar(0.42); bigTeddy.position.set(0.95, -0.95, 1.0); bigTeddy.rotation.y = -0.4;
  const myTeddy = mkTeddy(0xB8865A, false); scene.add(myTeddy); myTeddy.scale.setScalar(0.32); myTeddy.visible = false;
  function babyEx(ex, t) { const op = ["look", "cry", "wet"].includes(ex), cl = ex === "sleep", hp = ex === "laugh" || ex === "happy";
    bEyes.forEach((e) => { e.closed.visible = cl; e.open.visible = op || ex === "smile"; e.happy.visible = hp; e.lid.visible = ex === "cry" || ex === "wet"; e.tear.visible = ex === "cry"; e.brow.rotation.z = Math.PI / 2 + (ex === "cry" || ex === "wet" ? e.sx * -0.35 : 0); e.brow.position.y = ex === "cry" ? 0.32 : 0.3;
      e.iris.position.x = e.pup.position.x = ex === "look" ? 0.0 : 0; });
    bMouth.paci.visible = cl; bMouth.cry.visible = ex === "cry"; bMouth.smile.visible = ex === "smile" || ex === "look"; bMouth.laugh.visible = hp; bMouth.pout.visible = ex === "wet"; if (ex === "cry") bMouth.cry.scale.y = 0.8 + Math.sin(t * 9) * 0.12; }
  // Tränen-Wasserfälle
  const wfTex = (() => { const c = document.createElement("canvas"); c.width = 64; c.height = 256; const g = c.getContext("2d"); g.fillStyle = "#5FC2FF"; g.fillRect(0, 0, 64, 256); for (let i = 0; i < 40; i++) { g.fillStyle = i % 2 ? "rgba(255,255,255,0.75)" : "rgba(170,230,255,0.8)"; g.fillRect((i * 37) % 60, (i * 53) % 256, 3 + (i % 3) * 2, 30 + (i % 5) * 10); } const tx = new THREE.CanvasTexture(c); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(2, 3); return tx; })();
  const falls = []; for (const x of [-9, 9]) { const len = Math.hypot(52, PLY); const m = new THREE.Mesh(new THREE.PlaneGeometry(7, len), new THREE.MeshBasicMaterial({ map: wfTex, transparent: true, opacity: 0.92 })); m.position.set(x, PLY / 2 + 0.6, BZ + 28 + 26 + 0.8); m.rotation.x = -Math.atan2(52, PLY); babyW.add(m); m.visible = false; falls.push(m); }
  // Flut
  const floodTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d"); g.fillStyle = "#2E8FD8"; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 70; i++) { const q = mulberry(500 + i); g.strokeStyle = `rgba(255,255,255,${0.25 + q() * 0.4})`; g.lineWidth = 2 + q() * 3; g.beginPath(); const x = q() * 256, y = q() * 256; g.arc(x, y, 6 + q() * 16, 0.2, 2.6); g.stroke(); } const tx = new THREE.CanvasTexture(c); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(8, 30); return tx; })();
  const flood = new THREE.Mesh(new THREE.PlaneGeometry(60, 260), new THREE.MeshStandardMaterial({ map: floodTex, transparent: true, opacity: 0.88, roughness: 0.15, metalness: 0.1 })); flood.rotation.x = -Math.PI / 2; flood.position.set(0, 0.5, -60); street.add(flood); flood.visible = false;
  // Uhrturm
  const clockT = new THREE.Group(); clockT.position.set(-15, 0, -20); street.add(clockT); { const tw = std({ map: brickT }); box(4.4, 22, 4.4, tw, 0, 11, 0, clockT); box(5, 0.6, 5, std({ color: 0xE8E2D0 }), 0, 22.3, 0, clockT); const rf = add(new THREE.Mesh(new THREE.ConeGeometry(3.6, 6, 4), std({ color: 0x2E3A6A })), clockT); rf.position.y = 25.6; rf.rotation.y = Math.PI / 4;
    for (const r of [0, Math.PI / 2, Math.PI, -Math.PI / 2]) { const f = new THREE.Group(); f.rotation.y = r; clockT.add(f); const d = add(new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.5, 0.2, 28), std({ color: 0xFFF8E6 })), f); d.rotation.x = Math.PI / 2; d.position.set(0, 18.5, 2.25); box(0.12, 1.1, 0.1, darkB, 0, 18.9, 2.4, f, false); const mh = box(0.9, 0.12, 0.1, darkB, 0.35, 18.5, 2.4, f, false); add(new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.12, 8, 28), std({ color: 0xD9A520, metalness: 0.6 })), f).position.set(0, 18.5, 2.3); } }
  // Kissen-Autos
  const pCars = []; const mkPCar = (col) => { const g = new THREE.Group(); const bm = std({ color: col, roughness: 0.4, metalness: 0.2 }); box(2.0, 0.8, 3.8, bm, 0, 0.95, 0, g); box(1.8, 0.7, 2.0, bm, 0, 1.7, -0.2, g); box(1.82, 0.5, 1.6, std({ color: 0x9FD8FF, roughness: 0.1 }), 0, 1.75, -0.2, g, false);
    const pm = std({ color: 0xFFFFFF, roughness: 0.95 }); for (const [x, z] of [[-1.05, 1.2], [1.05, 1.2], [-1.05, -1.2], [1.05, -1.2]]) { const p = add(new THREE.Mesh(new THREE.SphereGeometry(0.55, 16, 10), pm), g); p.position.set(x, 0.5, z); p.scale.set(0.55, 1, 1.25); } scene.add(g); g.visible = false; pCars.push(g); return g; };
  [0xE63946, 0x3A86FF, 0xFFBE0B].forEach(mkPCar);
  // Feder-Schulglocke, Feuerwerks-Verbot, Vögel
  const featherBell = new THREE.Group(); scene.add(featherBell); { const c = document.createElement("canvas"); c.width = 128; c.height = 256; const g = c.getContext("2d"); g.fillStyle = "#FFFFFF"; g.beginPath(); g.ellipse(64, 128, 46, 120, 0, 0, 7); g.fill(); g.strokeStyle = "#C8C8D0"; g.lineWidth = 4; g.beginPath(); g.moveTo(64, 250); g.lineTo(64, 10); g.stroke(); for (let i = 0; i < 14; i++) { g.beginPath(); g.moveTo(64, 30 + i * 15); g.lineTo(i % 2 ? 20 : 108, 20 + i * 15); g.stroke(); }
    const tx = new THREE.CanvasTexture(c); const f = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 1.0), new THREE.MeshStandardMaterial({ map: tx, transparent: true, alphaTest: 0.4, side: THREE.DoubleSide })); f.position.y = -0.5; featherBell.add(f); featherBell.userData.f = f; box(0.8, 0.12, 0.12, std({ color: 0x2B2B33 }), 0, 0.06, 0, featherBell); } featherBell.visible = false;
  const fwSign = new THREE.Group(); scene.add(fwSign); { box(0.15, 2.6, 0.15, std({ color: 0x5A606C }), 0, 1.3, 0, fwSign); const sg = screen(1.8, 1.8, 360, 360, (g, k, w, h) => { g.fillStyle = "#FFFFFF"; g.fillRect(0, 0, w, h); g.strokeStyle = "#E63946"; g.lineWidth = 34; g.beginPath(); g.arc(w / 2, h / 2, 140, 0, 7); g.stroke(); g.fillStyle = "#222"; g.font = "bold 70px Lilita"; g.textAlign = "center"; g.fillText("BOOM", w / 2, h / 2 + 25); g.beginPath(); g.moveTo(80, 80); g.lineTo(280, 280); g.stroke(); }); sg.position.set(0, 3.2, 0.1); fwSign.add(sg); } fwSign.visible = false;
  const birds39 = new THREE.Group(); scene.add(birds39); { box(8, 0.04, 0.04, std({ color: 0x222222 }), 0, 0, 0, birds39, false); const cs = [0x3A86FF, 0xFFBE0B, 0xE63946, 0x06D6A0, 0x8338EC]; for (let i = 0; i < 5; i++) { const b = new THREE.Group(); b.position.set(-3 + i * 1.5, 0.22, 0); birds39.add(b); const m = std({ color: cs[i] }); add(new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 10), m), b).scale.set(1, 0.9, 1.2); const hd = add(new THREE.Mesh(new THREE.SphereGeometry(0.13, 12, 10), m), b); hd.position.set(0, 0.2, 0.12); const bk = add(new THREE.Mesh(new THREE.ConeGeometry(0.04, 0.12, 6), std({ color: 0xFFA500 })), b); bk.position.set(0, 0.18, 0.27); bk.rotation.x = Math.PI / 2; for (const sx of [-1, 1]) add(new THREE.Mesh(new THREE.SphereGeometry(0.025, 6, 4), darkB), b).position.set(sx * 0.07, 0.25, 0.22); } } birds39.visible = false;
  // Kühlschrank, Tür-Floß, Rassel, Bus, Glas
  const fridge39 = box(1.1, 1.9, 0.9, std({ color: 0xF2F4F7, roughness: 0.3 }), 0, 0, 0, scene); fridge39.visible = false; box(0.06, 0.5, 0.06, std({ color: 0x8A8F99 }), 0.4, 0.3, 0.47, fridge39, false);
  const door39 = new THREE.Group(); scene.add(door39); box(1.2, 0.12, 2.4, std({ color: 0x7A4A2A }), 0, 0, 0, door39); add(new THREE.Mesh(new THREE.SphereGeometry(0.07, 8, 6), std({ color: 0xD9A520, metalness: 0.7 })), door39).position.set(0.45, 0.08, 0.2); door39.visible = false;
  const rattle = new THREE.Group(); babyW.add(rattle); { const h = add(new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.8, 9, 16), std({ color: 0xFFD23F })), rattle); h.position.y = 4.5; const bl = add(new THREE.Mesh(new THREE.SphereGeometry(3.4, 24, 18), std({ color: 0xFF6FA5, roughness: 0.4 })), rattle); bl.position.y = 11; const rg = add(new THREE.Mesh(new THREE.TorusGeometry(3.45, 0.35, 10, 30), std({ color: 0x8FD3FF })), rattle); rg.position.y = 11; rg.rotation.x = Math.PI / 2; for (let i = 0; i < 6; i++) { const d = add(new THREE.Mesh(new THREE.SphereGeometry(0.5, 10, 8), std({ color: [0xFFFFFF, 0xFFD23F][i % 2] })), rattle); d.position.set(Math.cos(i) * 3.2, 11 + Math.sin(i * 2) * 1.5, Math.sin(i) * 3.2); } }
  rattle.position.set(-16, 22, BZ + 28 + 26); rattle.rotation.z = 0.5;
  const bus39 = new THREE.Group(); scene.add(bus39); { const ym = std({ color: 0xFFC21A }); box(2.4, 2.2, 7, ym, 0, 1.5, 0, bus39); box(2.42, 0.2, 7.02, std({ color: 0x222222 }), 0, 1.2, 0, bus39, false); for (let i = 0; i < 5; i++) for (const sx of [-1, 1]) box(0.04, 0.7, 0.9, std({ color: 0x9FD8FF }), sx * 1.21, 2.0, -2.6 + i * 1.2, bus39, false); for (const [x, z] of [[-1.1, 2.3], [1.1, 2.3], [-1.1, -2.3], [1.1, -2.3]]) { const w = add(new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.3, 14), darkB), bus39); w.rotation.z = Math.PI / 2; w.position.set(x, 0.45, z); } } bus39.visible = false;
  const shards = []; for (let i = 0; i < 40; i++) { const q = mulberry(6100 + i); const sh = new THREE.Mesh(new THREE.TetrahedronGeometry(0.12 + q() * 0.12), new THREE.MeshPhysicalMaterial({ color: 0xCFEFFF, transparent: true, opacity: 0.7, roughness: 0.05 })); sh.userData = { a: q() * 6.28, v: 2 + q() * 3, up: 1 + q() * 3, x: (q() < 0.5 ? -1 : 1) * (4.4 + q() * 0.5), z: -20 + q() * 45, y: 1.5 + q() * 3 }; scene.add(sh); sh.visible = false; shards.push(sh); }
  const bigDrops = []; for (let i = 0; i < 5; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(2.2, 20, 16), new THREE.MeshPhysicalMaterial({ color: 0x8AD8FF, transparent: true, opacity: 0.75, roughness: 0.02, transmission: 0.3 })); d.scale.set(1, 1.3, 1); scene.add(d); d.visible = false; bigDrops.push(d); }

  // =================== SORRY / GROSSSTADT (Video 40) ===================
  const CX = 14000; const SCR40 = []; const cityG = new THREE.Group(); cityG.position.x = CX; scene.add(cityG); cityG.visible = false;
  const winTex = (pal, seed, lit) => { const c = document.createElement("canvas"); c.width = 128; c.height = 256; const g = c.getContext("2d"); const q = mulberry(seed);
    g.fillStyle = pal[0]; g.fillRect(0, 0, 128, 256); for (let y = 0; y < 8; y++) for (let x = 0; x < 4; x++) { const on = lit && q() < 0.55; const gr = g.createLinearGradient(0, y * 32, 0, y * 32 + 26);
      if (on) { gr.addColorStop(0, "#FFE7A8"); gr.addColorStop(1, "#FFC86A"); } else { gr.addColorStop(0, pal[1]); gr.addColorStop(1, pal[2]); } g.fillStyle = gr; g.fillRect(x * 32 + 3, y * 32 + 4, 26, 24); }
    if (!lit) { g.fillStyle = "rgba(255,255,255,0.18)"; g.beginPath(); g.moveTo(0, 256); g.lineTo(128, 60); g.lineTo(128, 110); g.lineTo(0, 300); g.fill(); }
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.wrapS = tx.wrapT = THREE.RepeatWrapping; return tx; };
  const PALS = [["#2C5A8C", "#8FD3FF", "#3B7CC4"], ["#1E6F6A", "#9FF0E0", "#2FA69A"], ["#C9B79A", "#5E7FA8", "#33507A"], ["#8A3B2E", "#7FB0D8", "#3E6A94"], ["#E8E4DC", "#6EA6D8", "#2F6FA8"], ["#3A3F55", "#A8C8FF", "#5878C8"]];
  const BMATS = PALS.map((p, k) => { const d = winTex(p, 70 + k, false), n = winTex(p, 70 + k, true); const m = std({ map: d, roughness: 0.35, metalness: 0.25, emissive: 0xFFFFFF, emissiveMap: n, emissiveIntensity: 0 }); m.userData = { d, n }; return m; });
  const CBUILD = []; const roofM = std({ color: 0x5A606C });
  const bld = (x, z, w, d, h, k) => { const m = BMATS[k].clone(); m.map = BMATS[k].map.clone(); m.map.needsUpdate = true; m.map.repeat.set(Math.max(1, Math.round(w / 4)), Math.max(1, Math.round(h / 8))); m.emissiveMap = BMATS[k].userData.n.clone(); m.emissiveMap.needsUpdate = true; m.emissiveMap.repeat.copy(m.map.repeat); CBUILD.push(m);
    const b = box(w, h, d, m, x, h / 2, z, cityG); box(w + 0.4, 0.6, d + 0.4, roofM, x, h + 0.3, z, cityG, false); const q = mulberry(Math.floor(x * 7 + z * 13 + h)); if (q() < 0.6) box(w * 0.3, 2, d * 0.3, roofM, x + (q() - 0.5) * w * 0.4, h + 1.6, z + (q() - 0.5) * d * 0.4, cityG, false);
    if (h > 50 && q() < 0.5) { const an = add(new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.3, 10, 6), roofM), cityG); an.position.set(x, h + 5.6, z); } return b; };
  // Straßen
  const roadTex = (() => { const c = document.createElement("canvas"); c.width = 256; c.height = 512; const g = c.getContext("2d"); g.fillStyle = "#34363C"; g.fillRect(0, 0, 256, 512); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(255,255,255,${Math.random() * 0.05})`; g.fillRect(Math.random() * 256, Math.random() * 512, 2, 2); }
    g.fillStyle = "#F2C230"; g.fillRect(122, 0, 4, 512); g.fillRect(130, 0, 4, 512); g.fillStyle = "#E8E8E8"; for (let y = 0; y < 512; y += 64) { g.fillRect(62, y, 4, 36); g.fillRect(190, y, 4, 36); } const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.wrapS = tx.wrapT = THREE.RepeatWrapping; return tx; })();
  const rt = roadTex.clone(); rt.needsUpdate = true; rt.repeat.set(1, 30); const avenue = add(new THREE.Mesh(new THREE.PlaneGeometry(14, 600), std({ map: rt, roughness: 0.9 })), cityG, false, true); avenue.rotation.x = -Math.PI / 2; avenue.position.set(0, 0.02, -100);
  const swM = std({ color: 0xBFC3C9, roughness: 0.85 }); for (const sx of [-1, 1]) box(6, 0.2, 600, swM, sx * 10, 0.1, -100, cityG, false);
  const gnd = add(new THREE.Mesh(new THREE.PlaneGeometry(1400, 1400), std({ color: 0x9AA0A8 })), cityG, false, true); gnd.rotation.x = -Math.PI / 2; gnd.position.set(0, -0.02, -100);
  const ZSTREETS = [0, -60, -120, -180, 60];
  for (const zs of ZSTREETS) { const r2 = roadTex.clone(); r2.needsUpdate = true; r2.repeat.set(1, 12); const cr = add(new THREE.Mesh(new THREE.PlaneGeometry(12, 300), std({ map: r2, roughness: 0.9 })), cityG, false, true); cr.rotation.set(-Math.PI / 2, 0, Math.PI / 2); cr.position.set(0, 0.03, zs);
    for (let i = -6; i <= 6; i++) box(0.9, 0.02, 3.2, basic({ color: 0xEDEDED }), i * 1.3 * 0 + (i % 2 ? 0 : 0), 0.05, zs + 8, cityG, false).position.x = i * 1.0; }
  // Gebäude-Blöcke
  { let k = 0; for (const side of [-1, 1]) for (const zs of [[60, 6], [0, -54], [-60, -114], [-120, -174], [-180, -260], [120, 66]]) { let z = zs[0] - 6; while (z > zs[1] + 4) { const q = mulberry(9000 + k * 31); const w = 10 + q() * 8, d = 12 + q() * 10; const cz = z - w / 2; const near = Math.abs(cz + 40) < 70; const h = (near ? 26 : 18) + q() * (near ? 80 : 40);
        bld(side * (13 + d / 2), cz, d, w, h, k % BMATS.length); if (q() < 0.5) bld(side * (13 + d + 9), cz + 2, 14, w, h * (0.6 + q() * 0.8), (k + 3) % BMATS.length); z -= w + 1; k++; } } }
  // Skyline weit weg
  { const sm = std({ color: 0x6F8FB8, roughness: 1 }); for (let i = 0; i < 70; i++) { const q = mulberry(9700 + i); const a = q() * 6.28, r = 260 + q() * 140; const h = 40 + q() * 140; box(20 + q() * 20, h, 20 + q() * 20, sm, Math.cos(a) * r, h / 2, -100 + Math.sin(a) * r, cityG, false); } }
  // Läden + Schilder
  const SHOPS = [["COFFEE", "#6B3E26", "#FFE2B0"], ["PIZZA", "#C81E3A", "#FFFFFF"], ["BANK", "#1E3A8A", "#FFD23F"], ["BOOKS", "#2E7D32", "#FFFFFF"], ["NAMES 4 SALE", "#111111", "#FFD23F"], ["PHARMACY", "#0FA36B", "#FFFFFF"], ["SUSHI", "#222222", "#FF6F61"], ["FLOWERS", "#E86FA6", "#FFFFFF"]];
  { let k = 0; for (const side of [-1, 1]) for (let z = 50; z > -170; z -= 15) { if (ZSTREETS.some((zs) => Math.abs(z - zs) < 9)) continue; const [t, bg, fg] = SHOPS[k % SHOPS.length]; const aw = box(0.2, 0.6, 8, std({ color: new THREE.Color(bg) }), side * 12.6, 3.4, z, cityG, false); aw.rotation.z = side * 0.35;
      const sg = screen(6, 1.2, 600, 120, (g, kk, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.font = "bold 80px Lilita"; g.textAlign = "center"; g.fillText(t, w / 2, h / 2 + 28); }); SCR40.push(sg); sg.position.set(side * 12.9, 4.6, z); sg.rotation.y = -side * Math.PI / 2; cityG.add(sg); k++; } }
  // Bäume, Laternen, Ampeln
  const CLAMPS = []; { const trunk = std({ color: 0x6B4A2F }), leaf = std({ color: 0x4E9A3A, flatShading: true }), poleM = std({ color: 0x2B2B33, metalness: 0.5 });
    for (const side of [-1, 1]) for (let z = 56; z > -200; z -= 12) { if (ZSTREETS.some((zs) => Math.abs(z - zs) < 8)) continue; const tr = add(new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.2, 2.4, 6), trunk), cityG); tr.position.set(side * 8.2, 1.2, z); const lf = add(new THREE.Mesh(new THREE.IcosahedronGeometry(1.3, 0), leaf), cityG); lf.position.set(side * 8.2, 3.0, z);
      box(0.14, 5.4, 0.14, poleM, side * 7.3, 2.7, z - 6, cityG); const bl = box(0.6, 0.18, 0.4, std({ color: 0xFFF2C8, emissive: 0xFFD27A, emissiveIntensity: 0 }), side * 6.8, 5.4, z - 6, cityG, false); CLAMPS.push(bl.material); }
    for (const zs of ZSTREETS) for (const sx of [-1, 1]) { box(0.16, 4.2, 0.16, poleM, sx * 7.4, 2.1, zs + sx * 6.5, cityG); const hd = box(0.5, 1.3, 0.4, std({ color: 0x1A1A1A }), sx * 7.4, 4.4, zs + sx * 6.5, cityG); [0xFF3B30, 0xFFCC00, 0x34C759].forEach((c, i) => { add(new THREE.Mesh(new THREE.SphereGeometry(0.12, 8, 6), basic({ color: i === 2 ? c : 0x333333 })), cityG).position.set(sx * 7.4, 4.8 - i * 0.38, zs + sx * 6.5 + 0.22 * -sx); }); } }
  // Riesen-Bildschirm am Platz
  const bigScr = screen(16, 9, 960, 540, (g, k, w, h) => { const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, "#1B1F4A"); gr.addColorStop(1, "#7A1E6A"); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = "#FFD23F"; g.font = "bold 120px Lilita"; g.textAlign = "center"; g.fillText("SAY MY NAME", w / 2, 210); g.fillStyle = "#FFFFFF"; g.font = "bold 80px Lilita"; g.fillText("CHAMPION", w / 2, 340); g.font = "60px Lilita"; g.fillText("♥ ♥ ♥", w / 2, 440); });
  SCR40.push(bigScr); bigScr.position.set(-12.9, 22, -40); bigScr.rotation.y = Math.PI / 2; cityG.add(bigScr);
  // Autos
  const mkCar = (col, taxi) => { const g = new THREE.Group(); const bm = std({ color: col, roughness: 0.3, metalness: 0.3 }); box(2.0, 0.8, 4.0, bm, 0, 0.75, 0, g); box(1.8, 0.7, 2.2, bm, 0, 1.45, -0.2, g); box(1.82, 0.5, 1.8, std({ color: 0x223040, roughness: 0.1 }), 0, 1.5, -0.2, g, false);
    if (taxi) box(0.7, 0.25, 0.4, basic({ color: 0xFFFFFF }), 0, 1.95, -0.2, g, false); for (const [x, z] of [[-1, 1.3], [1, 1.3], [-1, -1.3], [1, -1.3]]) { const w = add(new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.3, 12), std({ color: 0x151515 })), g); w.rotation.z = Math.PI / 2; w.position.set(x, 0.38, z); } cityG.add(g); return g; };
  const CARS = []; { const cols = [0xE63946, 0xFFFFFF, 0x1D3557, 0xFFC21A, 0x2A9D8F, 0x8D99AE, 0xF4A261, 0x111111, 0xFFC21A, 0x3A86FF]; for (let i = 0; i < 18; i++) CARS.push({ g: mkCar(cols[i % cols.length], cols[i % cols.length] === 0xFFC21A), lane: [-4.8, -1.6, 1.6, 4.8][i % 4], o: (i * 37) % 300, v: 9 + (i % 5) * 2 }); }
  // Zahlen-Schilder über Köpfen
  const TAGS = []; for (let i = 0; i < 10; i++) { const c = document.createElement("canvas"); c.width = 512; c.height = 160; const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tx, transparent: true, depthWrite: false })); sp.visible = false; scene.add(sp); TAGS.push({ sp, c, tx, last: null }); }
  const drawTag = (T, txt, col) => { if (T.last === txt + col) return; T.last = txt + col; const g = T.c.getContext("2d"); g.clearRect(0, 0, 512, 160); g.fillStyle = "rgba(25,28,40,0.82)"; g.beginPath(); g.roundRect(8, 16, 496, 128, 64); g.fill(); g.strokeStyle = col; g.lineWidth = 8; g.stroke();
    g.fillStyle = col; g.font = `bold ${txt.length > 9 ? 70 : 92}px Lilita`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, 256, 84); T.tx.needsUpdate = true; };
  const fmtN = (n) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  // Stadion
  const SDX40 = CX + 600; const stad40 = new THREE.Group(); stad40.position.x = SDX40; scene.add(stad40); stad40.visible = false;
  { const pitch = add(new THREE.Mesh(new THREE.PlaneGeometry(40, 64), std({ map: grassT, color: 0x6CC24A })), stad40, false, true); pitch.rotation.x = -Math.PI / 2; const lm = basic({ color: 0xFFFFFF }); const cc = add(new THREE.Mesh(new THREE.RingGeometry(5, 5.3, 48), lm), stad40, false, false); cc.rotation.x = -Math.PI / 2; cc.position.y = 0.03; box(40, 0.02, 0.3, lm, 0, 0.03, 0, stad40, false);
    const fanT = (() => { const c = document.createElement("canvas"); c.width = 512; c.height = 256; const g = c.getContext("2d"); g.fillStyle = "#4A4E6A"; g.fillRect(0, 0, 512, 256); const cs = ["#E63946", "#FFD23F", "#3A86FF", "#FFFFFF", "#2A9D8F", "#F4A261"]; for (let y = 0; y < 16; y++) for (let x = 0; x < 32; x++) { g.fillStyle = cs[(x * 7 + y * 3) % 6]; g.fillRect(x * 16 + 3, y * 16 + 5, 10, 9); g.fillStyle = "#F1C27D"; g.fillRect(x * 16 + 5, y * 16 + 1, 6, 5); } const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(6, 2); return tx; })();
    for (const [x, z, ry, len] of [[0, -40, 0, 70], [0, 40, Math.PI, 70], [-28, 0, Math.PI / 2, 90], [28, 0, -Math.PI / 2, 90]]) { const st = new THREE.Mesh(new THREE.PlaneGeometry(len, 30), std({ map: fanT })); st.position.set(x, 13, z); st.rotation.set(-0.6, ry, 0, "YXZ"); stad40.add(st); }
    for (let i = 0; i < 4; i++) { const p = box(0.6, 34, 0.6, std({ color: 0xCCCCCC }), (i < 2 ? -1 : 1) * 32, 17, (i % 2 ? -1 : 1) * 46, stad40); const lp = box(5, 3, 0.5, basic({ color: 0xFFFFFF }), (i < 2 ? -1 : 1) * 32, 34, (i % 2 ? -1 : 1) * 46, stad40, false); } }
  // Auktionshaus
  const AX40 = CX + 900; const auct = new THREE.Group(); auct.position.x = AX40; scene.add(auct); auct.visible = false;
  { const fl = add(new THREE.Mesh(new THREE.PlaneGeometry(40, 40), std({ color: 0x6B3A2A, roughness: 0.6 })), auct, false, true); fl.rotation.x = -Math.PI / 2;
    const curT = (() => { const c = document.createElement("canvas"); c.width = 256; c.height = 64; const g = c.getContext("2d"); for (let x = 0; x < 256; x += 16) { const gr = g.createLinearGradient(x, 0, x + 16, 0); gr.addColorStop(0, "#7A0F1E"); gr.addColorStop(0.5, "#C21E3A"); gr.addColorStop(1, "#7A0F1E"); g.fillStyle = gr; g.fillRect(x, 0, 16, 64); } const tx = new THREE.CanvasTexture(c); tx.wrapS = THREE.RepeatWrapping; tx.repeat.set(6, 1); return tx; })();
    const cw = new THREE.Mesh(new THREE.PlaneGeometry(40, 16), std({ map: curT })); cw.position.set(0, 8, -12); auct.add(cw); box(14, 1.2, 6, std({ color: 0x3A1E14 }), 0, 0.6, -8, auct); box(1.4, 1.6, 0.9, std({ color: 0x5A2E1A }), 3, 2.0, -6.4, auct); box(16, 0.6, 0.6, goldM, 0, 1.25, -5, auct, false);
    const scr = screen(12, 5, 960, 400, (g, k, w, h) => { g.fillStyle = "#14102A"; g.fillRect(0, 0, w, h); g.strokeStyle = "#FFD23F"; g.lineWidth = 10; g.strokeRect(8, 8, w - 16, h - 16); g.fillStyle = "#FFD23F"; g.font = "bold 70px Lilita"; g.textAlign = "center"; g.fillText("NAME AUCTION", w / 2, 100); g.fillStyle = "#FFFFFF"; g.font = "bold 130px Lilita"; g.fillText("CHAMPION", w / 2, 250); g.fillStyle = "#4CFF7A"; g.font = "bold 80px Lilita"; g.fillText("$ 99,000,000", w / 2, 350); }); SCR40.push(scr); scr.position.set(0, 9, -11.8); auct.add(scr);
    const spot = new THREE.SpotLight(0xFFE2B0, 0, 40, 0.5, 0.5); spot.position.set(0, 14, 4); spot.target.position.set(0, 1, -8); auct.add(spot); auct.add(spot.target); auct.userData.spot = spot;
    const chairM = std({ color: 0x2B2B33 }); for (let r = 0; r < 3; r++) for (let i = -3; i <= 3; i++) box(1.0, 0.9, 1.0, chairM, i * 2.2, 0.45, 2 + r * 3, auct); }
  // Register-Buch "TAKEN"
  const regBook = new THREE.Group(); scene.add(regBook); { const pg = (names) => { const c = document.createElement("canvas"); c.width = 256; c.height = 320; const g = c.getContext("2d"); g.fillStyle = "#FFF6DD"; g.fillRect(0, 0, 256, 320); g.font = "bold 28px Lilita"; names.forEach((n, i) => { g.fillStyle = "#333"; g.textAlign = "left"; g.fillText(n, 20, 40 + i * 38); g.save(); g.translate(170, 32 + i * 38); g.rotate(-0.15); g.strokeStyle = "#D0021B"; g.lineWidth = 3; g.strokeRect(-36, -18, 80, 26); g.fillStyle = "#D0021B"; g.font = "bold 20px Lilita"; g.textAlign = "center"; g.fillText("TAKEN", 4, 2); g.restore(); }); const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; return std({ map: tx }); };
    const cv = std({ color: 0x1E3A8A }); box(0.52, 0.03, 0.66, cv, -0.27, 0, 0, regBook); box(0.52, 0.03, 0.66, cv, 0.27, 0, 0, regBook); const L = new THREE.Mesh(new THREE.PlaneGeometry(0.48, 0.62), pg(["Max", "Emma", "Leo", "Mia", "Noah", "Lily", "Ben", "Zoe"])); L.rotation.x = -Math.PI / 2; L.position.set(-0.26, 0.02, 0); regBook.add(L); const R = new THREE.Mesh(new THREE.PlaneGeometry(0.48, 0.62), pg(["Sam", "Ava", "Jack", "Ella", "Finn", "Ruby", "Tom", "Ivy"])); R.rotation.x = -Math.PI / 2; R.position.set(0.26, 0.02, 0); regBook.add(R); } regBook.visible = false;
  // Zettel "SORRY", Baby-Bündel, Jacke auf Stuhl
  const sorryNote = screen(0.9, 0.6, 300, 200, (g, k, w, h) => { g.fillStyle = "#FFF8E8"; g.fillRect(0, 0, w, h); g.fillStyle = "#2B2B33"; g.font = "bold 76px Lilita"; g.textAlign = "center"; g.fillText("Sorry", w / 2, h / 2 + 26); g.strokeStyle = "#E86FA6"; g.lineWidth = 6; g.beginPath(); g.moveTo(60, 160); g.lineTo(240, 160); g.stroke(); }); SCR40.push(sorryNote); scene.add(sorryNote); sorryNote.visible = false;
  const bundle = new THREE.Group(); scene.add(bundle); { add(new THREE.Mesh(new THREE.SphereGeometry(0.32, 16, 12), std({ color: 0xBFE3FF, roughness: 0.95 })), bundle).scale.set(1, 0.8, 1.5); const hb = add(new THREE.Mesh(new THREE.SphereGeometry(0.17, 16, 12), std({ color: 0xF1C27D })), bundle); hb.position.set(0, 0.15, 0.38); for (const sx of [-1, 1]) { const e = add(new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.008, 6, 10, Math.PI), std({ color: 0x222222 })), bundle); e.position.set(sx * 0.06, 0.18, 0.54); e.rotation.z = Math.PI; } } bundle.visible = false;
  const jacket = new THREE.Group(); scene.add(jacket); { const wd = std({ color: 0x6B4A2F }); box(1.1, 0.12, 1.1, wd, 0, 1.0, 0, jacket); box(1.1, 1.3, 0.12, wd, 0, 1.7, -0.5, jacket); for (const [x, z] of [[-0.48, -0.48], [0.48, -0.48], [-0.48, 0.48], [0.48, 0.48]]) box(0.1, 1.0, 0.1, wd, x, 0.5, z, jacket); const jm = std({ color: 0x5A6B4A, roughness: 0.95 }); const jb = box(1.0, 1.0, 0.25, jm, 0, 1.75, -0.38, jacket); jb.rotation.x = 0.12; for (const sx of [-1, 1]) { const sl = box(0.25, 0.9, 0.25, jm, sx * 0.62, 1.45, -0.3, jacket); sl.rotation.z = sx * 0.2; } } jacket.visible = false;
  // Innenräume: U-Bahn, Aufzug, Café
  const IX40 = CX + 1300; const inter40 = new THREE.Group(); inter40.position.x = IX40; scene.add(inter40); inter40.visible = false;
  { // U-Bahn-Wagen bei z=0
    const flm = std({ color: 0x5E6470 }); box(4.4, 0.1, 22, flm, 0, 0, 0, inter40); const wallM = std({ color: 0xDDE3EA }); for (const sx of [-1, 1]) { box(0.15, 3.4, 22, wallM, sx * 2.2, 1.7, 0, inter40); for (let i = -4; i <= 4; i++) box(0.05, 1.0, 1.6, basic({ color: 0x0E1830 }), sx * 2.12, 2.1, i * 2.4, inter40, false); box(0.6, 0.5, 22, std({ color: 0x3A86FF }), sx * 1.8, 0.5, 0, inter40); }
    box(4.4, 0.1, 22, std({ color: 0xF2F4F7 }), 0, 3.4, 0, inter40); for (let i = -4; i <= 4; i++) box(0.08, 3.4, 0.08, std({ color: 0xD9D9D9, metalness: 0.8 }), 0, 1.7, i * 2.4, inter40);
    for (let i = -4; i <= 4; i++) box(1.2, 0.04, 0.1, basic({ color: 0xFFFFFF }), 0, 3.32, i * 2.4 + 1.2, inter40, false);
    // Aufzug bei z=40
    const em = std({ color: 0xB8BEC8, metalness: 0.7, roughness: 0.3 }); box(3.6, 0.1, 3.6, std({ color: 0x3A3F55 }), 0, 0, 40, inter40); box(3.6, 3.4, 0.1, em, 0, 1.7, 38.2, inter40); for (const sx of [-1, 1]) box(0.1, 3.4, 3.6, em, sx * 1.8, 1.7, 40, inter40); box(3.6, 0.1, 3.6, std({ color: 0xF2F2F2, emissive: 0xFFFFFF, emissiveIntensity: 0.3 }), 0, 3.4, 40, inter40); box(0.4, 0.8, 0.05, std({ color: 0x222222 }), 1.7, 1.6, 41, inter40);
    // Café bei z=80
    box(10, 0.1, 10, std({ color: 0xC89B6A }), 0, 0, 80, inter40); box(10, 4, 0.2, std({ color: 0xE9DCC9 }), 0, 2, 75.2, inter40); box(6, 1.2, 1.2, std({ color: 0x5A3A22 }), 0, 0.6, 77.4, inter40); const menu = screen(4, 1.6, 400, 160, (g, k, w, h) => { g.fillStyle = "#1E1E1E"; g.fillRect(0, 0, w, h); g.fillStyle = "#FFFFFF"; g.font = "bold 60px Lilita"; g.textAlign = "center"; g.fillText("COFFEE", w / 2, 95); }); SCR40.push(menu); menu.position.set(0, 3.0, 75.35); inter40.add(menu);
    for (let i = 0; i < 4; i++) { const cp = add(new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.09, 0.28, 12), std({ color: 0xFFFFFF })), inter40); cp.position.set(-2 + i * 1.2, 1.35, 77.4); } }
  const coffeeSplash = []; for (let i = 0; i < 16; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.06, 6, 4), std({ color: 0x6B3E1E })); d.visible = false; d.userData = { a: i * 2.4, v: 1 + (i % 4) * 0.4 }; scene.add(d); coffeeSplash.push(d); }
  const rain40 = new THREE.InstancedMesh(new THREE.BoxGeometry(0.03, 0.7, 0.03), basic({ color: 0xBFD8FF, transparent: true, opacity: 0.5 }), 600); rain40.frustumCulled = false; scene.add(rain40); rain40.visible = false; const RD40 = []; { const q = mulberry(4040); for (let i = 0; i < 600; i++) RD40.push([(q() - 0.5) * 30, q() * 16, (q() - 0.5) * 30, 12 + q() * 6]); }
  const ghostSet = new Set();
  Object.assign(A, { jansen: makeChar({ shirt: 0x8A8F99, pants: 0x4A4A4A, design: "stripe", hair: "bald", skin: 0xF0C49A }), star: makeChar({ shirt: 0xFFD23F, pants: 0x1E5AC8, design: "stripe", hair: "messy", hairCol: 0x1A1A1A, skin: 0x8D5524 }) });
  function crowd40(s, u, t) { const cityOn = ["city", "cityN", "cityD"].includes(s.m);
      const CR = (i) => CROWD[i % CROWD.length];
      if (s.peds && (cityOn || s.m === "inter")) { const [n, zc, xs] = s.peds; for (let i = 0; i < n; i++) { const c = CR(i + 4); const q = mulberry(500 + i); const side = i % 2 ? 1 : -1; const dir = q() < 0.5 ? 1 : -1; const x = xs !== undefined ? xs + (q() - 0.5) * 4 : side * (8.6 + q() * 3.2);
          const z = zc + ((q() * 40 + dir * u * 1.6) % 40 + 40) % 40 - 20; c.root.visible = true; c.root.scale.setScalar(1); c.root.position.set((s.m === "inter" ? IX40 : CX) + x, 0, z); c.root.rotation.set(0, dir > 0 ? 0 : Math.PI, 0); c.head.position.set(0, 2.0, 0); c.head.visible = true; c.spring.visible = false; c.robot(false, false); c.setEx(["neutral", "smile", "neutral", "grin"][i % 4]); pose(c, s.packed ? "idle" : "walk", u + i * 0.37); c.light(0); } }
      if (s.choir) { const [x, z, ry, n] = s.choir; for (let i = 0; i < n; i++) { const c = CR(i); c.root.visible = true; c.root.scale.setScalar(1); c.root.position.set(x + (i - (n - 1) / 2) * 1.1, s.choirY || 0, z + (i % 2) * 0.6); c.root.rotation.set(0, ry * D2R, 0); c.head.position.set(0, 2.0, 0); c.head.visible = true; c.spring.visible = false; c.robot(false, false); c.setEx(s.choirEx || "laugh"); pose(c, s.choirP || "sad", u + i * 0.3); c.light(0); c.hat.visible = false; } }
  }
  function setMode40(m, s, t) { const ci = { city: 1, cityN: 2, cityD: 3, stad: 1, auct: 4, inter: 5 }[m]; if (!ci) return; shopIn.visible = false;
    if (ci === 1) { scene.background = new THREE.Color(0x8FCFFF); scene.fog.color.set(0xCFE8FA); scene.fog.near = 120; scene.fog.far = 520; hemi.intensity = 1.15; hemi.color.set(0xE8F4FF); hemi.groundColor.set(0x6B6A60); sun.intensity = 2.7; sun.color.set(0xFFF1D8); shopL.intensity = 0; renderer.toneMappingExposure = 1.1; }
    if (ci === 2) { scene.background = new THREE.Color(0x0A1030); scene.fog.color.set(0x0E1638); scene.fog.near = 80; scene.fog.far = 420; hemi.intensity = 0.55; hemi.color.set(0x7F90D8); hemi.groundColor.set(0x22222E); sun.intensity = 0.5; sun.color.set(0xAFC6FF); shopL.intensity = 0; renderer.toneMappingExposure = 1.15; }
    if (ci === 3) { scene.background = new THREE.Color(0xF29E6D); scene.fog.color.set(0xF2B38A); scene.fog.near = 100; scene.fog.far = 460; hemi.intensity = 0.8; hemi.color.set(0xFFC9A0); hemi.groundColor.set(0x5A3A3A); sun.intensity = 2.0; sun.color.set(0xFFB070); shopL.intensity = 0; renderer.toneMappingExposure = 1.1; }
    if (ci === 4) { scene.background = new THREE.Color(0x120A10); scene.fog.color.set(0x120A10); scene.fog.near = 30; scene.fog.far = 90; hemi.intensity = 0.6; hemi.color.set(0xFFD8B0); hemi.groundColor.set(0x3A1E14); sun.intensity = 0.4; shopL.intensity = 0; renderer.toneMappingExposure = 1.15; }
    if (ci === 5) { scene.background = new THREE.Color(0x1A1E28); scene.fog.color.set(0x1A1E28); scene.fog.near = 30; scene.fog.far = 120; hemi.intensity = 1.0; hemi.color.set(0xF0F4FF); hemi.groundColor.set(0x5A5A60); sun.intensity = 0.6; shopL.intensity = 0; renderer.toneMappingExposure = 1.1; } }

  // =================== TV IN TV (Video 41) ===================
  const LX = CX + 2600; const lrG = new THREE.Group(); lrG.position.set(LX, 0, 0); scene.add(lrG); lrG.visible = false;
  const staticTex = (() => { const c = document.createElement("canvas"); c.width = 160; c.height = 90; const g = c.getContext("2d"); const q = mulberry(41); for (let y = 0; y < 90; y++) for (let x = 0; x < 160; x++) { const v = Math.floor(q() * 255); g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x, y, 1, 1); } const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; return tx; })();
  const tvParts = {}; const mkLR = (par) => { const P0 = {}; const wp = (() => { const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d"); g.fillStyle = "#E8D9C0"; g.fillRect(0, 0, 128, 128); g.fillStyle = "#D9C6A6"; for (let x = 0; x < 128; x += 32) g.fillRect(x, 0, 12, 128); const tx = new THREE.CanvasTexture(c); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(6, 2); tx.colorSpace = THREE.SRGBColorSpace; return tx; })();
    const wallM = std({ map: wp }); const fl = add(new THREE.Mesh(new THREE.PlaneGeometry(12, 12), std({ map: woodT, color: 0xC08850 })), par, false, true); fl.rotation.x = -Math.PI / 2;
    P0.front = box(12, 4.6, 0.2, wallM, 0, 2.3, -6, par); P0.back = box(12, 4.6, 0.2, wallM, 0, 2.3, 6, par); for (const sx of [-1, 1]) box(0.2, 4.6, 12, wallM, sx * 6, 2.3, 0, par); P0.ceil = box(12, 0.2, 12, std({ color: 0xF4EFE6 }), 0, 4.6, 0, par);
    const rug = add(new THREE.Mesh(new THREE.CircleGeometry(2.6, 32), std({ color: 0x3A6EA5 })), par, false, true); rug.rotation.x = -Math.PI / 2; rug.position.set(0, 0.02, -1.6); rug.scale.y = 0.7;
    // Couch
    const cm = std({ color: 0xC0392B, roughness: 0.9 }); box(4.2, 0.55, 1.5, cm, 0, 0.28, 2.4, par); box(4.2, 1.2, 0.4, cm, 0, 0.9, 3.0, par); for (const sx of [-1, 1]) box(0.4, 0.85, 1.5, cm, sx * 2.1, 0.55, 2.4, par); for (const sx of [-1, 1]) box(1.9, 0.25, 1.3, std({ color: 0xD5483A, roughness: 0.95 }), sx * 1.0, 0.68, 2.35, par);
    // TV-Möbel + Fernseher (Rahmen aus 4 Leisten, Rückwand, Bildschirm)
    box(4.4, 0.7, 0.9, std({ color: 0x4A3424 }), 0, 0.35, -5.4, par); const fm = std({ color: 0x15161A, roughness: 0.4 });
    box(3.5, 0.15, 0.25, fm, 0, 1.9 + 1.0, -5.55, par); box(3.5, 0.15, 0.25, fm, 0, 1.9 - 1.0, -5.55, par); for (const sx of [-1, 1]) box(0.15, 2.15, 0.25, fm, sx * 1.7, 1.9, -5.55, par);
    P0.tvBack = box(3.4, 1.9, 0.12, fm, 0, 1.9, -5.68, par); P0.scr = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 1.8), new THREE.MeshBasicMaterial({ color: 0xFFFFFF, toneMapped: false, map: staticTex })); P0.scr.position.set(0, 1.9, -5.6); par.add(P0.scr);
    box(0.5, 0.06, 0.3, fm, 0, 0.73, -5.4, par);
    // Lampe, Pflanze, Regal, Fenster
    const lamp = add(new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.55, 0.6, 16, 1, true), std({ color: 0xFFE8B0, emissive: 0xFFD27A, emissiveIntensity: 0.6, side: THREE.DoubleSide })), par); lamp.position.set(3.6, 2.0, 2.6); box(0.06, 1.7, 0.06, fm, 3.6, 0.85, 2.6, par);
    const pot = add(new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.28, 0.6, 12), std({ color: 0xD9774A })), par); pot.position.set(-4.6, 0.3, -4.6); const pl = add(new THREE.Mesh(new THREE.IcosahedronGeometry(0.7, 0), std({ color: 0x3E8E41, flatShading: true })), par); pl.position.set(-4.6, 1.1, -4.6);
    box(0.4, 2.4, 2.4, std({ color: 0x6B4A2F }), 5.7, 1.2, -1.8, par); for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) box(0.3, 0.45, 0.15, std({ color: [0xE63946, 0x3A86FF, 0xFFBE0B, 0x2A9D8F][(i + j) % 4] }), 5.6, 0.5 + i * 0.75, -2.7 + j * 0.5, par, false);
    const win = box(0.05, 1.8, 2.6, basic({ color: 0x9FD8FF }), -5.88, 2.5, 1.2, par, false); P0.win = win;
    return P0; };
  Object.assign(tvParts, mkLR(lrG));
  const tvLight41 = new THREE.PointLight(0x9FC8FF, 0, 9, 1.4); tvLight41.position.set(0, 1.9, -4.6); lrG.add(tvLight41);
  const lrLamp = new THREE.PointLight(0xFFD9A0, 0, 14, 1.4); lrLamp.position.set(3.4, 2.6, 2.2); lrG.add(lrLamp);
  // Riesen-Zimmer hinter der Glasscheibe
  const giantG = new THREE.Group(); scene.add(giantG); giantG.visible = false; const gParts = mkLR(giantG); giantG.scale.setScalar(8); giantG.position.set(LX, -13.2, 51.6); gParts.scr.visible = false; gParts.tvBack.visible = false; gParts.front.visible = false;
  const glass41 = new THREE.Mesh(new THREE.PlaneGeometry(12, 4.6), new THREE.MeshPhysicalMaterial({ color: 0xBFE6FF, transparent: true, opacity: 0.16, roughness: 0.05, metalness: 0.1, side: THREE.DoubleSide, depthWrite: false })); glass41.position.set(LX, 2.3, 5.9); scene.add(glass41); glass41.visible = false;
  const gLight41 = new THREE.PointLight(0xFFE2B0, 0, 160, 1.2); gLight41.position.set(LX, 30, 60); scene.add(gLight41);
  // Rekursion
  const RT41 = []; for (let i = 0; i < 7; i++) RT41.push(new THREE.WebGLRenderTarget(768, 432, { samples: 0 })); RT41.forEach((r) => (r.texture.colorSpace = THREE.SRGBColorSpace));
  const tvCam = new THREE.PerspectiveCamera(42, 16 / 9, 0.05, 2000);
  // Pizza, Münze, Gold, Hubschrauber, Auto
  const mkPizza = () => { const g = new THREE.Group(); add(new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.06, 28), std({ color: 0xE8A84A })), g); const ch = add(new THREE.Mesh(new THREE.CylinderGeometry(0.44, 0.44, 0.07, 28), std({ color: 0xFFD45A })), g); ch.position.y = 0.01; for (let i = 0; i < 7; i++) { const p = add(new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.08, 12), std({ color: 0xC0392B })), g); p.position.set(Math.cos(i * 0.9) * (0.12 + (i % 3) * 0.1), 0.02, Math.sin(i * 0.9) * (0.12 + (i % 3) * 0.1)); } g.visible = false; scene.add(g); return g; };
  const pizzaS = mkPizza(), pizzaB = mkPizza();
  const coinM41 = std({ color: 0xFFC83D, metalness: 0.7, roughness: 0.3 }); const coinS = add(new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.03, 20), coinM41), scene); coinS.visible = false; const coinB = add(new THREE.Mesh(new THREE.CylinderGeometry(3.2, 3.2, 0.7, 40), coinM41), scene); coinB.visible = false;
  const gold41 = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.16, 0.16, 0.05, 12), coinM41, 400); gold41.visible = false; scene.add(gold41); { const mm = new THREE.Matrix4(), q = mulberry(4141); for (let i = 0; i < 400; i++) { const a = q() * 6.28, r = Math.pow(q(), 0.6) * 4.6; const h = Math.max(0, 1.6 - r * 0.32) * q(); mm.makeRotationFromEuler(new THREE.Euler(q() * 0.6, q() * 3, q() * 0.6)); mm.setPosition(LX + Math.cos(a) * r, 0.03 + h, -1 + Math.sin(a) * r); gold41.setMatrixAt(i, mm); } }
  const heli = new THREE.Group(); scene.add(heli); heli.visible = false; { const hm = std({ color: 0xE63946, roughness: 0.4 }); add(new THREE.Mesh(new THREE.SphereGeometry(0.8, 18, 14), hm), heli).scale.set(1, 0.85, 1.4); add(new THREE.Mesh(new THREE.SphereGeometry(0.62, 16, 12), std({ color: 0x9FD8FF, roughness: 0.1 })), heli).position.set(0, 0.15, 0.62); const tl = box(0.2, 0.2, 2.2, hm, 0, 0.2, -1.8, heli); const fin = box(0.08, 0.6, 0.4, hm, 0, 0.5, -2.8, heli);
    const rot = new THREE.Group(); rot.position.y = 0.95; heli.add(rot); for (let i = 0; i < 2; i++) { const b = box(3.6, 0.04, 0.18, std({ color: 0x222222 }), 0, 0, 0, rot, false); b.rotation.y = i * Math.PI / 2; } heli.userData.rot = rot; for (const sx of [-1, 1]) box(0.08, 0.08, 1.6, std({ color: 0x333333 }), sx * 0.5, -0.75, 0, heli); }
  const car41 = new THREE.Group(); scene.add(car41); car41.visible = false; { const bm = std({ color: 0x3A86FF, roughness: 0.3, metalness: 0.3 }); box(2.0, 0.8, 4.0, bm, 0, 0.75, 0, car41); box(1.8, 0.7, 2.2, bm, 0, 1.45, -0.2, car41); box(1.82, 0.5, 1.8, std({ color: 0x223040, roughness: 0.1 }), 0, 1.5, -0.2, car41, false); for (const [x, z] of [[-1, 1.3], [1, 1.3], [-1, -1.3], [1, -1.3]]) { const w = add(new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.3, 12), std({ color: 0x151515 })), car41); w.rotation.z = Math.PI / 2; w.position.set(x, 0.38, z); } }
  const debris41 = []; for (let i = 0; i < 24; i++) { const d = box(0.3 + (i % 3) * 0.15, 0.08, 0.3, std({ color: 0xF4EFE6 }), 0, 0, 0, scene, false); d.visible = false; d.userData = { a: i * 2.3, v: 1 + (i % 4) * 0.6 }; debris41.push(d); }
  // Handy + Gesicht im Nichts
  const PHX = CX + 3600; const phoneG = new THREE.Group(); phoneG.position.set(PHX, 0, 0); scene.add(phoneG); phoneG.visible = false;
  const phoneScr = new THREE.Mesh(new THREE.PlaneGeometry(2.7, 5.6), new THREE.MeshBasicMaterial({ color: 0xFFFFFF, toneMapped: false, map: staticTex })); { const body = add(new THREE.Mesh(new THREE.BoxGeometry(3.0, 6.0, 0.3), std({ color: 0x111114, roughness: 0.3, metalness: 0.5 })), phoneG); body.position.set(0, 4, 0); phoneScr.position.set(0, 4, 0.16); phoneG.add(phoneScr); }
  const phoneGlow41 = new THREE.PointLight(0xBFD8FF, 0, 30, 1.4); phoneGlow41.position.set(0, 4, 2.0); phoneG.add(phoneGlow41); const phoneGlow2 = new THREE.PointLight(0xBFD8FF, 0, 30, 1.2); phoneGlow2.position.set(0, 5, -2.5); phoneG.add(phoneGlow2);
  const viewer = makeChar({ shirt: 0x3A3F55, pants: 0x22304A, design: "hoodie", hair: "hood", skin: 0xF1C27D }); Object.assign(A, { viewer });
  const thumb = new THREE.Group(); phoneG.add(thumb); { const tm = std({ color: 0xE8B48A, roughness: 0.7 }); const t1 = add(new THREE.Mesh(new THREE.CapsuleGeometry(0.7, 2.6, 8, 16), tm), thumb); const nail = add(new THREE.Mesh(new THREE.SphereGeometry(0.5, 16, 10), std({ color: 0xF5D0BE, roughness: 0.3 })), thumb); nail.scale.set(1, 1.3, 0.3); nail.position.set(0, 1.0, 0.55); } thumb.visible = false;
  const phoneCam = new THREE.PerspectiveCamera(40, 16 / 9, 0.05, 500);
  function setMode41(m, s, t) { const c = { lr: 1, lrN: 2, void: 3 }[m]; if (!c) return; shopIn.visible = false;
    if (c === 1) { scene.background = new THREE.Color(0x9FD8FF); scene.fog.color.set(0xE8D9C0); scene.fog.near = 60; scene.fog.far = 900; hemi.intensity = 0.95; hemi.color.set(0xFFF4E0); hemi.groundColor.set(0x7A5A3A); sun.intensity = 1.4; sun.color.set(0xFFF1D8); shopL.intensity = 0; renderer.toneMappingExposure = 1.1; }
    if (c === 2) { scene.background = new THREE.Color(0x0A1030); scene.fog.color.set(0x0A1030); scene.fog.near = 60; scene.fog.far = 900; hemi.intensity = 0.35; hemi.color.set(0x8FA0E0); hemi.groundColor.set(0x22202A); sun.intensity = 0.15; shopL.intensity = 0; renderer.toneMappingExposure = 1.15; }
    if (c === 3) { scene.background = new THREE.Color(0x020306); scene.fog.color.set(0x020306); scene.fog.near = 40; scene.fog.far = 200; hemi.intensity = 0.12; hemi.color.set(0x8FA0E0); hemi.groundColor.set(0x000000); sun.intensity = 0.0; shopL.intensity = 0; renderer.toneMappingExposure = 1.2; } }
  function tvRecurse(s, t) { const D = s.tvDepth || 6; const scr = tvParts.scr; const cp = s.tvCamP || [LX, 2.75, 5.0];
    const isVoid = s.m === "void"; const sv = {}; if (isVoid) { sv.lr = lrG.visible; sv.ph = phoneG.visible; sv.bg = scene.background; sv.hi = hemi.intensity; sv.su = sun.intensity; sv.tl = tvLight41.intensity; sv.ll = lrLamp.intensity; lrG.visible = true; phoneG.visible = false; scene.background = new THREE.Color(0x9FD8FF); hemi.intensity = 0.95; sun.intensity = 1.2; tvLight41.intensity = 4; lrLamp.intensity = 8; }
    for (let k = D - 1; k >= 0; k--) { tvCam.position.set(cp[0], cp[1], cp[2]); tvCam.lookAt(LX, 1.75, -5.6);
      if (s.tvShake) tvCam.rotateZ(Math.sin(t * 23 + k * 1.7) * 0.012 * k * k * s.tvShake);
      if (s.tvTilt) tvCam.rotateZ(-clamp((t - LS[S.indexOf(s)]) / 1.2, 0, 1) * 0.16 * k);
      scr.material.map = k === D - 1 ? staticTex : RT41[k + 1].texture; renderer.setRenderTarget(RT41[k]); renderer.render(scene, tvCam); }
    renderer.setRenderTarget(null); scr.material.map = RT41[0].texture;
    if (isVoid) { phoneScr.material.map = RT41[0].texture; lrG.visible = sv.lr; phoneG.visible = sv.ph; scene.background = sv.bg; hemi.intensity = sv.hi; sun.intensity = sv.su; tvLight41.intensity = sv.tl; lrLamp.intensity = sv.ll; } }

  // =================== TUNG RAIN (Video 42) ===================
  // Wetter-Studio
  const WX = CX + 4200; const wxG = new THREE.Group(); wxG.position.x = WX; scene.add(wxG); wxG.visible = false;
  const WXICON = { spag: ["SPAGHETTI", "#FFD45A", "~"], duck: ["RUBBER DUCKS", "#FFD23F", "●"], cat: ["CATS", "#F4A261", "♥"], pancake: ["PANCAKES", "#D9A25B", "◎"], tung: ["TUNG TUNG TUNG SAHUR", "#8B5A2B", "!"], kevin: ["KEVIN", "#E63946", "?"] };
  const wxScr = screen(9, 5.4, 900, 540, (g, k, w, h) => { const [txt, col] = WXICON[k] || ["SUNNY", "#FFD23F"]; const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#1E5AC8"); gr.addColorStop(1, "#0A2A6A"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = "#3FA34D"; g.beginPath(); g.ellipse(w * 0.45, h * 0.6, 300, 160, 0.2, 0, 7); g.fill(); g.fillStyle = "#FFFFFF"; g.font = "bold 50px Lilita"; g.textAlign = "left"; g.fillText("TOMORROW", 30, 70);
    g.fillStyle = "#FFFFFF"; for (let i = 0; i < 3; i++) { const cx = 220 + i * 230, cy = 240; g.beginPath(); g.arc(cx, cy, 55, 0, 7); g.arc(cx + 55, cy + 10, 45, 0, 7); g.arc(cx - 50, cy + 15, 40, 0, 7); g.fill(); g.fillStyle = col; for (let j = 0; j < 4; j++) { g.beginPath(); g.arc(cx - 40 + j * 28, cy + 90 + (j % 2) * 30, 12, 0, 7); g.fill(); } g.fillStyle = "#FFFFFF"; }
    g.fillStyle = col; g.font = `bold ${txt.length > 12 ? 62 : 96}px Lilita`; g.textAlign = "center"; g.strokeStyle = "#000"; g.lineWidth = 10; g.strokeText(txt, w / 2, h - 50); g.fillText(txt, w / 2, h - 50); }); wxScr.position.set(0, 3.4, -3); wxG.add(wxScr);
  { const fl = add(new THREE.Mesh(new THREE.PlaneGeometry(20, 14), std({ color: 0x2A2E3A })), wxG, false, true); fl.rotation.x = -Math.PI / 2; box(20, 8, 0.2, std({ color: 0x14161E }), 0, 4, -3.4, wxG); box(10, 0.3, 0.3, basic({ color: 0x3A86FF }), 0, 6.3, -3.1, wxG, false); box(3, 1, 1.2, std({ color: 0x1E3A8A }), 3.6, 0.5, -0.6, wxG); }
  const wxL = new THREE.PointLight(0xFFF2DD, 0, 30, 1.2); wxL.position.set(0, 5, 4); wxG.add(wxL);
  Object.assign(A, { wxman: makeChar({ shirt: 0x1E3A8A, pants: 0x1E2A4A, design: "suit", hair: "messy", hairCol: 0x3A2214, skin: 0xF1C27D }) });
  // Regen-Objekte
  const mkDuck = () => { const g = new THREE.Group(); const y = std({ color: 0xFFD23F, roughness: 0.4 }); add(new THREE.Mesh(new THREE.SphereGeometry(0.32, 14, 10), y), g).scale.set(1.2, 0.85, 1); const h = add(new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 10), y), g); h.position.set(0.22, 0.3, 0); const bk = add(new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.18, 8), std({ color: 0xFF7A00 })), g); bk.position.set(0.42, 0.28, 0); bk.rotation.z = -Math.PI / 2; for (const sz of [-1, 1]) add(new THREE.Mesh(new THREE.SphereGeometry(0.03, 6, 4), std({ color: 0x111111 })), g).position.set(0.33, 0.38, sz * 0.09); return g; };
  const mkNoodle = () => { const g = new THREE.Group(); const c = new THREE.CatmullRomCurve3(Array.from({ length: 8 }, (_, i) => new THREE.Vector3(Math.sin(i * 1.3) * 0.25, i * 0.12, Math.cos(i * 1.7) * 0.25))); add(new THREE.Mesh(new THREE.TubeGeometry(c, 30, 0.035, 5), std({ color: 0xFFE08A, roughness: 0.6 })), g); return g; };
  const mkPancake = () => { const g = new THREE.Group(); add(new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.42, 0.09, 18), std({ color: 0xD9A25B })), g); const b = box(0.12, 0.05, 0.12, std({ color: 0xFFF3B0 }), 0, 0.07, 0, g); return g; };
  const mkCatS = () => { const g = new THREE.Group(); const o = std({ color: [0xF4A261, 0x3A3A3A, 0xFFFFFF, 0xC8A27A][Math.floor(Math.random() * 4)] }); box(0.5, 0.3, 0.28, o, 0, 0.25, 0, g); box(0.26, 0.24, 0.26, o, 0.3, 0.42, 0, g); for (const sz of [-1, 1]) { const e = add(new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.12, 4), o), g); e.position.set(0.3, 0.6, sz * 0.08); } const tl = box(0.05, 0.05, 0.35, o, -0.3, 0.38, 0, g); tl.rotation.x = 0.8; return g; };
  tungPose("watch", 0, "smile"); tung.scale.setScalar(1);
  const POOLS = {}; const mkPool = (k, fn, n) => { POOLS[k] = []; for (let i = 0; i < n; i++) { const o = fn(); o.visible = false; scene.add(o); POOLS[k].push(o); } };
  mkPool("duck", mkDuck, 70); mkPool("spag", mkNoodle, 70); mkPool("pancake", mkPancake, 60); mkPool("cat", mkCatS, 40); mkPool("tung", () => tung.clone(), 46);
  const plate42 = new THREE.Group(); scene.add(plate42); add(new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.24, 0.04, 20), std({ color: 0xFFFFFF, roughness: 0.3 })), plate42); plate42.visible = false;
  const stack42 = new THREE.Group(); scene.add(stack42); for (let i = 0; i < 9; i++) { const p = mkPancake(); p.position.y = i * 0.1; p.rotation.y = i; stack42.add(p); } const syrup = add(new THREE.Mesh(new THREE.SphereGeometry(0.3, 12, 8, 0, 6.28, 0, 1.2), std({ color: 0x7A3E12, roughness: 0.2 })), stack42); syrup.position.y = 0.85; syrup.scale.y = 0.4; stack42.visible = false;
  const hole42 = new THREE.Group(); scene.add(hole42); hole42.visible = false; { const hm = add(new THREE.Mesh(new THREE.CircleGeometry(1.6, 28), basic({ color: 0x120A06 })), hole42); hm.rotation.x = -Math.PI / 2; hm.position.y = 0.03; const dm = add(new THREE.Mesh(new THREE.ConeGeometry(1.4, 0.9, 12), std({ color: 0x6B4A2F, flatShading: true })), hole42); dm.position.set(2.4, 0.45, 0.4); }
  const planks42 = new THREE.Group(); scene.add(planks42); planks42.visible = false; { const pm = std({ color: 0xA0703C }); for (let i = 0; i < 3; i++) { const p = box(2.2, 0.28, 0.08, pm, 0, i * 0.5, 0, planks42); p.rotation.z = (i - 1) * 0.25; } }
  function rainUpdate42(s, u, t) { for (const k in POOLS) POOLS[k].forEach((o) => (o.visible = false));
    (s.rainObj || []).forEach(([k, x, z, r, n, sc, ground]) => { const P0 = POOLS[k]; const q0 = mulberry(k.length * 97 + Math.floor(x * 3 + z * 7)); for (let i = 0; i < Math.min(n, P0.length); i++) { const o = P0[i]; const a = q0() * 6.28, rr = Math.sqrt(q0()) * r, sp = 6 + q0() * 5, ph = q0();
        o.visible = true; o.scale.setScalar(sc || 1); let y; if (ground) y = 0.05 + (k === "tung" ? 0 : q0() * 0.4); else { y = 40 - (((u * sp / 40) + ph) % 1) * 40; } o.position.set(x + Math.cos(a) * rr, y, z + Math.sin(a) * rr);
        if (ground) o.rotation.set(0, q0() * 6.28, 0); else o.rotation.set(t * (1 + ph) + i, t * 0.7 + i, k === "tung" ? Math.sin(t * 3 + i) * 0.3 : t + i); if (k === "tung" && ground) o.position.y = Math.abs(Math.sin(t * 5 + i)) * 0.15 * (sc || 1); } }); }
  const studioCam42 = new THREE.PerspectiveCamera(36, 16 / 9, 0.05, 300);
  function studioPass(s) { if (!s.tvStudio) return; const sv = wxG.visible; wxG.visible = true; wxL.intensity = 60; studioCam42.position.set(WX + 0.9, 2.7, 8.4); studioCam42.lookAt(WX + 0.9, 2.6, -2.5);
    renderer.setRenderTarget(RT41[0]); renderer.render(scene, studioCam42); renderer.setRenderTarget(null); tvParts.scr.material.map = RT41[0].texture; wxG.visible = sv; if (!sv) wxL.intensity = 0; }
  function setMode42(m, s, t) { if (m !== "wx") return; shopIn.visible = false; scene.background = new THREE.Color(0x0A0C14); scene.fog.color.set(0x0A0C14); scene.fog.near = 30; scene.fog.far = 120; hemi.intensity = 0.7; hemi.color.set(0xDDE6FF); hemi.groundColor.set(0x22222A); sun.intensity = 0.3; shopL.intensity = 0; renderer.toneMappingExposure = 1.1; }

  // =================== PS4 KID (Video 44) ===================
  const mkPS5 = () => { const g = new THREE.Group(); const w = std({ color: 0xF4F6F8, roughness: 0.35 }), k = std({ color: 0x15161A, roughness: 0.3 }); const s1 = box(0.12, 1.0, 0.6, w, -0.11, 0.5, 0, g); s1.rotation.z = 0.04; const s2 = box(0.12, 1.0, 0.6, w, 0.11, 0.5, 0, g); s2.rotation.z = -0.04; box(0.12, 0.92, 0.5, k, 0, 0.47, 0, g); box(0.02, 0.5, 0.02, basic({ color: 0x4FA8FF }), 0, 0.5, 0.31, g, false); box(0.35, 0.04, 0.35, k, 0, 0.02, 0, g); return g; };
  const mkPS4 = () => { const g = new THREE.Group(); const k = std({ color: 0x18191D, roughness: 0.4 }); const a = box(0.9, 0.11, 0.6, k, 0, 0.06, 0, g); a.rotation.z = 0; box(0.9, 0.02, 0.62, std({ color: 0x2A2C33 }), 0, 0.12, 0, g); box(0.88, 0.01, 0.02, basic({ color: 0x3A86FF }), 0, 0.13, 0.3, g, false); return g; };
  const mkPad = (col) => { const g = new THREE.Group(); const m = std({ color: col, roughness: 0.4 }); box(0.36, 0.08, 0.16, m, 0, 0, 0, g); for (const sx of [-1, 1]) { const h = add(new THREE.Mesh(new THREE.CapsuleGeometry(0.06, 0.12, 4, 8), m), g); h.position.set(sx * 0.16, -0.02, 0.08); h.rotation.x = Math.PI / 2 + 0.3; add(new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.03, 10), std({ color: 0x222222 })), g).position.set(sx * 0.07, 0.05, 0.02); } return g; };
  const ps5L = mkPS5(); scene.add(ps5L); ps5L.visible = false; const ps4M = mkPS4(); scene.add(ps4M); ps4M.visible = false;
  const pads44 = [mkPad(0xF4F6F8), mkPad(0xF4F6F8), mkPad(0x18191D)]; pads44.forEach((p) => { scene.add(p); p.visible = false; });
  const smoke44 = []; for (let i = 0; i < 26; i++) { const sm = new THREE.Mesh(new THREE.SphereGeometry(0.12, 10, 8), new THREE.MeshStandardMaterial({ color: 0x777777, transparent: true, opacity: 0.6, roughness: 1, depthWrite: false })); sm.visible = false; sm.userData = { o: (i * 0.137) % 1, a: i * 2.3 }; scene.add(sm); smoke44.push(sm); }
  // Spiel-Bild (unsere Stadt) als Textur
  const RTG = new THREE.WebGLRenderTarget(960, 540); RTG.texture.colorSpace = THREE.SRGBColorSpace; const gameCam = new THREE.PerspectiveCamera(55, 16 / 9, 0.1, 1500);
  const phone44 = new THREE.Group(); scene.add(phone44); phone44.visible = false; { box(0.34, 0.66, 0.04, std({ color: 0x111114, roughness: 0.3 }), 0, 0, 0, phone44); const sc = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.6), new THREE.MeshBasicMaterial({ map: RTG.texture, toneMapped: false })); sc.position.z = 0.022; sc.rotation.z = Math.PI / 2; phone44.add(sc); phone44.userData.sc = sc; }
  const phoneL44 = new THREE.PointLight(0x9FC8FF, 0, 3, 1.5); scene.add(phoneL44);
  const tv44 = new THREE.Group(); scene.add(tv44); tv44.visible = false; { const fm = std({ color: 0x15161A }); box(2.3, 1.36, 0.1, fm, 0, 0, 0, tv44); const sc = new THREE.Mesh(new THREE.PlaneGeometry(2.16, 1.22), new THREE.MeshBasicMaterial({ map: RTG.texture, toneMapped: false })); sc.position.z = 0.056; tv44.add(sc); box(0.6, 0.06, 0.3, fm, 0, -0.72, 0.05, tv44); }
  const tvL44 = new THREE.PointLight(0xBFD8FF, 0, 8, 1.4); scene.add(tvL44);
  // Sparschwein + Münzen
  const pig = new THREE.Group(); scene.add(pig); pig.visible = false; { const pm = std({ color: 0xF7A8C8, roughness: 0.5 }); add(new THREE.Mesh(new THREE.SphereGeometry(0.45, 24, 18), pm), pig).scale.set(1.25, 1, 1); const sn = add(new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.12, 16), pm), pig); sn.rotation.z = Math.PI / 2; sn.position.x = 0.58; for (const sz of [-1, 1]) { const e = add(new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.18, 4), pm), pig); e.position.set(0.32, 0.4, sz * 0.18); add(new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), std({ color: 0x111111 })), pig).position.set(0.5, 0.15, sz * 0.14); for (const sx of [-1, 1]) { const l = add(new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.25, 8), pm), pig); l.position.set(sx * 0.28, -0.42, sz * 0.2); } } box(0.18, 0.02, 0.04, std({ color: 0x111111 }), 0, 0.45, 0, pig, false); }
  const coins44 = []; for (let i = 0; i < 20; i++) { const c = add(new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.025, 16), coinM41), scene); c.visible = false; c.userData = { o: i * 0.11 }; coins44.push(c); }
  // Limo-Stand
  const lemon44 = new THREE.Group(); scene.add(lemon44); lemon44.visible = false; { const wd = std({ color: 0xE9C46A }); box(1.8, 0.9, 0.7, wd, 0, 0.45, 0, lemon44); for (const sx of [-1, 1]) box(0.08, 1.4, 0.08, wd, sx * 0.85, 1.6, 0, lemon44); const sg = screen(1.8, 0.5, 360, 100, (g, k, w, h) => { g.fillStyle = "#FFE45A"; g.fillRect(0, 0, w, h); g.fillStyle = "#C0392B"; g.font = "bold 60px Lilita"; g.textAlign = "center"; g.fillText("LEMONADE", w / 2, 72); }, false); sg.position.set(0, 2.3, 0.05); lemon44.add(sg); lemon44.userData.sg = sg;
    const pit = add(new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.14, 0.32, 16), new THREE.MeshPhysicalMaterial({ color: 0xFFF27A, transparent: true, opacity: 0.8, roughness: 0.05 })), lemon44); pit.position.set(-0.4, 1.06, 0); }
  // Feuerwehrleute
  Object.assign(A, { fire1: makeChar({ shirt: 0x2B2B33, pants: 0x2B2B33, design: "zip", hair: "cap", capCol: 0xE63946, skin: 0xC68642 }), fire2: makeChar({ shirt: 0x2B2B33, pants: 0x2B2B33, design: "zip", hair: "cap", capCol: 0xE63946, skin: 0xF1C27D }), clerk: makeChar({ shirt: 0x3A86FF, pants: 0x22304A, design: "zip", hair: "messy", hairCol: 0x6B3E1E, skin: 0xF1C27D }) });
  function gamePass(s, t) { if (!s.game) return; const sv = { c: cityG.visible, bg: scene.background, fogN: scene.fog.near, fogF: scene.fog.far, fc: scene.fog.color.getHex(), hi: hemi.intensity, su: sun.intensity };
    cityG.visible = true; scene.background = new THREE.Color(0x0A1030); scene.fog.near = 80; scene.fog.far = 420; scene.fog.color.set(0x0E1638); CBUILD.forEach((m) => (m.emissiveIntensity = 1.3)); CLAMPS.forEach((m) => (m.emissiveIntensity = 2.5)); hemi.intensity = Math.max(hemi.intensity, 0.6);
    const cvis = CARS.map((c) => c.g.visible); CARS.forEach((c) => (c.g.visible = true)); cityG.updateMatrixWorld(true); const car = CARS[s.gameCar || 0].g; const cp = car.getWorldPosition(new THREE.Vector3()); const mv = car.rotation.y === 0 ? 1 : -1;
    gameCam.position.set(cp.x + 0.6, 3.2, cp.z - mv * 7.0); gameCam.lookAt(cp.x, 1.0, cp.z + mv * 5); if (s.gameShake) gameCam.rotateZ(Math.sin(t * 30) * 0.03);
    renderer.setRenderTarget(RTG); renderer.render(scene, gameCam); renderer.setRenderTarget(null); CARS.forEach((c, i) => (c.g.visible = cvis[i]));
    cityG.visible = sv.c; scene.background = sv.bg; scene.fog.near = sv.fogN; scene.fog.far = sv.fogF; scene.fog.color.setHex(sv.fc); hemi.intensity = sv.hi; sun.intensity = sv.su; if (s.m !== "cityN") { CBUILD.forEach((m) => (m.emissiveIntensity = 0)); CLAMPS.forEach((m) => (m.emissiveIntensity = 0)); } }

  // ---------- Video 45: Biscuit (sprechende Hunde) ----------
  function mkDog45(col, o) { o = o || {}; const g = new THREE.Group(); scene.add(g); g.visible = false; const m = std({ color: col }), wm = std({ color: o.muzzle || 0xF6E7C8 }), dk = basic({ color: 0x141414 });
    const body = new THREE.Group(); g.add(body); box(0.56, 0.5, 1.05, m, 0, 0, 0, body); box(0.4, 0.34, 0.06, wm, 0, -0.02, 0.53, body, false); body.position.y = 0.62;
    if (o.spots) for (const [x, y, z] of o.spots) box(0.2, 0.2, 0.02, std({ color: o.spotCol || 0x3A2A1A }), x, y, z, body, false);
    const col45 = box(0.6, 0.1, 0.16, std({ color: o.collar || 0xD62839 }), 0, 0.24, 0.42, body, false); const tag = add(new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.02, 12), std({ color: 0xF2C14E, metalness: 0.7, roughness: 0.3 })), body, false); tag.rotation.x = Math.PI / 2; tag.position.set(0, 0.12, 0.52);
    const hd = new THREE.Group(); hd.position.set(0, 0.42, 0.52); body.add(hd); box(0.46, 0.44, 0.44, m, 0, 0.14, 0.06, hd);
    const snout = box(0.28, 0.14, 0.26, wm, 0, 0.04, 0.38, hd); const nose = box(0.14, 0.09, 0.06, dk, 0, 0.12, 0.52, hd, false);
    const jaw = new THREE.Group(); jaw.position.set(0, -0.04, 0.26); hd.add(jaw); box(0.24, 0.07, 0.24, wm, 0, -0.02, 0.12, jaw); const tng = box(0.12, 0.02, 0.12, std({ color: 0xE8697A }), 0, 0.02, 0.14, jaw, false);
    const eyes = [], brows = [];
    for (const sx of [-1, 1]) { const ew = box(0.11, 0.12, 0.02, basic({ color: 0xFFFFFF }), sx * 0.11, 0.2, 0.285, hd, false); const ep = box(0.07, 0.09, 0.02, dk, sx * 0.11, 0.19, 0.295, hd, false); box(0.025, 0.025, 0.01, basic({ color: 0xFFFFFF }), sx * 0.11 + 0.015, 0.215, 0.306, hd, false); eyes.push(ep);
      const br = box(0.12, 0.03, 0.02, std({ color: o.brow || 0x5A3A1E }), sx * 0.11, 0.31, 0.29, hd, false); brows.push(br); }
    const ears = []; for (const sx of [-1, 1]) { const ep = new THREE.Group(); ep.position.set(sx * 0.25, 0.32, 0.02); hd.add(ep); box(0.08, 0.3, 0.2, std({ color: o.ear || col }), sx * 0.03, -0.14, 0, ep); ears.push(ep); }
    const legs = []; for (const [x, z] of [[-0.18, 0.38], [0.18, 0.38], [-0.18, -0.38], [0.18, -0.38]]) { const lp = new THREE.Group(); lp.position.set(x, 0.42, z); g.add(lp); box(0.15, 0.42, 0.15, m, 0, -0.21, 0, lp); box(0.16, 0.06, 0.18, wm, 0, -0.39, 0.02, lp, false); legs.push(lp); }
    const tail = new THREE.Group(); tail.position.set(0, 0.2, -0.52); body.add(tail); const tl = box(0.09, 0.09, 0.42, m, 0, 0, -0.2, tail); tail.rotation.x = -0.7;
    if (o.grey) { box(0.3, 0.06, 0.02, std({ color: 0xEDEDED }), 0, 0.27, 0.29, hd, false); }
    g.userData = { body, hd, jaw, eyes, brows, ears, legs, tail, sc: o.sc || 1 }; g.scale.setScalar(o.sc || 1); return g; }
  const D45 = { bis: mkDog45(0xD99A4E, { ear: 0xB9783A, collar: 0xD62839 }), pep: mkDog45(0x9A928A, { muzzle: 0xEDEBE6, ear: 0x6E6862, collar: 0x2B59C3, brow: 0xE8E8E8, grey: 1, sc: 0.95 }),
    d1: mkDog45(0xF2F2F2, { spots: [[0.29, 0.1, 0.2], [-0.29, -0.05, -0.2], [0.29, 0.05, -0.3]], spotCol: 0x1A1A1A, ear: 0x222222, muzzle: 0xFFFFFF, collar: 0x06D6A0, sc: 0.95 }),
    d2: mkDog45(0x5A3A22, { ear: 0x3A2414, collar: 0xFFBE0B, sc: 1.1 }), d3: mkDog45(0x2A2A2E, { muzzle: 0xC9A27A, ear: 0x1A1A1C, collar: 0x8338EC, sc: 0.8 }), d4: mkDog45(0xE8C99A, { ear: 0xC9A06A, collar: 0xFF4D8D, sc: 0.7 }) };
  function poseDog45(g, p, t, o) { const U = g.userData; o = o || {}; const B = U.body;
    B.position.set(0, 0.62, 0); B.rotation.set(0, 0, 0); U.hd.rotation.set(0, 0, 0); U.legs.forEach((l, i) => { l.rotation.set(0, 0, 0); l.position.y = 0.42; l.position.z = [0.38, 0.38, -0.38, -0.38][i]; }); U.jaw.rotation.x = 0; U.tail.rotation.set(-0.7, 0, 0);
    U.ears.forEach((e, i) => (e.rotation.set(0, 0, (i ? -1 : 1) * 0.08))); U.brows.forEach((b, i) => { b.rotation.z = 0; b.position.y = 0.31; }); U.eyes.forEach((e) => (e.scale.y = 1));
    if (p === "sit") { B.rotation.x = -0.55; B.position.set(0, 0.6, -0.12); U.hd.rotation.x = 0.5; U.legs[2].rotation.x = -1.2; U.legs[3].rotation.x = -1.2; U.legs[2].position.set(U.legs[2].position.x, 0.25, -0.35); U.legs[3].position.set(U.legs[3].position.x, 0.25, -0.35); U.legs[0].position.z = 0.25; U.legs[1].position.z = 0.25; U.tail.rotation.x = 0.4; }
    if (p === "lie" || p === "sleep") { B.position.y = 0.3; U.legs.forEach((l, i) => { l.rotation.x = i < 2 ? -1.45 : 1.45; l.position.y = 0.12; }); U.legs[0].position.z = 0.6; U.legs[1].position.z = 0.6; U.hd.rotation.x = p === "sleep" ? 0.35 : 0.1; U.hd.position.y = p === "sleep" ? 0.3 : 0.42; }
    else U.hd.position.y = 0.42;
    if (p === "walk" || p === "run") U.legs.forEach((l, i) => (l.rotation.x = Math.sin(t * (p === "run" ? 16 : 9) + (i % 2 === (i < 2 ? 0 : 1) ? 0 : Math.PI)) * 0.5));
    if (p === "jump") { const q = Math.abs(Math.sin(t * 6)); g.position.y += q * 0.5; U.legs.forEach((l, i) => (l.rotation.x = (i < 2 ? -0.6 : 0.6) * q)); }
    if (p === "hide") { B.position.y = 0.42; B.rotation.x = 0.15; U.legs.forEach((l) => { l.position.y = 0.3; }); U.ears.forEach((e, i) => (e.rotation.z = (i ? -1 : 1) * 0.6)); U.tail.rotation.x = 0.9; }
    if (p === "howl") { U.hd.rotation.x = -0.7; }
    if (o.look) U.hd.rotation.y = o.look; if (o.tilt) U.hd.rotation.z = Math.sin(t * 1.5) * 0.12 + o.tilt;
    const tk = o.talk ? (o.talk === 2 ? 0.5 : o.talk === 3 ? 0.12 : 0.3) * Math.abs(Math.sin(t * (o.talk === 3 ? 10 : 13))) * (0.6 + 0.4 * Math.sin(t * 3.1)) : 0; U.jaw.rotation.x = tk; if (o.talk === 2) U.hd.rotation.x -= 0.5;
    if (o.wag) U.tail.rotation.y = Math.sin(t * (o.wag > 1 ? 22 : 12)) * 0.6; if (p === "sleep") { U.eyes.forEach((e) => (e.scale.y = 0.15)); U.jaw.rotation.x = 0; }
    if (o.sad) { U.brows.forEach((b, i) => { b.rotation.z = (i ? -1 : 1) * 0.45; b.position.y = 0.3; }); U.ears.forEach((e, i) => (e.rotation.z = (i ? -1 : 1) * 0.35)); U.tail.rotation.x = 0.6; U.hd.rotation.x += 0.18; }
    if (o.happy) { U.brows.forEach((b) => (b.position.y = 0.34)); U.eyes.forEach((e) => (e.scale.y = 0.6)); }
    if (o.wide) { U.eyes.forEach((e) => (e.scale.set(1.3, 1.3, 1))); U.brows.forEach((b) => (b.position.y = 0.36)); }
    if (o.shake) g.position.x += Math.sin(t * 70) * 0.012; }
  const bub45 = []; for (let i = 0; i < 3; i++) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFFE2A8, transparent: true, depthWrite: false, opacity: 0.5 })); sp.visible = false; scene.add(sp); bub45.push(sp); }
  // Requisiten
  const props45 = new THREE.Group(); scene.add(props45);
  const tub45 = new THREE.Group(); props45.add(tub45); { const wm = std({ color: 0xFBFBFB, roughness: 0.25 }); box(2.6, 0.9, 1.2, wm, 0, 0.75, 0, tub45); box(2.4, 0.08, 1.0, std({ color: 0x9FD8F2, roughness: 0.1 }), 0, 1.17, 0, tub45, false); for (const [x, z] of [[-1.1, -0.45], [1.1, -0.45], [-1.1, 0.45], [1.1, 0.45]]) box(0.14, 0.3, 0.14, std({ color: 0xD9B44A, metalness: 0.6 }), x, 0.15, z, tub45);
    const sc = [0xFF4D5E, 0x3A86FF, 0xFFBE0B, 0x06D6A0, 0x8338EC, 0xFFFFFF, 0xFB5607]; for (let i = 0; i < 26; i++) { const s = box(0.32, 0.08, 0.13, std({ color: sc[i % 7] }), -1.0 + (i * 0.37) % 2.0, 0.05 + (i % 3) * 0.06, -0.3 + ((i * 0.53) % 0.9), tub45, false); s.rotation.y = i * 1.3; } }
  const vac45 = new THREE.Group(); props45.add(vac45); { const r = std({ color: 0xE63946, roughness: 0.35 }); const c = add(new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.38, 0.6, 18), r), vac45); c.rotation.z = Math.PI / 2; c.position.y = 0.4; box(0.12, 1.3, 0.12, std({ color: 0x8D99AE, metalness: 0.6 }), 0.7, 0.75, 0, vac45).rotation.z = -0.5; box(0.7, 0.12, 0.3, std({ color: 0x333333 }), 1.05, 0.06, 0, vac45); for (const s of [-1, 1]) { const w = add(new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.08, 14), std({ color: 0x222222 })), vac45); w.rotation.x = Math.PI / 2; w.position.set(0, 0.16, s * 0.4); } }
  const wash45 = new THREE.Group(); props45.add(wash45); { box(1.4, 1.6, 1.3, std({ color: 0xF4F4F4, roughness: 0.3 }), 0, 0.8, 0, wash45); const ring = add(new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.07, 10, 28), std({ color: 0xB8C0CC, metalness: 0.7, roughness: 0.25 })), wash45); ring.position.set(0, 0.72, 0.66);
    const gl = add(new THREE.Mesh(new THREE.SphereGeometry(0.42, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0xBFE6FF, transparent: true, opacity: 0.22, roughness: 0.05, depthWrite: false })), wash45, false, false); gl.rotation.x = Math.PI / 2; gl.position.set(0, 0.72, 0.66); const inner = add(new THREE.Mesh(new THREE.CircleGeometry(0.42, 28), std({ color: 0x1B2430 })), wash45, false); inner.position.set(0, 0.72, 0.655); box(1.2, 0.18, 0.04, std({ color: 0xDADDE3 }), 0, 1.45, 0.66, wash45, false); for (const x of [-0.4, 0, 0.35]) box(0.1, 0.1, 0.05, basic({ color: 0x3A86FF }), x, 1.45, 0.69, wash45, false); }
  const bowl45 = new THREE.Group(); props45.add(bowl45); { add(new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.24, 0.16, 20), std({ color: 0x3A86FF, roughness: 0.3 })), bowl45).position.y = 0.08; for (let i = 0; i < 14; i++) box(0.07, 0.06, 0.07, std({ color: 0x8B5A2B }), Math.cos(i) * 0.15 * ((i % 3) / 2 + 0.3), 0.17, Math.sin(i * 1.7) * 0.15 * ((i % 4) / 3 + 0.2), bowl45, false); }
  const bench45 = new THREE.Group(); props45.add(bench45); { const wd = std({ color: 0x8A5A34 }); box(2.6, 0.1, 0.7, wd, 0, 0.55, 0, bench45); box(2.6, 0.6, 0.08, wd, 0, 0.95, -0.33, bench45); for (const x of [-1.15, 1.15]) for (const z of [-0.28, 0.28]) box(0.1, 0.55, 0.1, wd, x, 0.27, z, bench45); }
  const plate45 = new THREE.Group(); props45.add(plate45); { add(new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.24, 0.03, 20), std({ color: 0xFFFFFF })), plate45); const ck = box(0.26, 0.2, 0.22, std({ color: 0xFFF1F5 }), 0, 0.12, 0, plate45); box(0.27, 0.05, 0.23, std({ color: 0xFF5FA2 }), 0, 0.22, 0, plate45, false); box(0.03, 0.14, 0.03, std({ color: 0x3A86FF }), 0, 0.32, 0, plate45, false);
    const fl = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFFC060, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); fl.scale.setScalar(0.3); fl.position.y = 0.44; plate45.add(fl); }
  const sun45 = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFFB35C, transparent: true, depthWrite: false, fog: false })); sun45.scale.setScalar(90); scene.add(sun45); sun45.visible = false;
  const sunD45 = new THREE.Mesh(new THREE.CircleGeometry(9, 40), new THREE.MeshBasicMaterial({ color: 0xFFD27A, fog: false, toneMapped: false })); scene.add(sunD45); sunD45.visible = false;
  const porchL45 = new THREE.PointLight(0xFFB566, 0, 9, 1.4); scene.add(porchL45); const lamp45 = new THREE.PointLight(0xFFC27A, 0, 7, 1.5); scene.add(lamp45);
  const stars45 = []; for (let i = 0; i < 6; i++) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFFF3C4, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); sp.visible = false; scene.add(sp); stars45.push(sp); }
  Object.assign(A, { dad: makeChar({ shirt: 0x3A6EA5, pants: 0x2E2E3A, design: null, hair: "short", hairCol: 0x3A2214, skin: 0xE0AC69 }),
    grandpa: makeChar({ shirt: 0x8C6E54, pants: 0x4A4A55, design: "stripe", hair: "short", hairCol: 0xE8E8E8, skin: 0xE0AC69, glasses: true, stache: true }),
    kidA: makeChar({ shirt: 0x06D6A0, pants: 0x2E3A59, design: "star", hair: "pony", hairCol: 0x2A1A10, skin: 0x8D5524, blush: true }), kidB: makeChar({ shirt: 0xFFBE0B, pants: 0x22304A, design: "stripe", hair: "messy", hairCol: 0xC98B3C, skin: 0xF1C27D }),
    manA: makeChar({ shirt: 0x5C6B7A, pants: 0x2E2E3A, design: "suit", hair: "short", hairCol: 0x222222, skin: 0xC68642 }), womA: makeChar({ shirt: 0xB5838D, pants: 0x3D405B, design: null, hair: "bun", hairCol: 0x6B3E1E, skin: 0xF1C27D }) });

  // ---------- Video 46: Zero ----------
  const chick46 = new THREE.Group(); scene.add(chick46); chick46.visible = false;
  { const y = std({ color: 0xFFD23F }), o = std({ color: 0xFF8C1A }), r = std({ color: 0xE63946 }), w = basic({ color: 0xFFFFFF }), k = basic({ color: 0x111111 });
    box(1.15, 1.5, 0.85, y, 0, 1.25, 0, chick46); for (const s of [-1, 1]) { const wg = box(0.18, 0.9, 0.6, y, s * 0.68, 1.35, -0.05, chick46); wg.rotation.z = s * 0.25; chick46.userData["w" + s] = wg; }
    box(0.72, 0.72, 0.72, y, 0, 2.31, 0, chick46); box(0.3, 0.16, 0.26, o, 0, 2.2, 0.48, chick46); box(0.12, 0.3, 0.42, r, 0, 2.8, 0.02, chick46); box(0.12, 0.2, 0.2, r, 0, 2.06, 0.38, chick46, false);
    for (const s of [-1, 1]) { box(0.14, 0.16, 0.02, w, s * 0.17, 2.42, 0.365, chick46, false); box(0.07, 0.1, 0.02, k, s * 0.17, 2.41, 0.372, chick46, false); }
    for (const s of [-1, 1]) box(0.24, 0.42, 0.3, o, s * 0.22, 0.21, 0.05, chick46); box(0.5, 0.4, 0.2, y, 0, 1.3, -0.5, chick46).rotation.x = -0.5; }
  const bowl46 = new THREE.Group(); scene.add(bowl46); bowl46.visible = false;
  { add(new THREE.Mesh(new THREE.SphereGeometry(0.5, 24, 16), new THREE.MeshPhysicalMaterial({ color: 0xCFEFFF, transparent: true, opacity: 0.3, roughness: 0.05, depthWrite: false })), bowl46, false, false).position.y = 0.5;
    const wt = add(new THREE.Mesh(new THREE.SphereGeometry(0.46, 24, 12, 0, Math.PI * 2, Math.PI * 0.35, Math.PI * 0.65), new THREE.MeshStandardMaterial({ color: 0x5EC8F2, transparent: true, opacity: 0.45 })), bowl46, false, false); wt.position.y = 0.5;
    const fish = new THREE.Group(); fish.position.set(0, 0.45, 0); bowl46.add(fish); box(0.26, 0.16, 0.08, std({ color: 0xFF7A1A }), 0, 0, 0, fish); const tl = box(0.1, 0.16, 0.04, std({ color: 0xFFA64D }), -0.17, 0, 0, fish); tl.rotation.z = 0.6; box(0.03, 0.03, 0.09, basic({ color: 0x111111 }), 0.08, 0.03, 0, fish, false); bowl46.userData.fish = fish;
    add(new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.45, 0.06, 20), std({ color: 0x8B5A2B })), bowl46).position.y = 0.03; }
  const table46 = new THREE.Group(); scene.add(table46); table46.visible = false;
  { const wd = std({ color: 0xFFFFFF }); add(new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, 0.06, 20), std({ color: 0xF4F1EA })), table46).position.y = 1.05; box(0.1, 1.05, 0.1, std({ color: 0x333333 }), 0, 0.52, 0, table46);
    const cl = add(new THREE.Mesh(new THREE.CylinderGeometry(0.72, 0.72, 0.2, 20, 1, true), std({ color: 0xE63946, side: THREE.DoubleSide })), table46, false); cl.position.y = 0.96; box(0.06, 0.22, 0.06, std({ color: 0xFFFFFF }), 0.2, 1.19, 0, table46); box(0.3, 0.02, 0.3, wd, -0.2, 1.09, 0.1, table46);
    for (const s of [-1, 1]) { const ch = new THREE.Group(); ch.position.set(0, 0, s * 1.0); table46.add(ch); box(0.6, 0.08, 0.6, std({ color: 0x8A5A34 }), 0, 0.62, 0, ch); box(0.6, 0.7, 0.08, std({ color: 0x8A5A34 }), 0, 1.0, s * 0.28, ch); for (const [x, z] of [[-0.25, -0.25], [0.25, -0.25], [-0.25, 0.25], [0.25, 0.25]]) box(0.07, 0.62, 0.07, std({ color: 0x5A3A22 }), x, 0.31, z, ch, false); } }
  const mirror46 = new THREE.Group(); scene.add(mirror46); mirror46.visible = false;
  { const fr = std({ color: 0x5A3A22 }); box(1.6, 0.12, 0.12, fr, 0, 3.36, 0, mirror46); box(1.6, 0.12, 0.12, fr, 0, 0.06, 0, mirror46); box(0.12, 3.4, 0.12, fr, -0.76, 1.7, 0, mirror46); box(0.12, 3.4, 0.12, fr, 0.76, 1.7, 0, mirror46); const gl = add(new THREE.Mesh(new THREE.PlaneGeometry(1.4, 3.2), new THREE.MeshPhysicalMaterial({ color: 0xDDEFFF, transparent: true, opacity: 0.16, roughness: 0.02, depthWrite: false })), mirror46, false, false); gl.position.set(0, 1.7, 0.0); }
  const conf46 = []; { const cc = [0xFF4D8D, 0xFFBE0B, 0x3A86FF, 0x06D6A0, 0x8338EC, 0xFB5607]; for (let i = 0; i < 90; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.16, 0.24), basic({ color: cc[i % 6], side: THREE.DoubleSide })); m.visible = false; m.userData = { a: Math.random() * 6.28, r: Math.random(), o: Math.random(), s: 0.5 + Math.random() }; scene.add(m); conf46.push(m); } }
  const flash46 = new THREE.PointLight(0xFFFFFF, 0, 14, 1.2); scene.add(flash46);

  // ---------- Video 47: Kevins Haus (Nacht), Veranda, Wandschrank, Ich-Perspektive mit Handy ----------
  const KH = 9000; const kh47 = new THREE.Group(); kh47.position.set(KH, 0, 0); scene.add(kh47); kh47.visible = false;
  const KHL = {};
  { const G = kh47;
    const plankC = cv(512, 512), pg = plankC.getContext("2d"); for (let i = 0; i < 8; i++) { pg.fillStyle = ["#8A5A36", "#94633D", "#7E5231", "#8F5E39"][i % 4]; pg.fillRect(0, i * 64, 512, 64); pg.fillStyle = "rgba(0,0,0,0.25)"; pg.fillRect(0, i * 64, 512, 3); pg.fillRect((i * 173) % 512, i * 64, 3, 64); }
    const plankT = new THREE.CanvasTexture(plankC); plankT.colorSpace = THREE.SRGBColorSpace; plankT.wrapS = plankT.wrapT = THREE.RepeatWrapping; plankT.repeat.set(4, 4);
    const wpC = cv(256, 256), wg = wpC.getContext("2d"); wg.fillStyle = "#3E5C7A"; wg.fillRect(0, 0, 256, 256); wg.fillStyle = "#47698A"; for (let i = 0; i < 8; i++) wg.fillRect(i * 32, 0, 14, 256); wg.fillStyle = "#E8D9B0"; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) if ((i + j) % 2 === 0) { wg.beginPath(); wg.arc(i * 32 + 7, j * 32 + 16, 2.5, 0, 6.3); wg.fill(); }
    const wpT = new THREE.CanvasTexture(wpC); wpT.colorSpace = THREE.SRGBColorSpace; wpT.wrapS = wpT.wrapT = THREE.RepeatWrapping; wpT.repeat.set(5, 2);
    const fl = add(new THREE.Mesh(new THREE.PlaneGeometry(12, 10), std({ map: plankT, roughness: 0.6 })), G, false, true); fl.rotation.x = -Math.PI / 2;
    const wallM = std({ map: wpT, roughness: 0.9 }), trimM = std({ color: 0xF2EBDD }), H4 = 4.2;
    box(12, H4, 0.2, wallM, 0, H4 / 2, 5.1, G); box(12, 0.3, 0.24, trimM, 0, 0.15, 4.98, G, false);
    // Nordwand mit Haustür (x -3, Breite 1.6, Höhe 3.0)
    box(8.2, H4, 0.2, wallM, 1.9, H4 / 2, -5.1, G); box(2.2, H4, 0.2, wallM, -4.9, H4 / 2, -5.1, G); box(1.6, H4 - 3.0, 0.2, wallM, -3, 3.0 + (H4 - 3.0) / 2, -5.1, G);
    box(0.16, 3.1, 0.3, trimM, -3.88, 1.55, -5.0, G); box(0.16, 3.1, 0.3, trimM, -2.12, 1.55, -5.0, G); box(1.92, 0.16, 0.3, trimM, -3, 3.08, -5.0, G);
    const door = new THREE.Group(); door.position.set(-3.8, 0, -5.1); G.add(door); KHL.door = door;
    box(1.6, 3.0, 0.12, std({ color: 0x7A2E22, roughness: 0.55 }), 0.8, 1.5, 0, door); for (const [y, h] of [[2.25, 0.9], [0.95, 1.1]]) box(1.1, h, 0.04, std({ color: 0x6A261C }), 0.8, y, 0.07, door, false);
    const knob = add(new THREE.Mesh(new THREE.SphereGeometry(0.075, 12, 10), std({ color: 0xD9A520, metalness: 0.8, roughness: 0.3 })), door); knob.position.set(1.42, 1.45, 0.1); KHL.knob = knob;
    const peep = add(new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.05, 14), std({ color: 0xD9A520, metalness: 0.8, roughness: 0.3 })), door, false); peep.rotation.x = Math.PI / 2; peep.position.set(0.8, 2.35, 0.08);
    box(12, 0.2, 10.4, std({ color: 0xE8E2D4 }), 0, H4 + 0.1, 0, G, false);
    // Westwand mit Fenster (z -1..1)
    box(0.2, H4, 4.0, wallM, -6.1, H4 / 2, -3.0, G); box(0.2, H4, 4.0, wallM, -6.1, H4 / 2, 3.0, G); box(0.2, 1.3, 2.0, wallM, -6.1, 0.65, 0, G); box(0.2, H4 - 3.2, 2.0, wallM, -6.1, 3.2 + (H4 - 3.2) / 2, 0, G);
    const winGl = box(0.05, 1.9, 2.0, basic({ color: 0x15203A, toneMapped: false }), -6.12, 2.25, 0, G, false); KHL.win = winGl;
    box(0.14, 2.0, 0.1, trimM, -6.0, 2.25, 0, G, false); box(0.14, 0.1, 2.0, trimM, -6.0, 2.25, 0, G, false); box(0.2, 0.12, 2.3, trimM, -5.95, 1.28, 0, G, false);
    KHL.streaks = []; for (let i = 0; i < 14; i++) { const s0 = box(0.02, 0.28, 0.02, basic({ color: 0x8FB0E0, transparent: true, opacity: 0.6 }), -6.05, 2, -0.9 + (i * 0.137 % 1) * 1.8, G, false); s0.userData = { o: (i * 0.29) % 1, sp: 0.6 + (i % 4) * 0.25 }; KHL.streaks.push(s0); }
    for (const sz of [-1.1, 1.1]) box(0.08, 2.7, 0.5, std({ color: 0x7A3B52 }), -5.92, 2.4, sz, G, false);
    // Ostwand mit Wandschrank-Nische (z 1.4..3.4)
    box(0.2, H4, 6.4, wallM, 6.1, H4 / 2, -1.8, G); box(0.2, H4, 1.6, wallM, 6.1, H4 / 2, 4.2, G); box(0.2, H4 - 3.0, 2.0, wallM, 6.1, 3.0 + (H4 - 3.0) / 2, 2.4, G);
    const clo = new THREE.Group(); clo.position.set(6.1, 0, 2.4); G.add(clo); KHL.clo = clo;
    box(1.4, 0.1, 2.2, std({ color: 0x5E4630 }), 0.7, 0.05, 0, clo, false); box(1.4, 3.0, 0.1, std({ color: 0x2E3440 }), 0.7, 1.5, -1.05, clo); box(1.4, 3.0, 0.1, std({ color: 0x2E3440 }), 0.7, 1.5, 1.05, clo);
    box(0.1, 3.0, 2.2, std({ color: 0x2E3440 }), 1.4, 1.5, 0, clo); box(1.5, 0.1, 2.2, std({ color: 0x2A2F38 }), 0.7, 3.0, 0, clo);
    box(0.05, 0.05, 2.0, std({ color: 0xBFC2C9, metalness: 0.6 }), 1.1, 2.55, 0, clo, false);
    [[0x2B59C3, 0.25], [0xF4A261, 0.55], [0x5E8C6A, 0.85]].forEach(([col, z]) => { box(0.5, 1.0, 0.12, std({ color: col }), 1.1, 2.0, z, clo); box(0.5, 0.25, 0.3, std({ color: col }), 1.1, 2.4, z, clo, false); });
    box(0.6, 0.4, 0.5, std({ color: 0xB08A5A }), 0.9, 0.3, -0.6, clo); box(0.5, 0.35, 0.45, std({ color: 0xC49A64 }), 0.9, 0.72, -0.6, clo);
    KHL.slats = []; const slM = std({ color: 0x8A7560, roughness: 0.8 });
    for (const side of [-1, 1]) { const d = new THREE.Group(); d.position.set(0.03, 0, side * 0.5); clo.add(d); KHL.slats.push(d);
      box(0.06, 3.0, 0.08, slM, 0, 1.5, -0.46, d); box(0.06, 3.0, 0.08, slM, 0, 1.5, 0.46, d); box(0.06, 0.08, 1.0, slM, 0, 2.96, 0, d); box(0.06, 0.1, 1.0, slM, 0, 0.05, 0, d);
      for (let i = 0; i < 14; i++) { const sl = box(0.05, 0.04, 0.86, slM, 0, 0.25 + i * 0.19, 0, d, false); sl.rotation.z = 0.35; } }
    const cKnob = add(new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), std({ color: 0xD9A520, metalness: 0.8, roughness: 0.3 })), clo); cKnob.position.set(-0.04, 1.45, -0.1); KHL.cKnob = cKnob;
    const cKnobIn = add(new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), std({ color: 0xBFC2C9, metalness: 0.8, roughness: 0.3 })), clo); cKnobIn.position.set(0.1, 1.45, -0.1); KHL.cKnobIn = cKnobIn;
    // Sofa, Tisch, TV, Schlafsäcke, Lampe
    const sofaM = std({ color: 0x5A6B8C, roughness: 0.9 }); box(3.4, 0.55, 1.2, sofaM, 1.0, 0.28, 2.3, G); box(3.4, 1.0, 0.35, sofaM, 1.0, 0.9, 2.85, G); box(0.35, 0.8, 1.2, sofaM, -0.85, 0.65, 2.3, G); box(0.35, 0.8, 1.2, sofaM, 2.85, 0.65, 2.3, G);
    box(1.4, 0.18, 1.0, std({ color: 0x6A7B9C }), 0.3, 0.62, 2.25, G, false); box(1.4, 0.18, 1.0, std({ color: 0x6A7B9C }), 1.75, 0.62, 2.25, G, false);
    box(0.5, 0.4, 0.15, std({ color: 0xFFD23F }), -0.4, 0.95, 2.5, G, false); box(0.5, 0.4, 0.15, std({ color: 0xE63946 }), 2.4, 0.95, 2.5, G, false);
    box(1.8, 0.1, 0.9, std({ color: 0x6B4A2E }), 1.0, 0.5, 0.6, G); for (const [x, z] of [[0.2, 0.25], [1.8, 0.25], [0.2, 0.95], [1.8, 0.95]]) box(0.08, 0.45, 0.08, std({ color: 0x4A3220 }), x, 0.23, z, G, false);
    box(0.8, 0.06, 0.8, std({ color: 0xF2EBDD }), 1.45, 0.58, 0.6, G, false); { const pz = std({ color: 0xF2B544 }); const pzm = add(new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.03, 20), pz), G, false); pzm.position.set(1.45, 0.63, 0.6); for (let i = 0; i < 6; i++) { const pp = add(new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.02, 10), std({ color: 0xB8322A })), G, false); pp.position.set(1.45 + Math.cos(i) * 0.2, 0.65, 0.6 + Math.sin(i) * 0.2); } }
    { const bw = add(new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.14, 0.16, 16), std({ color: 0xE8E2D4 })), G, false); bw.position.set(0.45, 0.63, 0.55); for (let i = 0; i < 9; i++) box(0.09, 0.02, 0.07, std({ color: 0xF2C14E }), 0.45 + Math.cos(i * 2.1) * 0.1, 0.72, 0.55 + Math.sin(i * 2.1) * 0.1, G, false).rotation.y = i; }
    for (const [x, col] of [[0.85, 0xE63946], [1.05, 0x2B59C3]]) { const cn = add(new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.2, 12), std({ color: col, metalness: 0.5, roughness: 0.4 })), G, false); cn.position.set(x, 0.65, 0.9); }
    box(2.6, 0.7, 0.6, std({ color: 0x3A2A22 }), 2.6, 0.35, -4.6, G); box(2.4, 1.4, 0.12, std({ color: 0x111114, roughness: 0.3 }), 2.6, 1.6, -4.62, G);
    const tvS = box(2.2, 1.22, 0.02, basic({ color: 0x2B4C7A, toneMapped: false }), 2.6, 1.6, -4.55, G, false); KHL.tvS = tvS;
    KHL.tvL = new THREE.PointLight(0x7FA8FF, 0, 9, 1.4); KHL.tvL.position.set(2.6, 1.6, -3.6); G.add(KHL.tvL);
    box(1.0, 0.25, 2.4, std({ color: 0xD62839, roughness: 0.9 }), -1.6, 0.13, 0.2, G); box(0.9, 0.18, 0.5, std({ color: 0xF2EBDD }), -1.6, 0.32, -0.7, G, false);
    box(1.0, 0.25, 2.4, std({ color: 0x2B59C3, roughness: 0.9 }), 3.9, 0.13, 0.9, G); box(0.9, 0.18, 0.5, std({ color: 0xF2EBDD }), 3.9, 0.32, 0.0, G, false);
    box(3.6, 0.03, 2.6, std({ color: 0x8C4A5A, roughness: 1 }), 1.0, 0.015, 0.8, G, false);
    box(0.08, 2.6, 0.08, std({ color: 0x2A2A2A, metalness: 0.5 }), -2.2, 1.3, 4.3, G); { const sh = add(new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.4, 0.5, 14, 1, true), std({ color: 0xF2DDB0, emissive: 0xFFC870, emissiveIntensity: 0.6, side: THREE.DoubleSide })), G, false); sh.position.set(-2.2, 2.7, 4.3); KHL.shade = sh; }
    KHL.lamp = new THREE.PointLight(0xFFC98A, 0, 16, 1.2); KHL.lamp.position.set(-2.2, 2.6, 4.0); KHL.lamp.castShadow = false; G.add(KHL.lamp);
    KHL.ceil = new THREE.PointLight(0xFFE2B0, 0, 18, 1.3); KHL.ceil.position.set(0.5, 3.8, 0); G.add(KHL.ceil);
    KHL.moon = new THREE.PointLight(0x5A7FD8, 0, 14, 1.2); KHL.moon.position.set(-5.0, 2.6, 0); G.add(KHL.moon);
    KHL.doorL = new THREE.PointLight(0xBFD0FF, 0, 9, 1.3); KHL.doorL.position.set(-3, 2.6, -4.3); G.add(KHL.doorL);
    KHL.flash = new THREE.PointLight(0xCFE0FF, 0, 30, 1.0); KHL.flash.position.set(-7.5, 3, 0); G.add(KHL.flash);
    // Küche (Ost-Nord)
    box(0.8, 1.1, 3.0, std({ color: 0xE8E2D4 }), 5.6, 0.55, -3.3, G); box(0.85, 0.08, 3.0, std({ color: 0x3A3F55 }), 5.58, 1.14, -3.3, G, false);
    box(0.9, 2.6, 0.9, std({ color: 0xE6E9EE, roughness: 0.35, metalness: 0.2 }), 5.5, 1.3, -1.2, G); box(0.05, 0.6, 0.05, std({ color: 0x9AA0AA, metalness: 0.7 }), 5.0, 1.6, -0.85, G, false);
    // Bilder: Familienfoto Kevin + Mama
    const ph = screen(0.9, 0.7, 180, 140, (g) => { g.fillStyle = "#F7E7C6"; g.fillRect(0, 0, 180, 140); g.fillStyle = "#8FC8F0"; g.fillRect(8, 8, 164, 124);
      for (const [x, s, skin, hair, shirt] of [[60, 1.1, "#FFDBAC", "#E8C66A", "#B5838D"], [120, 0.85, "#FFDBAC", "#E8C66A", "#E63946"]]) { g.fillStyle = shirt; g.fillRect(x - 22 * s, 82, 44 * s, 60); g.fillStyle = skin; g.fillRect(x - 18 * s, 82 - 38 * s, 36 * s, 36 * s); g.fillStyle = hair; g.fillRect(x - 19 * s, 82 - 42 * s, 38 * s, 12 * s); g.fillStyle = "#1B1410"; g.fillRect(x - 9 * s, 82 - 26 * s, 5, 7); g.fillRect(x + 5 * s, 82 - 26 * s, 5, 7); } }, false);
    ph.position.set(-1.2, 2.5, 4.99); ph.rotation.y = Math.PI; G.add(ph); box(1.0, 0.8, 0.05, std({ color: 0x6B4A2E }), -1.2, 2.5, 5.02, G, false);
    const ph2 = screen(0.7, 0.9, 140, 180, (g) => { g.fillStyle = "#EDE6D6"; g.fillRect(0, 0, 140, 180); g.fillStyle = "#5E8C6A"; g.fillRect(10, 10, 120, 160); g.fillStyle = "#C98B3C"; g.fillRect(40, 70, 60, 50); g.fillStyle = "#3A2214"; g.fillRect(48, 82, 8, 8); g.fillRect(84, 82, 8, 8); g.fillStyle = "#1B1410"; g.fillRect(64, 98, 12, 8); }, false);
    ph2.position.set(3.4, 2.5, 4.99); ph2.rotation.y = Math.PI; G.add(ph2); box(0.8, 1.0, 0.05, std({ color: 0x3A2A22 }), 3.4, 2.5, 5.02, G, false);
    // Veranda draußen (z < -5)
    const por = new THREE.Group(); G.add(por); KHL.por = por;
    box(5.0, 0.2, 4.0, std({ map: plankT, color: 0x9A9A9A }), -3, -0.1, -7.2, por); box(5.0, 0.3, 1.0, std({ color: 0x7A7A80 }), -3, -0.45, -9.6, por);
    for (const x of [-5.3, -0.7]) { box(0.2, 3.4, 0.2, trimM, x, 1.7, -9.0, por); box(0.12, 1.0, 3.8, trimM, x, 0.5, -7.2, por, false); }
    box(5.0, 0.2, 4.2, std({ color: 0x5A4A44 }), -3, 3.5, -7.1, por, false);
    { const exM = std({ color: 0xBFD7EA }); box(2.2, H4, 0.2, exM, -4.9, H4 / 2, -5.32, por); box(8.2, H4, 0.2, exM, 1.9, H4 / 2, -5.32, por); box(1.6, H4 - 3.0, 0.2, exM, -3, 3.0 + (H4 - 3.0) / 2, -5.32, por); }
    const plamp = box(0.22, 0.34, 0.22, basic({ color: 0xFFE0A0, toneMapped: false }), -1.8, 3.0, -5.45, por, false); KHL.plamp = plamp;
    KHL.porchL = new THREE.PointLight(0xFFC070, 0, 9, 1.3); KHL.porchL.position.set(-2.4, 2.9, -6.0); por.add(KHL.porchL);
    const yard = add(new THREE.Mesh(new THREE.PlaneGeometry(60, 40), std({ color: 0x1A2A1E })), por, false, true); yard.rotation.x = -Math.PI / 2; yard.position.set(-3, -0.6, -28);
    for (let i = 0; i < 6; i++) { const sl = new THREE.PointLight(0xFFB060, 0, 14, 1.6); sl.position.set(-14 + i * 6, 4, -24); por.add(sl); box(0.15, 4, 0.15, std({ color: 0x333333 }), -14 + i * 6, 1.4, -24, por, false); box(0.4, 0.2, 0.4, basic({ color: 0xFFD08A, toneMapped: false }), -14 + i * 6, 3.5, -24, por, false); (KHL.sl = KHL.sl || []).push(sl); }
    for (let i = 0; i < 4; i++) box(5, 4 + (i % 2), 4, std({ color: [0x3A4A5A, 0x4A3A4A, 0x3A4A3E, 0x50463A][i] }), -16 + i * 9, 1.5, -32, por);
  }
  const NOTE47 = document.getElementById("note47"), PEEP47 = document.getElementById("peep47"), CHO47 = document.getElementById("cho47"), PART47 = document.getElementById("part47");
  // Handy-Bildschirme (Canvas)
  const RULES47 = ["When Kevin's mom knocks tonight, DON'T let him open the door.", "Lights off. Hide in the closet. Don't make a sound.", "Stay in the closet. She can't open closets.", "Kevin is lying. RUN. NOW.", "Don't look back. No matter what you hear.", "Go to the hospital. Find the real mom.", "You forgot to say goodbye, bro.", "", "Don't look up tonight."];
  function wrap47(g, txt, x, y, maxW, lh) { const ws = txt.split(" "); let line = "", yy = y; for (const w of ws) { const t2 = line ? line + " " + w : w; if (g.measureText(t2).width > maxW && line) { g.fillText(line, x, yy); line = w; yy += lh; } else line = t2; } if (line) g.fillText(line, x, yy); return yy; }
  function rr47(g, x, y, w, h, r, col) { g.fillStyle = col; g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); g.fill(); }
  function drawPhone47(g, k, w, h) {
    const sans = "'DejaVu Sans', sans-serif"; const time = { lock0: "11:59", lock1: "12:00", lock2: "12:14", lock3: "12:21", lock4: "12:33", lock5: "12:36", lock6: "12:41", lock7: "1:04", kmsg: "1:04", chat3: "12:22", callK: "12:09", sentK: "12:22", darkK: "12:22" }[k] || "12:00";
    if (k.startsWith("lock")) { const n = +k.slice(4); const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#2A1E5C"); gr.addColorStop(1, "#0E1230"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      g.fillStyle = "#FFFFFF"; g.textAlign = "center"; g.font = `bold 150px ${sans}`; g.fillText(time, w / 2, 260); g.font = `34px ${sans}`; g.fillStyle = "#C8CCE8"; g.fillText("Saturday, November 29", w / 2, 320);
      if (n > 0) { const red = n === 4, msg = n === 7; rr47(g, 24, 400, w - 48, 300, 34, red ? "rgba(70,12,18,0.92)" : msg ? "rgba(14,40,26,0.94)" : "rgba(30,30,44,0.92)"); g.textAlign = "left"; g.fillStyle = red ? "#FF6B6B" : msg ? "#7FE0A8" : "#9AA0B8"; g.font = `bold 30px ${sans}`; g.fillText(msg ? "MESSAGES" : "UNKNOWN NUMBER", 60, 455); g.textAlign = "right"; g.fillText("now", w - 56, 455);
        g.textAlign = "left"; g.fillStyle = red ? "#FF4D5E" : msg ? "#2BB673" : "#FFD23F"; g.font = `bold 58px ${sans}`; g.fillText(msg ? "Kevin" : "RULE " + n, 60, 530); g.fillStyle = "#FFFFFF"; g.font = `36px ${sans}`; wrap47(g, RULES47[n - 1], 60, 585, w - 120, 44); }
      g.fillStyle = "rgba(255,255,255,0.8)"; rr47(g, w / 2 - 90, h - 40, 180, 10, 5, "rgba(255,255,255,0.7)"); return; }
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#14161E"); gr.addColorStop(1, "#0A0B10"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = "#FFFFFF"; g.font = `bold 30px ${sans}`; g.textAlign = "left"; g.fillText(time, 40, 56);
    if (k === "kmsg") { g.fillStyle = "#1C1E28"; g.fillRect(0, 70, w, 120); g.fillStyle = "#2BB673"; g.beginPath(); g.arc(80, 130, 36, 0, 6.3); g.fill(); g.fillStyle = "#FFF"; g.font = `bold 40px ${sans}`; g.textAlign = "center"; g.fillText("T", 80, 144);
      g.textAlign = "left"; g.font = `bold 38px ${sans}`; g.fillText("Townie \u{1F308}", 136, 140); rr47(g, 110, 300, w - 140, 150, 26, "#2E7CF6"); g.fillStyle = "#FFF"; g.font = `36px ${sans}`; wrap47(g, "You forgot to say goodbye, bro.", 132, 352, w - 190, 44);
      g.fillStyle = "#7FA8FF"; g.font = `bold 28px ${sans}`; g.textAlign = "right"; g.fillText("Delivered", w - 40, 490); return; }
    if (k === "darkK") { g.fillStyle = "#000"; g.fillRect(0, 0, w, h); return; }
    if (k === "callK") { const g2 = g.createRadialGradient(w / 2, 300, 20, w / 2, 300, 420); g2.addColorStop(0, "#3A6A5A"); g2.addColorStop(1, "#10181A"); g.fillStyle = g2; g.fillRect(0, 70, w, h - 70);
      g.fillStyle = "#E8C66A"; g.beginPath(); g.arc(w / 2, 300, 110, 0, 6.3); g.fill(); g.fillStyle = "#1B1410"; g.font = `bold 120px ${sans}`; g.textAlign = "center"; g.fillText("M", w / 2, 345);
      g.fillStyle = "#FFFFFF"; g.font = `bold 66px ${sans}`; g.fillText("Mom ♥", w / 2, 500); g.font = `38px ${sans}`; g.fillStyle = "#9FE8C0"; g.fillText("00:07", w / 2, 560);
      g.fillStyle = "#E63946"; g.beginPath(); g.arc(w / 2, h - 170, 70, 0, 6.3); g.fill(); g.fillStyle = "#FFF"; g.fillRect(w / 2 - 34, h - 178, 68, 18); return; }
    const sent = k === "sentK"; const n = sent ? 3 : +k.slice(4);
    g.fillStyle = "#1C1E28"; g.fillRect(0, 70, w, 120); g.fillStyle = sent ? "#2BB673" : "#5A5E70"; g.beginPath(); g.arc(80, 130, 36, 0, 6.3); g.fill(); g.fillStyle = "#FFF"; g.font = `bold 40px ${sans}`; g.textAlign = "center"; g.fillText(sent ? "T" : "?", 80, 144);
    g.textAlign = "left"; g.font = `bold 38px ${sans}`; g.fillText(sent ? "Townie \u{1F308}" : "Unknown Number", 136, 126); g.font = `26px ${sans}`; g.fillStyle = sent ? "#7FE0A8" : "#9AA0B8"; g.fillText(sent ? "Scheduled messages" : "No Caller ID", 136, 162);
    let y = 240; g.font = `33px ${sans}`;
    for (let i = 0; i < n; i++) { const txt = "RULE " + (i + 1) + ": " + RULES47[i]; const lines = []; { const ws = txt.split(" "); let ln = ""; for (const wd of ws) { const t2 = ln ? ln + " " + wd : wd; if (g.measureText(t2).width > w - 200 && ln) { lines.push(ln); ln = wd; } else ln = t2; } lines.push(ln); }
      const bh = lines.length * 42 + 30, bw = w - 140, bx = sent ? 110 : 30; rr47(g, bx, y, bw, bh, 26, sent ? "#2E7CF6" : "#2A2D3A"); g.fillStyle = "#FFFFFF"; lines.forEach((ln, j) => g.fillText(ln, bx + 22, y + 46 + j * 42)); y += bh + 22; }
    if (sent) { g.fillStyle = "#7FA8FF"; g.font = `bold 28px ${sans}`; g.textAlign = "right"; g.fillText("Sent ✓✓", w - 40, y + 10); }
  }
  const phScr47 = screen(0.135, 0.27, 512, 1024, drawPhone47, true);
  const kph47 = new THREE.Group(); scene.add(kph47); kph47.visible = false; box(0.34, 0.66, 0.04, std({ color: 0x1A1A22, roughness: 0.3 }), 0, 0, 0, kph47);
  const kScr47 = screen(0.31, 0.62, 512, 1024, drawPhone47, true); kScr47.position.z = 0.022; kph47.add(kScr47);
  const kphL47 = new THREE.PointLight(0xBFD8FF, 0, 3.5, 1.5); scene.add(kphL47);
  // Ich-Perspektive: Arm (grüner Hoodie), Hand, Handy – Kind der Kamera
  const fp47 = new THREE.Group(); fp47.visible = false;
  { const sleeve = std({ color: 0x2BB673, roughness: 0.85 }), skin = std({ color: 0xE0AC69, roughness: 0.7 });
    const arm = new THREE.Group(); fp47.add(arm); fp47.userData.arm = arm;
    box(0.11, 0.11, 0.3, sleeve, 0.03, -0.06, 0.18, arm, false).rotation.x = 0.35; box(0.125, 0.125, 0.05, std({ color: 0x23955E }), 0.025, -0.02, 0.04, arm, false);
    const hand = box(0.1, 0.13, 0.05, skin, 0.0, 0.0, 0.0, arm, false); hand.position.set(0.0, 0.01, -0.01);
    box(0.035, 0.09, 0.035, skin, -0.07, 0.03, 0.0, arm, false).rotation.z = -0.5; for (let i = 0; i < 3; i++) box(0.03, 0.03, 0.04, skin, 0.065, 0.06 - i * 0.04, -0.02, arm, false);
    const ph = new THREE.Group(); ph.position.set(0, 0.04, -0.035); arm.add(ph); box(0.145, 0.29, 0.014, std({ color: 0x15151C, roughness: 0.25, metalness: 0.3 }), 0, 0, 0, ph, false); phScr47.position.z = 0.0075; ph.add(phScr47); fp47.userData.ph = ph; }
  const fpGlow47 = new THREE.PointLight(0xC8D8FF, 0, 2.5, 1.6); fp47.add(fpGlow47); fpGlow47.position.set(0, 0.1, -1.1); fpGlow47.distance = 4;
  // Hunde-Bürgermeister: Hut + Podest
  const podium47 = new THREE.Group(); scene.add(podium47); podium47.visible = false;
  { box(1.4, 1.3, 0.9, std({ color: 0x6B3A22 }), 0, 0.65, 0, podium47); box(1.5, 0.1, 1.0, std({ color: 0x4A2814 }), 0, 1.33, 0, podium47); const st = screen(0.9, 0.5, 180, 100, (g) => { g.fillStyle = "#1E3A8A"; g.fillRect(0, 0, 180, 100); big(g, "MAYOR", 90, 54, 40, "#FFD23F"); }, false); st.position.set(0, 0.75, 0.46); podium47.add(st);
    box(2.6, 0.06, 0.06, std({ color: 0xD9A520, metalness: 0.6 }), 0, 2.4, -0.6, podium47, false); }
  const dogHat47 = new THREE.Group(); scene.add(dogHat47); dogHat47.visible = false; box(0.34, 0.04, 0.34, std({ color: 0x111111 }), 0, 0, 0, dogHat47, false); box(0.22, 0.3, 0.22, std({ color: 0x111111 }), 0, 0.16, 0, dogHat47, false); box(0.23, 0.05, 0.23, std({ color: 0xC81E3A }), 0, 0.06, 0, dogHat47, false);
  function setMode47(m, s, t) {
    hL48.intensity = 0; hG48.visible = m === "hosp47";
    if (m === "hospN") { shopIn.visible = false; hospOut.visible = true; scene.background = new THREE.Color(0x05070E); scene.fog.color.set(0x05070E); scene.fog.near = 20; scene.fog.far = 70; hemi.intensity = 0.32; hemi.color.set(0x7F94D0); hemi.groundColor.set(0x1A1420); sun.intensity = 0; renderer.toneMappingExposure = 1.2; RAIN.visible = true; hN48.intensity = 40; }
    else hN48.intensity = 0;
    if (s.rain47 && !["kh", "khDark", "clo"].includes(m)) RAIN.visible = true;
    const on = ["kh", "khDark", "porch", "clo"].includes(m); kh47.visible = on; KHL.por.visible = on;
    if (m === "hosp47") { shopIn.visible = false; hospIn.visible = true; LIGHTS_C.forEach(([lm, pl]) => (pl.intensity = 8)); scene.background = new THREE.Color(0x070A14); hL48.intensity = 16; hemi.intensity = 0.9; hemi.color.set(0xEAF4FF); sun.intensity = 0; renderer.toneMappingExposure = 1.1; }
    if (!on) { KHL.lamp.intensity = 0; return; }
    shopIn.visible = false; scene.background = new THREE.Color(0x05070E); scene.fog.color.set(0x05070E); scene.fog.near = 14; scene.fog.far = 46;
    const dark = m === "khDark" || m === "clo"; const fl = s.flicker47 && Math.sin(t * 37) * Math.sin(t * 13) > 0.1 ? 0.1 : 1;
    hemi.intensity = dark ? 0.16 : m === "porch" ? 0.3 : 0.42; hemi.color.set(dark ? 0x4A62B0 : 0x9FAEE0); hemi.groundColor.set(0x1A1420); sun.intensity = 0;
    KHL.lamp.intensity = dark ? 0 : 22 * fl; KHL.shade.material.emissiveIntensity = dark ? 0 : 0.6 * fl; KHL.ceil.intensity = 0; KHL.tvL.intensity = dark ? 0 : 7 * (0.8 + 0.2 * Math.sin(t * 7));
    KHL.tvS.material.color.set(dark ? 0x05060A : [0x2B4C7A, 0x3A6A9A, 0x24405E][Math.floor(t * 1.3) % 3]); KHL.moon.intensity = dark ? 9 : 4;
    KHL.porchL.intensity = m === "porch" ? 12 * (s.pflick ? (Math.sin(t * 41) > 0.3 ? 0.2 : 1) : 1) : 6; KHL.plamp.material.color.set(KHL.porchL.intensity > 10 ? 0xFFE0A0 : 0x8A7040); KHL.sl.forEach((l) => (l.intensity = 18));
    renderer.toneMappingExposure = dark ? 1.25 : 1.2; RAIN.visible = m === "porch" || (!!s.rain47 && m === "porch");
  }
  // Gabeldach + beleuchtete Fenster für die Außenansicht
  { const P0 = KHL.por; for (const sx of [-1, 1]) { const r = box(12.6, 0.3, 6.2, std({ color: 0x3A2A2E }), 0, 5.6, -0.2 + sx * 2.6, P0, false); r.rotation.x = sx * 0.55; }
    for (const x of [0.2, 3.4]) { box(1.3, 1.5, 0.05, basic({ color: 0xFFC870, toneMapped: false }), x, 2.2, -5.45, P0, false); box(1.45, 0.1, 0.1, std({ color: 0xF2EBDD }), x, 2.2, -5.47, P0, false); box(0.1, 1.6, 0.1, std({ color: 0xF2EBDD }), x, 2.2, -5.47, P0, false); } }
  Object.assign(A, { momF: makeChar({ shirt: 0x9B5DE5, pants: 0x3D405B, design: null, hair: "long", hairCol: 0xE8C66A, skin: 0xFFDBAC }),
    kevinF: makeChar({ shirt: 0xE63946, pants: 0x2E3A59, design: "star", hair: "messy", hairCol: 0xE8C66A, skin: 0xFFDBAC }),
    momR: makeChar({ shirt: 0x2A9D8F, pants: 0x2A9D8F, design: "zip", hair: "bun", hairCol: 0xE8C66A, skin: 0xFFDBAC }) });
  const BUZZ47 = [29.3, 46.45, 99.9], KNOCK47 = [], FLASH47 = [1.0, 22.9, 37.0, 54.5, 89.3], NOTES47 = [[3.75, 7.6, 4], [29.45, 35.6, 5], [46.65, 51.6, 6], [100.1, 999, 7]], CHOICE47 = 103.3;
  // Video 48: Krankenhaus-Glastür (z = +5) mit Fake-Kevin draußen, Nachtlicht am Eingang außen
  const hG48 = new THREE.Group(); scene.add(hG48); hG48.visible = false; const H48 = 5100, hStreaks48 = [];
  { const fr = std({ color: 0xBFC5CC, metalness: 0.5, roughness: 0.4 });
    box(0.16, 3.6, 0.16, fr, H48 - 1.95, 1.8, 5.0, hG48); box(0.16, 3.6, 0.16, fr, H48 + 1.95, 1.8, 5.0, hG48); box(0.12, 3.0, 0.12, fr, H48, 1.5, 5.0, hG48); box(4.0, 0.16, 0.16, fr, H48, 3.0, 5.0, hG48); box(4.0, 0.6, 0.12, fr, H48, 3.3, 5.0, hG48);
    for (const sx of [-1, 1]) { const gl = box(1.85, 2.9, 0.03, basic({ color: 0x9FC8E0, transparent: true, opacity: 0.16, depthWrite: false }), H48 + sx * 0.98, 1.5, 5.0, hG48, false); box(0.05, 0.4, 0.06, fr, H48 + sx * 0.2, 1.4, 4.92, hG48, false); }
    const sg = screen(1.6, 0.36, 320, 72, (g, k, w, h) => { g.fillStyle = "#1A3A2A"; g.fillRect(0, 0, w, h); big(g, "EXIT", w / 2, h / 2 + 2, h * 0.7, "#5CFF9A"); }, false); sg.position.set(H48, 3.3, 4.92); sg.rotation.y = Math.PI; hG48.add(sg);
    const gr = add(new THREE.Mesh(new THREE.PlaneGeometry(30, 30), std({ color: 0x1C2028, roughness: 0.4, metalness: 0.2 })), hG48, false, true); gr.rotation.x = -Math.PI / 2; gr.position.set(H48, -0.02, 20);
    box(0.14, 4.4, 0.14, std({ color: 0x333333 }), H48 + 2.6, 2.2, 9.0, hG48, false); box(0.5, 0.18, 0.5, basic({ color: 0xCFE0FF, toneMapped: false }), H48 + 2.6, 4.4, 9.0, hG48, false);
    for (let i = 0; i < 40; i++) { const st = box(0.02, 0.5, 0.02, basic({ color: 0xA8C4F0, transparent: true, opacity: 0.55 }), H48 - 3 + (i * 0.173 % 1) * 6, 2, 5.6 + (i * 0.311 % 1) * 5, hG48, false); st.userData = { o: (i * 0.37) % 1, sp: 1.2 + (i % 3) * 0.4 }; hStreaks48.push(st); } }
  const hL48 = new THREE.PointLight(0xA8C0FF, 0, 9, 1.3); hL48.position.set(5101.6, 3.6, 8.0); scene.add(hL48);
  const hN48 = new THREE.PointLight(0xFFD8A0, 0, 16, 1.4); hN48.position.set(4802, 4.0, -12.0); scene.add(hN48);
  let whip47 = 0, GRADE47 = "";
  function tgt47(c, shot, castPos, pp) { const l3 = (a, b, q) => a.map((v, k) => v + (b[k] - v) * q);
    let E = c.e2 ? l3(c.e, c.e2, pp) : c.e.slice(), Aim;
    if (c.atc) { const pos = castPos && castPos[c.atc], ent = (shot.cast || []).find((e) => e[0] === c.atc); let x = 0, z = 0, y0 = 0; const ps = ent ? ent[4] : "idle";
      if (pos) { x = pos[0]; z = pos[1]; y0 = pos[4] + 0.5 * /sit|crouch/.test(ps); } else if (ent) { const o = ent[6] || {}; x = ent[1]; z = ent[2]; y0 = o.y || 0; if (o.to) { x = o.to[0]; z = o.to[1]; } }
      Aim = [x, y0 + (/sit|crouch/.test(ps) ? 1.81 : 2.31) + (c.ady || 0), z];
      if (pos && A[c.atc]) { const ch = A[c.atc]; ch.root.updateMatrixWorld(true); const hv = ch.head.getWorldPosition(new THREE.Vector3()); Aim = [hv.x, hv.y + 0.3 + (c.ady || 0), hv.z]; } }
    else if (c.atHand) { const ch = A[c.atHand]; ch.root.updateMatrixWorld(true); const hv = ch.armR.localToWorld(new THREE.Vector3(0, -0.95, 0.2)); Aim = [hv.x, hv.y + 0.18, hv.z]; }
    else Aim = c.at2 ? l3(c.at, c.at2, pp) : c.at.slice();
    const d = Aim.map((v, k) => v - E[k]), L = Math.hypot(...d), pu = (c.push === undefined ? 0.15 : c.push) * pp; if (L > 0.6) E = E.map((v, k) => v + d[k] / L * Math.min(pu, L - 0.5));
    return [E, Aim]; }
  function pov47(c, s, i, u, dur, p, t, castPos) { let [E, Aim] = tgt47(c, s, castPos, p);
    let cu = u, pc = null, ps = null;
    if (s.cams) { const n = s.cams.length, f = clamp(u / dur, 0, 0.9999) * n, kk = Math.floor(f); cu = (f - kk) * dur / n; if (kk > 0) { pc = s.cams[kk - 1]; ps = s; } }
    if (!pc && i > 0) { ps = S[i - 1]; pc = ps.cams ? ps.cams[ps.cams.length - 1] : ps.cam; }
    whip47 = 0;
    if (pc && pc.pov && cu < 0.22) { const [E0, A0] = tgt47(pc.pov, ps, null, 1); if (Math.hypot(E0[0] - E[0], E0[1] - E[1], E0[2] - E[2]) < 4) { const w = smooth(cu / 0.22);
        const d0 = A0.map((v, k) => v - E0[k]), d1 = Aim.map((v, k) => v - E[k]), n0 = Math.hypot(...d0), n1 = Math.hypot(...d1);
        const dir = d0.map((v, k) => v / n0 * (1 - w) + d1[k] / n1 * w); E = E0.map((v, k) => v + (E[k] - v) * w); Aim = E.map((v, k) => v + dir[k] * 3); whip47 = 1 - w; } }
    const bob = c.walk ? Math.abs(Math.sin(u * 7.5)) * 0.05 : Math.sin(t * 1.7) * 0.006; E[1] += bob; Aim[1] += bob * 0.6; Aim[0] += Math.sin(t * 0.9) * 0.01;
    return [E, Aim]; }
  // ---------- Licht
  const hemi = new THREE.HemisphereLight(0xD8E8FF, 0x6B5A40, 0.9); scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xFFF1D8, 2.6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, near: 1, far: 80 }); sun.shadow.bias = -0.0005; scene.add(sun); scene.add(sun.target);
  const skyDay = new THREE.Color(0x7EC4F5), skyNight = new THREE.Color(0x0B1030);
  scene.fog = new THREE.Fog(0xBFE0F8, 40, 120);

  const sunDisc = new THREE.Mesh(new THREE.SphereGeometry(10, 24, 16), basic({ color: 0xFFF2B0, fog: false, toneMapped: false })); sunDisc.position.set(VX + 30, 150, -330); village.add(sunDisc);
  const sunGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xFFE9A0, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false, toneMapped: false })); sunGlow.scale.set(90, 90, 1); sunGlow.position.copy(sunDisc.position); village.add(sunGlow);
  // ---------- Einstellungen
  // Video 48 (Part 2): cam.pov {e,e2,at|atc,fov,push,walk}, fp {k,up}, kph, kick48, rain47, glowK
  const C = (x) => CX + x, K = (x) => KH + x, HQ = (x) => 5100 + x, HP = (x) => 4800 + x;
  const DOOR = [K(-3), 1.8, -5.0], CLO = [K(6.75), 1.45, 1.7];
  const KVc = (ex, p, ry, o) => ["kevin", K(6.72), 3.15, ry === undefined ? 178 : ry, p === "phone" ? "sitHold" : "sit", ex || "scared", Object.assign({ y: -0.45 }, o)];
  const MOMp = (ex, p, o) => ["momF", K(-3), -6.7, 0, p || "idle", ex || "grin", Object.assign({ tilt: 0.12 }, o)];
  const MOMc = (ex, o) => ["momF", K(5.4), 2.2, 90, "reach", ex || "grin", o];
  const EL = [K(4.3), 2.3, 1.6], EH = [HQ(0), 2.3, 0.6];
  const KVh = (ex, p, o) => ["kevin", HQ(0), -3.4, 0, p || "idle", ex || "neutral", o];
  const MRh = (ex, p, o) => ["momR", HQ(-1.1), -2.4, 20, p || "idle", ex || "serious", o];
  const ME_h = (ex, a) => ["me", HQ(0), 0.6, 180, "idle", ex || "wet", { show: [a, 99] }];
  const KF = (ex, p) => ["kevinF", HQ(0.3), 7.2, 180, p || "wave", ex || "smirk"];
  const RUNc = (z0, z1, from, dur, ex, show) => ["me", C(-9.5), z0, 180, "run", ex || "scared", { to: [C(-9.5), z1], from, dur, show: show || [0, 99] }];
  const S = [
    /* L0 */ { m: "porch", cams: [{ p: [K(-6.5), 2.2, -19], p2: [K(-5.5), 2.3, -15.5], t: [K(-2.5), 2.6, -5.5], fov: 50 }, { m2: "clo", pov: { e: CLO, at: [K(6.15), 1.45, 2.3], fov: 62, push: 0.1 } }], cast: [KVc("wide"), MOMc("grin")], rattle47: 0, part: 1, fp: 0 },
    /* L1 */ { m: "clo", cast: [KVc("wide"), MOMc("grin")], rattle47: 0, cam: { pov: { e: CLO, at: [K(6.9), 0.8, 1.9], fov: 81 } }, fp: { k: "lock4", up: [0, 1, 0, 0.4] } },
    /* T7.1 */ { m: "clo", cast: [KVc("smirk"), MOMc("grin")], rattle47: 0, cam: { pov: { e: CLO, atc: "kevin", fov: 74, push: 0.15 } }, fp: { k: "lock4", up: 0 } },
    /* L2 */ { m: "clo", kick48: 0.55, shake: 1, cast: [KVc("shock"), ["momF", K(5.4), 2.2, 90, "reach", "shock", { to: [K(4.6), 0.3], from: 8.85, dur: 0.35 }], ["me", K(6.2), 2.4, 270, "run", "angry", { to: [K(4.7), 2.0], from: 9.4, dur: 0.55, show: [1.15, 99] }]],
      cams: [{ pov: { e: CLO, at: [K(6.1), 1.6, 2.4], fov: 74, push: 0.2 } }, { m2: "khDark", p: [K(3.0), 2.7, 4.5], p2: [K(3.2), 2.65, 4.4], t: [K(5.6), 1.4, 2.2], fov: 58 }], fp: 0 },
    /* L3 */ { m: "khDark", kick48: -1, cast: [KVc("scared")], cam: { pov: { e: EL, atc: "kevin", fov: 84, push: 0.15 } }, fp: { k: "lock4", up: 0 } },
    /* L4 */ { m: "khDark", kick48: -1, cast: [KVc("scared"), ["momF", K(2.6), -0.4, 40, "idle", "grin", { tilt: 0.22 }]], cam: { pov: { e: EL, atc: "momF", fov: 82, push: 0.2 } }, fp: { k: "lock4", up: 0 } },
    /* L5 */ { m: "khDark", kick48: -1, cast: [KVc("smirk"), ["momF", K(2.6), -0.4, 40, "reach", "evil", { tilt: 0.35 }]], cams: [{ pov: { e: EL, atc: "momF", fov: 62, push: 0.35 } }, { pov: { e: EL, atc: "kevin", fov: 64, push: 0.2 } }], glowK: 1, fp: { k: "lock4", up: 0 } },
    /* L6 */ { m: "khDark", door47: [-1.3, -1.3], cast: [], cam: { pov: { e: [K(3.6), 2.3, 0.6], e2: [K(-1.0), 2.3, -2.6], at: DOOR, fov: 86, walk: 1 } }, fp: { k: "lock4", up: 0 } },
    /* L7 */ { m: "porch", door47: [-1.3, -1.3], cast: [["me", K(-3), -5.2, 180, "run", "scared", { to: [K(-3), -11.5], from: 19.55, dur: 1.6 }], ["kevin", K(-3), -4.7, 180, "reach", "scared"]],
      cams: [{ p: [K(-3.4), 2.0, -13.6], p2: [K(-3.4), 2.0, -12.9], t: [K(-3), 1.8, -6], fov: 52 }, { p: [K(-3.3), 2.5, -8.8], p2: [K(-3.25), 2.45, -8.4], t: [K(-3), 2.3, -4.7], fov: 38 }], fp: 0 },
    /* L8 */ { m: "porch", cam: { pov: { e: [K(-3), 2.3, -9], e2: [K(-3), 2.3, -18], at: [K(-3), 1.8, -40], fov: 84, walk: 1 } }, fp: { k: "lock4", up: 0 } },
    /* T24.6 */ { m: "porch", door47: [-1.3, -1.3], cast: [["me", K(-3), -14, 180, "run", "scared", { y: -0.6, to: [K(-3), -21.5], from: 24.6, dur: 2.3 }], ["momF", K(-3), -4.8, 180, "idle", "grin", { tilt: 0.2 }], ["kevin", K(-2.0), -6.6, 180, "idle", "smirk"]],
      cam: { p: [K(-4.3), 2.2, -27.5], p2: [K(-4.2), 2.2, -27.0], t: [K(-3), 2.0, -8], fov: 44 }, fp: 0 },
    /* L9 */ { m: "cityN", rain47: 1, cast: [RUNc(8, 1, 28.0, 1.4, "scared", [1.14, 99])], cams: [{ pov: { e: [C(-9.5), 2.3, 14], e2: [C(-9.5), 2.3, 8], at: [C(-9.5), 2.0, -25], fov: 84, walk: 1 } }, { p: [C(-9.1), 1.1, -2.6], p2: [C(-9.1), 1.1, -2.2], t: [C(-9.5), 1.0, 6], fov: 50 }], fp: { k: "lock4", up: 0 } },
    /* T29.2 */ { m: "cityN", rain47: 1, cam: { pov: { e: [C(-9.5), 2.3, 4], e2: [C(-9.5), 2.3, -1], at: [C(-9.5), 2.0, -30], fov: 84, walk: 1 } }, fp: { k: "lock5", up: [0, 1, 0.15, 0.35] } },
    /* L10 */ { m: "cityN", rain47: 1, cast: [RUNc(1, -5.5, 32.06, 4.74, "scared", [0, 2.37]), ["momF", C(-9.6), 7, 180, "idle", "grin", { tilt: 0.3, light: 0.8 }]],
      cams: [{ p: [C(-9.5), 2.5, -4], p2: [C(-9.5), 2.5, -7], t: [C(-9.5), 2.0, 0.5], t2: [C(-9.5), 2.0, -2.5], fov: 44 }, { p: [C(-9.2), 2.4, -7.5], p2: [C(-9.2), 2.4, -7.0], t: [C(-9.6), 2.2, 7], fov: 32 }], fp: 0 },
    /* L11 */ { m: "cityN", rain47: 1, shake: 1, cam: { pov: { e: [C(-9.5), 2.3, -6], e2: [C(-9.5), 2.3, -11], at: [C(-9.5), 2.0, -40], fov: 86, walk: 1 } }, fp: { k: "lock5", up: 0 } },
    /* L12 */ { m: "cityN", rain47: 1, cast: [RUNc(-10, -12.3, 39.92, 2.34, "scared")], cam: { p: [C(-9.5), 2.4, -14.2], p2: [C(-9.5), 2.4, -16.2], t: [C(-9.5), 2.1, -10.4], t2: [C(-9.5), 2.1, -12.6], fov: 36 }, fp: 0 },
    /* L13 */ { m: "cityN", rain47: 1, cast: [RUNc(-15.5, -19, 43.6, 1.4, "scared", [1.37, 99]), ["momF", C(-9.8), 1, 180, "idle", "grin", { tilt: 0.25, light: 0.5 }], ["kevin", C(-8.8), 2, 180, "idle", "smirk", { light: 0.5 }]],
      cams: [{ pov: { e: [C(-9.5), 2.3, -13], e2: [C(-9.5), 2.3, -16], at: [C(-9.5), 2.0, -45], fov: 86, walk: 1 } }, { p: [C(-4.5), 8.5, -27], p2: [C(-4.8), 8.2, -26.5], t: [C(-9.5), 0.5, -9], fov: 52 }], fp: { k: "lock5", up: 0 } },
    /* L14 */ { m: "cityN", rain47: 1, cam: { pov: { e: [C(-9.5), 2.3, -18], e2: [C(-9.5), 2.3, -20], at: [C(-9.5), 2.0, -45], fov: 84, walk: 1 } }, fp: { k: "lock5", up: 0 } },
    /* T46.6 */ { m: "cityN", rain47: 1, cam: { pov: { e: [C(-9.5), 2.3, -20], at: [C(-9.5), 1.6, -45], fov: 84 } }, fp: { k: "lock6", up: [0, 1, 0, 0.3] } },
    /* L15 */ { m: "cityN", rain47: 1, cams: [{ pov: { e: [C(-9.5), 2.3, -20], at: [C(-9.5), 1.6, -45], fov: 84 }, fpUp: 1 }, { m2: "hospN", p: [HP(2.5), 4.6, 7], p2: [HP(2.4), 4.2, 4], t: [HP(1), 5, -15], fov: 54 }], fp: { k: "lock6", up: 0 } },
    /* L16 */ { m: "hospN", cast: [["me", HP(2), -2.6, 180, "run", "scared", { to: [HP(2), -11.6], from: 52.28, dur: 4.4 }]],
      cams: [{ p: [HP(2.7), 2.6, 1.0], p2: [HP(2.5), 2.5, -2.5], t: [HP(2), 1.6, -14], fov: 48 }, { p: [HP(2.6), 2.2, -13.3], p2: [HP(2.55), 2.2, -13.1], t: [HP(2), 2.0, -8], fov: 44 }], fp: 0 },
    /* L17 */ { m: "hosp47", cast: [["momR", HQ(0), -7, 0, "walk", "shock", { to: [HQ(0), -2.6], from: 56.9, dur: 2.2 }]], cam: { pov: { e: EH, atc: "momR", fov: 80 } }, fp: 0 },
    /* L18 */ { m: "hosp47", cast: [["momR", HQ(0), -2.6, 0, "idle", "shock"], MOMp("evil", "idle", { tilt: 0.4 })], cams: [{ pov: { e: EH, atc: "momR", fov: 72, push: 0.25 } }, { m2: "porch", p: [K(-1.4), 1.5, -5.65], p2: [K(-1.5), 1.55, -5.7], t: [K(-3), 2.5, -6.7], fov: 66, grade: "saturate(0.6) contrast(1.3)" }], fp: 0 },
    /* L19 */ { m: "hosp47", cast: [["momR", HQ(0), -2.6, 0, "idle", "serious"]], cam: { pov: { e: EH, atc: "momR", fov: 76 } }, fp: 0 },
    /* L20 */ { m: "hosp47", shake: 1, cast: [["momR", HQ(0), -2.6, 0, "idle", "shock"]], cam: { pov: { e: EH, atc: "momR", fov: 68, push: 0.35 } }, fp: 0 },
    /* L21 */ { m: "hosp47", cast: [["momR", HQ(0), -2.6, 0, "idle", "sad", { to: [HQ(-1.1), -2.4], from: 70.4, dur: 0.7 }], ["kevin", HQ(0), -10, 0, "walk", "neutral", { to: [HQ(0), -3.4], from: 69.6, dur: 3.3 }]],
      cams: [{ pov: { e: EH, atc: "momR", fov: 76 } }, { pov: { e: EH, atc: "kevin", fov: 70 } }], fp: 0 },
    /* L22 */ { m: "hosp47", cast: [KVh("neutral"), MRh("serious"), ME_h("wet", 1.27)], cams: [{ pov: { e: EH, atc: "kevin", fov: 78 } }, { p: [HQ(1.7), 2.4, -2.2], p2: [HQ(1.6), 2.4, -2.0], t: [HQ(0), 2.1, 0.6], fov: 52 }], fp: 0 },
    /* L23 */ { m: "hosp47", cast: [KVh("neutral"), MRh("serious")], cam: { pov: { e: EH, atc: "kevin", fov: 70, push: 0.2 } }, fp: 0 },
    /* L24 */ { m: "hosp47", cast: [KVh("sad"), MRh("serious"), ME_h("shock", 1.26)], cams: [{ pov: { e: EH, atc: "kevin", fov: 72 } }, { p: [HQ(0.7), 3.0, -4.8], p2: [HQ(0.65), 2.95, -4.5], t: [HQ(0), 2.1, 0.6], fov: 40 }], fp: 0 },
    /* L25 */ { m: "hosp47", cast: [KVh("sad"), MRh("serious")], cam: { pov: { e: EH, atc: "momR", fov: 74 } }, fp: 0 },
    /* L26 */ { m: "hosp47", cast: [KVh("neutral"), MRh("serious")], cam: { pov: { e: EH, atc: "kevin", fov: 50, push: 0.45 } }, fp: 0 },
    /* T84.6 */ { m: "clo", kick48: -1, cast: [["kevinF", K(6.72), 3.15, 178, "sit", "grin", { y: -0.45 }]], glowK: "kevinF", cam: { pov: { e: CLO, atc: "kevinF", fov: 62, push: 0.3 } }, grade: "saturate(0.5) contrast(1.35) hue-rotate(-12deg)", fp: 0 },
    /* T86.0 */ { m: "hosp47", cast: [KVh("neutral"), MRh("serious")], cam: { pov: { e: EH, atc: "kevin", fov: 56 } }, fp: 0 },
    /* L27 */ { m: "hosp47", cast: [KF("smirk")], cams: [{ pov: { e: EH, at: [HQ(0.3), 2.0, 8], fov: 72 } }, { pov: { e: EH, atc: "kevinF", fov: 38, push: 0.6 } }], fp: 0 },
    /* L28 */ { m: "hosp47", cast: [KF("grin"), ["kevin", HQ(-0.5), -1.6, 0, "idle", "scared"], ["me", HQ(0.3), 0.6, 0, "idle", "shock"], ["momR", HQ(-1.3), -2.2, 10, "idle", "scared"]],
      cam: { p: [HQ(-1.6), 3.3, -6.6], p2: [HQ(-1.5), 3.2, -6.0], t: [HQ(0.3), 1.9, 7], fov: 30 }, fp: 0 },
    /* L29 */ { m: "hosp47", cast: [KF("grin"), ["me", HQ(0.3), 0.6, 0, "idle", "shock"], ["kevin", HQ(-0.6), -0.9, 0, "idle", "scared"], ["momR", HQ(-1.3), -1.4, 0, "reach", "scared"]],
      cams: [{ pov: { e: EH, atc: "kevinF", fov: 32 } }, { p: [HQ(0.6), 2.4, 3.9], p2: [HQ(0.55), 2.4, 3.6], t: [HQ(-0.4), 1.9, -0.8], fov: 54 }], fp: 0 },
    /* L30 */ { m: "hosp47", cast: [KF("smirk", "idle")], cam: { pov: { e: EH, atc: "kevinF", fov: 46 } }, fp: { k: "lock6", up: 0 } },
    /* T99.85 */ { m: "hosp47", cast: [KF("smirk", "idle")], cam: { pov: { e: EH, at: [HQ(0.25), 1.3, 6.5], fov: 72 } }, fp: { k: "lock7", up: [0, 1, 0.15, 0.3] } },
    /* T101.4 */ { m: "hosp47", cast: [KF("grin", "phone")], kph: ["kmsg", "kevinF", "show", 0.6], cam: { pov: { e: EH, atc: "kevinF", ady: -0.3, fov: 34, push: 0.3 } }, fp: 0 },
    /* T103.3 */ { m: "hosp47", cast: [KF("grin", "phone")], kph: ["kmsg", "kevinF", "show", 0.6], cam: { pov: { e: EH, atc: "kevinF", ady: -0.3, fov: 30 } }, fp: 0, choice: 1 },
  ];
  function LS0(i) { return LS[i]; }

  function placeCrowd(cr, u, s, t, camP) {
    CROWD.forEach((c) => { c.root.visible = false; c.lamp.visible = false; c.hat.visible = false; c.blind.visible = false; c.castArm.visible = false; }); ROB.forEach((c) => { c.root.visible = false; });
    PL.forEach((c) => { c.root.visible = false; }); ZZ.forEach((z) => (z.visible = false)); sBall.visible = false; gcLayout(null, u, t, camP); camFlash.forEach((f) => (f.visible = false));
    if (!cr) return;
    const near = (x, y, z) => camP && Math.hypot(x - camP[0], y - camP[1], z - camP[2]) < 2.4;
    const put = (c, x, z, ry, p, e, uu) => { if (near(x, 1.4, z)) return false; c.root.visible = true; c.root.scale.setScalar(1); c.root.position.set(x, 0, z); c.root.rotation.set(0, ry * D2R, 0); c.head.position.set(0, 2.0, 0); c.head.visible = true;
      c.spring.visible = false; c.robot(false, false); c.setEx(e); pose(c, p, uu); c.light(0); return true; };
    const rnd = (i) => { const q = mulberry(1100 + i); return [q(), q(), q()]; };
    if (cr === "lookAway") CROWD.forEach((c, i) => { if (i >= 10) return; const [a, b] = rnd(i); const dir = b > 0.5 ? 1 : -1; if (put(c, (a - 0.5) * 8, 6 - ((b * 22 + u * 1.0 * dir + 50) % 22), dir > 0 ? 180 : 0, "walk", "neutral", u + a * 3)) c.head.rotation.x = 0.45; });
    if (cr === "parade" || cr === "gasp") CROWD.forEach((c, i) => { if (i >= 14) return; const [x, z, ry] = crowdLaughPos(i); if (put(c, x, z, 180 + ((ry % 50) - 25), cr === "gasp" ? "hands" : ["cheer", "up", "wave"][i % 3], cr === "gasp" ? "shock" : "grin", u + i * 0.6)) c.hat.visible = cr === "parade"; });
    if (cr === "hang") { const POSTS = [[-4.6, 14], [4.6, -11], [-4.6, -6], [4.6, -16], [-4.6, 24], [4.4, 11], [-4.4, -10], [4.4, -9], [-4.4, 17.5], [4.4, 21]]; CROWD.forEach((c, i) => { if (i >= 14) return; const [lx, lz] = POSTS[i % POSTS.length]; const dir = lx > 0 ? -1 : 1; const lvl = Math.floor(i / POSTS.length);
      if (put(c, lx + dir * 2.9, lz + lvl * 0.5, 90 * dir, "hands", i % 2 ? "scared" : "shock", u + i)) { c.root.position.y = 2.4 + lvl * 0.9 + Math.sin(u * 3 + i) * 0.08; c.root.rotation.set(0, 0, dir * Math.PI / 2 + Math.sin(u * 2 + i) * 0.05); c.legL.rotation.x = Math.sin(u * 6 + i) * 0.5; c.legR.rotation.x = -Math.sin(u * 6 + i) * 0.5; } }); }
    if (cr === "isle") CROWD.forEach((c, i) => { if (i >= 20) return; const a = i / 20 * 6.28 + 0.3, r = 6.5 + (i % 3) * 1.4; if (put(c, ISX + Math.cos(a) * r, Math.sin(a) * r * 0.8 + 1, -a * 57.3 - 90, ["cheer", "dance", "up", "dance", "wave"][i % 5], ["grin", "smile", "grin", "laugh", "grin"][i % 5], u + i * 0.5)) c.hat.visible = true; });
    if (cr === "fallHome") CROWD.forEach((c, i) => { if (i >= 12) return; const q = mulberry(970 + i); const x = (q() - 0.5) * 8, z = 10 - q() * 20; if (put(c, x, z, q() * 360, "up", "grin", u + i)) { c.root.position.y = Math.max(0, 8 + q() * 6 - u * 7); c.hat.visible = true; } });
    if (cr && cr.startsWith("bleach")) CROWD.forEach((c, i) => { if (i >= 22) return; const k = i % 4, j = Math.floor(i / 4); const x = CTX + 9.9 + k * 0.7, z = -6 + j * 2.3 + (k % 2) * 0.9;
      const p0 = cr === "bleachLaugh" ? "laughBig" : cr === "bleachSilent" ? "idle" : "cheer", e0 = cr === "bleachLaugh" ? "laugh" : cr === "bleachSilent" ? "shock" : "grin";
      if (put(c, x, z, -90, p0, e0, u + i * 0.6)) { c.root.position.y = 0.5 + k * 0.5 - 0.02; c.hat.visible = true; } });
    if (cr === "laugh" || cr === "holdin" || cr === "lookUpN") CROWD.forEach((c, i) => { if (i >= 14) return; const [x, z, ry] = crowdLaughPos(i); const p0 = cr === "laugh" ? "laughBig" : cr === "holdin" ? "cover" : "lookUp"; const e0 = cr === "laugh" ? "laugh" : cr === "holdin" ? "holdin" : "shock";
      put(c, x, z, cr === "lookUpN" ? 180 + (ry % 40) : ry, p0, e0, u + i * 0.7); });
    if (cr === "party") CROWD.forEach((c, i) => { if (i >= 20) return; const [a, b] = rnd(i + 40); const x = -3.6 + (i % 5) * 1.8 + (b - 0.5) * 0.8, z = -8.5 + Math.floor(i / 5) * 2.4 + (a - 0.5) * 0.8;
      if (put(c, x, z, (a - 0.5) * 140, ["cheer", "dance", "up", "dance", "wave"][i % 5], ["grin", "smile", "grin", "wide", "grin"][i % 5], u + a * 3)) c.hat.visible = true; });
  }

  const camera = new THREE.PerspectiveCamera(50, W / H, 0.02, 3000);
  const camFill = new THREE.PointLight(0xDDE6FF, 0, 14, 1.3); scene.add(camFill);
  const lab = document.getElementById("lab"), labSpan = lab.querySelector("span");
  const LABCOL = { r: "#FF4D5E", y: "#FFD23F", g: "#5CF08C" };
  const v3 = new THREE.Vector3(), look = new THREE.Vector3(), tmpV = new THREE.Vector3(), sparkC = new THREE.Vector3();
  const nightC = new THREE.Color(0x101730), dayC = new THREE.Color(0x8CCBF7);

  function setMode27(m, s, t) {
    skyStreet.visible = false; party.visible = m === "party"; lake.visible = m === "lake"; towerIn.visible = m === "tower"; lakeL.intensity = 0;
    if (m === "party") { renderer.toneMappingExposure = 1.35; }
    if (m === "lake") { shopIn.visible = false; scene.background = new THREE.Color(0x2380B0); scene.fog.color.set(0x2380B0); scene.fog.near = 2; scene.fog.far = 24;
      hemi.intensity = 1.1; hemi.color.set(0xBFEFFF); hemi.groundColor.set(0x2A5A6A); sun.intensity = 0.9; sun.color.set(0xCFF4FF); lakeL.intensity = 1.0; shopL.intensity = 0; renderer.toneMappingExposure = 1.1; }
    if (m === "roof27") { shopIn.visible = false; roofG.visible = true; skyRoof.visible = true; skyMat.emissiveIntensity = 1.0; stars.visible = true; scene.background = new THREE.Color(0x0B1022); scene.fog.color.set(0x0B1022); scene.fog.near = 60; scene.fog.far = 320;
      hemi.intensity = 0.55; hemi.color.set(0x7F90D8); hemi.groundColor.set(0x2A2A3A); sun.intensity = 0.7; sun.color.set(0xAFC6FF); roofL.intensity = 22; shopL.intensity = 0; renderer.toneMappingExposure = 1.3; }
    if (m === "tower") { shopIn.visible = false; scene.background = new THREE.Color(0x05060A); scene.fog.color.set(0x05060A); scene.fog.near = 30; scene.fog.far = 200; hemi.intensity = 0.18; hemi.color.set(0x8FA8FF); hemi.groundColor.set(0x1A1410); sun.intensity = 0; shopL.intensity = 0; }
  }
  function setMode29(m, s, t) { court.visible = m === "court";
    if (m === "court") { shopIn.visible = false; scene.background = new THREE.Color(0x0B1022); scene.fog.color.set(0x0B1022); scene.fog.near = 40; scene.fog.far = 160; hemi.intensity = 0.55; hemi.color.set(0x8FA0E0); hemi.groundColor.set(0x2A2A3A);
      sun.intensity = 0.5; sun.color.set(0xAFC6FF); shopL.intensity = 0; stars.visible = true; renderer.toneMappingExposure = 1.25; } }
  function setMode30(m, s, t) { island.visible = m === "isl"; skyG.visible = m === "isl" || m === "sky30";
    if (m === "isl" || m === "sky30") { shopIn.visible = false; scene.background = new THREE.Color(0x7EC8F8); scene.fog.color.set(0xCFE8FA); scene.fog.near = 30; scene.fog.far = 160; hemi.intensity = 1.15; hemi.color.set(0xE8F4FF); hemi.groundColor.set(0xB8C8E0);
      sun.intensity = 2.4; sun.color.set(0xFFF4DD); shopL.intensity = 0; renderer.toneMappingExposure = 1.1; } }
  function setMode31(m, s, t) { pond.visible = m === "pond";
    if (m === "pond") { shopIn.visible = false; scene.background = new THREE.Color(0x8CCBF7); scene.fog.color.set(0xCFE6F7); scene.fog.near = 40; scene.fog.far = 140; hemi.intensity = 1.0; hemi.color.set(0xD8E8FF); hemi.groundColor.set(0x6B5A40); sun.intensity = 2.5; sun.color.set(0xFFF1D8); shopL.intensity = 0; renderer.toneMappingExposure = 1.15; } }
  function setMode32(m, s, t) { if (m === "dusk") { scene.background = new THREE.Color(0xF29E6D); scene.fog.color.set(0xF2B38A); hemi.intensity = 0.7; hemi.color.set(0xFFC9A0); hemi.groundColor.set(0x5A3A40); sun.intensity = 1.6; sun.color.set(0xFF9A50); clouds.forEach((c) => (c.visible = true)); renderer.toneMappingExposure = 1.1; } }
  function setMode(m, s, t) {
    const m27 = m; if (m === "party") m = "night"; if (m === "dusk") m = "day"; if (m === "lake" || m === "roof27" || m === "tower" || m === "court" || m === "sky30" || m === "isl" || m === "pond" || m === "city" || m === "cityN" || m === "cityD" || m === "stad" || m === "auct" || m === "inter" || m === "lr" || m === "lrN" || m === "void" || m === "wx" || m === "kh" || m === "khDark" || m === "porch" || m === "clo" || m === "hosp47" || m === "hospN") m = "shop";
    const st = m === "night" || m === "day", rm = m === "room" || m === "roomNight";
    street.visible = st; room.visible = rm; hospRoom.visible = false; kitchen.visible = m === "kitchen" || m === "kitchenNight"; schoolHall.visible = false; shopIn.visible = m === "shop"; roofG.visible = false;
    hallway.visible = m === "hall"; bath.visible = m === "bath" || m === "bathDay";
    village.visible = false; hospOut.visible = false; hospIn.visible = false; subway.visible = false; dorm.visible = false; field.visible = false; towers.visible = false; glassB.visible = false; airport.visible = false;
    fact.visible = false; school.visible = false; stadium.visible = false; studio.visible = false; machine.visible = false; voidG.visible = false;
    const dark = m === "hall" ? !!s.night : m === "bath" ? true : false;
    const night = ["night", "roomNight", "kitchenNight", "shop"].includes(m) || dark;
    scene.background = night ? new THREE.Color(m === "hall" || m === "bath" || m === "shop" ? 0x050608 : 0x0B1022) : dayC;
    scene.fog.color.set(night ? 0x0B1022 : 0xCFE6F7); scene.fog.near = st ? 50 : 300; scene.fog.far = st ? 240 : 600;
    hemi.intensity = { night: 0.55, day: 1.0, room: 0.9, roomNight: 0.4, kitchen: 0.9, kitchenNight: 0.45, shop: 0.6, hall: dark ? 0.18 : 0.7, bath: 0.2, bathDay: 0.8 }[m];
    hemi.color.set(night ? 0x7F90D8 : 0xD8E8FF); hemi.groundColor.set(night ? 0x2A2A3A : 0x6B5A40);
    sun.intensity = { night: 0.8, day: 2.6, room: 2.0, roomNight: 0.25, kitchen: 1.6, kitchenNight: 0.2, shop: 0.05, hall: 0.05, bath: 0.05, bathDay: 0.4 }[m]; sun.color.set(night ? 0xAFC6FF : 0xFFF1D8);
    skyMat.emissiveIntensity = night ? 1.0 : 0.0; skyStreet.visible = st; skyRoof.visible = false; moonM.visible = false; moon2M.visible = false; setBeam(BEAM, false); setBeam(BEAM2, false);
    vMoon.visible = false; vMoonGlow.visible = false; stars.visible = false; sunDisc.visible = false; sunGlow.visible = false; vLamps.forEach((l) => (l.intensity = 0));
    lampLights.forEach((l) => (l.intensity = m === "night" ? 25 : 0)); LGLOW.forEach((g) => (g.visible = m === "night")); porch.intensity = 0;
    roomLamp.intensity = m === "room" ? 8 : 0; roomLamp.color.set(0xFFE2B0); kLamp.intensity = m === "kitchen" ? 9 : m === "kitchenNight" ? 4 : 0; kSky.material.color.set(m === "kitchenNight" ? 0x101830 : 0xA9D7F5);
    moon.visible = m === "night"; clouds.forEach((c) => (c.visible = m === "day")); winSky.material.color.set(night ? 0x101A3A : 0x8CC8FF); moonL.intensity = m === "roomNight" ? 6 : 0; nightLamp.intensity = 0;
    voidLight.intensity = 0; voidFill.intensity = 0; clockL.intensity = m === "roomNight" ? 1.5 : 0; ivPole.visible = false; clockBox.visible = m === "roomNight";
    subL.intensity = 0; dormL.intensity = 0; pigL.intensity = 0; fieldL.intensity = 0; towL.forEach((l) => (l.intensity = 0)); brL.forEach((l) => (l.intensity = 0)); airL.intensity = 0;
    factBlue.intensity = 0; factMoon.intensity = 0; factGlow.intensity = 0; fsLight.intensity = 0; gLight.intensity = 0; tvLight.intensity = 0; shopL.intensity = m === "shop" ? 30 : 0; roofL.intensity = 0; roofFlash.intensity = 0; doorSpot.intensity = 0;
    HALLL.forEach((l) => (l.intensity = 0)); LIGHTS_C.forEach(([lm, pl]) => (pl.intensity = 0)); houseGlow.visible = false; houseL.intensity = 0;
    const fl = s.flicker && Math.sin(t * 31) * Math.sin(t * 17) > 0.15 ? 0.15 : 1;
    HWL.forEach((l, k) => (l.intensity = m === "hall" ? (k < 3 ? (dark ? (k === 2 ? 2.5 : 0.8) : 5) : 9) * fl : 0)); BTL.forEach((l, k) => (l.intensity = m === "bath" || m === "bathDay" ? (k === 0 ? (m === "bathDay" ? 7 : 3.5) : 8) * fl : 0));
    squidG.visible = false; RAIN.visible = false; plane.visible = false; dog.visible = false; dog2.visible = false; SIRENS.forEach((sr) => { sr.gl.visible = false; sr.pl.intensity = 0; }); PC.forEach((p) => (p.visible = false)); SIL.forEach((x) => (x.visible = false));
    cageG.visible = false; tearMach.visible = false; bus.visible = false; car.visible = !!s.carCloth && st; if (s.carCloth) { car.position.set(1.6, 0, 7); car.rotation.y = Math.PI; } carCloths.forEach((c) => (c.visible = !!s.carCloth));
    shopCloths.forEach((c) => (c.visible = !!s.shopCloth)); sale.visible = false; phoneT.visible = false; phoneGlow.intensity = 0; missing.visible = false;
    rain.visible = false; petals.visible = false; breath.visible = false; raceArch.visible = false; dLight.visible = false; boardG.visible = false; elecG.visible = false; claws.visible = false;
    [ruler, nest, pigeon, crumb, peanut, coin, stand, conf, egg, dryer, book, micro, iceCream, backpack, parkSign, photo, bigTable, saddle, flashL, bigLamp, card, keyM, keyGlow, ball, rope, liftCar, ...birds, ...debris, ...eggs, ...shell, ...hot, ...bolts].forEach((o) => { if (o) o.visible = false; });
    renderer.toneMappingExposure = night ? 1.3 : 1.15;
    setMode27(m27, s, t); setMode29(m27, s, t); setMode30(m27, s, t); setMode31(m27, s, t); setMode32(m27, s, t); setMode40(m27, s, t); setMode41(m27, s, t); setMode42(m27, s, t); setMode47(m27, s, t);
  }
  const smooth = (x) => { x = clamp(x, 0, 1); return 0.5 - 0.5 * Math.cos(Math.PI * x); };
  const M = { baby, mama };

  function render(t) {
    let i = 0; for (let k = 0; k < LS.length; k++) if (t >= LS[k]) i = k;
    let s = S[i], t0 = LS[i], t1 = i + 1 < LS.length ? LS[i + 1] : DUR, u = t - t0, dur = t1 - t0, p = smooth(u / dur);
    setMode(s.m, s, t);
    for (const k in A) { A[k].root.visible = false; A[k].lamp.visible = false; A[k].castArm.visible = false; } let mainCh = null, mainLv = 0, redAt = null;
    for (const k in D) D[k].root.visible = false;
    for (const k in M) M[k].root.visible = false;
    const castPos = {}; handMic.visible = false; coneH.visible = false; testP.visible = false; sqCard.visible = false; bigTin.visible = false; handMarble.visible = false; blindH.visible = false; mirH.visible = false; trophy.visible = false; pen.visible = false; knife.visible = false; let sparkOn = false;
    (s.cast || []).forEach(([name, x, z, r, ps, ex, o]) => {
      o = o || {}; if (o.show && (u < o.show[0] || u >= o.show[1])) return; if (o.turn) r = o.turn[0] + (o.turn[1] - o.turn[0]) * smooth((u - o.turn[2]) / o.turn[3]);
      const ch = A[name]; ch.root.visible = true; let X0 = x, Z0 = z, P = ps, Y0 = o.y || 0;
      if (o.to) { const q = clamp((t - (o.from || t0)) / o.dur, 0, 1); X0 = x + (o.to[0] - x) * q; Z0 = z + (o.to[1] - z) * q; if (q >= 1) P = ps === "walk" ? "idle" : ps; }
      ch.root.scale.setScalar(1); ch.root.rotation.set(0, r * D2R, 0); ch.root.position.set(X0, Y0, Z0);
      if (o.poseAfter && t >= o.poseAfter[0]) P = o.poseAfter[1]; ch.setEx(o.exAfter && t >= o.exAfter[0] ? o.exAfter[1] : ex); pose(ch, P, u);
      if (o.sneeze && t >= o.sneeze) { const q = t - o.sneeze; ch.head.rotation.x = q < 0.25 ? -0.4 : 0.35 * Math.max(0, 1 - (q - 0.25) * 2); }
      if (o.lie) { ch.root.rotation.set(-Math.PI / 2, 0, 0, "YXZ"); ch.root.position.set(X0, 1.15, Z0 + 1.2); }
      if (o.fly) { const q = clamp((t - o.fly[2]) / 0.7, 0, 1); ch.root.position.set(x + (o.fly[0] - x) * q, Math.sin(q * Math.PI) * 4 + q * 0.3, z + (o.fly[1] - z) * q); ch.root.rotation.set(-q * 6, r * D2R, 0); if (q >= 1) { ch.root.position.y = 0.3; ch.root.rotation.set(0, r * D2R, 0); } }
      if (o.inTrash) { ch.root.position.y = -0.9; ch.setEx("scared"); }
      const bot = !!o.bot;
      let gl = o.glow === true || (Array.isArray(o.glow) && t >= o.glow[0]);
      if (o.flicker !== undefined && t >= o.flicker) gl = Math.floor((t - o.flicker) * 10) % 4 !== 1;
      ch.robot(bot, gl); ch.hat.visible = !!o.hat; ch.blind.visible = !!o.blind; if (o.sc) ch.root.scale.setScalar(o.sc); ch.head.visible = !o.headless; ch.head.position.set(0, 2.0, 0); ch.head.rotation.z = o.tilt || 0; ch.spring.visible = false; if (o.headDown) ch.head.rotation.x = 0.6;
      if (o.sitL) { pose(ch, "sit", u); ch.head.rotation.x = -0.5; }
      ch.castArm.visible = !!o.castArm;
      if (o.holdL) { ch.root.updateMatrixWorld(true); const pr = { pen, knife }[o.holdL]; pr.visible = true; ch.armL.localToWorld(pr.position.set(0, -0.95, 0.15)); pr.rotation.set(0.5, r * D2R + 0.4, 0, "YXZ"); }
      { let lv = 0; if (typeof o.light === "number") lv = o.light; else if (Array.isArray(o.light)) lv = o.light[0] + (o.light[1] - o.light[0]) * clamp(u / dur, 0, 1); else if (o.light) lv = u >= o.light.at ? o.light.lvl * outBack(clamp((u - o.light.at) / 0.3, 0, 1)) : 0;
        ch.light(lv, o.lightCol); if (o.main && lv > 0) { mainCh = ch; mainLv = lv; } if (o.red !== undefined) redAt = o.red; }
      if (o.rise !== undefined) { const q = clamp((u - o.rise) / 0.7, 0, 1); ch.root.position.y = Y0 - 1.6 * (1 - q); }
      if (o.jump) { const q = clamp((t - o.jump[0]) / 0.55, 0, 1); ch.root.position.set(x + (o.jump[1] - x) * q, Y0 + (o.jump[3] - Y0) * q + Math.sin(q * Math.PI) * 1.4, z + (o.jump[2] - z) * q); if (q >= 1) pose(ch, "idle", u); }
      if (o.glitch !== undefined && t >= o.glitch) { ch.setEx(["evil", "wide", "shock", "sleep", "scared"][Math.floor(t * 14) % 5]); ch.head.position.x = Math.sin(t * 71) * 0.05; ch.head.rotation.z = Math.sin(t * 53) * 0.12; }
      if (o.headOff !== undefined && t >= o.headOff) { const q = t - o.headOff; ch.head.position.set(-q * 0.9, Math.max(-1.6, 2.0 + 6.5 * q - 7 * q * q), -q * 0.6); ch.head.rotation.set(q * 9, q * 4, 0); }
      if ((o.headOff !== undefined && t >= o.headOff) || o.headless) { ch.spring.visible = true; const bb = 0.55 + Math.sin(u * 14) * 0.12; ch.spring.scale.set(1, bb, 1); ch.spring.position.set(0, 2.0 + bb / 2, 0); ch.spring.rotation.z = Math.sin(u * 9) * 0.3; }
      if (o.sparks !== undefined && t >= o.sparks) { ch.root.updateMatrixWorld(true); ((o.headOff !== undefined && t >= o.headOff) || o.headless ? ch.spring : ch.head).getWorldPosition(sparkC); if (!o.headless && o.headOff === undefined) sparkC.y += 0.3; sparkOn = true; }
      if (o.hold) { ch.root.updateMatrixWorld(true); const hv = ch.armR.localToWorld(tmpV.set(0, -0.95, 0.12)); const pr = { mic: handMic, cone: coneH, test: testP, card: sqCard, marble: handMarble, tin: bigTin, blind: blindH, mirror: mirH, mirrorUp: mirH, trophy, pen, knife }[o.hold]; pr.visible = true;
        pr.position.copy(hv); pr.rotation.set(0, r * D2R, 0); if (o.hold === "test") pr.position.y += 0.32; if (o.hold === "cone") pr.position.y += 0.14; if (o.hold === "tin") pr.position.y += 0.05;
        if (o.hold === "mirror" || o.hold === "mirrorUp") { const up = o.hold === "mirrorUp"; const hp = ch.root.localToWorld(tmpV.set(0, up ? 2.9 : 1.45, up ? 0.3 : 0.62)); mirH.position.copy(hp); mirH.rotation.set(up ? -0.5 : 0, r * D2R, 0, "YXZ"); } }
      if (o.drop !== undefined && t >= o.drop) { const q = t - o.drop; ch.root.position.y = Y0 - 4.9 * q * q; ch.setEx("shock"); pose(ch, "hands", u); }
      if (o.fall !== undefined && t >= o.fall) { const q = clamp((t - o.fall) / 0.35, 0, 1); ch.root.rotation.set(q * Math.PI / 2, r * D2R, 0, "YXZ"); ch.root.position.y = Y0 + q * 0.3; ch.setEx("sleep"); }
      castPos[name] = [ch.root.position.x, ch.root.position.z, r, o.sc || 1, ch.root.position.y]; });
    const mPos = {};
    (s.mon || []).forEach(([name, x, y, z, ry, mode, sc, o]) => { const m = M[name]; o = o || {}; m.root.visible = true;
      let X0 = x, Y0 = y, Z0 = z; if (o.to) { const q = smooth((t - (o.from || t0)) / o.dur); X0 = x + (o.to[0] - x) * q; Y0 = y + (o.to[1] - y) * q; Z0 = z + (o.to[2] - z) * q; }
      let yaw = ry * D2R;
      if (o.hands) { const h = A[o.hands]; h.root.updateMatrixWorld(true); tmpV.set(0, 1.35, 0.75).applyMatrix4(h.root.matrixWorld); X0 = tmpV.x; Y0 = tmpV.y - 0.45 * sc; Z0 = tmpV.z; yaw = h.root.rotation.y; }
      m.root.scale.setScalar(sc); m.root.position.set(X0, Y0, Z0); m.root.rotation.set(0, yaw, 0); m.pose(mode, u);
      m.glowE.forEach((g) => (g.visible = !!o.eyes)); m.eyes.forEach((e) => (e.material.emissiveIntensity = o.eyes ? 1.5 : 0));
      mPos[name] = [X0, Y0, Z0, sc]; });
    // Requisiten
    cake.visible = !!s.cake; msgPhone.visible = !!s.phoneAt; if (s.phoneAt) { msgPhone.position.set(s.phoneAt[0], s.phoneAt[1], s.phoneAt[2]); msgPhone.rotation.set(s.phoneAt[4], s.phoneAt[3], 0, "YXZ"); }
    billboard.userData.set(s.bb || "token27"); fScreen.userData.set(s.fs || "robotday"); shopSign.userData.set(s.shop || "dentist"); icSign.userData.set(s.shop || "dentist"); counter.visible = s.shop === "ice";
    TVS.forEach((tvm, k) => tvm.userData.set(["game", "game2", "game3"][k])); tv.userData.set(s.tvKey || "game"); bigScreen.userData.set("robotday"); micHead.visible = !s.micTaken;
    { const dq = s.doors === 2 ? 1 : Array.isArray(s.doors) ? smooth((u - s.doors[0]) / s.doors[1]) : 0;
      gDoors.forEach((d, k) => { const zc = k === 0 ? 0.0 - dq * 0.95 : 1.0 + dq * 0.95; d.position.set(GX, 2.5, zc); d.userData.fr.position.set(GX, 2.5, k === 0 ? zc + 0.5 : zc - 0.5); }); }
    SPK.forEach((sp) => { sp.visible = sparkOn; if (sparkOn) { const q = (u * 1.4 + sp.userData.o) % 1, a = sp.userData.a; sp.position.set(sparkC.x + Math.cos(a) * q * sp.userData.v, sparkC.y + q * 1.2 - q * q * 1.6, sparkC.z + Math.sin(a) * q * sp.userData.v); sp.scale.setScalar(1.4 - q); } });
    if (s.m === "stadium") crowdUpdate(u, !!s.cheer);
    if (s.card) { sqCard.visible = true; sqCard.position.set(...s.card[0]); sqCard.rotation.set(s.card[2] || 0, s.card[1] || 0, 0, "YXZ"); } sqCard.userData.set(s.cardKey || "x");
    tins.visible = !!s.tins; if (s.tins) tins.position.set(...s.tins);
    marbles.visible = !!s.marbles; if (s.marbles) marbles.position.set(...s.marbles);
    bankPhone.visible = !!s.bank; if (s.bank) { bankPhone.position.set(s.bank[0], s.bank[1], s.bank[2]); bankPhone.rotation.set(s.bank[4], s.bank[3], 0, "YXZ"); }
    { const mf = Array.isArray(s.money) ? s.money[0] + (s.money[1] - s.money[0]) * smooth(u / dur) : (s.money !== undefined ? s.money : 0.4); money.scale.set(0.62, Math.max(0.05, mf * 2.2), 0.7); money.position.y = -1.9 + mf * 1.2; pigGlow.material.opacity = 0.15 + mf * 0.35;
      BILLS.forEach((b) => { b.visible = !!s.bills; if (s.bills) { const q = (u * 0.7 + b.userData.o) % 1; b.position.set(b.userData.x, 3.2 - q * 4.5, b.userData.z); b.rotation.set(u * 3 + b.userData.o * 9, u * 2, 0); } }); }
    { const dh = doll.userData.head; let ry = s.dollFront ? 0 : Math.PI; if (s.dollTurn) ry = Math.PI * (1 - smooth((u - s.dollTurn[0]) / s.dollTurn[1])); dh.rotation.y = ry;
      const eyesOn = s.dollEyes !== undefined && u >= s.dollEyes; dollEyes.forEach((e) => (e.visible = eyesOn)); }
    tugRope.position.z = Array.isArray(s.ropeZ) ? s.ropeZ[0] + (s.ropeZ[1] - s.ropeZ[0]) * smooth(u / 1.0) : 0;
    PANELS.forEach((pr, k) => pr.forEach((pn, side) => { let vis = !(k < (s.broken || 0) && side === (k + 1) % 2); if (s.breakAt && s.breakAt[0] === k && s.breakAt[1] === side && t >= s.breakAt[2]) vis = false; pn.visible = vis; }));
    SHARD.forEach((sh) => { const on = s.breakAt && t >= s.breakAt[2]; sh.visible = !!on; if (on) { const q = t - s.breakAt[2], k = s.breakAt[0]; sh.position.set(GBX + (s.breakAt[1] ? 1 : -1) + Math.cos(sh.userData.a) * q * sh.userData.v, -4.9 * q * q - 0.05, 18.9 - k * 2.2 + Math.sin(sh.userData.a) * q * sh.userData.v); sh.rotation.set(q * 8, q * 5, 0); } });
    elecG.visible = !!s.elec; claws.visible = !!s.claws;
    dog.visible = !!s.dogs; dog2.visible = s.dogs === 1; if (s.dogs === 1) { dog.position.set(X + 0.2, 0, 3.4); dog.rotation.y = 0.6; dog2.position.set(X - 1.0, 0, 2.6); dog2.rotation.y = -0.3; dog.userData.tail.rotation.y = Math.sin(u * 8) * 0.4; }
    if (s.dogs === 2) { dog.position.set(FX + 1.2, 0, -1.5); dog.rotation.y = -0.4; }
    silentPhone.visible = !!s.phone; if (s.phone) { silentPhone.position.set(X, 1.2, 3.6); silentPhone.rotation.set(-0.9, 0, 0); }
    trash.visible = !!s.trash; if (s.trash) trash.position.set(s.trash[0], 0, s.trash[1]);
    cageDoor.rotation.y = s.cageOpen === 2 ? -1.9 : s.cageOpen === 1 ? -1.9 * smooth((u - 0.4) / 0.8) : 0;
    tears.forEach((d) => (d.visible = false)); babyTears.forEach((d) => (d.visible = false));
    if (s.tearsOn) { tears.forEach((d) => { const q = (u * 0.5 + d.userData.o) % 1; d.visible = true; d.position.set(FX + 0.3 + q * 3.3, 1.0 + Math.sin(q * Math.PI) * 2.2, -2 - q * 1.0); });
      babyTears.forEach((d) => { const q = (u * 0.8 + d.userData.o) % 1; d.visible = true; d.position.set(FX + d.userData.s * 0.13, 1.25 - q * 0.6, -1.75); }); }
    WIRES.forEach((w) => w.material.color.set(s.m === "factory" ? 0x2A5A85 : 0x1E3A55));
    pulses.forEach((pp) => { pp.visible = s.m === "factory"; const w = WIRES[pp.userData.k]; const q = (t * 0.25 + pp.userData.o) % 1; pp.position.set(FX + 9 - q * 18, w.position.y, -7.68); });
    hearts.forEach((h) => { h.visible = !!s.hearts; if (s.hearts) { const q = (u * 0.5 + h.userData.o) % 1; h.position.set(X + Math.sin(h.userData.o * 20) * 4, 14 + q * 10, -18 + Math.cos(h.userData.o * 13) * 2); h.scale.setScalar(1.5 + q); h.material.opacity = 1 - q; } });
    let shakeY = 0; if (s.shake) { const ph = (u * 1.6) % 1; shakeY = ph < 0.12 ? Math.sin(ph / 0.12 * Math.PI) * 0.12 : 0; }
    // Kamera
    let c = s.cam; if (s.cams) { const n = s.cams.length, f = clamp(u / dur, 0, 0.9999) * n, kk = Math.floor(f); c = s.cams[kk]; p = smooth(f - kk); } if (c.m2) setMode(c.m2, s, t);
    let P, Tg;
    if (c.follow) { const fp = c.follow.c ? castPos[c.follow.c] : mPos[c.follow.d]; const fx = fp[0], fz = c.follow.c ? fp[1] : fp[2], fy = c.follow.c ? 0 : fp[1];
      const off = c.follow.off2 ? c.follow.off.map((v, k) => v + (c.follow.off2[k] - v) * p) : c.follow.off; P = [fx + off[0], fy + off[1], fz + off[2]]; Tg = [fx + c.follow.look[0], fy + c.follow.look[1], fz + c.follow.look[2]]; }
    else if (c.pov) { const r47 = pov47(c.pov, s, i, u, dur, p, t, castPos); P = r47[0]; Tg = r47[1]; c = Object.assign({}, c, { fov: c.pov.fov || 70 }); }
    else if (c.dface) { const e = (s.dogs || []).find((d) => d[0] === c.dface); const [k, x, y, z, ry, dp, dop] = e; const sc = (dop && dop.inWash) ? 0.4 : D45[k].userData.sc; const hl = dp === "sit" ? [1.38, 0.3] : (dp === "lie" || dp === "sleep") ? [0.78, 0.78] : dp === "hide" ? [0.98, 0.6] : [1.2, 0.62];
      const r0 = ry * D2R, hx = x + Math.sin(r0) * hl[1] * sc, hz = z + Math.cos(r0) * hl[1] * sc, hy = y + hl[0] * sc; const ra = r0 + (c.ang || 0) + (c.orbit || 0) * (p - 0.5); const d = (c.d || 1.6) * (1.08 - 0.16 * p);
      P = [hx + Math.sin(ra) * d, hy + (c.dy || 0.08), hz + Math.cos(ra) * d]; Tg = [hx, hy - 0.04 + (c.ty || 0), hz]; }
    else if (c.face) { const [x, z, r, sc, y0] = castPos[c.face]; const hy = 2.31 * sc + y0; const ra = (r * D2R) + (c.orbit || 0) * (p - 0.5);
      const f = [Math.sin(ra), Math.cos(ra)], rt = [Math.cos(ra), -Math.sin(ra)], d = c.d * 1.55 * sc * (1.12 - 0.24 * p);
      P = [x + f[0] * d + rt[0] * (c.dx || 0) * sc, hy + (c.dy || 0) * sc, z + f[1] * d + rt[1] * (c.dx || 0) * sc]; Tg = [x, hy - 0.05 * sc + (c.dy || 0) * 0.4, z]; }
    else { const p2 = c.p2 || [c.p[0] + (c.t[0] - c.p[0]) * 0.22, c.p[1] + (c.t[1] - c.p[1]) * 0.22, c.p[2] + (c.t[2] - c.p[2]) * 0.22];
      P = [0, 1, 2].map((k) => c.p[k] + (p2[k] - c.p[k]) * p); const t2 = c.t2 || c.t; Tg = [0, 1, 2].map((k) => c.t[k] + (t2[k] - c.t[k]) * p); }
    P[1] += shakeY; Tg[1] += shakeY * 1.5;
    camFill.position.set(P[0], P[1] + 0.6, P[2]); camFill.color.set(s.beamLit ? 0xD8EEFF : 0xDDE6FF); camFill.intensity = (["day", "vday", "field", "air"].includes(s.m) ? 0 : ["dorm", "subway"].includes(s.m) ? 3 : 7) * clamp(Math.hypot(P[0] - Tg[0], P[1] - Tg[1], P[2] - Tg[2]) / 4, 0.2, 1);
    if (RAIN.visible) { RD.forEach(([x, y, z, sp], i) => { const yy = ((y - t * sp) % 14 + 14) % 14; dummy.position.set(P[0] + x * 0.6 + (Tg[0] - P[0]) * 0.35, yy - 3 + Tg[1] * 0.3, P[2] + z * 0.6 + (Tg[2] - P[2]) * 0.35); dummy.rotation.set(0, 0, 0.08); dummy.scale.setScalar(1); dummy.updateMatrix(); RAIN.setMatrixAt(i, dummy.matrix); }); RAIN.instanceMatrix.needsUpdate = true; }
    // ---- Video 26: Spiegel, Tuch, Beschlag, Riss, Welle, Requisiten ----
    { const cv2 = s.cover || {}; [[hallMirror, cv2.hall], [bathMirror, cv2.bath]].forEach(([mr, st2]) => { const d = mr.userData; d.cloth.visible = st2 === 1 || st2 === "fall";
        d.cloth.position.set(0, 0, 0); d.cloth.rotation.set(0, 0, 0); if (st2 === "fall") { const q = clamp((u - 0.3) / 0.7, 0, 1); d.cloth.position.set(0, -q * q * 2.4, 0.15 + q * 0.6); d.cloth.rotation.x = q * 1.2; }
        d.fog.visible = false; d.crack.visible = false; d.glass.scale.set(1, 1, 1); d.glass.material.opacity = 0.14; d.glow.intensity = 0; });
      const pm = s.m === "bath" || s.m === "bathDay" ? bathMirror : hallMirror, pd = pm.userData;
      if (s.fog) { pd.fog.visible = true; pd.fog.material.opacity = Array.isArray(s.fog) ? clamp((u - s.fog[0]) / s.fog[1], 0, 1) : 1; }
      if (s.crack) { const q = Array.isArray(s.crack) ? clamp((u - s.crack[0]) / s.crack[1], 0, 1) : 1; pd.crack.visible = q > 0; pd.crack.scale.setScalar(Math.max(0.05, q)); }
      if (s.ripple) { const a = s.ripple * 0.05; pd.glass.scale.set(1 + Math.sin(t * 22) * a, 1 + Math.cos(t * 19) * a, 1); pd.glass.material.opacity = 0.14 + s.ripple * 0.2 * (0.5 + 0.5 * Math.sin(t * 9)); pd.glow.intensity = s.ripple * 25; }
      if (c.flash) renderer.toneMappingExposure += 1.4 * Math.max(0, Math.sin(u * 7));
      letter.visible = !!s.letter; letter.position.set(KX - 0.75, 1.06, -0.85); toast.visible = !!s.toast; toast.position.set(KX - 0.65, 1.05, -0.85);
      if (s.dogWatch || s.dogHappy) { dog.visible = true; dog.position.set(KX + 0.8, 0, 1.2); dog.rotation.set(0, -Math.PI / 2 - 0.4, 0); dog.userData.tail.rotation.y = s.dogHappy ? Math.sin(t * 12) * 0.6 : 0; dog.position.y = s.dogWatch ? Math.abs(Math.sin(t * 30)) * 0.01 : 0; }
    }
    // ---- Video 27: Kisten, Glanz, Gold-Gegenstände, Party, See, Uhrturm ----
    { const val = (v, def) => v === undefined ? def : Array.isArray(v) ? clamp((u - v[0]) / v[1], 0, 1) * (v[2] === undefined ? 1 : v[2]) : v;
      const ac = s.chest; ch27.visible = !!ac; chGlow.visible = false; chLight.intensity = 0; RAYS.forEach((r) => (r.visible = false)); GSPK.forEach((g2) => (g2.visible = false));
      [potato, duck, seat27, gTok, gTokSmall, socks, nest27, raccoon, cup27, flash27, goggles].forEach((o) => (o.visible = false)); dustLid.visible = false; puff.forEach((pf) => (pf.visible = false)); flSpot.intensity = 0;
      const glowAt = (pos, sc, gl) => { const g1 = Math.min(1.2, gl); chGlow.visible = true; chGlow.position.copy(pos); chGlow.scale.setScalar(2.0 * sc * g1 * (1 + 0.08 * Math.sin(t * 9))); chGlow.material.opacity = 0.7 * Math.min(1, gl);
        chLight.position.copy(pos).add(new THREE.Vector3(0, 0.4, 0)); chLight.intensity = 10 * g1;
        RAYS.forEach((r, k) => { r.visible = true; r.position.copy(pos); const a = r.userData.a + t * 0.6; r.rotation.set(r.userData.tilt * Math.cos(a), a, r.userData.tilt * Math.sin(a), "YXZ"); r.scale.set(sc * 0.8, sc * 0.6 * Math.min(1.2, gl) * (0.8 + 0.2 * Math.sin(t * 5 + k)), sc * 0.8); r.material.opacity = 0.35 * Math.min(1, gl); });
        GSPK.forEach((sp) => { const q = (u * 0.7 + sp.userData.o) % 1; sp.visible = true; sp.position.set(pos.x + Math.cos(sp.userData.a + q * 3) * sp.userData.r * sc, pos.y + q * 1.6 * sc, pos.z + Math.sin(sp.userData.a + q * 3) * sp.userData.r * sc); sp.scale.setScalar(Math.max(0.01, 1.5 * (1 - q) * sc)); }); };
      if (ac) { ch27.position.set(ac[0], ac[1], ac[2]); ch27.rotation.y = (ac[3] || 0) * D2R; const sc = ac[4] || 1; ch27.scale.setScalar(sc); ch27.updateMatrixWorld(true);
        let op = ease(val(s.open, 0)); if (s.close) op *= 1 - ease(clamp((u - s.close[0]) / s.close[1], 0, 1)); let gl = val(s.glow, 0); if (s.glowOff !== undefined && u > s.glowOff) gl *= Math.max(0.15, 1 - (u - s.glowOff) / 0.35);
        setChest(ch27, op, gl, 0); dustLid.visible = !!s.dusty && (s.puff === undefined || u < s.puff);
        if (gl > 0.01 && op > 0.1) glowAt(ch27.localToWorld(tmpV.set(0, 0.7, 0)).clone(), sc, gl);
        if (s.item) { const it = { potato, duck, seat: seat27, token: gTok }[s.item]; it.visible = true; const q = s.itemRise ? ease(clamp((u - s.itemRise[0]) / s.itemRise[1], 0, 1)) : 1; const base = ch27.localToWorld(tmpV.set(0, 0.45, 0)).clone();
          it.position.set(base.x, base.y + q * 0.85 * sc, base.z); it.rotation.set(s.item === "token" ? 0 : 0.25, t * 1.4, 0); it.scale.setScalar(sc * (s.itemSc || 1)); }
        if (s.puff !== undefined && u >= s.puff) { const q = clamp((u - s.puff) / 1.2, 0, 1); const c0 = ch27.localToWorld(tmpV.set(0, 0.9, 0)).clone(); puff.forEach((pf) => { pf.visible = true; const r = 0.3 + q * 1.4; pf.position.set(c0.x + Math.cos(pf.userData.a) * r, c0.y + q * 0.6 + pf.userData.o * 0.3, c0.z + Math.sin(pf.userData.a) * r); pf.scale.setScalar(0.6 + q * 1.2); pf.material.opacity = 0.7 * (1 - q); }); } }
      if (s.tok) { gTok.visible = true; gTok.position.set(s.tok[0], s.tok[1], s.tok[2]); gTok.rotation.set(0, (s.tok[3] || 0) * D2R + (s.tokSpin ? Math.sin(t * 2) * 0.5 : 0), 0); gTok.scale.setScalar(s.tok[4] || 1);
        if (s.tokGlow) glowAt(gTok.position.clone(), (s.tok[4] || 1) * 0.8, s.tokGlow); }
      MANY.forEach((c) => (c.visible = false));
      if (s.many) { LAY[s.many].forEach(([x, z, ry, sc2], k) => { const c = MANY[k]; c.visible = true; c.position.set(x, 0, z); c.rotation.y = ry * D2R; c.scale.setScalar(sc2 || 0.9);
        let op = s.manyOpen === 1 ? 1 : 0; if (s.manyOpen === "seq") op = ease(clamp((u - k * 0.18) / 0.3, 0, 1)); setChest(c, op, s.manyGlow ? op : 0, 0); }); }
      if (s.socks) { socks.visible = true; socks.position.set(s.socks[0], 0, s.socks[1]); }
      if (s.nest) { nest27.visible = true; nest27.position.set(s.nest[0], 0, s.nest[1]); nest27.rotation.y = (s.nest[2] || 0) * D2R; let y = 0;
        NEST.forEach((c, k) => { const qOut = k ? ease(clamp((u - 0.2 - (k - 1) * 0.5) / 0.4, 0, 1)) : 0; if (k) y += (0.08 + qOut * 0.62) * [1, 0.62, 0.38, 0.22][k - 1]; c.position.set(0, y, 0); c.rotation.y = k * 0.25;
          const qSelf = ease(clamp((u - 0.2 - k * 0.5) / 0.4, 0, 1)); setChest(c, k === NEST.length - 1 ? 0 : qSelf, 0, 0); }); }
      if (s.racc) { raccoon.visible = true; raccoon.position.set(s.racc[0], s.racc[1] || 0, s.racc[2]); raccoon.rotation.y = (s.racc[3] || 0) * D2R; raccoon.userData.tl.rotation.y = Math.sin(t * 6) * 0.5; raccoon.userData.hd.rotation.z = Math.sin(t * 3) * 0.15; raccoon.scale.setScalar(s.racc[4] || 1); }
      punchT.visible = !!s.punch || s.m === "party";
      if (s.bowlTok) { gTokSmall.visible = true; let q = 1; if (Array.isArray(s.bowlTok)) q = clamp((u - s.bowlTok[0]) / 0.5, 0, 1); punchT.updateMatrixWorld(true); const bp = punchT.localToWorld(tmpV.set(0, 1.3, 0)).clone();
        gTokSmall.position.set(bp.x + 0.08, bp.y + (1 - q * q) * 1.1, bp.z); gTokSmall.rotation.set(0.9 + (1 - q) * 4, t * 0.3, 0); }
      // gehaltene Requisiten
      (s.cast || []).forEach(([name, x, z, r, ps, ex, o]) => { o = o || {}; const ch = A[name]; if (!ch || !ch.root.visible) return; ch.root.updateMatrixWorld(true);
        if (o.goggles) { goggles.visible = true; ch.head.localToWorld(goggles.position.set(0, 0.4, 0.34)); ch.head.getWorldQuaternion(goggles.quaternion); goggles.scale.setScalar(ch.root.scale.x); }
        if (o.h27) { const hv = ch.armR.localToWorld(tmpV.set(0, -0.95, 0.12)).clone(); const pr = { cup: cup27, flash: flash27, token: gTok, tokenS: gTokSmall }[o.h27]; pr.visible = true; pr.position.copy(hv); pr.rotation.set(0, ch.root.rotation.y, 0); pr.scale.setScalar(o.h27 === "token" ? 0.6 : 1);
          if (o.h27 === "flash") { flSpot.intensity = 40; pr.rotation.set(0.25, ch.root.rotation.y, 0); }
          if (o.h27 === "token") { pr.position.y += 0.18; if (o.tokGlow) glowAt(pr.position.clone(), 0.55, o.tokGlow); }
          if (o.h27 === "cup") { pr.position.y -= 0.12; if (o.cupTok) { gTokSmall.visible = true; gTokSmall.position.copy(hv).add(new THREE.Vector3(0, 0.12, 0)); gTokSmall.rotation.set(1.2, t, 0); } if (o.cupGlow) glowAt(hv.clone().add(new THREE.Vector3(0, 0.2, 0)), 0.45, val(o.cupGlow, 0)); } } });
      // Party, See, Turm
      PLITE.forEach((l, k) => (l.intensity = s.m === "party" ? 16 * (0.55 + 0.45 * Math.sin(t * 4 + k * 1.7)) : 0)); PBULB.forEach((b, k) => b.material.color.set(s.m === "party" && Math.sin(t * 6 + k) > -0.3 ? 0xFFE7A8 : 0x5A4A30));
      CONF27.forEach((cf) => { cf.visible = !!s.conf; if (s.conf) { const q = (u * cf.userData.sp * 0.4 + cf.userData.o) % 1; const cx = s.conf[0], cz = s.conf[1]; cf.position.set(cx + cf.userData.x * 0.6, 5.5 - q * 5.5, cz + cf.userData.z * 0.5); cf.rotation.set(t * 3 + cf.userData.o * 9, t * 2, 0); } });
      if (s.m === "lake") { BUB.forEach((b) => { const q = (t * b.userData.sp * 0.25 + b.userData.o) % 1; b.position.set(b.userData.x + Math.sin(q * 12 + b.userData.o * 9) * 0.1, q * 7, b.userData.z); });
        WEED.forEach((w) => { let h = w.children[0], k = 0; while (h) { h.rotation.z = Math.sin(t * 1.5 + w.userData.o + k * 0.6) * 0.12; h = h.children.find((c2) => c2.type === "Group"); k++; } });
        lake.userData.fish.forEach((f) => { const a = t * 0.4 + f.userData.o; f.position.set(LKX + Math.cos(a) * f.userData.r, f.userData.y, -5 + Math.sin(a) * f.userData.r * 0.6); f.rotation.y = -a; }); }
      if (s.m === "tower") { GEARS.forEach((g2) => g2.rotation.set(0, g2.userData.ry, t * g2.userData.sp, "YXZ"));
        let on = s.towerOn ? (Array.isArray(s.towerOn) ? clamp((u - s.towerOn[0]) / s.towerOn[1], 0, 1) : 1) : 0; if (on > 0 && on < 1) on = Math.sin(u * 40) > 0 ? 1 : 0.1;
        TWL[0].intensity = 40; TWL[1].intensity = 26 * on; TWL[2].intensity = 26 * on; TWL[1].userData.bulb.material.color.set(on > 0.5 ? 0xFFE7A8 : 0x4A4030); TWL[2].userData.bulb.material.color.set(on > 0.5 ? 0xFFE7A8 : 0x4A4030);
        hemi.intensity = 0.18 + 0.5 * on; renderer.toneMappingExposure = 1.2 + 0.1 * on;
        TDUST.forEach((d) => { d.position.set(TWX2 + d.userData.x + Math.sin(t * 0.3 + d.userData.o * 9) * 0.3, d.userData.y + Math.sin(t * 0.5 + d.userData.o * 7) * 0.2, d.userData.z); }); }
      if (s.homeParty && s.m === "roomNight") { moonL.color.setHSL((t * 0.3) % 1, 0.9, 0.55); moonL.intensity = 9; } else moonL.color.set(0x7A9CFF);
    }
    // ---- Video 28: Lachsteuer ----
    { chGlow.material.color.set(0xFFC531); POPS.forEach((sp) => (sp.visible = false)); [meter, phone28, cat, leash, teeth, cash, jarG].forEach((o) => (o.visible = false)); SMOKE.forEach((sm) => (sm.visible = false)); RINGS.forEach((r) => (r.visible = false));
      turnTowerExtras(!!s.tv28); tvGlow.intensity = s.tv28 ? 14 * (0.8 + 0.2 * Math.sin(t * 13)) : 0; meterLed.material.color.set(0x3A0008); meterS.userData.set("ok");
      let pk = 0; const pop = (txt, x, y, z, at, size, life) => { if (pk >= POPS.length || u < at) return; life = life || 1.1; const q = (u - at) / life; if (q > 1) return; const sp = POPS[pk++]; sp.visible = true; sp.material.map = txtTex(txt); sp.material.needsUpdate = true;
        sp.position.set(x, y - 0.35 + q * 0.4, z); const sc = (size || 1) * (0.3 + 0.7 * outBack(clamp(q / 0.25, 0, 1))); sp.scale.set(sc * 1.6, sc * 0.8, 1); sp.material.opacity = q > 0.7 ? (1 - q) / 0.3 : 1; };
      (s.pops || []).forEach(([txt, x, y, z, at, size, life]) => pop(txt, x, y, z, at, size, life));
      if (s.popsLoop) { const [txt, x, y, z, per, size] = s.popsLoop; for (let k = 0; k < 3; k++) { const at = ((u / per) | 0) * per - k * per; if (at >= 0) pop(txt, x + ((k * 37 + ((u / per) | 0) * 13) % 7 - 3) * 0.12, y, z, at, size, per * 2.2); } }
      if (s.haCrowd) { for (let i = 0; i < 14 && pk < POPS.length; i++) { const [x, z] = crowdLaughPos(i); const per = 1.1 + (i % 4) * 0.2, ph = (i * 0.37) % 1; const at = Math.floor(u / per + ph) * per - ph * per; if (at >= 0) pop(i % 3 ? "HA!" : "HAHA", x, 2.9, z, at, 0.7, per); } }
      // gehaltene Requisiten
      (s.cast || []).forEach(([name, x, z, r, ps, ex, o]) => { o = o || {}; const ch = A[name]; if (!ch || !ch.root.visible) return; ch.root.updateMatrixWorld(true); const hv = ch.armR.localToWorld(tmpV.set(0, -0.95, 0.12)).clone();
        if (o.h28 === "meter") { meter.visible = true; meter.position.copy(hv).add(new THREE.Vector3(0, -0.2, 0)); meter.rotation.set(0, ch.root.rotation.y, 0);
          const bp = o.beep !== undefined && u >= o.beep; const bm = o.boom !== undefined && u >= o.boom;
          if (bp && !bm) { const on = Math.sin(t * (o.fast ? 40 : 18)) > 0; meterS.userData.set(on ? "beep" : "ok"); meterLed.material.color.set(on ? 0xFF2A3A : 0x3A0008); }
          if (bm) { meterS.userData.set("boom"); const q = clamp((u - o.boom) / 1.2, 0, 1); const c0 = meter.position.clone().add(new THREE.Vector3(0, 0.4, 0));
            SMOKE.forEach((sm, k) => { sm.visible = true; const a = k * 0.63; sm.position.set(c0.x + Math.cos(a) * q * 0.6, c0.y + q * 1.2 + (k % 3) * 0.1, c0.z + Math.sin(a) * q * 0.6); sm.scale.setScalar(0.3 + q * 1.1); sm.material.opacity = 0.75 * (1 - q); });
            if (q < 0.4) { chGlow.visible = true; chGlow.material.color.set(0xFF8A30); chGlow.position.copy(c0); chGlow.scale.setScalar(2.6 * (1 - q / 0.4)); chGlow.material.opacity = 1; } } }
        if (o.h28 === "phone") { phone28.visible = true; phone28.position.copy(hv).add(new THREE.Vector3(0, 0.1, 0)); phone28.rotation.set(-0.5, ch.root.rotation.y, 0, "YXZ"); }
        if (o.leash && s.cat) { cat.updateMatrixWorld(true); const cp = cat.userData.hd.localToWorld(tmpV.set(0, -0.1, -0.1)).clone(); const d = cp.clone().sub(hv); leash.visible = true; leash.position.copy(hv).add(cp).multiplyScalar(0.5); leash.scale.set(1, 1, d.length()); leash.lookAt(cp); }
        if (o.teeth !== undefined && u >= o.teeth) { teeth.visible = true; const q = u - o.teeth; const hp = ch.head.localToWorld(tmpV.set(0, 0.15, 0.35)).clone(); const dir = new THREE.Vector3(Math.sin(r * D2R), 0, Math.cos(r * D2R));
          teeth.position.copy(hp).add(dir.multiplyScalar(q * 2.0)); teeth.position.y += q * 1.6 - q * q * 2.5; teeth.rotation.set(q * 6, r * D2R, q * 3); teeth.scale.setScalar(2.2); } });
      if (s.cat) { cat.visible = true; const [cx, cz, cr, walk] = s.cat; let X = cx, Z = cz; if (s.catTo) { const q = clamp(u / s.catTo[2], 0, 1); X = cx + (s.catTo[0] - cx) * q; Z = cz + (s.catTo[1] - cz) * q; }
        cat.position.set(X, walk ? Math.abs(Math.sin(u * 10)) * 0.04 : 0, Z); cat.rotation.y = cr * D2R; cat.userData.tl.rotation.z = Math.sin(t * 5) * 0.4; cat.userData.hd.rotation.y = Math.sin(t * 1.3) * 0.2; cat.scale.setScalar(s.catSc || 1); }
      if (s.cash) { cash.visible = true; cash.position.set(s.cash[0], 0, s.cash[1]); }
      if (s.jars) { jarG.visible = true; JARS.forEach((j, k) => { const a = -1.4 + k / JARS.length * 2.8 + Math.PI; const rr2 = 2.2 + (k % 3) * 0.7; j.position.set(TWX2 - 1.4 + Math.cos(a) * rr2 * -1, 0, -0.6 + Math.sin(a) * rr2); }); }
      if (s.btn !== undefined) { const pr = u >= s.btn && u < s.btn + 0.4; redBtn.position.y = pr ? 1.0 : 1.06; redBtn.material.emissive.set(u >= s.btn ? 0xFF1020 : 0x5A0008); }
      if (s.rings) { SPK28.forEach((h, k) => { h.updateMatrixWorld(true); const c0 = h.localToWorld(tmpV.set(0, 0, 0.7)).clone(); for (let m = 0; m < 2; m++) { const r = RINGS[k * 2 + m]; if (!r) continue; const q = (u * 0.9 + m * 0.5 + k * 0.13) % 1; r.visible = true; r.position.copy(c0); r.quaternion.copy(h.getWorldQuaternion(new THREE.Quaternion())); r.scale.setScalar(0.3 + q * (k === 4 ? 9 : 4)); r.material.opacity = 1 - q; } }); }
    }
    // ---- Video 29: Platz, Tung, Ball, Wetter ----
    { tung.visible = false; ball29.visible = false; looseBat.visible = false; FALL.forEach((f) => (f.visible = false)); scoreB.userData.set(s.score || "0-0");
      FLOOD.forEach((l) => (l.intensity = s.m === "court" ? 70 : 0));
      if (s.tung) { const [x, z, r, p, ex, o0] = s.tung; const o = o0 || {}; tung.visible = true; let X = x, Z = z; if (o.to) { const q = clamp(u / o.dur, 0, 1); X = x + (o.to[0] - x) * q; Z = z + (o.to[1] - z) * q; }
        tungPose(o.exAt && u >= o.exAt[0] ? (o.exAt[2] || p) : p, u, o.exAt && u >= o.exAt[0] ? o.exAt[1] : ex); tung.position.x = X; tung.position.z = Z; tung.rotation.y = r * D2R; tung.scale.setScalar(o.sc || 1.7); }
      if (s.looseBat) { looseBat.visible = true; const [x, z, at] = s.looseBat; const q = at === undefined ? 1 : clamp((u - at) / 0.5, 0, 1); looseBat.position.set(x, 0.09 + (1 - q * q) * 2.2, z); looseBat.rotation.set(Math.PI / 2 * q, 0.6, (1 - q) * 3); }
      const hand = (name) => { const ch = A[name]; ch.root.updateMatrixWorld(true); return ch.armR.localToWorld(new THREE.Vector3(0, -0.95, 0.15)); };
      if (s.dribble) { const hp = hand(s.dribble); const k = Math.abs(Math.sin(u * 9)); ball29.visible = true; ball29.position.set(hp.x, 0.13 + (1 - k) * Math.max(0.2, hp.y - 0.3), hp.z); ball29.rotation.x = u * 8; }
      if (s.shot) { const [name, at, rz] = s.shot; ball29.visible = true; const rim = new THREE.Vector3(CTX, 3.05, rz); if (u < at) { const hp = hand(name); ball29.position.copy(hp).add(new THREE.Vector3(0, 0.3, 0)); }
        else { const q = clamp((u - at) / 0.9, 0, 1); const from = s.shotFrom ? new THREE.Vector3(...s.shotFrom) : rim.clone().add(new THREE.Vector3(0, -0.6, 4.5)); ball29.position.lerpVectors(from, rim, q); ball29.position.y += Math.sin(q * Math.PI) * 2.2; if (q >= 1) ball29.position.y = 3.05 - Math.min(2.9, (u - at - 0.9) * (u - at - 0.9) * 5); ball29.rotation.x = u * 10; } }
      if (s.ballAt) { ball29.visible = true; ball29.position.set(...s.ballAt); }
      if (s.fall) { const snow = s.fall === "snow"; FALL.forEach((f) => { f.visible = true; const q = (t * f.userData.sp * (snow ? 0.25 : 1.6) + f.userData.o) % 1; f.position.set(P[0] + (Tg[0] - P[0]) * 0.5 + f.userData.x * 0.6 + (snow ? Math.sin(t + f.userData.o * 9) * 0.3 : 0), 7 - q * 8, P[2] + (Tg[2] - P[2]) * 0.5 + f.userData.z * 0.6);
          f.scale.set(snow ? 1.6 : 1, snow ? 0.11 : 1, snow ? 1.6 : 1); f.material.color.set(snow ? 0xFFFFFF : 0xCFE4FF); f.material.opacity = snow ? 1 : 0.8; }); }
    }
    // ---- Video 30: Schwerkraft, Himmel, Insel ----
    { [cereal].forEach((o) => (o.visible = false)); MILK.forEach((m) => (m.visible = false)); FLAKES.forEach((f) => (f.visible = false)); FLOATS.forEach((f) => (f.visible = false)); bellRings.forEach((r) => (r.visible = false)); kCeil.visible = s.m === "kitchen";
      BIRDS.forEach((b) => (b.visible = false));
      if (s.floaty) FLOATS.forEach((f) => { f.visible = true; const d = f.userData; f.position.set(d.x, d.y + Math.sin(t * 1.3 + d.o) * 0.4 + (s.floaty === 2 ? u * 1.5 : 0), d.z); f.rotation.set(t * 0.5 + d.o, t * 0.4, 0); });
      if (s.cereal) { cereal.visible = true; cereal.position.set(...s.cereal); MILK.forEach((m) => { m.visible = true; const q = (u * 0.35 + m.userData.o) % 1; m.position.set(s.cereal[0] + Math.cos(m.userData.a) * 0.2 * (1 - q), s.cereal[1] + 0.2 + q * 1.4, s.cereal[2] + Math.sin(m.userData.a) * 0.2 + q * (s.milkZ || 0)); });
        FLAKES.forEach((f) => { f.visible = true; const q = (u * 0.3 + f.userData.o) % 1; f.position.set(s.cereal[0] + Math.cos(f.userData.a) * 0.4 * q, s.cereal[1] + 0.25 + q * 1.6, s.cereal[2] + Math.sin(f.userData.a) * 0.4 * q); f.rotation.set(t * 2 + f.userData.o, t, 0); }); }
      if (s.ceilCat) { cat.visible = true; cat.position.set(...s.ceilCat); cat.rotation.set(0, 0.6, Math.PI); cat.userData.tl.rotation.z = Math.sin(t * 5) * 0.4; cat.scale.setScalar(0.9); }
      if (s.ballF) { ball29.visible = true; const [x, y, z, sp] = s.ballF; ball29.position.set(x + Math.sin(u * 1.2) * 0.2, y + u * (sp || 0.8), z); ball29.rotation.set(u, u * 0.7, 0); }
      if (s.birds) BIRDS.forEach((b, k) => { b.visible = true; const [cx, cy, cz] = s.birds; const ph = u * 2 + b.userData.o; b.position.set(cx - 6 + ((u * 3 + k * 1.7) % 12), cy + Math.sin(ph) * 0.4 + (k % 3) * 0.8, cz - (k % 2) * 1.5); b.rotation.y = -Math.PI / 2; const fl = Math.sin(t * 14 + k) * 0.6; b.userData.w1.rotation.z = fl; b.userData.w2.rotation.z = -fl; });
      if (skyG.visible) { const rise = s.rise30 ? u * s.rise30 : 0; SKYCL.forEach((c, k) => { c.position.y = ((-40 + ((k * 37) % 80) - rise + 400) % 80) - 40; }); }
      if (island.visible) island.children.forEach((c) => { if (c.userData && c.userData.o !== undefined && c.type === "Group" && c.children.length === 2) c.position.y += Math.sin(t * 1.5 + c.userData.o) * 0.004; });
      if (s.bell) { const q = u - s.bell; const sw = q > 0 ? Math.sin(q * 9) * Math.exp(-q * 1.5) * 0.25 : 0; bell.userData.bb.rotation.z = sw;
        if (q > 0) bellRings.forEach((r, k) => { const qq = (q * 0.8 + k * 0.25) % 1; r.visible = true; r.position.set(ISX, 6.5, -6); r.rotation.x = Math.PI / 2; r.scale.setScalar(2 + qq * 18); r.material.opacity = 1 - qq; }); }
      // fliegende Figuren: o.lift = [y0, y1], o.tumble
      (s.cast || []).forEach(([name, x, z, r, ps, ex, o]) => { o = o || {}; const ch = A[name]; if (!ch || !ch.root.visible) return;
        if (o.lift) { const q = clamp(u / dur, 0, 1); ch.root.position.y = o.lift[0] + (o.lift[1] - o.lift[0]) * (o.liftEase ? q * q : q) + Math.sin(u * 2.5) * 0.08; }
        if (o.tumble) { ch.root.rotation.z = Math.sin(u * 1.7) * 0.35; ch.root.rotation.x = Math.sin(u * 1.3) * 0.25; } });
      if (s.teethHop) { teeth.visible = true; const [x, y, z] = s.teethHop; const q = (u % 1.2) / 1.2; teeth.position.set(x, y + Math.sin(Math.min(1, q * 2) * Math.PI) * 0.35, z); teeth.rotation.set(0, 0.6, 0); teeth.scale.setScalar(1.5); }
    }
    // ---- Video 31: See, Splash, Zettel, Doppelte ----
    { SPL.forEach((d) => (d.visible = false)); RIP.forEach((r) => (r.visible = false)); stone.visible = false; piles.forEach((p) => (p.visible = false)); noteS.visible = false; noteS2.visible = false; cat2.visible = false; teeth2.visible = false;
      if (s.m === "pond") pond.userData.water.material.map.offset.set(t * 0.01, t * 0.006);
      if (s.splash) { const [x, z, at] = s.splash; const q = u - at; if (q > 0) { SPL.forEach((d) => { const qq = Math.min(1, q / 1.1); d.visible = qq < 1; d.position.set(x + Math.cos(d.userData.a) * qq * d.userData.v * 0.6, Math.max(0, qq * d.userData.up - qq * qq * d.userData.up * 1.1), z + Math.sin(d.userData.a) * qq * d.userData.v * 0.6); d.material.opacity = 1 - qq; });
        RIP.forEach((r, k) => { const qq = (q * 0.6 + k * 0.25) % 1; r.visible = true; r.position.set(x, 0.05, z); r.scale.setScalar(0.3 + qq * 3); r.material.opacity = 1 - qq; }); } }
      if (s.skip) { const [x0, z0, at] = s.skip; const q = clamp((u - at) / 1.6, 0, 1); if (q > 0 && q < 1) { stone.visible = true; const hop = Math.abs(Math.sin(q * Math.PI * 4)) * 0.5 * (1 - q); stone.position.set(x0 - q * 1.5, 0.08 + hop, z0 - q * 8); }
        if (q > 0) RIP.forEach((r, k) => { const tk = at + k * 0.4; const qq = clamp((u - tk) / 0.9, 0, 1); r.visible = u > tk && qq < 1; r.position.set(x0 - (k + 1) / 4 * 1.5, 0.05, z0 - (k + 1) / 4 * 8 * 0.9); r.scale.setScalar(0.2 + qq * 1.2); r.material.opacity = 1 - qq; }); }
      if (s.piles) s.piles.forEach((p, k) => { piles[k].visible = true; piles[k].position.set(...p); });
      if (s.note) { noteS.visible = true; noteS.position.set(...s.note[0]); noteS.rotation.set(s.note[1] || 0, s.note[2] || 0, 0); noteS.userData.set(s.note[3]); }
      if (s.note2) { noteS2.visible = true; noteS2.position.set(...s.note2[0]); noteS2.rotation.set(s.note2[1] || 0, s.note2[2] || 0, 0); noteS2.userData.set(s.note2[3]); }
      if (s.twoCats) { [cat, cat2].forEach((c, k) => { c.visible = true; c.position.set(s.twoCats[0] + k * 1.1, s.twoCats[1], s.twoCats[2] + k * 0.4); c.rotation.set(0, 0.6 - k * 0.9, Math.PI); c.scale.setScalar(0.9); }); cat.userData.tl.rotation.z = Math.sin(t * 5) * 0.4; }
      if (s.twoTeeth) { [teeth, teeth2].forEach((tt, k) => { tt.visible = true; tt.position.set(s.twoTeeth[0] + k * 0.45, s.twoTeeth[1] + Math.abs(Math.sin(t * 4 + k)) * 0.06, s.twoTeeth[2]); tt.rotation.set(0, 0.3, 0); tt.scale.setScalar(1.6); }); }
      if (s.dog31) { dog.visible = true; const [x, z, ry] = s.dog31; dog.position.set(x, 0, z); dog.rotation.set(0, ry * D2R, 0); dog.userData.tail.rotation.y = Math.sin(t * 12) * 0.6; }
    }
    // ---- Video 32: Schatten ----
    { SHC.forEach((c) => (c.root.visible = false));
      if (s.shMeet) { SHC.forEach((c, i) => { const row = Math.floor(i / 6), col = i % 6; c.root.visible = true; c.root.scale.setScalar(1.18); c.root.position.set(-3.2 + col * 1.3 + (row % 2) * 0.6, 0, -31.5 + row * 1.8); c.root.rotation.set(0, Math.PI, 0); pose(c, s.shMeet === "cheer" ? "cheer" : "idle", u + i * 0.4); }); }
      (s.cast || []).forEach(([name, x, z, r, ps, ex, o]) => { o = o || {}; const ch = A[name]; if (!ch || !ch.root.visible) return;
        if (o.peel) { const q = ease(clamp((u - o.peel[0]) / o.peel[1], 0, 1)); ch.root.rotation.set(-Math.PI / 2 * (1 - q), r * D2R, 0, "YXZ"); }
        if (o.flat) ch.root.rotation.set(-Math.PI / 2, r * D2R, 0, "YXZ"); });
    }
    // ---- Video 33: Bärte ----
    { stage.visible = !!s.stage; [bigSt, grSt, broom, beard, crown33].forEach((o) => (o.visible = false)); birdsSt.forEach((b) => (b.visible = false));
      const onHead = (obj, ch, x, y, z) => { ch.root.updateMatrixWorld(true); obj.visible = true; ch.head.localToWorld(obj.position.set(x, y, z)); ch.head.getWorldQuaternion(obj.quaternion); };
      (s.cast || []).forEach(([name, x, z, r, ps, ex, o]) => { o = o || {}; const ch = A[name]; if (!ch || !ch.root.visible) return;
        if (o.bigSt) { onHead(bigSt, ch, 0, 0.2, 0.42); if (o.stFall !== undefined && u >= o.stFall) { const q = u - o.stFall; bigSt.position.y -= Math.min(2.6, 4.9 * q * q); bigSt.rotateX(Math.min(1.4, q * 3)); }
          if (o.birds) birdsSt.forEach((b, k) => { b.visible = true; b.position.copy(bigSt.position).add(new THREE.Vector3(-0.5 + k * 0.5, 0.2 + Math.abs(Math.sin(t * 6 + k)) * 0.05, 0.12)); b.rotation.y = r * D2R + Math.sin(t * 2 + k) * 0.4; }); }
        if (o.grSt) onHead(grSt, ch, 0, 0.17, 0.33);
        if (o.broom) { onHead(broom, ch, -0.1, 0.18, 0.4); }
        if (o.beard) onHead(beard, ch, 0, 0.12, 0.33);
        if (o.crown) onHead(crown33, ch, 0, 0.78, 0);
        if (o.birdHead) { const b = birdsSt[0]; ch.root.updateMatrixWorld(true); b.visible = true; ch.head.localToWorld(b.position.set(0, 0.88, 0.05)); b.position.y += Math.abs(Math.sin(t * 5)) * 0.05; b.rotation.y = r * D2R; }
        if (o.birdFly) { const b = birdsSt[0]; const q = clamp(u / o.birdFly[2], 0, 1); b.visible = true; b.position.set(o.birdFly[0][0] + (o.birdFly[1][0] - o.birdFly[0][0]) * q, o.birdFly[0][1] + (o.birdFly[1][1] - o.birdFly[0][1]) * q + Math.sin(q * Math.PI) * 0.8, o.birdFly[0][2] + (o.birdFly[1][2] - o.birdFly[0][2]) * q); } });
    }
    // ---- Video 34: Pfeffer, Niesen, Tausch ----
    { PEP.forEach((p) => (p.visible = false)); SNZ.forEach((s2) => (s2.visible = false)); capT.visible = false; tuft.visible = false;
      if (s.pepper) { const [x, y, z, x2, y2, z2] = s.pepper; PEP.forEach((p) => { const q = (u * 0.9 + p.userData.o) % 1; p.visible = true; p.position.set(x + (x2 - x) * q + Math.cos(p.userData.a) * 0.2 * q, y + (y2 - y) * q + Math.sin(q * Math.PI) * 0.4, z + (z2 - z) * q + Math.sin(p.userData.a) * 0.2 * q); }); }
      if (s.sneeze) { const [x, y, z, ry, at] = s.sneeze; const q = u - at; if (q > 0 && q < 1.2) SNZ.forEach((sp) => { sp.visible = true; const a = ry * D2R + sp.userData.a; const d = q * sp.userData.v; sp.position.set(x + Math.sin(a) * d, y + sp.userData.up * d, z + Math.cos(a) * d); sp.scale.setScalar(0.3 + q * 0.8); sp.material.opacity = 1 - q / 1.2; }); }
      if (s.flash34 !== undefined) { const d = u - s.flash34; if (d >= 0 && d < 0.5) renderer.toneMappingExposure += 3 * (1 - d / 0.5); }
      if (s.tungCap && tung.visible) { tung.updateMatrixWorld(true); capT.visible = true; tung.localToWorld(capT.position.set(0, 4.95, 0.05)); tung.getWorldQuaternion(capT.quaternion); capT.scale.setScalar(tung.scale.x); }
      if (s.dogKev) { dog.visible = true; const [x, z, ry] = s.dogKev; dog.position.set(x, 0, z); dog.rotation.set(0, ry * D2R, 0); dog.userData.tail.rotation.y = Math.sin(t * 12) * 0.6; dog.updateMatrixWorld(true); tuft.visible = true; dog.localToWorld(tuft.position.set(0, 1.12, 0.55)); dog.getWorldQuaternion(tuft.quaternion); }
    }
    // ---- Video 35: Pizza-Mond ----
    { pizzaM.visible = false; pzGlow.visible = false; donutM.visible = false; phone35.visible = false; pbox.visible = false; slice.visible = false;
      const skyOn = s.m === "night" || s.m === "party" || c.m2 === "night";
      if (skyOn) moon.visible = false;
      if (skyOn && s.pizza !== undefined && s.pizza !== "dark") { if (s.pizza === "donut") { donutM.visible = true; donutM.lookAt(P[0], P[1], P[2]); } else { pizzaM.visible = true; pizzaM.material.map = PZT[s.pizza]; pizzaM.lookAt(P[0], P[1], P[2]); pzGlow.visible = true; pzGlow.position.copy(pizzaM.position); } }
      if (s.pizza === "dark") { scene.background = new THREE.Color(0x020204); stars.visible = false; }
      (s.cast || []).forEach(([name, x, z, r, ps, ex, o]) => { o = o || {}; const ch = A[name]; if (!ch || !ch.root.visible) return; ch.root.updateMatrixWorld(true);
        if (o.ph35) { phone35.visible = true; ch.armR.localToWorld(phone35.position.set(0, -0.95, 0.18)); phone35.rotation.set(-0.7, r * D2R + Math.PI, 0, "YXZ"); phS.userData.set(o.ph35 === "ok" && (o.okAt === undefined || u >= o.okAt) ? "ok" : "menu"); }
        if (o.slice) { slice.visible = true; ch.armR.localToWorld(slice.position.set(0, -1.0, 0.2)); slice.rotation.set(-0.3, r * D2R, Math.PI / 2); }
        if (o.boxHead) { pbox.visible = true; pbox.scale.setScalar(0.6); ch.root.localToWorld(pbox.position.set(0, (o.boxY || 5.4), 0.3)); pbox.rotation.set(0, r * D2R, 0); pbox.userData.lid.rotation.x = 0; pbox.userData.ig.intensity = 0; } });
      if (s.phoneShot) { phone35.visible = true; phone35.position.set(0.15, 1.65, 9.0); phone35.rotation.set(-0.1, 0, 0.05); phS.userData.set(s.phoneShot === "ok" && (s.okAt === undefined || u >= s.okAt) ? "ok" : "menu"); }
      if (s.pbox) { pbox.visible = true; pbox.scale.setScalar(1); pbox.position.set(s.pbox[0], s.pboxY || 0, s.pbox[1]); pbox.rotation.set(0, (s.pbox[2] || 0) * D2R, 0); const q = s.lidOpen !== undefined ? ease(clamp((u - s.lidOpen) / 0.8, 0, 1)) : 0; pbox.userData.lid.rotation.x = -q * 1.9; pbox.userData.ig.intensity = q * 30; }
    }
    // ---- Video 36: Geschenk, Wachsen ----
    { gift.visible = false; fishBowl.visible = false; confB.forEach((c2) => (c2.visible = false));
      if (s.gift) { gift.visible = true; const [x, y, z, ry] = s.gift; gift.position.set(x, y, z); gift.rotation.y = (ry || 0) * D2R; const q = s.giftOpen !== undefined ? ease(clamp((u - s.giftOpen) / 0.5, 0, 1)) : 0; gift.userData.lid.position.set(0, 0.7 + q * 0.9, -q * 0.4); gift.userData.lid.rotation.x = -q * 1.2;
        if (q > 0) confB.forEach((c2) => { c2.visible = true; const qq = (u - s.giftOpen) * 0.8 + c2.userData.o * 0.4; c2.position.set(x + Math.cos(c2.userData.a) * qq * 0.8, y + 0.8 + qq * 2 - qq * qq * 2.2, z + Math.sin(c2.userData.a) * qq * 0.8); c2.rotation.set(t * 4, t * 3, 0); }); }
      if (s.bowl) { fishBowl.visible = true; fishBowl.position.set(...s.bowl); fishBowl.userData.fish.position.set(Math.sin(t * 1.5) * 0.15, Math.sin(t * 2) * 0.05, Math.cos(t * 1.5) * 0.1); fishBowl.userData.fish.rotation.y = -t * 1.5 + Math.PI / 2; }
      if (s.tung) tung.position.y += s.tungY || 0;
      if (s.tung && s.tungGrow) { const [s0, s1, d] = s.tungGrow; const q = ease(clamp(u / d, 0, 1)); tung.scale.setScalar(s0 + (s1 - s0) * q); }
    }

    // ---- Video 37: Schuhkarton, Pullover, Keks, Wachsen/Schrumpfen ----
    { shoebox.visible = false; sweater.visible = false; cookie.visible = false;
      if (s.shoebox) { shoebox.visible = true; const [x, z, ry] = s.shoebox; shoebox.position.set(x, 0, z); shoebox.rotation.y = (ry || 0) * D2R; }
      if (s.sweater) { sweater.visible = true; const [x, y, z, ry] = s.sweater; sweater.position.set(x, y + Math.sin(t * 2) * 0.02, z); sweater.rotation.set(0, (ry || 0) * D2R, 0); }
      if (s.cookie) { cookie.visible = true; const [x, y, z, ry] = s.cookie; cookie.position.set(x, y, z); cookie.rotation.set(0, (ry || 0) * D2R, Math.sin(t * 2) * 0.2); }
      if (s.grow) for (const [nm, s0, s1, at, d] of s.grow) { const ch = A[nm]; if (!ch) continue; const q = ease(clamp((u - at) / d, 0, 1)); ch.root.scale.setScalar(s0 + (s1 - s0) * q); }
    }

    // ---- Video 38: Bogen, Regelbuch, Münzen ----
    { arch38.visible = false; book38.visible = false; coins38.forEach((c2) => (c2.visible = false));
      if (s.arch) { arch38.visible = true; const [x, z, ry] = s.arch; arch38.position.set(x, 0, z); arch38.rotation.y = (ry || 0) * D2R; }
      if (s.book) { book38.visible = true; const [x, y, z, rx, ry] = s.book; book38.position.set(x, y, z); book38.rotation.set((rx || 0) * D2R, (ry || 0) * D2R, 0, "YXZ"); }
      if (s.coins) { const [x, y, z] = s.coins; coins38.forEach((c2) => { c2.visible = true; const q = ((u * 0.9 + c2.userData.o) % 1); c2.position.set(x + Math.cos(c2.userData.a) * (0.2 + q * 0.6), y + q * 1.2 - q * q * 2.2, z + Math.sin(c2.userData.a) * (0.2 + q * 0.6)); c2.rotation.set(t * 5 + c2.userData.a, 0, t * 3); }); }
      if (s.grow) for (const [nm, s0, s1, at, d] of s.grow) { const ch = A[nm]; if (!ch) continue; const q = ease(clamp((u - at) / d, 0, 1)); ch.root.scale.setScalar(s0 + (s1 - s0) * q); }
    }

    // ---- Video 38 Teil 2 ----
    { trash38.visible = false;
      if (s.trash) { trash38.visible = true; const [x, z, h0, h1, d] = s.trash; const q = d ? ease(clamp(u / d, 0, 1)) : 1; const h = h0 + ((h1 === undefined ? h0 : h1) - h0) * q; trash38.position.set(x, 0, z); trash38.scale.set(0.4 + h * 0.6, h, 0.4 + h * 0.6); }
    }

    // ---- Video 39: Riesenbaby ----
    { const stM = ["day", "night", "dusk"].includes(s.m);
      if (stM) { scene.fog.near = s.fog ? s.fog[0] : 110; scene.fog.far = s.fog ? s.fog[1] : 650; }
      canvas.style.filter = s.grade || "";
      babyEx(s.baby || "sleep", t); bb39.position.set(0, PLY + 0.95 * BS + (s.baby === "sleep" || !s.baby ? Math.sin(t * 0.9) * 0.25 : 0), BZ - 6);
      bb39.rotation.set(s.baby === "cry" ? Math.sin(t * 7) * 0.02 : 0, s.babyRy || 0, s.baby === "laugh" ? Math.sin(t * 9) * 0.04 : 0);
      bArms[1].rotation.x = s.teddyUp ? -0.5 : 0; bigTeddy.position.y = s.teddyUp ? -0.55 : -0.95;
      falls.forEach((f) => (f.visible = !!s.falls)); wfTex.offset.y = t * 1.6;
      flood.visible = s.flood !== undefined; let FY = 0; if (flood.visible) { const fl = Array.isArray(s.flood) ? s.flood : [s.flood, s.flood, 1]; FY = fl[0] + (fl[1] - fl[0]) * ease(clamp(u / fl[2], 0, 1)); flood.position.y = FY; floodTex.offset.set(Math.sin(t * 0.7) * 0.05, t * 0.35); }
      pCars.forEach((c, k) => { const pc = s.pcars && s.pcars[k]; c.visible = !!pc; if (!pc) return; const [x, z, ry] = pc; c.position.set(x + (flood.visible ? Math.sin(t * 0.8 + k) * 0.4 : 0), flood.visible ? FY - 0.55 + Math.sin(t * 2 + k) * 0.12 : 0, z + (flood.visible ? u * 1.4 : 0)); c.rotation.set(flood.visible ? Math.sin(t * 1.7 + k) * 0.08 : 0, ry * D2R + (flood.visible ? u * 0.25 : 0), flood.visible ? Math.cos(t * 1.3 + k) * 0.08 : 0); });
      featherBell.visible = !!s.feather; if (s.feather) { const [x, y, z, ry] = s.feather; featherBell.position.set(x, y, z); featherBell.rotation.y = ry * D2R; featherBell.userData.f.rotation.z = Math.sin(t * 3) * 0.35; }
      fwSign.visible = !!s.fw; if (s.fw) { fwSign.position.set(s.fw[0], 0, s.fw[1]); fwSign.rotation.y = s.fw[2] * D2R; }
      birds39.visible = !!s.birds; if (s.birds) { const [x, y, z, ry] = s.birds; birds39.position.set(x, y, z); birds39.rotation.y = ry * D2R; birds39.children.forEach((b, k) => { if (k) b.rotation.z = Math.sin(t * 3 + k) * 0.15; }); }
      const at = (nm, fw, up) => { const ch = A[nm]; if (!ch || !ch.root.visible) return null; const ry = ch.root.rotation.y, sc = ch.root.scale.x; return [ch.root.position.x + Math.sin(ry) * fw * sc, ch.root.position.y + up * sc, ch.root.position.z + Math.cos(ry) * fw * sc, ry]; };
      fridge39.visible = false; if (s.fridge) { const p = at(s.fridge, 0.75, 1.55); if (p) { fridge39.visible = true; fridge39.position.set(p[0], p[1], p[2]); fridge39.rotation.y = p[3]; } }
      door39.visible = !!s.door; if (s.door) { door39.position.set(s.door[0], FY + 0.06 + Math.sin(t * 2) * 0.06, s.door[1] + u * 1.2); door39.rotation.set(Math.sin(t * 1.5) * 0.05, (s.door[2] || 0) * D2R + u * 0.2, Math.cos(t * 1.2) * 0.05); }
      if (s.catOn) { const p = at(s.catOn, 0.55, 1.35); if (p) { cat.visible = true; cat.position.set(p[0], p[1] - 0.35, p[2]); cat.rotation.set(0, p[3] + Math.PI / 2, 0); cat.scale.setScalar(0.8); } }
      myTeddy.visible = false; if (s.myTeddy) { const p = at(s.myTeddy[0], s.myTeddy[1] ? 0.2 : 0.55, s.myTeddy[1] ? 3.0 : 1.2); if (p) { myTeddy.visible = true; myTeddy.position.set(p[0], p[1], p[2]); myTeddy.rotation.y = p[3]; } }
      bus39.visible = false; if (s.bus) { bus39.visible = true; const [x0, y0, z0, x1, y1, z1, d] = s.bus; const q = clamp(u / d, 0, 1); bus39.position.set(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q + Math.sin(q * Math.PI) * 14, z0 + (z1 - z0) * q); bus39.rotation.set(q * 5, 0.4, q * 2); }
      shards.forEach((sh) => (sh.visible = false)); if (s.shatter !== undefined) { const q = u - s.shatter; if (q > 0 && q < 1.6) shards.forEach((sh) => { const d = sh.userData; sh.visible = true; sh.position.set(d.x - Math.sign(d.x) * q * d.v * 0.6, d.y + d.up * q - 4.9 * q * q * 0.6, d.z + Math.sin(d.a) * q); sh.rotation.set(t * 6 + d.a, t * 4, 0); }); }
      bigDrops.forEach((d) => (d.visible = false)); if (s.drops) { const [x, y, z] = s.drops; bigDrops.forEach((d, k) => { d.visible = true; const q = ((u * 0.55 + k * 0.21) % 1); d.position.set(x + (k - 2) * 5, y + 26 - q * 30, z + Math.sin(k * 3) * 4); }); }
    }

    // ---- Video 40: Großstadt, Zahlen, Regen, Geister ----
    { const cityOn = ["city", "cityN", "cityD"].includes(s.m); cityG.visible = cityOn; stad40.visible = s.m === "stad"; auct.visible = s.m === "auct"; inter40.visible = s.m === "inter";
      const nC = s.m === "cityN"; CBUILD.forEach((m) => (m.emissiveIntensity = nC ? 1.3 : 0)); CLAMPS.forEach((m) => (m.emissiveIntensity = nC ? 2.5 : 0)); auct.userData.spot.intensity = s.m === "auct" ? 500 : 0;
      canvas.style.filter = s.grade || ""; SCR40.forEach((m) => m.userData.set("a"));
      CARS.forEach((c) => { c.g.visible = cityOn && !s.noCars; const dir = c.lane > 0 ? -1 : 1; const z = 60 - (((c.o + t * c.v) % 320) + 320) % 320; c.g.position.set(c.lane, 0, dir > 0 ? z : -200 - z); c.g.rotation.y = dir > 0 ? Math.PI : 0; });
      const CR = (i) => CROWD[i % CROWD.length];
      const posOf = (tg) => { if (Array.isArray(tg)) return [tg[0], tg[1], tg[2], 1]; const ch = tg[0] === "c" && !A[tg] ? CR(+tg.slice(1)) : A[tg]; if (!ch || !ch.root.visible) return null; const sc = ch.root.scale.x; return [ch.root.position.x, ch.root.position.y + 3.55 * sc, ch.root.position.z, sc]; };
      TAGS.forEach((T) => (T.sp.visible = false)); (s.tags || []).forEach((tg, k) => { const [who, val, col, sz] = tg; const p = posOf(who); if (!p) return; const T = TAGS[k]; let txt;
        if (typeof val === "string") txt = val; else if (Array.isArray(val)) { const q = clamp(u / (val[2] || 1), 0, 1); const e = val[3] ? q * q * q : q; txt = fmtN(val[0] + (val[1] - val[0]) * e); } else txt = fmtN(val);
        drawTag(T, txt, col || "#FFFFFF"); T.sp.visible = true; const S0 = (sz || 1) * p[3]; T.sp.scale.set(1.9 * S0 * (txt.length > 8 ? 1.25 : 1), 0.6 * S0, 1); T.sp.position.set(p[0], p[1] + 0.15 * S0, p[2]); });
      sorryNote.visible = !!s.note; if (s.note) { sorryNote.position.set(s.note[0], s.note[1], s.note[2]); sorryNote.rotation.set(s.note[4] || 0, (s.note[3] || 0) * D2R, 0); }
      regBook.visible = !!s.reg; if (s.reg) { regBook.position.set(s.reg[0], s.reg[1], s.reg[2]); regBook.rotation.set(-0.2, (s.reg[3] || 0) * D2R, 0, "YXZ"); }
      jacket.visible = !!s.jacket; if (s.jacket) { jacket.position.set(s.jacket[0], 0, s.jacket[1]); jacket.rotation.y = (s.jacket[2] || 0) * D2R; }
      bundle.visible = false; if (s.bundle) { const ch = A[s.bundle]; if (ch && ch.root.visible) { const ry = ch.root.rotation.y; bundle.visible = true; bundle.position.set(ch.root.position.x + Math.sin(ry) * 0.45, ch.root.position.y + 1.45, ch.root.position.z + Math.cos(ry) * 0.45); bundle.rotation.set(0, ry + Math.PI / 2, 0.2); } }
      coffeeSplash.forEach((d) => (d.visible = false)); if (s.splash) { const [x, y, z, at] = s.splash; const q = u - (at || 0); if (q > 0 && q < 1.2) coffeeSplash.forEach((d) => { d.visible = true; d.position.set(x + Math.cos(d.userData.a) * q * d.userData.v, y + q * 2 - q * q * 4, z + Math.sin(d.userData.a) * q * d.userData.v); }); }
      rain40.visible = !!s.rain; if (s.rain) { const mm = new THREE.Matrix4(); RD40.forEach((r, i) => { const yy = ((r[1] - t * r[3]) % 16 + 16) % 16; mm.makeTranslation(P[0] + r[0], P[1] - 4 + yy, P[2] - 8 + r[2]); rain40.setMatrixAt(i, mm); }); rain40.instanceMatrix.needsUpdate = true; }
      ghostSet.forEach((nm) => { if (!s.ghost || s.ghost[0] !== nm) { A[nm].root.traverse((o) => { if (o.material && o.userData.g0) { o.material.transparent = o.userData.g0.tr; o.material.opacity = o.userData.g0.op; o.material.depthWrite = true; } }); ghostSet.delete(nm); } });
      if (s.ghost) { const [nm, o0, o1, d] = s.ghost; const op = o1 === undefined ? o0 : o0 + (o1 - o0) * clamp(u / (d || 1), 0, 1); ghostSet.add(nm); A[nm].root.traverse((o) => { if (o.material && !Array.isArray(o.material)) { if (!o.userData.g0) { o.material = o.material.clone(); o.userData.g0 = { tr: o.material.transparent, op: o.material.opacity }; } o.material.transparent = op < 0.99; o.material.opacity = op; o.material.depthWrite = op > 0.9; } }); }
    }

    // ---- Video 41: TV in TV ----
    { const lrOn = s.m === "lr" || s.m === "lrN"; lrG.visible = lrOn; phoneG.visible = s.m === "void";
      giantG.visible = !!s.giant; glass41.visible = !!s.giant || !!s.glassOnly; tvParts.back.visible = !s.giant && !s.glassOnly; gLight41.intensity = s.giant ? 900 : 0;
      tvLight41.intensity = lrOn ? (s.m === "lrN" ? 16 : 5) * (0.85 + 0.15 * Math.sin(t * 13) * Math.sin(t * 7)) : 0; lrLamp.intensity = lrOn ? (s.m === "lrN" ? 2.5 : 8) : 0; tvParts.win.material.color.set(s.m === "lrN" ? 0x101A3A : 0x9FD8FF);
      if (!s.tv && s.m !== "void") tvParts.scr.material.map = staticTex;
      const SCRP = [LX, 1.9, -5.6];
      pizzaS.visible = false; pizzaB.visible = false; coinS.visible = false; coinB.visible = false; car41.visible = false; heli.visible = false; thumb.visible = false; debris41.forEach((d) => (d.visible = false));
      if (s.pizzaIn) { const [x0, y0, z0] = s.pizzaIn; const q = ease(clamp((u - 0.2) / 0.9, 0, 1)); pizzaS.visible = true; pizzaS.position.set(x0 + (SCRP[0] - x0) * q, y0 + (SCRP[1] - y0) * q, z0 + (SCRP[2] + 0.1 - z0) * q); pizzaS.rotation.set(Math.PI / 2 * q, 0, 0); pizzaS.scale.setScalar(1 - q * 0.85); }
      if (s.coinIn) { const [x0, y0, z0] = s.coinIn; const q = ease(clamp((u - 0.1) / 0.6, 0, 1)); coinS.visible = true; coinS.position.set(x0 + (SCRP[0] - x0) * q, y0 + (SCRP[1] - y0) * q, z0 + (SCRP[2] + 0.1 - z0) * q); coinS.rotation.set(Math.PI / 2, 0, 0); coinS.scale.setScalar(1 - q * 0.8); }
      if (s.pizzaFall !== undefined) { const q = clamp((u - s.pizzaFall) / 0.45, 0, 1); pizzaB.visible = true; pizzaB.scale.setScalar(5); pizzaB.position.set(LX + 0.6, 4.6 + (1 - q * q) * 6 - q * q * 4.25, -1.4); pizzaB.rotation.set(0.12 * (1 - q), 0, 0.08);
        if (q > 0) debris41.forEach((d) => { d.visible = true; const w = (u - s.pizzaFall) * 0.9; d.position.set(LX + 0.6 + Math.cos(d.userData.a) * w * d.userData.v, Math.max(0.05, 4.5 - w * w * 9), -1.4 + Math.sin(d.userData.a) * w * d.userData.v); d.rotation.set(w * 5, w * 3, 0); }); }
      if (s.pizzaB) { pizzaB.visible = true; pizzaB.scale.setScalar(5); pizzaB.position.set(LX + 0.6, 0.35, -1.4); pizzaB.rotation.set(0, 0, 0.08); }
      if (s.coinFall) { const [x, z, at] = s.coinFall; const q = clamp((u - at) / 0.4, 0, 1); car41.visible = true; car41.position.set(x, 0, z); car41.rotation.y = Math.PI / 2; car41.scale.set(1, q >= 1 ? 0.28 : 1, 1); coinB.visible = true; coinB.position.set(x, 0.35 + (1 - q * q) * 30 + (q >= 1 ? 0.25 : 1.5 * (1 - q)), z); coinB.rotation.set(q >= 1 ? 0.05 : 0.4, 0, 0); }
      gold41.visible = !!s.gold;
      if (s.heli) { const [x, y, z, ry, sc, dx, dy, dz] = s.heli; heli.visible = true; const q = clamp(u / dur, 0, 1); heli.position.set(x + (dx || 0) * q, y + (dy || 0) * q + Math.sin(t * 3) * 0.02 * sc * 10, z + (dz || 0) * q); heli.rotation.set(0.12, ry * D2R, Math.sin(t * 2) * 0.05); heli.scale.setScalar(sc); heli.userData.rot.rotation.y = t * 40; }
      if (s.thumb) { const [y0, y1, d] = s.thumb; const q = ease(clamp(u / d, 0, 1)); thumb.visible = true; thumb.position.set(1.4, y0 + (y1 - y0) * q, 1.4); thumb.rotation.set(0.3, 0, -0.35); }
      phoneGlow41.intensity = s.m === "void" ? 60 : 0; phoneGlow2.intensity = s.m === "void" ? 90 : 0;
    }

    // ---- Video 42: Wetter-Regen ----
    { babyW.visible = false; wxG.visible = s.m === "wx"; wxL.intensity = s.m === "wx" ? 60 : 0; wxScr.userData.set(s.wx || "spag");
      rainUpdate42(s, u, t);
      plate42.visible = false; if (s.plate) { const nm = s.plate; let px, py, pz, ry; if (nm === "tung") { px = tung.position.x; pz = tung.position.z; ry = tung.rotation.y; const sc = tung.scale.x; py = tung.position.y + 1.6 * sc; px += Math.sin(ry) * 0.9 * sc; pz += Math.cos(ry) * 0.9 * sc; } else { const ch = A[nm]; if (ch && ch.root.visible) { ry = ch.root.rotation.y; px = ch.root.position.x + Math.sin(ry) * 0.5; py = ch.root.position.y + 1.3; pz = ch.root.position.z + Math.cos(ry) * 0.5; } }
        if (px !== undefined) { plate42.visible = true; plate42.position.set(px, py, pz); } }
      stack42.visible = !!s.stack; if (s.stack) stack42.position.set(...s.stack);
      hole42.visible = !!s.hole; if (s.hole) hole42.position.set(s.hole[0], 0, s.hole[1]);
      planks42.visible = !!s.planks; if (s.planks) { planks42.position.set(s.planks[0], s.planks[1], s.planks[2]); planks42.rotation.y = (s.planks[3] || 0) * D2R; }
      if (s.fridgeAt) { fridge39.visible = true; fridge39.position.set(s.fridgeAt[0], 0.95, s.fridgeAt[1]); fridge39.rotation.y = (s.fridgeAt[2] || 0) * D2R; }
    }

    // ---- Video 44: PS4 Kid ----
    { babyW.visible = false;
      const placeAt = (o, arr) => { if (!arr) { o.visible = false; return; } o.visible = true; o.position.set(arr[0], arr[1], arr[2]); o.rotation.set(0, (arr[3] || 0) * D2R, 0); if (arr[4]) o.scale.setScalar(arr[4]); else o.scale.setScalar(1); };
      placeAt(ps5L, s.ps5); placeAt(ps4M, s.ps4); placeAt(tv44, s.tv44); placeAt(pig, s.pig); placeAt(lemon44, s.lemon); if (s.lemon) lemon44.userData.sg.userData.set("a");
      tvL44.intensity = s.tv44 ? 6 : 0; if (s.tv44) tvL44.position.set(s.tv44[0], s.tv44[1], s.tv44[2] + 1.0);
      if (s.ps4 && s.shake44) ps4M.position.x += Math.sin(t * 60) * 0.02;
      pads44.forEach((p) => (p.visible = false)); (s.pads || []).forEach((nm, k) => { const ch = A[nm]; if (!ch || !ch.root.visible) return; const p = pads44[k]; const ry = ch.root.rotation.y, sc = ch.root.scale.x; p.visible = true; p.position.set(ch.root.position.x + Math.sin(ry) * 0.42 * sc, ch.root.position.y + 1.25 * sc, ch.root.position.z + Math.cos(ry) * 0.42 * sc); p.rotation.set(-0.5, ry, Math.sin(t * 9 + k) * 0.08); p.scale.setScalar(sc); });
      phone44.visible = false; phoneL44.intensity = 0; if (s.phone44) { const ch = A[s.phone44]; if (ch && ch.root.visible) { const ry = ch.root.rotation.y; phone44.visible = true; phone44.position.set(ch.root.position.x + Math.sin(ry) * 0.45, ch.root.position.y + 1.75, ch.root.position.z + Math.cos(ry) * 0.45); phone44.rotation.set(0.25, ry + Math.PI, 0); phoneL44.intensity = 4; phoneL44.position.set(ch.root.position.x + Math.sin(ry) * 0.7, ch.root.position.y + 2.0, ch.root.position.z + Math.cos(ry) * 0.7); } }
      smoke44.forEach((sm) => (sm.visible = false)); if (s.smoke) { const [x, y, z] = s.smoke; smoke44.forEach((sm) => { const q = (u * 0.7 + sm.userData.o) % 1; sm.visible = true; sm.position.set(x + Math.sin(sm.userData.a + q * 3) * 0.3 * q, y + q * 2.4, z + Math.cos(sm.userData.a) * 0.3 * q); sm.scale.setScalar(0.5 + q * 2.5); sm.material.opacity = 0.6 * (1 - q); }); }
      coins44.forEach((c) => (c.visible = false)); if (s.coins44 && s.pig) { const [x, y, z] = s.pig; const n = s.coins44; coins44.forEach((c, k) => { if (k >= n) return; const q = ((u * 1.2 + c.userData.o) % 1); c.visible = true; c.position.set(x, y + 0.45 + (1 - q) * 2.4, z); c.rotation.set(Math.PI / 2, 0, t * 6 + k); }); }
      if (s.faint) { const ch = A[s.faint]; if (ch && ch.root.visible) { const q = ease(clamp(u / 0.5, 0, 1)); ch.root.rotation.set(-q * Math.PI / 2, ch.root.rotation.y, 0, "YXZ"); ch.root.position.y += q * 0.25; } }
      if (s.game && tvParts && tvParts.scr) tvParts.scr.material.map = RTG.texture;
    }

    // ---- Video 45: Biscuit ----
    { const pl = (o, a) => { if (!a) { o.visible = false; return; } o.visible = true; o.position.set(a[0], a[1], a[2]); o.rotation.set(0, (a[3] || 0) * D2R, 0); o.scale.setScalar(a[4] || 1); };
      pl(tub45, s.tub); pl(vac45, s.vac); pl(wash45, s.wash); pl(bowl45, s.bowl); pl(bench45, s.bench); pl(plate45, s.plate);
      if (s.vac && s.vacOn) { vac45.position.x += Math.sin(t * 50) * 0.02; vac45.position.z += Math.sin(t * 1.3) * 0.6; }
      for (const k in D45) D45[k].visible = false;
      (s.dogs || []).forEach(([k, x, y, z, ry, p, o]) => { const g = D45[k]; o = o || {}; g.visible = true; let X = x, Z = z; if (o.to) { const q = ease(clamp(u / (o.dur || 1.5), 0, 1)); X = x + (o.to[0] - x) * q; Z = z + (o.to[1] - z) * q; }
        g.position.set(X, y, Z); g.rotation.set(0, ry * D2R, 0); poseDog45(g, p || "stand", t, o); if (o.inWash) { g.scale.setScalar(0.4); } else g.scale.setScalar(g.userData.sc);
        if (o.roll) g.rotation.z = o.roll; });
      sun45.visible = sunD45.visible = !!s.sunset; if (s.sunset) { sun45.position.set(...s.sunset); sunD45.position.set(...s.sunset); sunD45.lookAt(camera.position); }
      porchL45.intensity = s.porch ? 9 : 0; if (s.porch) porchL45.position.set(...s.porch); lamp45.intensity = s.lamp45 ? 5 : 0; if (s.lamp45) lamp45.position.set(...s.lamp45);
      stars45.forEach((sp) => (sp.visible = false)); if (s.zzz) { const [x, y, z] = s.zzz; stars45.forEach((sp, k) => { if (k > 2) return; const q = (u * 0.5 + k / 3) % 1; sp.visible = true; sp.position.set(x + q * 0.4, y + q * 0.9, z); sp.scale.setScalar(0.12 + q * 0.2); sp.material.opacity = 1 - q; }); }
      if (s.plateHand) { const ch = A[s.plateHand]; if (ch && ch.root.visible) { const ry = ch.root.rotation.y; plate45.visible = true; plate45.scale.setScalar(1); plate45.position.set(ch.root.position.x + Math.sin(ry) * 0.6, ch.root.position.y + 1.35, ch.root.position.z + Math.cos(ry) * 0.6); } }
      const dy = document.getElementById("day45"); if (s.day) { const fi = clamp(u / 0.35, 0, 1), fo = clamp((dur - u) / 0.35, 0, 1); dy.style.display = "block"; dy.textContent = s.day; dy.style.opacity = Math.min(fi, fo); dy.style.letterSpacing = (0.3 + u * 0.04) + "em"; } else dy.style.display = "none";
      if (s.flash) { canvas.style.filter = "sepia(0.75) contrast(1.08) brightness(1.04) saturate(0.9)"; }
    }

    // ---- Video 46: Zero ----
    { const pl = (o, a) => { if (!a) { o.visible = false; return; } o.visible = true; o.position.set(a[0], a[1], a[2]); o.rotation.set(0, (a[3] || 0) * D2R, 0); o.scale.setScalar(a[4] || 1); };
      pl(bowl46, s.fishbowl); pl(table46, s.table46); pl(mirror46, s.mirror); if (s.fishbowl) { const f = bowl46.userData.fish; f.position.x = Math.sin(t * 1.3) * 0.18; f.rotation.y = Math.cos(t * 1.3) > 0 ? 0 : Math.PI; }
      chick46.visible = false; if (s.chicken) { const ch = A[s.chicken]; if (ch && ch.root.visible) { chick46.visible = true; chick46.position.copy(ch.root.position); chick46.position.y += ch.head.position.y - 2.0 + 0; chick46.rotation.copy(ch.root.rotation); chick46.scale.copy(ch.root.scale); const fl = Math.sin(t * 16) * 0.5; chick46.userData["w-1"].rotation.z = -0.25 - Math.max(0, fl); chick46.userData["w1"].rotation.z = 0.25 + Math.max(0, fl); } }
      conf46.forEach((m) => (m.visible = false)); if (s.confetti) { const [x, y, z, r] = s.confetti; conf46.forEach((m) => { const d = m.userData, q = (u * 0.35 * d.s + d.o) % 1; m.visible = true; m.position.set(x + Math.cos(d.a) * d.r * r, y - q * y, z + Math.sin(d.a) * d.r * r); m.rotation.set(t * 3 * d.s, t * 2 + d.a, 0); }); }
      flash46.intensity = 0; if (s.flash46) { const ph = (u * 2.2) % 1; flash46.intensity = ph < 0.08 ? 60 : 0; flash46.position.set(...s.flash46); }
    }

    // ---- Video 47: Ich-Perspektive, Handy, Spion, Tür, Blitze, Overlays ----
    { const cm = c.m2 || s.m, pv = !!c.pov, peepOn = !!(c.peep || s.peep);
      if (!fp47.parent) { scene.add(camera); camera.add(fp47); }
      const fpo = c.fpUp !== undefined ? Object.assign({}, s.fp || {}, { up: c.fpUp }) : s.fp;
      fp47.visible = pv && !!fpo && !peepOn; fpGlow47.intensity = 0;
      if (fp47.visible) { phScr47.userData.set(fpo.k || "lock0"); let up = fpo.up || 0; if (Array.isArray(up)) up = up[0] + (up[1] - up[0]) * smooth((u - up[2]) / up[3]);
        const gv = fpo.give ? smooth(u / 0.5) : 0, arm = fp47.userData.arm;
        const lo = [0.19, -0.46, -0.5], hi = [0.03, -0.11, -0.36], gp = [-0.02, -0.06, -0.62];
        const pos = lo.map((v, k) => v + (hi[k] - v) * up).map((v, k) => v + (gp[k] - v) * gv);
        const wk = c.pov.walk ? Math.abs(Math.sin(u * 7.5)) * 0.012 : 0;
        arm.position.set(pos[0] + Math.sin(t * 1.3) * 0.004, pos[1] + Math.sin(t * 1.1) * 0.004 + wk, pos[2]);
        arm.rotation.set(-0.7 * (1 - up) - 0.06 * up, -0.3 * (1 - up) + 0.03 * up - gv * 0.4, 0.22 * (1 - up) + 0.04 * up);
        if (BUZZ47.some((b) => t >= b && t < b + 0.55)) { arm.position.x += Math.sin(t * 170) * 0.0035; arm.rotation.z += Math.sin(t * 140) * 0.03; }
        fpGlow47.intensity = (cm === "clo" || cm === "khDark") ? 0.8 + up * 1.4 : 0; }
      kph47.visible = false; kphL47.intensity = 0;
      if (s.kph) { const [key, who, md, sc] = s.kph; const ch = A[who]; if (ch && ch.root.visible) { kScr47.userData.set(key); ch.root.updateMatrixWorld(true);
        const hv = ch.head.getWorldPosition(new THREE.Vector3()); const dx = P[0] - hv.x, dz = P[2] - hv.z, dl = Math.hypot(dx, dz) || 1;
        kph47.visible = true; kph47.position.set(hv.x + dx / dl * 0.62, hv.y - 0.45, hv.z + dz / dl * 0.62); kph47.scale.setScalar(sc || 0.55);
        if (md === "show") kph47.lookAt(P[0], P[1], P[2]); else { kph47.rotation.set(-0.55, ch.root.rotation.y + Math.PI, 0, "YXZ"); }
        kphL47.position.set(hv.x + (P[0] - hv.x) * 0.15, hv.y + 0.5, hv.z + (P[2] - hv.z) * 0.15); kphL47.intensity = (cm === "clo" || cm === "khDark" || cm === "cityN") ? 4 : 1.5; } }
      const gkc = s.glowK ? A[s.glowK === 1 ? "kevin" : s.glowK] : null; if (gkc && gkc.root.visible) { gkc.root.updateMatrixWorld(true); const hp = gkc.root.localToWorld(tmpV.set(0, 1.6, 0.9)); kphL47.position.copy(hp); kphL47.intensity = 3.2; }
      PEEP47.style.display = peepOn ? "block" : "none";
      { let nn = 0, on = 0; NOTES47.forEach(([a, b, n]) => { if (t >= a && t < b) { nn = n; on = a; } });
        if (nn) { NOTE47.style.display = "block"; if (NOTE47.dataset.n !== String(nn)) { NOTE47.dataset.n = String(nn); NOTE47.querySelector(".nr").textContent = "RULE " + nn; NOTE47.querySelector(".nt").textContent = RULES47[nn - 1]; NOTE47.classList.toggle("red", nn === 4); NOTE47.classList.toggle("msg", nn === 7); NOTE47.querySelector(".nh span").textContent = nn === 7 ? "\u25CF MESSAGES" : "\u25CF UNKNOWN NUMBER"; if (nn === 7) NOTE47.querySelector(".nr").textContent = "KEVIN"; }
          const q = clamp((t - on) / 0.28, 0, 1); NOTE47.style.transform = `translateY(${(1 - outBack(q)) * -260}px)`; } else NOTE47.style.display = "none"; }
      PART47.style.display = t > 0.2 && t < 4.4 ? "block" : "none";
      { const q = clamp((t - CHOICE47) / 0.45, 0, 1); CHO47.style.display = q > 0 ? "flex" : "none"; if (q > 0) { CHO47.style.opacity = q; CHO47.querySelector(".cc").style.transform = `scale(${0.7 + 0.3 * outBack(q)})`; } }
      // Tür, Knauf, Klopfen, Schrank
      KHL.door.rotation.y = s.door47 ? (s.door47.length > 2 ? s.door47[0] + (s.door47[1] - s.door47[0]) * smooth((u - s.door47[2]) / s.door47[3]) : s.door47[0]) : 0;
      KHL.doorL.intensity = KHL.door.rotation.y < -0.2 ? 16 : 0; KHL.door.position.z = -5.1; if (KNOCK47.some((k) => t >= k && t < k + 0.14)) KHL.door.position.z = -5.1 + Math.sin(t * 120) * 0.012;
      KHL.knob.rotation.z = c.knob47 ? Math.sin(t * 26) * 0.45 : 0;
      const rat = s.rattle47 !== undefined && u >= s.rattle47; KHL.cKnob.rotation.x = rat ? Math.sin(t * 34) * 0.6 : 0; KHL.cKnobIn.rotation.x = KHL.cKnob.rotation.x; KHL.cKnobIn.position.y = 1.45 + (rat ? Math.sin(t * 34) * 0.01 : 0);
      { const kq = s.kick48 === undefined ? 0 : s.kick48 < 0 ? 1 : smooth((u - s.kick48) / 0.22); KHL.slats.forEach((d, k) => { const sd = k === 0 ? -1 : 1; d.position.set(0.03 - kq * 1.5 + (rat ? Math.sin(t * 47 + k) * 0.008 : 0), 0, sd * (0.5 + kq * 0.7)); d.rotation.set(0, sd * kq * 1.45, sd * kq * 0.12); }); }
      hStreaks48.forEach((st) => { const q = (t * st.userData.sp + st.userData.o) % 1; st.position.y = 4.2 - q * 4.4; });
      KHL.streaks.forEach((st) => { const q = (t * st.userData.sp + st.userData.o) % 1; st.position.y = 3.05 - q * 1.6; });
      podium47.visible = !!s.podium; if (s.podium) podium47.position.set(s.podium[0], 0, s.podium[1]);
      dogHat47.visible = false; if (s.dogHat && D45[s.dogHat].visible) { const hd = D45[s.dogHat].userData.hd; hd.updateMatrixWorld(true); hd.getWorldPosition(tmpV); dogHat47.visible = true; dogHat47.position.set(tmpV.x, tmpV.y + 0.36, tmpV.z); dogHat47.rotation.set(0, Math.sin(t * 2) * 0.1, 0.12); }
      let fk = 0; FLASH47.forEach((f) => { const d = t - f; if (d >= 0 && d < 0.45) fk = Math.max(fk, d < 0.07 || (d > 0.14 && d < 0.2) ? 1 : 0.25 * (1 - d / 0.45)); });
      KHL.flash.intensity = fk * 220; KHL.win.material.color.set(fk > 0.5 ? 0xDDE8FF : 0x15203A); if (fk && cm === "porch") hemi.intensity += fk * 1.6;
      if (fk && cm === "clo") hemi.intensity += fk * 0.5; if (fk && (cm === "cityN" || cm === "hospN")) hemi.intensity += fk * 1.4; if (fk && cm === "hosp47") hL48.intensity += fk * 160;
      GRADE47 = (s.grade || (cm === "clo" ? "saturate(0.7) contrast(1.1) brightness(1.05)" : cm === "khDark" ? "saturate(0.8) contrast(1.05)" : (cm === "porch" || cm === "hospN") ? "saturate(0.85) contrast(1.08)" : cm === "cityN" ? "saturate(0.8) contrast(1.1) brightness(0.92)" : cm === "hosp47" ? "saturate(1.05)" : cm === "kh" ? "saturate(1.08)" : ""))
        + (whip47 > 0.05 ? ` blur(${(whip47 * 7).toFixed(1)}px)` : "") + (t >= CHOICE47 ? ` blur(${(9 * clamp((t - CHOICE47) / 0.45, 0, 1)).toFixed(1)}px) brightness(${(1 - 0.5 * clamp((t - CHOICE47) / 0.45, 0, 1)).toFixed(2)})` : "");
    }
    // ---- Video 25: Bens Licht, Strahl, Uhr, EKG ----
    { const beat = s.pulse ? (() => { const ph = (t * s.pulse) % 1; return 0.72 + 0.28 * (Math.exp(-((ph - 0.1) ** 2) / 0.003) + 0.6 * Math.exp(-((ph - 0.28) ** 2) / 0.003)); })() : 1;
      benL.intensity = 0; benFlare.visible = false; thinBeam.visible = false; redLamp.visible = false;
      if (mainCh) { mainCh.root.updateMatrixWorld(true); const lp = mainCh.lamp.getWorldPosition(new THREE.Vector3()); mainCh.lamp.scale.setScalar(beat);
        benL.position.copy(lp); benL.intensity = mainLv * 1.6 * beat; benFlare.visible = true; benFlare.position.copy(lp); benFlare.scale.setScalar(mainLv * 0.26 * beat); benFlare.material.opacity = 0.6;
        if (s.beam25 && u >= (s.beam25.from || 0)) { const to = s.beam25.to ? new THREE.Vector3(...s.beam25.to) : lp.clone().add(new THREE.Vector3(...s.beam25.dir).multiplyScalar(80)); const q = clamp((u - (s.beam25.from || 0)) / 0.5, 0, 1);
          thinBeam.visible = true; const d = to.clone().sub(lp); const L = d.length() * q; thinBeam.position.copy(lp); thinBeam.scale.set(1, Math.max(0.01, L), 1); thinBeam.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), d.normalize()); thinBeam.material.opacity = 0.6 + 0.35 * beat; }
        if (redAt !== null && (redAt < 5 ? u >= redAt : t >= redAt)) { redLamp.visible = true; redLamp.position.copy(lp).add(new THREE.Vector3(0.9, 0.1, 0)); const q = clamp(((redAt < 5 ? u - redAt : t - redAt)) / 0.3, 0, 1); redLamp.scale.setScalar(outBack(q) * (1 + 0.08 * Math.sin(t * 8))); } }
      if (s.beamNorth) { thinBeam.visible = true; const lp = new THREE.Vector3(-6, 7, 10), d = new THREE.Vector3(0.05, 0, -1); thinBeam.position.copy(lp); thinBeam.scale.set(1, 90, 1); thinBeam.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), d.normalize()); thinBeam.material.opacity = 0.9; }
      clockR.userData.set(s.clock || (s.clock312 ? "312" : "300")); ecgScr.userData.set(((t * (s.pulse || 1.2)) % 1).toFixed(2));
      if (c.eyesOpen) A.mom.setEx("neutral");
    }
    // ---- Video 24: Mond, Strahl, Lampen, Sirenen, Polizei, Fenster ----
    { const mm = c.m2 || s.m, outdoor = mm === "night" || mm === "roof", night = mm === "night" || mm === "party";
      const mp = mm === "roof" ? MOONR : MOONP; moonM.visible = false; moonM.position.copy(mp); moonM.lookAt(P[0], P[1], P[2]);
      let key = s.moonKey || "sleep"; if (s.moonAt !== undefined) { const ta = s.moonAt > 5 ? s.moonAt : t0 + s.moonAt; if (t < ta) key = "sleep"; }
      if (s.moonClose && u >= s.moonClose[0] + s.moonClose[1] * 0.5) key = "sleep";
      moonM.userData.face.userData.set(key); moonM.userData.glow.material.opacity = key === "sleep" ? 0.5 : 1.0;
      moon2M.visible = false; if (s.moon2) { moon2M.position.set(mp.x - 90, 105, -190); moon2M.lookAt(P[0], P[1], P[2]); moon2M.userData.face.userData.set(s.moon2); }
      const to = new THREE.Vector3(0, 0, 0); let on = false, kk = 7;
      if (s.beam && outdoor) { on = true; const b = s.beam; if (b.to) to.set(...b.to); if (b.path) { const q = clamp(u / dur, 0, 1); to.set(...b.path[0]).lerp(new THREE.Vector3(...b.path[1]), q); }
        if (b.grow) { const q = clamp((u - b.grow[0]) / b.grow[1], 0, 1); to.copy(mp.clone().lerp(to, Math.max(0.02, q))); if (q < 1) kk = 0; } }
      if (s.beamFaint && outdoor) { on = true; to.set(RFX + 2, 0, 1); kk = 0; }
      setBeam(BEAM, on, mp, to, kk); BEAM.m.material.opacity = s.beamFaint ? 0.1 : 0.42;
      let ron = false; if (s.reflect && outdoor) { const q = clamp((u - s.reflect[0]) / s.reflect[1], 0, 1); if (q > 0) { ron = true; const fr = new THREE.Vector3(RFX, 0.6, 0); setBeam(BEAM2, true, fr, fr.clone().lerp(mp, q), 0); } } if (!ron) setBeam(BEAM2, false);
      const wm = s.win || (night ? "on" : "off");
      nightWins.forEach((w, k) => { let wo = wm === "on"; const fr = (k * 37 % 29) / 29; if (wm === "cover" || wm === "outProg") wo = fr > u / dur; w.emissive.set(0xFFC060);
        w.emissiveIntensity = wo && night ? 1.3 : 0; w.color.set(night ? (wo ? 0xFFD98A : 0x141822) : 0xFFD98A); });
      SIRENS.forEach((sr) => { const so = !!s.siren && night; sr.gl.visible = so; sr.pl.intensity = so ? 22 * (0.5 + 0.5 * Math.sin(t * 12)) : 0; sr.gl.material.opacity = so ? 0.35 + 0.65 * Math.abs(Math.sin(t * 6)) : 0; });
      const order = LP.map((l, k) => k).sort((a, b) => LP[b][1] - LP[a][1]); let burst = null;
      LGLOW.forEach((g2, k) => { let lo = night; if (s.lampsOut && night) { const rank = order.indexOf(k), tk = s.lampsOut[0] + rank * s.lampsOut[1]; if (u >= tk) { lo = false; if (u - tk < 0.6) burst = [g2.position.clone(), u - tk]; } } g2.visible = lo; lampLights[k].intensity = lo ? 25 : 0; });
      if (burst) { SPK.forEach((sp) => { const q = (burst[1] * 1.6 + sp.userData.o * 0.3) % 1; sp.visible = true; sp.position.set(burst[0].x + Math.cos(sp.userData.a) * q * sp.userData.v, burst[0].y + q * 1.0 - q * q * 2.2, burst[0].z + Math.sin(sp.userData.a) * q * sp.userData.v); sp.scale.setScalar(1.6 - q); }); }
      PC.forEach((pc, k) => { pc.visible = !!s.police && k < 2; if (!pc.visible) return; if (s.police === "parked") { pc.position.set(k ? -2.5 : 3, 0, k ? -12 : -4); pc.rotation.y = k ? -0.2 : 0.3; }
        else { pc.position.set(k ? -1.6 : 1.6, 0, k ? 14 - u * 9 : -18 + u * 9); pc.rotation.y = k ? Math.PI : 0; }
        const fl = Math.sin(t * 14) > 0; pc.userData.lr.intensity = fl ? 26 : 2; pc.userData.lb.intensity = fl ? 2 : 26; pc.userData.r.material.color.set(fl ? 0xFF4040 : 0x501010); pc.userData.b.material.color.set(fl ? 0x102050 : 0x4070FF); });
      SIL.forEach((m2) => { m2.visible = !!s.silh && night; m2.position.x = 6.86 + Math.sin(t * 9 + m2.position.z) * 0.0; m2.rotation.z = Math.sin(t * 7 + m2.position.y) * 0.08; });
      const dg = Array.isArray(s.doorGlow) ? smooth((u - s.doorGlow[0]) / s.doorGlow[1]) : (s.doorGlow || 0); shopDoorGlow.material.opacity = dg * 0.9; doorSpot.intensity = dg * 70;
      if (s.dogWall) dog.visible = true; if (s.dogWall) { dog.position.set(KX + 3.7, 0, -0.5); dog.rotation.set(0, Math.PI / 2, 0); dog.userData.tail.rotation.y = 0; }
      glasses.visible = !!s.glasses; glasses.position.set(KX + 0.8, 0.025, 0.6); glasses.rotation.y = 0.4;
      steam.forEach((st2) => { st2.visible = !!s.steam; if (s.steam) { const q = (u * 0.5 + st2.userData.o) % 1; st2.position.set(KX + 0.8 + Math.sin(q * 6 + st2.userData.o * 9) * 0.05, 0.05 + q * 0.5, 0.6); st2.scale.setScalar(0.1 + q * 0.2); st2.material.opacity = 0.25 * (1 - q); } });
      const nm = Array.isArray(s.mirrors) ? Math.round(s.mirrors[0] + (s.mirrors[1] - s.mirrors[0]) * clamp(u / dur, 0, 1)) : (s.mirrors || 0); RMIR.forEach((m2, k) => (m2.visible = k < nm));
      const hitOn = s.mirGlow && u >= s.mirGlow[0]; mirMat.emissiveIntensity = hitOn ? 1.8 : 0.25; roofFlash.intensity = hitOn && mm === "roof" ? 80 : 0;
      DUST.forEach((d) => { d.position.set(MSX + d.userData.x + Math.sin(t * 0.3 + d.userData.o * 9) * 0.3, d.userData.y + Math.sin(t * 0.5 + d.userData.o * 7) * 0.2, d.userData.z); });
      if (s.flashAt !== undefined) { const d = u - s.flashAt; if (d >= 0 && d < 0.5) renderer.toneMappingExposure += 2.5 * (1 - d / 0.5); }
    }
    camera.position.set(...P); look.set(...Tg); camera.fov = c.fov; camera.updateProjectionMatrix(); camera.lookAt(look);
    const roll = (c.roll || 0) + (((c.roll2 !== undefined ? c.roll2 : (c.roll || 0))) - (c.roll || 0)) * p; if (roll) camera.rotateZ(roll);
    if (s.beamLit) camFill.intensity = 30;
    placeCrowd(s.cr, u, s, t, P); crowd40(s, u, t);
    const sd = Math.max(16, Math.min(80, Math.hypot(P[0] - Tg[0], P[1] - Tg[1], P[2] - Tg[2]) * 0.9));
    Object.assign(sun.shadow.camera, { left: -sd, right: sd, top: sd, bottom: -sd, far: sd * 6 }); sun.shadow.camera.updateProjectionMatrix();
    sun.position.set(Tg[0] - sd * 0.6, Tg[1] + sd * 1.1, Tg[2] + sd * 0.7); sun.target.position.set(Tg[0], Tg[1], Tg[2]);
    if (s.m === "vday" || s.m === "vnight") petalUpdate(t);
    gamePass(s, t); if (s.tv || s.m === "void") tvRecurse(s, t); else studioPass(s);
    canvas.style.filter = GRADE47;
    renderer.render(scene, camera);
    if (s.lab) { v3.set(...s.lab[2]).project(camera); const on = v3.z < 1; lab.style.display = on ? "block" : "none";
      if (on) { labSpan.textContent = s.lab[0]; labSpan.style.color = LABCOL[s.lab[1]]; lab.style.left = clamp((v3.x + 1) / 2 * W, 300, W - 300) + "px";
        lab.style.top = clamp((1 - v3.y) / 2 * H, 330, 1050) + "px"; const q = clamp(u / 0.22, 0, 1); labSpan.style.transform = `scale(${0.4 + 0.6 * outBack(q)})`; labSpan.style.opacity = q > 0 ? 1 : 0; } }
    else lab.style.display = "none";
  }

  const st = { t: 0 };
  const tl = gsap.timeline({ paused: true });
  tl.to(st, { t: DUR, duration: DUR, ease: "none", onUpdate: () => render(st.t) }, 0);
  window.__timelines["world"] = tl;
  return Promise.all([document.fonts.load("80px Lilita"), shirtImgReady]).then(() => render(0));
}).catch((e) => { console.error("world build failed", e); throw e; });
"""


MARKS = re.findall(r"/\* (L\d+|T[\d.]+) \*/", WORLD_JS)
assert MARKS[0] == "L0", MARKS[:3]
LS = [0.0] + [round(LINES[int(m[1:])]["start"] - 0.06, 3) if m[0] == "L" else float(m[1:]) for m in MARKS[1:]]
assert LS == sorted(LS), [(m, x) for m, x in zip(MARKS, LS)]


def world_html():
    js = WORLD_JS.replace("__LS__", json.dumps(LS)).replace("__DUR__", str(TOTAL)).replace("__KW__", json.dumps(KW))
    return f"""<template>
  <style>
    @font-face {{ font-family: 'Lilita'; src: url('assets/LilitaOne-Regular.ttf') format('truetype'); }}
    #root {{ position:absolute; inset:0; background:#0B1030; }}
    #w-canvas {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; }}
    #day45 {{ position:absolute; display:none; left:0; right:0; top:640px; text-align:center; font-family:'DejaVu Sans',sans-serif; font-weight:300; font-size:112px; color:#FFF6E8; text-shadow:0 2px 18px rgba(0,0,0,0.45); }}
    #note47 {{ position:absolute; display:none; left:40px; right:40px; top:70px; background:rgba(16,16,24,0.95); border-radius:36px; padding:26px 36px 32px; border:4px solid rgba(255,210,63,0.75); box-shadow:0 14px 44px rgba(0,0,0,0.6); }}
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
    #lab {{ position:absolute; display:none; transform:translate(-50%,-50%); white-space:nowrap; }}
    #lab span {{ display:inline-block; font-family:'Lilita',sans-serif; font-size:76px; letter-spacing:0.01em;
      -webkit-text-stroke:12px #000; paint-order:stroke fill; text-shadow:0 6px 0 #000; }}
  </style>
  <div id="root" data-composition-id="world" data-width="{W}" data-height="{H}" data-duration="{fmt(TOTAL)}" data-layout-allow-overlap>
    <canvas id="w-canvas" width="{W}" height="{H}"></canvas>
    <div id="lab"><span>LABEL</span></div>
    <div id="day45"></div>
    <div id="peep47"></div>
    <div id="note47"><div class="nh"><span>&#9679; UNKNOWN NUMBER</span><span>now</span></div><div class="nr">RULE 1</div><div class="nt">text</div></div>
    <div id="part47"><div class="p1">PART 2</div><div class="p2">You chose: <b>TRUST RULE 4</b></div></div>
    <div id="cho47"><div class="cc"><div class="h">WHAT DO YOU DO?</div><div class="b g">OPEN THE DOOR</div><div class="or">OR</div><div class="b r">RUN AGAIN</div><div class="cm">Comment for <b>PART 3</b> &#8595;</div></div></div>
  </div>
  <script>
{js}
  </script>
</template>
"""


def captions_html():
    """Genau ein Wort pro Untertitel – Neon-Gelb, Lilita One, dicke Kontur (Referenz B/C). Markierte Wörter größer."""
    items = []
    for li, l in enumerate(LINES):
        marks = []
        for m in re.finditer(r"\{(\w):([^}]*)\}|([^{}\s]+)", l["show"]):
            marks += [False] * len(m.group(3).split()) if m.group(3) else [True] * len(m.group(2).split())
        for w, mk in zip(l["words"], marks):
            items.append((w["text"].strip(".,:;!?\"'"), w["start"], w["end"], mk, SPKS[li]))
    groups, js = [], []
    for i, (txt, s, e, mk, sp) in enumerate(items):
        nxt = items[i + 1][1] if i + 1 < len(items) else TOTAL
        end = min(nxt - 0.02, e + 0.45)
        st = max(0.03, s - 0.02)
        gid = f"wd{i}"
        cls = ("wd big" if mk else "wd") + " s" + sp
        groups.append(f'<div id="{gid}" class="clip {cls}" data-start="{fmt(st)}" data-duration="{fmt(max(0.08, end - st))}" data-track-index="1">'
                      f'<span>{txt}</span></div>')
        js.append(f'    tl.fromTo("#{gid} span", {{scale:0.82}}, {{scale:1, duration:0.1, ease:"back.out(3)"}}, {fmt(st)});')
    return f"""<template>
  <style>
    @font-face {{ font-family: 'Lilita'; src: url('assets/LilitaOne-Regular.ttf') format('truetype'); }}
    #root {{ position:absolute; inset:0; }}
    .wd {{ position:absolute; left:40px; right:40px; top:1290px; text-align:center; overflow:visible; }}
    .wd span {{ display:inline-block; font-family:'Lilita',sans-serif; font-size:100px; line-height:1; color:#E8FF3A;
      -webkit-text-stroke:18px #000; paint-order:stroke fill; text-shadow:0 7px 0 #000, 0 0 24px rgba(0,0,0,0.45); }}
    .wd.big span {{ font-size:122px; }}
    .wd.sK span {{ color:#5CE1FF; }} .wd.sM span {{ color:#FF7AB8; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{chr(10).join('    ' + g for g in groups)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
    window.__timelines["captions"] = tl;
  </script>
</template>
"""


def line_word(i, prefix, n=1):
    k = 0
    for w in LINES[i]["words"]:
        if re.sub(r"[^\w'-]", "", w["text"]).lower().startswith(prefix.lower()):
            k += 1
            if k == n:
                return w["start"]
    raise KeyError((i, prefix))


# Ton: Handy-Pings, Licht-Klick, Karte; Klopfen/Vibration/Klingeln/Regen/Donner kommen als fx47.wav (synthetisch)
SFX = []
for t, f, v in [(29.45, "notification.mp3", 0.09), (46.65, "notification.mp3", 0.09), (100.1, "notification.mp3", 0.1),
                (8.85, "impact-bass-2.mp3", 0.07), (84.6, "glitch-1.mp3", 0.05), (88.9, "impact-bass-1.mp3", 0.05), (103.3, "pop.mp3", 0.08), (103.35, "impact-bass-1.mp3", 0.07)]:
    SFX.append((round(t, 3), f, v))


def write():
    comp = HERE / "compositions"
    comp.mkdir(exist_ok=True)
    (comp / "world.html").write_text(world_html())
    (comp / "captions.html").write_text(captions_html())
    (HERE / "assets" / "sfx").mkdir(parents=True, exist_ok=True)
    audio = []
    if (HERE / "assets" / "voice.wav").exists():
        audio.append('      <audio id="voice" class="clip" src="assets/voice.wav" data-start="0" data-track-index="10" data-volume="1"></audio>')
    music = HERE / "assets" / "source" / "music-base.wav"
    if music.exists():
        fade = TOTAL - 2.5
        import subprocess
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(music), "-t", str(TOTAL), "-af",
                        f"afade=t=in:d=0.4,afade=t=out:st={fade}:d=2.5,loudnorm=I=-23:TP=-4:LRA=9", "-ar", "44100", str(HERE / "assets" / "music.wav")], check=True)
        audio.append(f'      <audio id="music" class="clip" src="assets/music.wav" data-start="0" data-duration="{fmt(TOTAL)}" data-track-index="9" data-volume="1"></audio>')
    if (HERE / "assets" / "fx47.wav").exists():
        audio.append(f'      <audio id="fx47" class="clip" src="assets/fx47.wav" data-start="0" data-duration="{fmt(TOTAL)}" data-track-index="8" data-volume="1"></audio>')
    for j, (t, f, vol) in enumerate(sorted(SFX)):
        (HERE / "assets" / "sfx" / f).write_bytes((SFX_ROOT / f).read_bytes())
        d = min(audio_len(SFX_ROOT / f), TOTAL - t)
        audio.append(f'      <audio id="sfx{j}" class="clip" src="assets/sfx/{f}" data-start="{fmt(t)}" data-duration="{fmt(d)}" '
                     f'data-track-index="{11 + j}" data-volume="{vol}"></audio>')
    hosts = ""
    for z, (cid, kind) in enumerate((("world", "graphics"), ("captions", "captions"))):
        hosts += (f'      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="0" '
                  f'data-duration="{fmt(TOTAL)}" data-track-index="{z + 1}" data-track-kind="{kind}" data-width="{W}" data-height="{H}" '
                  f'style="z-index:{z + 1}"></div>\n')
    (HERE / "index.html").write_text(f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>{TITLE}</title>
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: 'Lilita'; src: url('assets/LilitaOne-Regular.ttf') format('truetype'); }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:#0B1030; }}
      #root {{ position:relative; width:100%; height:100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{fmt(TOTAL)}" data-width="{W}" data-height="{H}">
{hosts}{chr(10).join(audio)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
    print("total", TOTAL, "shots", len(LS), "sfx", len(SFX))


if __name__ == "__main__":
    write()
