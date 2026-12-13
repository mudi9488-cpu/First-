# Video-Prompt-Vorlage (Bild→Video, optional)
Start-Frame = unsere Plate (`scenes/plates/<plate>.png`) – sie trägt Komposition, Licht, Figuren.
Prompt beschreibt NUR: {SUBJECT kurz}. Camera: {EINE Bewegung aus presets/camera.json}. Motion: subtle environmental motion only; characters keep identical masks and proportions. Duration {Shot-Dauer} s, 30 fps.
Danach: Ergebnis mit `analyze_motion.py` + Sichtprüfung (Masken-Identität, Morphing, Flackern) – schlechter als die 2,5D-Plate → verwerfen.
