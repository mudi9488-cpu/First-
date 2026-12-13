# plan.json – Schema (eine Folge)

```jsonc
{
  "series": "PROTOTYP", "part": 1, "fps": 30, "size": [1080, 1920], "target_duration": [80, 95],
  "cast": {                       // Rollen-ID -> Stimme (references/voice-profiles.md)
    "N":    {"name": "Erzähler", "engine": "piper", "model": "pavoque-low", "speed": 0.93, "fx": "narrator_v3"},
    "KUNO": {"engine": "coqui", "model": "tts_models/de/thorsten/vits", "speed": 1.02, "fx": "mask_deep", "pitch": -3}
  },
  "shots": [{
    "id": "s01",                  // eindeutig, sortiert
    "plate": "hall_cover_wide",   // scenes/plates/<plate>.png (+ _depth.npy) | hud_cameras | hud_radio | hud_monitor
    "plate_b": "…_on",            // optional: zweite Plate (Licht an) für "strobe": true oder Aufwach-Flackern ("b_at")
    "grade": "interior_dark",     // presets/color-grading.json
    "rain": true,                 // Regen-Overlay
    "cam": "push_reveal",         // presets/camera.json-Name ODER {"preset": …, Overrides} ODER {zoom0, zoom1, x0, x1, y0, y1, ease, shake}
    "lines": [{"who": "N", "text": "…", "say": "optionale Aussprache-Schreibung"}],
    "min_dur": 2.2, "tail": 0.0, "silence_after": 0.0,
    "overlays": [{"type": "title|spec|timer|alert|scan|welcome|document|choice|comment_cta", "at": 0.3 | "line:k", …}],
    "sfx": [{"id": "<presets/sfx-library.json>", "at": 0 | "line:k", "align": "next_cut"}],
    "music": "intro|pulse|main|drop|silence|swell|outro",   // Sektion ab diesem Shot
    "beat": "dramaturgische Funktion (Pflicht!)"
  }]
}
```
Regeln: jeder Shot hat `beat`; Plates höchstens 2× wiederverwenden; Overlay-Zahlen nicht zusätzlich sprechen.
