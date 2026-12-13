# ref-01

> Gemessen = Zahlen aus den Skripten. Beobachtet/Vermutung ist im Text markiert.

## Technik (gemessen)

| Eigenschaft | Wert |
|---|---|
| Dauer | 90.733 s |
| Auflösung | 576×1024 (9:16) |
| Framerate | 30.0 fps konstant |
| Video | h264 High, 854 kbit/s, yuv420p, bt709 |
| Audio | aac 44100 Hz, 2 ch, 128 kbit/s |
| Shots | 45 |
| Shotlänge Ø / Median | 2.016 s / 1.667 s |
| kürzester / längster | 0.233 s / 7.267 s |
| Schnitte/min | 29.1 |
| Anteil <1 s / 1–3 s / >3 s | 42% / 33% / 24% |

## Bild (gemessen, ohne Plattform-Endcard)

| Metrik | Wert |
|---|---|
| luma_mean | 69.05 |
| black_p1 | 3.545 |
| white_p99 | 202.097 |
| contrast_std | 57.537 |
| clip_share | 0.004 |
| warmth_b_minus_r | -3.508 |
| sharpness | 573.472 |

Globale Palette: `#09050C` (37%) `#A79495` (20%) `#736167` (18%) `#37313C` (18%) `#D8CDCB` (7%)

## Kamera (gemessen, 2D-Bildbewegung)

Zeitanteile: static 46%, push_in 25%, tracking_3d 21%, pan_right 4%, pan_left 3%, handheld 1%, pull_out 1%

## Audio (gemessen)

| Metrik | Wert |
|---|---|
| lufs_integrated | -17.3 |
| peak_dbfs | -5.6 |
| lra_approx | 8.8 |
| speech_share | 0.519 |
| words | 107 |
| wpm_in_speech | 143 |
| wpm_overall | 74 |
| pause_median | 0.0 |
| music_tempo_bpm | 129.2 |
| music_key | D Moll |
| key_conf | 0.714 |
| stereo_side_mid_ratio | 0.0081 |

Impacts (Tiefbass-Onsets): 76.7s

## Shot-Liste (gemessen) mit Kamera-Klasse und Helligkeit

