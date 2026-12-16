#!/usr/bin/env python3
"""PHASE 11b/12 – Bild: rendert jeden Shot der Timeline zu edit/shots/<id>.mp4 (gecacht), dann Concat.

Pro Shot (2,5D):  Plate -> DOF(Tiefe) -> Bloom -> Grade   (einmal je Plate, Plate-Auflösung)
                  pro Frame: (Blend plate_b: Strobe/Aufwachen) -> Kamera-Crop -> Regen -> Vignette -> Korn
                  -> Story-Overlays (Titel, HUD, Wahlkarte …)  [Untertitel NICHT: die kommen per ASS in render_final]
Anim-Shots (Bildfolge), HUD-Shots (prozedural, overlays.plate_*) laufen über denselben Weg.
Cache: Hash aus Shot-Spec + Timeline-Fenster + Plate-mtime + Code-Version -> nur geänderte Shots neu.

Usage: python3 render_video.py <prod_dir> [--only s01,s02] [--workers 3] [--force]
"""
import argparse
import hashlib
import json
import math
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import overlays as O  # noqa: E402
import post as P  # noqa: E402
from common import load_json, save_json  # noqa: E402

VERSION = "rv7"
W, H = 1080, 1920


# ---------------------------------------------------------------- Hilfen

_CAM = None


def resolve_cam(c):
    """plan-'cam' darf ein Preset-Name (presets/camera.json) oder ein Dict mit 'preset' + Overrides sein."""
    global _CAM
    if _CAM is None:
        _CAM = json.loads((Path(__file__).resolve().parents[1] / "presets/camera.json").read_text())
    if isinstance(c, str):
        c = {"preset": c}
    c = dict(c)
    if "preset" in c:
        base = {k: v for k, v in _CAM[c.pop("preset")].items() if k != "use"}
        base.update(c)
        c = base
    return c

def auto_focus(depth):
    if depth is None:
        return None
    h, w = depth.shape
    c = depth[int(h * 0.35):int(h * 0.65), int(w * 0.35):int(w * 0.65)]
    return float(np.median(c[c < 500])) if np.any(c < 500) else None


def prelook(img, depth, g, focus=None, aperture=1.0):
    if depth is not None and aperture > 0:
        f = focus or auto_focus(depth)
        if f:
            img = P.dof(img, depth, f, aperture)
    img = P.bloom(img, g.get("bloom_threshold", 0.72), g.get("bloom_strength", 0.5), tint=g.get("bloom_tint", (1, .95, .9)))
    return P.grade(img, g)


VIG = None


def finish(img, g, seed):
    global VIG
    if VIG is None:
        y, x = np.ogrid[:H, :W]
        r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        VIG = np.clip(r - 0.35, 0, 1) ** 1.6
    img = img * (1 - g.get("vignette", 0.35) * VIG)[..., None]
    return P.grain(img, g.get("grain", 0.02), seed=seed)


class Rain:
    """Regenschlieren in 2 Tiefenebenen, additiv; fällt schräg mit ~2400 px/s (nah) / 1300 px/s (fern)."""
    def __init__(self, seed=11):
        rng = np.random.default_rng(seed)
        self.layers = []
        for n, ln, a, speed, blur in ((520, (22, 48), 0.10, 1300, 0), (160, (70, 140), 0.16, 2600, 1)):
            tile = np.zeros((H * 2, W), np.float32)
            for _ in range(n * 2):
                x, y = rng.integers(0, W), rng.integers(0, H * 2)
                L = rng.integers(*ln)
                cv2.line(tile, (int(x), int(y)), (int(x - L * 0.12), int(y + L)), float(a * rng.uniform(0.5, 1.0)), 1 + blur, cv2.LINE_AA)
            if blur:
                tile = cv2.GaussianBlur(tile, (0, 0), 1.2)
            self.layers.append((tile, speed))

    def frame(self, t):
        out = np.zeros((H, W), np.float32)
        for tile, sp in self.layers:
            off = int(t * sp) % H
            out += tile[H - off: 2 * H - off] if off else tile[H:2 * H]
        return out


RAIN = None


