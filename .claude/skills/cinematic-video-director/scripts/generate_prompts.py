#!/usr/bin/env python3
"""Shot-genaue Bild- und Video-Prompts für externe Generierungsmodelle (optionaler Upgrade-Pfad).

Baut je Shot aus plan.json + scenes/plates.json + Character-Bibel-Masken + Style-Bible-Palette + camera.json
einen strukturierten Prompt (Reihenfolge laut references/prompt-engineering.md) inkl. Negativ-Prompt.
Erzeugt KEINE Generierung (keine Kosten) – nur Dateien:
  <prod>/prompts/prompts.json   (maschinenlesbar, je Shot: image, video, negative, duration, start_frame)
  <prod>/prompts/prompts.md     (lesbar)

Aufruf: python3 generate_prompts.py <prod> [--model generic|kling|veo|flux]
"""
import argparse
import json
import zlib
from pathlib import Path

from common import load_json, save_json

SKILL = Path(__file__).resolve().parents[1]

STYLE = ("photoreal CG night thriller, glossy reflective surfaces, sodium practicals and cold blue ambient, "
         "deep blacks with slightly lifted shadows, one saturated accent color, anamorphic-feel 35mm, shallow depth of field, "
         "subtle film grain, vertical 9:16 composition with the subject in the upper-middle third, clean frame without text")
NEGATIVE = ("inconsistent character identity, deformed anatomy, extra fingers, missing limbs, distorted face, unnatural eyes, "
            "morphing, flickering, temporal inconsistency, floating objects, incorrect physics, texture instability, "
            "background warping, unintended camera shake, blurry details, compression artifacts, random text, logos, "
            "watermark, sudden style change, visible human face under the mask")
CHAR = {  # aus characters/CHARACTER-BIBLE.md – Identität nur über Maske, gleiche Silhouette
    "kuno": "KUNO: 1.75 m slim athletic figure, black hoodie #030304 with deep hood, faceted ivory origami mask #EBE8E0 with black triangle eyes and a centre fold",
    "sol": "SOL: 1.75 m slim athletic figure, black hoodie #030304 with deep hood, orange knitted mask #F2470A with black visor band and glowing cyan LED eye bar",
    "mara": "MARA: 1.75 m slim athletic figure, black hoodie #030304 with deep hood, mirror-chrome mask with narrow slit eyes, carries a small black tool bag",
}
GRADE = {  # Grade-Name -> Paletten-Kategorie der Style Bible
    "night_blue": "night_exterior", "night_warm": "night_warm", "interior_dark": "interior_mid", "bright": "bright",
}
CAM_WORDS = {
    "push_in": "slow push-in", "pull_out": "slow pull-out", "truck": "lateral tracking move", "static": "locked-off camera with subtle drift",
    "shake": "light handheld shake",
}
MODEL_HINT = {
    "generic": "",
    "kling": " Single continuous shot, one camera move only.",
    "veo": " Single shot, no cuts, no on-screen text, ambient audio off.",
    "flux": "",
}


def cam_phrase(cam):
    if isinstance(cam, str):
        cam = {"preset": cam}
    c = dict(cam)
    if "preset" in c:
        base = load_json(SKILL / "presets/camera.json")[c["preset"]]
        c = {**base, **c}
    z0, z1 = c.get("zoom0", 1.0), c.get("zoom1", 1.0)
    dx = c.get("x1", 0) - c.get("x0", 0)
    dy = c.get("y1", 0) - c.get("y0", 0)
    parts = []
    if z1 - z0 > 0.03:
        parts.append(CAM_WORDS["push_in"] + {"out": " that eases out", "in": " that accelerates"}.get(c.get("ease"), ""))
    elif z0 - z1 > 0.03:
        parts.append(CAM_WORDS["pull_out"])
    if abs(dx) > 0.02:
        parts.append(CAM_WORDS["truck"] + (" to the left" if dx < 0 else " to the right"))
    if abs(dy) > 0.02:
        parts.append("slight tilt " + ("up" if dy < 0 else "down"))
    if c.get("shake", 0) > 0.3:
        parts.append(CAM_WORDS["shake"])
    return ", ".join(parts) or CAM_WORDS["static"]


