# Prompts für externe Bild- und Video-Modelle (optional)

Die Standard-Pipeline rendert lokal (Blender). Externe Modelle sind ein **optionaler Upgrade-Pfad** und kosten Credits, deshalb nur mit Freigabe.
Vorlagen: `templates/image-prompt.md`, `templates/video-prompt.md`. `scripts/generate_prompts.py` erzeugt pro Shot einen Prompt aus `plan.json`.

## Aufbau (Reihenfolge = Gewicht)
Subject & Identität → Aussehen/Kleidung → Ausdruck/Körpersprache → Aktion → Umgebung → Tageszeit/Wetter → Licht (Richtung, Farbe) → Palette (HEX aus Style Bible) → Kamera (Winkel, Höhe, Objektiv, Bewegung) → DOF/Komposition → Material/Textur → Dauer, Start/End-Frame → Stil → Negativ.

## Serien-Stil-Block (immer anhängen)
> photoreal CG night thriller, wet asphalt reflections, sodium street lights and cold blue ambient, deep blacks with lifted shadows, single warm accent color, anamorphic-feel 35mm, shallow depth of field, subtle film grain, vertical 9:16 composition with subject in upper-middle third, no text

## Negativ-Block
> inconsistent character identity, deformed anatomy, extra fingers, missing limbs, distorted face, unnatural eyes, morphing, flickering, temporal inconsistency, floating objects, incorrect physics, texture instability, background warping, unintended camera shake, blurry details, compression artifacts, random text, logos, watermark, sudden style change

## Modellhinweise
- **Video (Kling, Veo, Runway, Wan …):** Unser Plate dient als Start-Frame. Nur **eine** Kamerabewegung pro Prompt (Begriffe aus `presets/camera.json`). 3–5 s. Bewegung klein halten, damit die Identität stabil bleibt.
- **Bild (FLUX und andere):** Zuerst das Character-Sheet als Referenz. Seed fixieren und Varianten in `prompts/log.jsonl` protokollieren.
- Erfolgreiche und fehlgeschlagene Prompts → `knowledge-base/LESSONS.md`.