| # | Start | Dauer | Kamera | Zoom %/s | Luma | Palette |
|---|---|---|---|---|---|---|
| 0 | 0.00 | 0.70 | push_in | 2.51 | 78.1 | `#08050F` `#8F8689` `#554042` |
| 1 | 0.70 | 0.47 | push_in | 3.63 | 73.6 | `#06040C` `#A08D8E` `#79686B` |
| 2 | 1.17 | 0.30 | push_in | 6.49 | 65.2 | `#050510` `#8D8B90` `#706569` |
| 3 | 1.47 | 1.10 | push_in | 3.29 | 65.3 | `#05040D` `#988788` `#6E5E5E` |
| 4 | 2.57 | 0.47 | static | -0.07 | 144.0 | `#A29C9D` `#C47674` `#CBADAC` |
| 5 | 3.03 | 0.47 | push_in | 1.76 | 142.9 | `#ABA5A7` `#CD8A89` `#7B7178` |
| 6 | 3.50 | 0.30 | tracking_3d | 0.2 | 129.8 | `#A6A2A5` `#776E74` `#C77E7D` |
| 7 | 3.80 | 0.47 | static | -0.41 | 138.3 | `#9E989B` `#C17270` `#C3ACAC` |
| 8 | 4.27 | 0.47 | tracking_3d | 0.01 | 129.8 | `#9A9498` `#666478` `#C17270` |
| 9 | 4.73 | 0.93 | static | 0.14 | 137.4 | `#9D9699` `#C67B7B` `#7F676E` |
| 10 | 5.67 | 0.37 | static | 0.4 | 142.1 | `#ACA5A6` `#CF8D8B` `#7B7279` |
| 11 | 6.03 | 5.00 | push_in | 4.11 | 122.2 | `#2E251D` `#C0AA93` `#E2CCAE` |
| 12 | 11.03 | 4.93 | static | -0.07 | 66.3 | `#04030A` `#A9A5AC` `#2B2E4A` |
| 13 | 15.97 | 0.70 | static | 0.62 | 67.2 | `#040309` `#ABA7AD` `#766A6B` |
| 14 | 16.67 | 1.17 | tracking_3d | 0.39 | 62.4 | `#05030C` `#A6A3A8` `#242B4A` |
| 15 | 17.83 | 0.87 | handheld | -0.85 | 67.1 | `#04030D` `#96959B` `#BEBCBF` |
| 16 | 18.70 | 2.33 | pan_left | 0.66 | 34.8 | `#03020B` `#21242D` `#515756` |
| 17 | 21.03 | 0.67 | static | 0.68 | 48.3 | `#090509` `#31282A` `#CFBCBE` |
| 18 | 21.70 | 0.33 | static | -0.14 | 44.8 | `#06050B` `#2D2B30` `#C6C0C6` |
| 19 | 22.03 | 1.00 | static | -0.39 | 47.6 | `#070509` `#362A28` `#D0C4C7` |
| 20 | 23.03 | 2.50 | static | 0.1 | 25.3 | `#050306` `#341B1B` `#5A5452` |
| 21 | 25.53 | 2.00 | static | 0.2 | 38.9 | `#0C0509` `#141536` `#2C3662` |
| 22 | 27.53 | 2.00 | static | 0.01 | 67.7 | `#040307` `#625253` `#3C3236` |
| 23 | 29.53 | 0.60 | pull_out | -1.87 | 104.3 | `#504446` `#050409` `#826464` |
| 24 | 30.13 | 0.47 | tracking_3d | 2.64 | 107.4 | `#4C3F41` `#06050A` `#816769` |
| 25 | 30.60 | 0.23 | – | – | 106.5 | `#4C3F41` `#826869` `#07050B` |
| 26 | 30.83 | 2.70 | push_in | 3.2 | 91.5 | `#0C0A12` `#403336` `#6E5D61` |
| 27 | 33.53 | 2.03 | tracking_3d | 12.06 | 55.2 | `#030308` `#2D3343` `#585E74` |
| 28 | 35.57 | 3.40 | pan_right | 0.77 | 83.8 | `#10101B` `#2F3951` `#D2C3C1` |
| 29 | 38.97 | 0.37 | tracking_3d | -7.97 | 83.1 | `#10101B` `#34384A` `#CEC5C9` |
| 30 | 39.33 | 0.33 | tracking_3d | -66.29 | 64.6 | `#080915` `#282E42` `#48556E` |
| 31 | 39.67 | 2.77 | tracking_3d | -4.59 | 15.8 | `#020207` `#192131` `#495868` |
| 32 | 42.43 | 5.03 | static | 0.02 | 44.9 | `#030208` `#634D4D` `#3B3441` |
| 33 | 47.47 | 2.00 | static | -0.03 | 16.6 | `#030108` `#080F38` `#2C0E05` |
| 34 | 49.47 | 2.13 | static | 0.05 | 17.3 | `#040205` `#320E07` `#7A5649` |
| 35 | 51.60 | 3.00 | static | -0.88 | 57.1 | `#070409` `#99766C` `#443A45` |
| 36 | 54.60 | 5.00 | tracking_3d | 0.39 | 54.3 | `#09060C` `#0F325C` `#675865` |
| 37 | 59.60 | 5.03 | static | 0.09 | 64.3 | `#05040E` `#A68E87` `#776468` |
| 38 | 64.63 | 4.97 | tracking_3d | -0.75 | 109.2 | `#B3A6A4` `#86838F` `#211A23` |
| 39 | 69.60 | 2.50 | static | -0.09 | 49.9 | `#11070E` `#4D2112` `#BA743F` |
| 40 | 72.10 | 2.00 | static | -0.06 | 41.9 | `#100508` `#151539` `#814B1C` |
| 41 | 74.10 | 1.67 | static | 0.35 | 47.4 | `#0B0305` `#3F2010` `#7D481C` |
| 42 | 75.77 | 3.70 | push_in | 3.06 | 89.3 | `#150E17` `#AE9D9D` `#85787F` |
| 43 | 79.47 | 7.27 | push_in | 8.48 | 91.0 | `#B19E9B` `#332827` `#110E12` |
| 44 | 86.73 | 4.00 | – | – | – |  |

## Transkript

Lokal: `ref-01-transkript.md` (22 Segmente; Drittinhalt, nicht im öffentlichen Repo).
