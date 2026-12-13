# Kamera-Regeln

Quelle: `analysis/cinematic/motion-ref-*.json` (optischer Fluss je Shot), `VERGLEICH-ALLE-REFERENZEN.md`.

## Gemessen (9 Referenzen)

| Klasse | Median | Spanne | Bedeutung |
|---|---|---|---|
| statisch | 56 % | 40–86 % | Grundton: ruhig, „beobachtend“ |
| Push-in | 25 % | 3–38 % | Hauptwerkzeug für Bedeutung |
| Tracking | 9 % | 4–21 % | Fahrten, Gänge |
| Handheld | ≈1 % | 0–1 % | fast nie |

Push-in-Geschwindigkeit gemessen 1–4 % Bildgröße/s. Typischer Hub 8–15 % über einen 3–6-s-Shot.

## Umsetzung
- Bibliothek: `presets/camera.json`. Im Plan `"cam": "push_reveal"` oder `{"preset": "...", "zoom1": 1.12}`.
- Die 2,5D-Kamera arbeitet auf 1,2×-Overscan-Plates. Der Tiefenpass erlaubt Parallaxe und DOF.
- Echte 3D-Bewegung (Bildfolge `anim` in Blender) nur, wenn Figuren oder Objekte sich bewegen müssen, z. B. `crew_walk`.

## Regeln
1. Pro Shot genau **eine** Bewegungsidee.
2. **Hook-Shot (0–3 s):** `push_reveal` mit Ease-out. Das Bild „kommt an“.
3. **Vor dem Twist:** `push_tension` (Ease-in), danach Musik-Drop und Stille.
4. **Fakten/Dialog:** `static_breath`. Totale Starre wirkt wie ein Standbild und KI-billig.
5. **Shake** nur gekoppelt an ein Ton-Ereignis.
6. **Blickrichtung:** Truck-Richtung = Bewegungsrichtung der Figur oder des Autos. Die 180°-Achse innerhalb einer Sequenz halten.
7. **Shot-Größen:** Masken-Close-ups 0,8–1,0 s im Stakkato. Totale für Ort und Zeit, mindestens 2,5 s.
