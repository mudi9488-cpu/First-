# STYLE BIBLE – „Nacht-Heist-Serie“ (abgeleitet aus 9 Referenzvideos)

Verbindlich für jede neue Folge. Alle Zahlen stammen aus Messungen (`analysis/*`). Wo etwas eine Einschätzung ist, steht das dabei. Maschinenlesbare Fassung: `.claude/skills/cinematic-video-director/presets/*.json`.

---

## 1. Format & Technik

| Merkmal | Referenz (gemessen) | Unser Standard |
|---|---|---|
| Auflösung | 576×1024 (TikTok-Re-Encode) | **1080×1920** (Master), 9:16 |
| Framerate | 30 fps CFR | **30 fps CFR** |
| Video | H.264, 365–855 kbit/s (stark komprimiert, Banding) | H.264 High, CRF 14 (Master) / CRF 19 + 10 Mbit/s max (Social) |
| Audio | AAC 44,1 kHz 128 kbit/s, fast mono | AAC 48 kHz 320 kbit/s, nahezu mono (Seite/Mitte < 0,05) |
| Farbraum | BT.709 | BT.709, Tags gesetzt |
| Länge | 21,6 s (Trailer) bis 94,8 s, Folgen 69–90 s + 4,2 s Plattform-Endcard | **75–95 s**, keine eigene Endcard |
| Lautheit | −17 bis −21 LUFS, Peak −5 bis −9 dBFS | **−14 LUFS, −1 dBTP** (plattformgerecht, Verhältnisse wie Referenz) |

## 2. Visueller Charakter

- **Realismusgrad:** stilisierte 3D-Game-Engine-Ästhetik. Die Autos sind nahezu fotoreal (Lack, Felgen, Licht). Die Umgebung ist blockhaft und reduziert: Gebäudequader mit Fensterraster, leere Straßen. Die Figuren sind bewusst detailarm.
- **Materialien:** nasser, spiegelnder Asphalt (Pfützen, Lichtreflexe), Metalllack mit Klarlack, matte Stoffe der Hoodies, emissive Fenster und Schilder.
- **Licht:** Nacht, wenige motivierte Quellen (Laternen-Natrium, Scheinwerfer, Blaulicht, Fensterlicht). Starkes **Bloom** an Scheinwerfern, deutliche **Schärfentiefe** (Hintergrund weich), kühle Schatten.
- **Atmosphäre:** leichter Dunst/Regen, Partikel nur bei Action (Funken, Trümmer), kein Lens-Flare-Kitsch.
- **Korn:** sehr leicht, durch die Kompression maskiert. Unser Korn liegt bei 0,018–0,022, luma-abhängig.
- **Schwächen der Referenz (nicht übernehmen):** Banding und Blockartefakte, matschige Texturen in Weitwinkeln, Clipping in Scheinwerfern (clip_share bis 3 %), statische Figuren ohne Gewichtsverlagerung.

## 3. Farbe – Szenenkategorien mit Paletten (gemessen, k-means über 242 Shots)

Farbtafel: `palettes.png` · Daten: `palettes.json`

| Kategorie | Shots | Luma Median (p10–p90) | Palette (Anteil absteigend) |
|---|---|---|---|
| **night_exterior** (Blau-Nacht) | 71 | 24,8 | `#04030C` `#060726` `#222B3B` `#4C5059` `#81878B` `#CFDCE0` Akzent `#1675C7` (Blaulicht) |
| **night_warm** (Natrium/Rücklicht) | 36 | 25,4 | `#040207` `#28201E` `#4B3E33` `#6D6967` `#CBAF98` Akzent `#E43113` (Rücklicht/Alarm) `#ECEFE5` |
| **interior_mid** (Halle, Bank) | 67 | 59,1 | `#06050C` `#625D64` `#222B3E` `#4A302E` `#9F969A` `#DED9D8` Akzent `#CC4F3C` |
| **bright** (Tag, Titel, Schnee) | 68 | 100,9 | `#110D14` `#6F676D` `#48393D` `#C0A8A7` `#998887` `#EEE5E3` Akzent `#A64845` |

**Regeln**
- Schwarzwert **p1 = 0,5–4** (Schwarz ist wirklich schwarz). Weiß **p99 = 200–240** (kein hartes Clipping).
- Kontrast (Luma-Std) **46–73**.
- Nacht-Shots: Blau > Rot (warmth_b−r = **+5 bis +18**). Innen-/Tag-Shots: neutral bis warm (−13 bis +4).
- **Einziger** Sättigungsakzent pro Bild: Rot (Rücklicht, Alarm, Logo) **oder** Blau (Blaulicht) **oder** das Cyan/Orange der Masken-LEDs.
- Grade-Presets: `night_blue`, `interior_dark`, `interior_cool`, `dawn_highway`, `hud_dark` (`presets/color-grading.json`).

