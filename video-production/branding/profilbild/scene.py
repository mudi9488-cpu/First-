"""Profilbild „Aura“: KUNO, SOL, MARA – Low-Angle-Heldenpose, farbiges Gegenlicht je Figur, nasser Boden, Nebel.

Usage: python3 scene.py [profile]   → aura_raw.png (+ _depth.npy) in diesem Ordner. Danach post.py.
Quadratisch (TikTok-Profilbild wird rund beschnitten → Köpfe im mittleren Kreis halten).
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, "/home/user/First-/.claude/skills/cinematic-video-director/scripts")
import blender_kit as K  # noqa: E402
import bpy  # noqa: E402

HERE = Path(__file__).resolve().parent
prof = sys.argv[1] if len(sys.argv) > 1 else "hero"

# ------------------------------------------------ Posen (Gelenk-Offsets zum Stand-Skelett)
WIDE = {"hip_l": (0.12, 0, 0.92), "kn_l": (0.2, -0.03, 0.52), "an_l": (0.27, 0.02, 0.1), "to_l": (0.3, -0.12, 0.05),
        "hip_r": (-0.12, 0, 0.92), "kn_r": (-0.2, -0.03, 0.52), "an_r": (-0.27, 0.02, 0.1), "to_r": (-0.3, -0.12, 0.05)}
CROSSED = dict(WIDE, **{"el_l": (0.25, -0.14, 1.2), "wr_l": (-0.13, -0.24, 1.29),
                        "el_r": (-0.25, -0.15, 1.17), "wr_r": (0.12, -0.25, 1.24),
                        "neck": (0, -0.03, 1.55)})
FISTS = dict(WIDE, **{"el_l": (0.33, 0.03, 1.19), "wr_l": (0.38, -0.04, 0.95),
                      "el_r": (-0.33, 0.03, 1.19), "wr_r": (-0.38, -0.04, 0.95),
                      "neck": (0, -0.04, 1.54)})
POCKETS = dict(WIDE, **{"an_l": (0.2, 0.02, 0.1), "to_l": (0.22, -0.12, 0.05), "kn_l": (0.16, -0.02, 0.52),
                        "an_r": (-0.2, 0.02, 0.1), "to_r": (-0.22, -0.12, 0.05), "kn_r": (-0.16, -0.02, 0.52),
                        "el_l": (0.31, 0.06, 1.16), "wr_l": (0.16, -0.17, 1.0),
                        "el_r": (-0.31, 0.06, 1.16), "wr_r": (-0.16, -0.17, 1.0),
                        "neck": (0, -0.02, 1.56)})

K.reset()
K.world_night(color=(0.002, 0.003, 0.008), strength=1.0, fog=0.0)

# Boden: nasser Asphalt (Spiegelungen der Aura-Lichter)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 4, 0))
K.assign(bpy.context.object, K.wet_asphalt_material(wetness=0.95))

# Figuren: KUNO vorn Mitte, SOL links, MARA rechts (leicht nach hinten versetzt, zur Mitte gedreht)
K.figure("KUNO", loc=(0, 0, 0), pose=CROSSED, mask="origami")
K.figure("SOL", loc=(-0.78, 0.5, 0), rot_z=0.22, pose=FISTS, mask="signal")
K.figure("MARA", loc=(0.78, 0.5, 0), rot_z=-0.22, pose=POCKETS, mask="chrome")

# Aura = starkes farbiges Gegenlicht hinter jeder Figur (+ Bodenreflex), schwaches kaltes Frontlicht
K.area((0, 1.6, 1.4), (0, -1, 1.3), power=260, size=0.9, color=(0.85, 0.9, 1.0))      # KUNO: weiß-kühl
K.area((-0.95, 2.1, 1.3), (-0.6, -1, 1.3), power=330, size=0.9, color=(1.0, 0.35, 0.05))  # SOL: orange
K.area((0.95, 2.1, 1.3), (0.6, -1, 1.3), power=300, size=0.9, color=(0.25, 0.6, 1.0))    # MARA: eisblau
K.area((0, 3.5, 3.6), (0, 0, 1.0), power=160, size=4, color=(0.9, 0.1, 0.12))           # roter Kopf-Rand (VANTEK)
K.area((0, -3.0, 0.4), (0, 0, 1.3), power=14, size=3, color=(0.55, 0.65, 1.0))          # Fill von unten

K.area((0, -2.2, 2.2), (0, 0.3, 1.5), power=22, size=1.5, color=(1.0, 0.92, 0.85))  # Masken-Key (zeigt Gesichter)
K.camera((0, -4.3, 0.55), (0, 0.2, 1.12), lens=40, dof_dist=4.35, fstop=4.0)
K.setup_render(prof, width=1440, height=1440)
bpy.context.scene.cycles.volume_bounces = 1
K.render_still(HERE / "aura_raw.png", depth=True)
print("OK", HERE / "aura_raw.png")
