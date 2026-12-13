# ref-03

> Gemessen = Zahlen aus den Skripten. Beobachtet/Vermutung ist im Text markiert.

## Technik (gemessen)

| Eigenschaft | Wert |
|---|---|
| Dauer | 84.433 s |
| Auflösung | 576×1024 (9:16) |
| Framerate | 30.0 fps konstant |
| Video | h264 High, 696 kbit/s, yuv420p, bt709 |
| Audio | aac 44100 Hz, 2 ch, 128 kbit/s |
| Shots | 29 |
| Shotlänge Ø / Median | 2.912 s / 2.3 s |
| kürzester / längster | 0.367 s / 12.633 s |
| Schnitte/min | 19.9 |
| Anteil <1 s / 1–3 s / >3 s | 28% / 34% / 38% |

## Bild (gemessen, ohne Plattform-Endcard)

| Metrik | Wert |
|---|---|
| luma_mean | 89.202 |
| black_p1 | 1.326 |
| white_p99 | 228.916 |
| contrast_std | 68.447 |
| clip_share | 0.025 |
| warmth_b_minus_r | -11.086 |
| sharpness | 567.397 |

Globale Palette: `#948A8C` (25%) `#0B0911` (24%) `#815C57` (21%) `#41343A` (18%) `#E3D1CE` (12%)

## Kamera (gemessen, 2D-Bildbewegung)

Zeitanteile: static 56%, push_in 32%, pan_left 9%, tracking_3d 4%

## Audio (gemessen)

| Metrik | Wert |
|---|---|
| lufs_integrated | -19.4 |
| peak_dbfs | -7.6 |
| lra_approx | 7.7 |
| speech_share | 0.599 |
| words | 119 |
| wpm_in_speech | 149 |
| wpm_overall | 89 |
| pause_median | 0.0 |
| music_tempo_bpm | 166.7 |
| music_key | D Moll |
| key_conf | 0.824 |
| stereo_side_mid_ratio | 0.0108 |

Impacts (Tiefbass-Onsets): 42.23s, 63.7s, 75.6s

## Shot-Liste (gemessen) mit Kamera-Klasse und Helligkeit

| # | Start | Dauer | Kamera | Zoom %/s | Luma | Palette |
|---|---|---|---|---|---|---|
| 0 | 0.00 | 2.30 | push_in | 42.35 | 109.5 | `#141219` `#484044` `#8A726E` |
| 1 | 2.30 | 0.93 | tracking_3d | 0.09 | 153.5 | `#F8F6F6` `#C8BFBC` `#998C89` |
| 2 | 3.23 | 4.33 | static | 0.27 | 133.0 | `#AEA0A0` `#C6BCBC` `#907F7F` |
| 3 | 7.57 | 0.70 | static | 0.95 | 105.2 | `#975C54` `#9D9493` `#8A7B78` |
| 4 | 8.27 | 0.73 | push_in | 2.28 | 103.4 | `#958D8C` `#9B5F57` `#423637` |
| 5 | 9.00 | 1.40 | push_in | 3.91 | 103.9 | `#999190` `#9A5C55` `#4D4041` |
| 6 | 10.40 | 0.47 | push_in | 4.29 | 102.4 | `#999291` `#9A5B54` `#807674` |
| 7 | 10.87 | 3.07 | push_in | 3.5 | 109.6 | `#989291` `#584C4D` `#995A53` |
| 8 | 13.93 | 1.67 | static | 0.58 | 59.1 | `#080608` `#615C58` `#413326` |
| 9 | 15.60 | 1.10 | static | -0.31 | 93.7 | `#918987` `#7E6E6C` `#912C25` |
| 10 | 16.70 | 1.20 | static | 1.17 | 94.1 | `#8F8382` `#796361` `#90241D` |
| 11 | 17.90 | 0.67 | push_in | 1.91 | 99.9 | `#8B8182` `#806463` `#482F31` |
| 12 | 18.57 | 0.77 | push_in | 4.63 | 101.9 | `#8E8282` `#726A6A` `#3E3033` |
| 13 | 19.33 | 1.47 | push_in | 5.08 | 97.5 | `#888282` `#6D6868` `#422F32` |
| 14 | 20.80 | 0.40 | push_in | 2.57 | 91.9 | `#776B6B` `#8D8888` `#22181B` |
| 15 | 21.20 | 0.37 | static | 1.48 | 104.9 | `#8D8484` `#706868` `#292024` |
| 16 | 21.57 | 2.67 | static | 0.02 | 76.8 | `#080507` `#635955` `#362E2D` |
| 17 | 24.23 | 7.03 | pan_left | -1.48 | 64.3 | `#060408` `#392B2B` `#BD9891` |
| 18 | 31.27 | 4.30 | static | 0.07 | 77.6 | `#171622` `#443E4A` `#E7CBC7` |
| 19 | 35.57 | 2.33 | static | 0.25 | 121.4 | `#D1BFBB` `#0F1436` `#EC948A` |
| 20 | 37.90 | 5.00 | push_in | 4.49 | 94.4 | `#4B4049` `#1F1E2B` `#849BDD` |
| 21 | 42.90 | 6.70 | static | -0.3 | 117.7 | `#160F12` `#F6EBE6` `#463C3E` |
| 22 | 49.60 | 3.33 | push_in | 5.99 | 11.9 | `#03020A` `#385565` `#251E28` |
| 23 | 52.93 | 5.97 | push_in | 3.02 | 77.5 | `#10080E` `#6D6B6E` `#433D41` |
| 24 | 58.90 | 4.33 | static | -0.01 | 18.8 | `#060309` `#232330` `#564E50` |
| 25 | 63.23 | 2.37 | static | 0.2 | 120.7 | `#0E1435` `#D5A29C` `#E2D0CC` |
| 26 | 65.60 | 2.17 | tracking_3d | 0.48 | 118.4 | `#0D0A14` `#CD9F97` `#E6D0CD` |
| 27 | 67.77 | 12.63 | static | -0.9 | 93.7 | `#0B0609` `#372B29` `#F6EAE4` |
| 28 | 80.40 | 4.03 | – | – | – |  |

## Transkript

Lokal: `ref-03-transkript.md` (28 Segmente; Drittinhalt, nicht im öffentlichen Repo).
