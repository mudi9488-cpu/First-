"""Charakter-Referenzblatt je Figur: Turnaround (vorn, 3/4, Seite, hinten) + Ganzkörper-Posen als
Emotionsträger (Masken-Figuren haben keine Mimik – Emotion läuft über Haltung, wie in der Referenz).
Gleiches Modell (blender_kit.figure) wie in jeder Szene -> Konsistenz per Konstruktion.

Usage: python3 character_sheet.py <kuno|sol|mara> [profile]  -> renders/sheet_<name>/*.png + sheet_<name>.jpg
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, "/home/user/First-/.claude/skills/cinematic-video-director/scripts")
import blender_kit as K  # noqa: E402
import bpy  # noqa: E402

CAST = {"kuno": "origami", "sol": "signal", "mara": "chrome"}
VIEWS = {"front": 0.0, "three_quarter": math.radians(35), "side": math.radians(90), "back": math.pi}
# Emotion -> Pose (Körpersprache); 'pose' muss in K.POSES existieren
EMOTIONS = {"neutral": "stand", "anspannung": "ready", "entschlossen": "point", "angst_deckung": "crouch", "fokus_beute": "bag"}
OUT = Path(__file__).resolve().parent / "renders"


def scene():
    K.reset()
    K.world_night((0.02, 0.022, 0.03), 1.0)
    bpy.ops.mesh.primitive_plane_add(size=30)
    K.assign(bpy.context.object, K.mat("studio_floor", (0.05, 0.05, 0.055), 0.6))
    K.area((-2.2, -2.6, 3.0), (0, 0, 1.0), power=380, size=3, color=(1.0, 0.95, 0.9))
    K.area((2.4, -1.5, 2.2), (0, 0, 1.0), power=160, size=3, color=(0.7, 0.8, 1.0))
    K.area((0, 2.8, 2.8), (0, 0, 1.4), power=420, size=2, color=(0.6, 0.7, 1.0))


def render(name, profile):
    mask = CAST[name]
    d = OUT / f"sheet_{name}"
    d.mkdir(parents=True, exist_ok=True)
    shots = []
    for v, rz in VIEWS.items():
        scene()
        K.figure(name, loc=(0, 0, 0), rot_z=rz, pose="stand", mask=mask)
        K.camera((0, -5.2, 1.0), (0, 0, 0.95), lens=40)
        K.setup_render(profile, width=720, height=1280)
        K.render_still(d / f"view_{v}.png", depth=False)
        shots.append(d / f"view_{v}.png")
    scene()
    K.figure(name, loc=(0, 0, 0), rot_z=0.25, pose="ready", mask=mask)
    K.camera((0.3, -1.45, 1.7), (0, 0, 1.62), lens=55)
    K.setup_render(profile, width=720, height=1280)
    K.render_still(d / "closeup.png", depth=False)
    shots.append(d / "closeup.png")
    for emo, pose in EMOTIONS.items():
        if pose not in K.POSES:
            continue
        scene()
        K.figure(name, loc=(0, 0, 0), rot_z=0.35, pose=pose, mask=mask, bag=(pose == "bag"))
        K.camera((0.9, -4.6, 1.1), (0, 0, 0.9), lens=40)
        K.setup_render(profile, width=720, height=1280)
        K.render_still(d / f"emo_{emo}.png", depth=False)
        shots.append(d / f"emo_{emo}.png")
    # Kontaktbogen
    from PIL import Image, ImageDraw, ImageFont
    w, h = 270, 480
    cols = 5
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * h + 60), (14, 14, 16))
    dr = ImageDraw.Draw(sheet)
    f = ImageFont.truetype("/home/user/First-/video-production/assets/fonts/Cinzel.ttf", 34)
    g = ImageFont.truetype("/home/user/First-/video-production/assets/fonts/Lato-Medium.ttf", 18)
    dr.text((14, 12), f"{name.upper()} · Maske {mask}", font=f, fill=(237, 227, 204))
    for k, p in enumerate(shots):
        im = Image.open(p).convert("RGB").resize((w, h))
        x, y = (k % cols) * w, 60 + (k // cols) * h
        sheet.paste(im, (x, y))
        dr.text((x + 8, y + h - 28), p.stem.replace("view_", "").replace("emo_", "emotion: "), font=g, fill=(230, 230, 230))
    sheet.save(OUT / f"sheet_{name}.jpg", quality=90)


if __name__ == "__main__":
    nm = sys.argv[1]
    prof = sys.argv[2] if len(sys.argv) > 2 else "draft"
    for n in (CAST if nm == "all" else [nm]):
        render(n, prof)