def rain_add(img, t, strength=1.0):
    global RAIN
    if RAIN is None:
        RAIN = Rain()
    r = RAIN.frame(t)[..., None] * strength
    return img + r * np.array([0.75, 0.82, 0.95], np.float32)


def blend_weight(spec, t, dur):
    """0 = plate, 1 = plate_b. strobe: Blaulicht-Rhythmus (Doppelblitz ~1,6 Hz); sonst: Aufwachen der Scheinwerfer."""
    if spec.get("strobe"):
        ph = (t * 1.6) % 1.0
        a = math.exp(-((ph - 0.08) / 0.05) ** 2) + 0.8 * math.exp(-((ph - 0.28) / 0.05) ** 2)
        return min(1.0, 0.15 + a)
    at = spec.get("b_at", 0.45)
    if t < at:
        return 0.0
    u = (t - at) / 0.35
    flick = 1.0 if u > 1 else (0.4 + 0.6 * (math.sin(u * 40) > -0.3)) * u
    return float(np.clip(flick, 0, 1))


# ---------------------------------------------------------------- HUD-Plates
def cctv(img, label, t, rain=False):
    """Plate -> Überwachungsbild: entsättigt, grünlich, Zeilen, Rauschen, Zeitstempel."""
    g = cv2.cvtColor((np.clip(img, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    g = np.clip((g - 0.02) * 1.6, 0, 1)
    if rain:
        r = rain_add(np.zeros(g.shape + (3,), np.float32), t, 1.4)[..., 1] if g.shape == (H, W) else 0
        g = np.clip(g + r, 0, 1)
    rgb = np.stack([g * 0.82, g * 0.95, g * 0.85], -1)
    rgb[::3] *= 0.86
    return rgb


def hud_base(kind, t, shot, tl, plates_dir):
    from PIL import Image, ImageDraw
    if kind == "cameras":
        thumbs = []
        srcs = ["ext_factory", "hall_cover_wide", "hall_cover_close", "ext_factory", "hall_cover_wide", "car_side"]
        for k, nm in enumerate(srcs * 2):
            im = P.load_plate(plates_dir / f"{nm}.png")
            h, w = im.shape[:2]
            cx = [0.5, 0.3, 0.7, 0.45, 0.6, 0.5][k % 6]
            z = 1.0 + 0.4 * (k // 6)
            cw = int(w / z); ch = int(cw * 4 / 3)
            ch = min(ch, h)
            x0 = int(np.clip(cx * w - cw / 2, 0, w - cw)); y0 = int((h - ch) * 0.55)
            c = cv2.resize(im[y0:y0 + ch, x0:x0 + cw], (300, 400), interpolation=cv2.INTER_AREA)
            c = cctv(c, "", t)
            thumbs.append(Image.fromarray((np.clip(c * 1.3, 0, 1) * 255).astype(np.uint8)))
        loop_from = None
        lines = [x for x in tl["events"]["lines"] if x["key"].startswith(shot["id"] + "_")]
        if len(lines) >= 3:
            loop_from = lines[2]["start"] - shot["start"] + 0.6
        base = O.plate_cameras(thumbs, t, loop_from)
        return np.asarray(base.convert("RGB"), np.float32) / 255
    if kind == "radio":
        lines = shot["spec"].get("hud_lines")
        return np.asarray((O.plate_radio(t, tuple(lines)) if lines else O.plate_radio(t)).convert("RGB"), np.float32) / 255
    if kind == "monitor_rain":
        im = P.load_plate(plates_dir / "ext_factory.png")
        fr, _ = P.camera_crop(im, None, 0, {"zoom0": 1.25, "zoom1": 1.25, "y0": -0.02}, (W, H))
        c = cctv(fr, "", t, rain=True)
        pil = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
        d = ImageDraw.Draw(pil)
        d.text((60, 120), "CAM 03 · TOR 4", font=O.font("mono", 46), fill=(220, 230, 220, 255))
        d.text((60, 180), "02:14:%02d" % (37 + int(t)), font=O.font("mono", 46), fill=(220, 230, 220, 255))
        if int(t * 2) % 2 == 0:
            d.ellipse((W - 210, 132, W - 180, 162), fill=(255, 50, 50, 255))
        d.text((W - 170, 147), "LIVE", font=O.font("mono", 46), fill=(255, 80, 80, 255), anchor="lm")
        return np.asarray(pil.convert("RGB"), np.float32) / 255
    if kind == "map":
        return np.asarray(O.plate_map(t, shot["dur"]).convert("RGB"), np.float32) / 255
    if kind == "car_screen":
        return np.asarray(O.plate_car_screen(t, shot["spec"].get("hud_stage", 1)).convert("RGB"), np.float32) / 255
    if kind == "floorplan":
        return floorplan_hud(t, shot, plates_dir)
    raise ValueError(kind)


def floorplan_hud(t, shot, plates_dir):
    """Grundriss-HUD: Bauplan (scenes/textures/blueprint.png) hochkant, Scanlinie, Zähler, Warnmarken.
    hud_lines im Shot überschreiben die Beschriftung (max. 3 Zeilen)."""
    from PIL import Image, ImageDraw
    bp = Path(plates_dir).parent / "textures" / "blueprint.png"
    im = Image.open(bp).convert("RGB").rotate(90, expand=True)
    sc = max(W / im.width, H * 0.72 / im.height)
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    base = Image.new("RGB", (W, H), (3, 14, 26))
    oy = int(H * 0.25)  # oben Platz für Zeilen, unten frei für Untertitel
    base.paste(im, ((W - im.width) // 2, oy))
    a = np.asarray(base, np.float32) / 255
    y = int(oy + (t * 0.45 % 1.0) * im.height)  # Scanlinie
    band = np.exp(-((np.arange(H) - y) / 18.0) ** 2)[:, None, None]
    a = np.clip(a + band * np.array([0.1, 0.45, 0.6]), 0, 1)
    pil = Image.fromarray((a * 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(pil)
    lines = shot["spec"].get("hud_lines") or ["WACHEN · 12", "DRUCKSENSOREN · AKTIV", "GLAS · P8B"]
    d.text((60, 110), "HALVORSEN · GRUNDRISS", font=O.font("mono", 44), fill=(140, 225, 255, 255))
    for i, txt in enumerate(lines):
        if t > 0.35 + i * 0.6:
            col = (255, 110, 100, 255) if i == len(lines) - 1 else (230, 240, 245, 255)
            d.text((60, 200 + i * 66), "> " + txt, font=O.font("mono", 52), fill=col)
    if int(t * 2.5) % 2 == 0:  # blinkende Vitrinenmarke
        cx, cy = W // 2, oy + int(im.height * 0.5)
        d.ellipse((cx - 48, cy - 48, cx + 48, cy + 48), outline=(255, 80, 80, 255), width=6)
    return np.asarray(pil.convert("RGB"), np.float32) / 255


# ---------------------------------------------------------------- Story-Overlays
# Kanal-Branding liegt bewusst NICHT im öffentlichen Repo: video-production/branding/local/brand.json (gitignored)
_BF = Path("/home/user/First-/video-production/branding/local/brand.json")
BRAND = json.loads(_BF.read_text()) if _BF.exists() else {}

def timer_value(tl, t_abs):
    sh = {s["id"]: s for s in tl["shots"]}
    t0 = next((o["t"] for o in tl["events"]["overlays"] if o["type"] == "timer"), None)
    show = next((o for o in tl["events"]["overlays"] if o["type"] == "timer_show"), None)
    if t0 is None:
        return None
    v0 = next(o for o in tl["events"]["overlays"] if o["type"] == "timer")["from"]
    if show:
        t1 = sh[show["shot"]]["start"]
        rate = (v0 - show["value"]) / max(1e-3, t1 - t0)
        end = show["shot_end"]
    else:
        rate, end = 1.0, t0 + v0
    if t_abs < t0 or t_abs > end:
        return None
    return v0 - (t_abs - t0) * rate


def overlay_layers(tl, shot, t_abs):
    """Liste RGBA-PIL-Ebenen für den Zeitpunkt t_abs."""
    out = []
    for o in tl["events"]["overlays"]:
        if o["shot"] != shot["id"]:
            continue
        t = t_abs - o["t"]
        if t < 0:
            continue
        typ = o["type"]
        if typ == "title" and t < o.get("out", 2.6):
            out.append(O.title(o["series"], o["part"], t, o.get("out", 2.6)))
        elif typ == "spec":
            out.append(O.spec(o["title"].split(" · ")[0], o["sub"], t, o["shot_end"] - o["t"]))
        elif typ == "scan":
            out.append(O.scan(o["text"], t))
        elif typ == "welcome":
            out.append(O.welcome(o["text"], t))
        elif typ == "document":
            out.append(O.document(o["lines"], t))
        elif typ == "alert":
            out.append(O.alert(o["text"], t))
        elif typ == "choice":
            out.append(O.choice(o["a"], o["b"], t))
            if o.get("brand") and BRAND.get("endcard"):
                out.append(O.brand_header(BRAND["endcard"], t))
        elif typ == "comment_cta":
            out.append(O.comment_cta(t))
    v = timer_value(tl, t_abs)
    if v is not None:
        tm = next(o for o in tl["events"]["overlays"] if o["type"] == "timer")
        if shot["id"] == tm["shot"]:
            out.append(O.timer(v, t_abs - tm["t"], label=tm.get("label", "SCHLEIFE")))
        else:
            out.append(O.small_timer(v, 1.0))
    return out


def composite(rgb_u8, layers):
    if not layers:
        return rgb_u8
    from PIL import Image
    base = Image.fromarray(rgb_u8).convert("RGBA")
    for l in layers:
        base.alpha_composite(l)
    return np.asarray(base.convert("RGB"))


# ---------------------------------------------------------------- Shot-Renderer
def render_shot(args):
    prod, shot, tl, out_path = args
    prod = Path(prod)
    plates = prod / "scenes/plates"
    s = shot["spec"]
    g = dict(P.GRADES.get(s.get("grade", "night_blue"), {}))
    g.update(s.get("grade_overrides", {}))
    cam = resolve_cam(s.get("cam", {}))
    cam["dur"] = shot["dur"]
    n = shot["frames"]
    fps = tl["fps"]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "12",
                           "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                           str(out_path)], stdin=subprocess.PIPE)
    A = B = DA = None
    aperture = s.get("aperture", 1.0)
    if not s.get("hud") and not s.get("anim"):
        a = P.load_plate(plates / f"{s['plate']}.png")
        DA = P.load_depth(plates / f"{s['plate']}.png", a.shape)
        A = prelook(a, DA, g, s.get("focus"), aperture)
        if s.get("plate_b"):
            b = P.load_plate(plates / f"{s['plate_b']}.png")
            B = prelook(b, DA, g, s.get("focus"), aperture)
    for k in range(n):
        u = k / max(1, n - 1)
        tt = k / fps
        if s.get("hud"):
            img = hud_base(s["hud"], tt, shot, tl, plates)
            img = P.bloom(img, g.get("bloom_threshold", 0.6), g.get("bloom_strength", 0.6))
            fr, _ = P.camera_crop(img, None, u, cam, (W, H))
            fr = P.grade(fr, g) if len(g) > 3 else np.clip(fr, 0, 1)
        elif s.get("anim"):
            seq = sorted((plates / s["plate"]).glob("f_*.png"))
            idx = min(len(seq) - 1, int(tt * fps * s.get("anim_speed", 1.0)) + s.get("anim_offset", 0))
            a = P.load_plate(seq[idx])
            fr, _ = P.camera_crop(prelook(a, None, g, None, 0), None, u, cam, (W, H))
        else:
            img = A if B is None else A * (1 - blend_weight(s, tt, shot["dur"])) + B * blend_weight(s, tt, shot["dur"])
            fr, _ = P.camera_crop(img, DA, u, cam, (W, H))
        if s.get("rain"):
            fr = rain_add(fr, tt, 0.9)
        fr = finish(np.clip(fr, 0, 1), g, seed=hash(shot["id"]) % 1000 + k)
        u8 = P.to_u8(fr)
        u8 = composite(u8, overlay_layers(tl, shot, shot["start"] + tt))
        ff.stdin.write(np.ascontiguousarray(u8).tobytes())
    ff.stdin.close()
    ff.wait()
    return shot["id"], ff.returncode


SUBTITLE_ONLY = {"split_phrases", "subtitle"}  # werden erst in render_final (ASS) benutzt -> kein Shot-Re-Render


def code_fingerprint(path):
    """Quelltext ohne Funktionen, die das Shot-Bild nicht beeinflussen."""
    import ast
    src = path.read_text()
    tree = ast.parse(src)
    keep = [ast.get_source_segment(src, n) or "" for n in tree.body
            if not (isinstance(n, ast.FunctionDef) and n.name in SUBTITLE_ONLY)]
    return "\n".join(keep)


def shot_hash(prod, shot, tl):
    s = shot["spec"]
    h = hashlib.sha1()
    h.update(VERSION.encode())
    h.update(json.dumps(s, sort_keys=True).encode())
    h.update(json.dumps(resolve_cam(s.get("cam", {})), sort_keys=True).encode())
    h.update(f"{shot['start']:.3f}{shot['dur']:.3f}".encode())
    ovs = [o for o in tl["events"]["overlays"] if o.get("shot") == shot["id"]]  # nur eigene Overlays
    h.update(json.dumps(ovs, sort_keys=True).encode())
    for k in ("plate", "plate_b"):
        if s.get(k):
            p = Path(prod) / "scenes/plates" / f"{s[k]}.png"
            if p.exists():
                h.update(str(p.stat().st_mtime).encode())
    if s.get("anim"):  # Animationssequenz: Anzahl + jüngste Änderung, sonst bleibt ein halbfertiger Render im Cache
        seq = list((Path(prod) / "scenes/plates" / s["plate"]).glob("f_*.png"))
        h.update(f"{len(seq)}:{max((q.stat().st_mtime for q in seq), default=0)}".encode())
    for f in ("overlays.py", "post.py"):
        h.update(code_fingerprint(Path(__file__).parent / f).encode())
    h.update(json.dumps(P.GRADES.get(s.get("grade", ""), {}), sort_keys=True).encode())
    return h.hexdigest()[:12]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prod")
    ap.add_argument("--only")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    prod = Path(a.prod)
    tl = load_json(prod / "edit/timeline.json")
    sd = prod / "edit/shots"
    sd.mkdir(parents=True, exist_ok=True)
    cache_f = sd / "cache.json"
    cache = load_json(cache_f) if cache_f.exists() else {}
    jobs = []
    for sh in tl["shots"]:
        if a.only and sh["id"] not in a.only.split(","):
            continue
        hsh = shot_hash(prod, sh, tl)
        out = sd / f"{sh['id']}.mp4"
        if not a.force and cache.get(sh["id"]) == hsh and out.exists():
            continue
        jobs.append(((str(prod), sh, tl, out), hsh))
    print(f"{len(jobs)} Shots zu rendern")
    with ProcessPoolExecutor(a.workers) as ex:
        for (sid, rc), (_, hsh) in zip(ex.map(render_shot, [j[0] for j in jobs]), jobs):
            print(sid, "ok" if rc == 0 else f"FEHLER {rc}", flush=True)
            if rc == 0:
                cache[sid] = hsh
                save_json(cache, cache_f)
    # Concat (verlustfrei, gleiche Parameter) – nur wenn alle Shots vorliegen
    sd = sd.resolve()
    missing = [s["id"] for s in tl["shots"] if not (sd / f"{s['id']}.mp4").exists()]
    if missing:
        print("Concat übersprungen, fehlende Shots:", ",".join(missing))
        return
    lst = sd / "concat.txt"
    lst.write_text("".join(f"file '{sd / (s['id'] + '.mp4')}'\n" for s in tl["shots"]))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    str(prod / "edit/picture.mp4")], check=True)
    print("->", prod / "edit/picture.mp4")


if __name__ == "__main__":
    main()
