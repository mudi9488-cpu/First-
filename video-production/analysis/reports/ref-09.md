# ref-09

> Gemessen = Zahlen aus den Skripten. Beobachtet/Vermutung ist im Text markiert.

## Technik (gemessen)

| Eigenschaft | Wert |
|---|---|
| Dauer | 85.467 s |
| Auflösung | 576×1024 (9:16) |
| Framerate | 30.0 fps konstant |
| Video | h264 High, 534 kbit/s, yuv420p, bt709 |
| Audio | aac 44100 Hz, 2 ch, 128 kbit/s |
| Shots | 42 |
| Shotlänge Ø / Median | 2.035 s / 1.833 s |
| kürzester / längster | 0.267 s / 6.5 s |
| Schnitte/min | 28.8 |
| Anteil <1 s / 1–3 s / >3 s | 24% / 55% / 21% |

## Bild (gemessen, ohne Plattform-Endcard)

| Metrik | Wert |
|---|---|
| luma_mean | 61.147 |
| black_p1 | 2.647 |
| white_p99 | 204.895 |
| contrast_std | 54.326 |
| clip_share | 0.019 |
| warmth_b_minus_r | -13.386 |
| sharpness | 485.699 |

Globale Palette: `#0A080C` (38%) `#48302D` (25%) `#6A5D5D` (23%) `#B97E77` (9%) `#E4DDD9` (5%)

## Kamera (gemessen, 2D-Bildbewegung)

Zeitanteile: static 53%, push_in 37%, tracking_3d 9%

## Audio (gemessen)

| Metrik | Wert |
|---|---|
| lufs_integrated | -17.8 |
| peak_dbfs | -5.3 |
| lra_approx | 10.5 |
| speech_share | 0.393 |
| words | 76 |
| wpm_in_speech | 143 |
| wpm_overall | 56 |
| pause_median | 0.0 |
| music_tempo_bpm | 99.4 |
| music_key | D Dur |
| key_conf | 0.623 |
| stereo_side_mid_ratio | 0.0333 |

Impacts (Tiefbass-Onsets): 46.65s, 61.3s, 74.97s, 76.07s

## Shot-Liste (gemessen) mit Kamera-Klasse und Helligkeit