def palette(grade, pal):
    cat = GRADE.get(grade, "night_exterior")
    p = pal.get(cat) or {}
    cols = p.get("palette") or p.get("colors") or []
    hexes = [c["hex"] if isinstance(c, dict) else c for c in cols][:5]
    acc = p.get("accent")
    acc = acc.get("hex") if isinstance(acc, dict) else acc
    return cat, hexes, acc


def build(prod, model="generic"):
    plan = load_json(prod / "screenplay/plan.json")
    plates = load_json(prod / "scenes/plates.json")
    palf = prod.parents[1] / "style-bible/palettes.json"
    pal = load_json(palf) if palf.exists() else {}
    pal = pal.get("categories", pal)
    tl_f = prod / "edit/timeline.json"
    durs = {s["id"]: s["dur"] for s in load_json(tl_f)["shots"]} if tl_f.exists() else {}
    out = []
    for s in plan["shots"]:
        p = plates.get(s["plate"])
        if not p:  # HUD/Grafik-Shots werden lokal gebaut, kein Generierungs-Prompt
            out.append({"id": s["id"], "plate": s["plate"], "skip": "HUD/Grafik – lokal (overlays.py)"})
            continue
        cat, hexes, acc = palette(s.get("grade"), pal)
        chars = "; ".join(CHAR[c] for c in p.get("chars", []))
        weather = "" if "rain" in p["env"] else (", steady rain, wet surfaces" if s.get("rain") else ", faint haze")
        light = "blue-red police strobes alternating" if s.get("strobe") else "motivated practical lighting"
        image = ". ".join(x for x in [
            p["subject"], chars, f"Environment: {p['env']}{weather}",
            f"Lighting: {light}, strong contrast, soft volumetric haze",
            f"Color palette: {', '.join(hexes)}" + (f", accent {acc}" if acc else ""),
            f"Camera: {p['shot']}", STYLE] if x) + "."
        dur = round(durs.get(s["id"], 3.0), 2)
        # Video-Prompt: Start-Frame (unsere Plate) trägt das Bild -> Prompt beschreibt nur Subjekt + Bewegung + Konstanz
        video = (f"{p['subject']}. Camera: {cam_phrase(s.get('cam', {}))}. Motion: subtle environmental motion only (rain, haze, light flicker); "
                 f"characters keep identical masks and proportions throughout. Duration {dur} s, 30 fps." + MODEL_HINT.get(model, ""))
        out.append({"id": s["id"], "plate": s["plate"], "beat": s.get("beat", ""), "palette_category": cat,
                    "image": image, "video": video, "negative": NEGATIVE, "duration": dur,
                    "start_frame": f"scenes/plates/{s['plate']}.png", "seed": zlib.crc32(s["plate"].encode()) % 2**31,
                    "characters": p.get("chars", [])})
    d = prod / "prompts"
    d.mkdir(exist_ok=True)
    save_json({"model": model, "negative": NEGATIVE, "style": STYLE, "shots": out}, d / "prompts.json")
    md = [f"# Prompts – {plan.get('series')} Teil {plan.get('part')} (Modell: {model})", "",
          "> Automatisch aus plan.json + plates.json + Bibel/Style Bible. Generierung nur mit Freigabe (Kosten).", "",
          f"**Negativ (alle Shots):** {NEGATIVE}", ""]
    for o in out:
        md.append(f"## {o['id']} · {o['plate']}" + (f" · {o.get('beat')}" if o.get("beat") else ""))
        if o.get("skip"):
            md += [f"_{o['skip']}_", ""]
            continue
        md += [f"**Bild:** {o['image']}", "", f"**Video ({o['duration']} s, Start-Frame `{o['start_frame']}`):** {o['video']}", ""]
    (d / "prompts.md").write_text("\n".join(md), encoding="utf-8")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prod")
    ap.add_argument("--model", default="generic", choices=list(MODEL_HINT))
    a = ap.parse_args()
    out = build(Path(a.prod).resolve(), a.model)
    n = sum(1 for o in out if not o.get("skip"))
    print(f"{n} Shot-Prompts, {len(out) - n} HUD-Shots übersprungen -> prompts/prompts.(json|md)")


if __name__ == "__main__":
    main()
