# Bild-Prompt-Vorlage (externe Modelle, optional)
Automatisch: `python3 scripts/generate_prompts.py <prod> --model flux`. Manuell in dieser Reihenfolge:

{SUBJECT}. {CHARACTER: Größe, Hoodie #030304, Maske (Bibel)}. Environment: {ORT}, {WETTER}. Lighting: {LICHTQUELLE, RICHTUNG, FARBE}, strong contrast, soft volumetric haze. Color palette: {5 HEX aus style-bible/palettes.json}, accent {AKZENT}. Camera: {EINSTELLUNG, HÖHE, OBJEKTIV}. {SERIEN-STIL-BLOCK}.
Negative: {NEGATIV-BLOCK aus references/prompt-engineering.md}
Seed: crc32(plate) – fest pro Plate. Referenzbild: characters/renders/sheet_<figur>.jpg