| # | Start | Dauer | Kamera | Zoom %/s | Luma | Palette |
|---|---|---|---|---|---|---|
| 0 | 0.00 | 2.70 | static | 0.88 | 39.9 | `#070506` `#7B6F6B` `#492D2A` |
| 1 | 2.70 | 6.50 | push_in | 6.67 | 84.3 | `#160C0C` `#807370` `#E25249` |
| 2 | 9.20 | 1.83 | tracking_3d | 0.48 | 36.2 | `#05040A` `#1C1A1F` `#3E3C3F` |
| 3 | 11.03 | 1.27 | push_in | 1.88 | 47.2 | `#060407` `#A68F7E` `#543C31` |
| 4 | 12.30 | 1.30 | static | 0.98 | 20.3 | `#050206` `#231508` `#462F0E` |
| 5 | 13.60 | 1.50 | push_in | 3.52 | 40.2 | `#070407` `#F72912` `#AB0506` |
| 6 | 15.10 | 1.63 | static | -0.0 | 44.7 | `#060709` `#626E67` `#353B38` |
| 7 | 16.73 | 2.50 | static | -0.73 | 54.3 | `#09070B` `#3B302D` `#FAF6EC` |
| 8 | 19.23 | 1.67 | push_in | 3.59 | 82.9 | `#07070E` `#C1B1A3` `#282128` |
| 9 | 20.90 | 2.67 | static | 0.01 | 65.4 | `#202836` `#060507` `#BBCBDC` |
| 10 | 23.57 | 2.00 | static | -0.0 | 27.5 | `#060709` `#333838` `#212324` |
| 11 | 25.57 | 3.00 | push_in | 4.25 | 93.9 | `#776D6B` `#B09999` `#110C0D` |
| 12 | 28.57 | 1.87 | static | 0.32 | 32.5 | `#030305` `#4A4031` `#352C1E` |
| 13 | 30.43 | 1.33 | push_in | 8.25 | 97.6 | `#6E6969` `#7B7979` `#5B5A5A` |
| 14 | 31.77 | 2.13 | push_in | 42.19 | 84.4 | `#5D5B5C` `#7A4544` `#777475` |
| 15 | 33.90 | 2.67 | push_in | 2.28 | 120.9 | `#9F9EA2` `#472F2F` `#7D7A7C` |
| 16 | 36.57 | 2.00 | push_in | 2.68 | 83.1 | `#140F11` `#4B3F41` `#777273` |
| 17 | 38.57 | 1.83 | push_in | 1.64 | 53.7 | `#0B0A0C` `#794846` `#212124` |
| 18 | 40.40 | 1.40 | static | 0.08 | 97.6 | `#7E726F` `#140E0F` `#4E4041` |
| 19 | 41.80 | 0.40 | static | -0.0 | 136.5 | `#FCF9F7` `#231818` `#63403A` |
| 20 | 42.20 | 2.27 | static | 0.08 | 126.1 | `#281A18` `#69443D` `#FAF5F1` |
| 21 | 44.47 | 0.70 | tracking_3d | 0.93 | 74.3 | `#624D4D` `#6F6464` `#652C29` |
| 22 | 45.17 | 0.73 | tracking_3d | 1.35 | 72.8 | `#605352` `#453A3A` `#632A28` |
| 23 | 45.90 | 0.47 | tracking_3d | 1.79 | 71.0 | `#5D4F4F` `#6C6565` `#632B28` |
| 24 | 46.37 | 0.50 | push_in | 1.71 | 72.9 | `#5D5252` `#652C2A` `#473939` |
| 25 | 46.87 | 0.93 | tracking_3d | 1.93 | 71.9 | `#574F4E` `#6A6565` `#622B29` |
| 26 | 47.80 | 0.63 | tracking_3d | 0.65 | 72.9 | `#5C5050` `#6C6768` `#652E2B` |
| 27 | 48.43 | 1.63 | push_in | 1.69 | 75.5 | `#686666` `#6A2B28` `#535050` |
| 28 | 50.07 | 1.30 | push_in | 1.61 | 77.4 | `#6C6869` `#6C2E2C` `#5C5656` |
| 29 | 51.37 | 2.27 | static | 0.31 | 47.4 | `#5F473A` `#0A090A` `#1D1A1A` |
| 30 | 53.63 | 2.00 | static | 0.12 | 52.2 | `#814844` `#0B090D` `#242025` |
| 31 | 55.63 | 0.70 | tracking_3d | -33.89 | 62.0 | `#0D0709` `#746663` `#453736` |
| 32 | 56.33 | 0.27 | – | – | 62.1 | `#0B080A` `#433636` `#7A716E` |
| 33 | 56.60 | 1.13 | tracking_3d | -17.69 | 58.4 | `#0C0707` `#7D6F6A` `#412D28` |
| 34 | 57.73 | 0.40 | tracking_3d | -33.67 | 34.3 | `#060306` `#231C1D` `#7E726D` |
| 35 | 58.13 | 3.00 | push_in | 1.51 | 14.3 | `#030207` `#05092C` `#2B3957` |
| 36 | 61.13 | 4.03 | static | 0.22 | 58.0 | `#060409` `#302A2B` `#625D62` |
| 37 | 65.17 | 3.47 | static | 0.9 | 37.4 | `#08060A` `#271E19` `#493B2F` |
| 38 | 68.63 | 4.00 | static | 0.36 | 24.8 | `#060407` `#232726` `#484C4D` |
| 39 | 72.63 | 3.17 | static | 1.14 | 33.4 | `#050407` `#182115` `#383D3C` |
| 40 | 75.80 | 5.47 | static | 0.88 | 60.8 | `#050409` `#343338` `#6B6D75` |
| 41 | 81.27 | 4.20 | – | – | – |  |

## Transkript

Lokal: `ref-09-transkript.md` (19 Segmente; Drittinhalt, nicht im öffentlichen Repo).