## 4. Typografie (gemessen per Glyphen-IoU gegen Referenz-Crops)

| Element | Referenz | Unsere Schrift (OFL) | Stil |
|---|---|---|---|
| Serientitel | Antiqua-Versalien, gesperrt | **Cinzel 900** (IoU 0,608, bester Treffer) | Creme `#EDE3CC`, Goldlinie `#C9A45C`, „TEIL n“ gesperrt in Gold, y ≈ 300 px |
| Untertitel | humanistische Grotesk (Gill-Sans-artig) | **Lato Medium** (IoU 0,527, bester Treffer) | gesprochen `#FFFFFF`, kommend `#9A9A9A`, weicher Schatten, Mitte y = 1462 px (76 %), ≈ 54 px |
| A/B-Karte | goldene Kreise mit Serif-Buchstaben | Cinzel 900 + Cinzel 700 Labels | Kreis-Ø 184 px, Gold, Labels creme gesperrt |
| HUD | technische Sans/Mono | Rajdhani Bold / Share Tech Mono | Grün `#3FD07A`, Rot `#FF3B3B`, Cyan `#5FE3FF`, Bernstein `#FFB020` |

**Untertitel-Regeln:** Wort-für-Wort-Karaoke. Pro Phrase höchstens 30 Zeichen und 6 Wörter. Kein Emoji, keine Kontur, nur Schatten. Die Untertitel liegen immer im unteren Safe-Bereich (unterhalb 1300 px, oberhalb 1700 px).

## 5. Kamera (gemessen: Zeitanteile der Bewegungsklassen)

| Klasse | Anteil (Spanne über 9 Videos) | Einsatz |
|---|---|---|
| statisch | 40–86 % | Dialog, Fakten, Spannung |
| Push-in (langsam) | 3–39 % | Wichtige Sätze, Reveals, Bedrohung |
| 3D-Tracking | 0–21 % | Fahrten, Verfolgungen |
| Pan | 0–17 % | Raum zeigen |
| Shake | 0–10 % (nur Trailer/Action) | Aufprall, Explosion |

Typische Bewegung: **Push-in 1,00 → 1,08–1,15 über die Shot-Dauer**, Ease-out bei Reveals, Ease-in vor dem Twist. Nie gleichzeitig Zoom und schneller Schwenk. Bibliothek: `presets/camera.json`.

## 6. Schnitt (gemessen)

- Ø Shot **1,5–4,3 s** (Median 1,2–3,5 s), **13–36 Schnitte/min**.
- Kürzester Shot 0,23 s (Action), längster 16,7 s (Fahrt oder Erklärung).
- **Harte Schnitte**, keine Blenden. Akzente setzen Whoosh und Impact.
- Sprache läuft fast lückenlos über die Schnitte (Pausen-Median 0 s).
- Masken-Stakkato: drei Close-ups à 0,8–1,0 s.
- Stille (Musik-Drop) vor der Pointe.

## 7. Figuren-Stil (Serien-DNA, neue Figuren)

- Schwarze Hoodies mit tiefer Kapuze und gleichem Schnitt. **Die Maske ist das einzige Erkennungsmerkmal** und trägt den Farbakzent.
- Die Masken dürfen nie den Referenzmasken gleichen. Unsere Masken: **Origami** (Kuno, weiß-facettiert), **Signal** (Sol, orange Strick mit Cyan-LED-Augen), **Chrom** (Mara, verspiegelt mit Schlitzaugen). Siehe `characters/`.
- Proportionen leicht stilisiert, realistische Größe ≈ 1,75 m.

## 8. Ton (gemessen)

- **Musik:** D-Moll, Puls ≈ 161–167 BPM (Achtel auf Halbzeit 82 BPM). Getragene Fläche mit Obertonlinien, gleichmäßiger Puls, Bass-lastig (60–250 Hz ≈ 44–54 %).
- **Sprache:** Musik etwa 10 dB unter der Sprache. Erzähler: ruhiger Bariton, f0 ≈ 105–130 Hz, 131–172 Wörter/min. Figuren: tief und gedämpft, kurz.
- **Sounddesign:** Impacts (Sub) auf Reveals, Whooshes auf Masken-Schnitten, durchgehende leise Atmo. Stille als Werkzeug.
- Details: `analysis/music/`, `presets/music-profile.json`, `presets/audio-mixing.json`.
