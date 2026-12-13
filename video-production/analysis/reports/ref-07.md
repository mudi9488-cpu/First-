# ref-07

> Gemessen = Zahlen aus den Skripten. Beobachtet/Vermutung ist im Text markiert.

## Technik (gemessen)

| Eigenschaft | Wert |
|---|---|
| Dauer | 85.733 s |
| Auflösung | 576×1024 (9:16) |
| Framerate | 30.0 fps konstant |
| Video | h264 High, 833 kbit/s, yuv420p, bt709 |
| Audio | aac 44100 Hz, 2 ch, 128 kbit/s |
| Shots | 28 |
| Shotlänge Ø / Median | 3.062 s / 2.516 s |
| kürzester / längster | 0.267 s / 10.067 s |
| Schnitte/min | 18.9 |
| Anteil <1 s / 1–3 s / >3 s | 11% / 46% / 43% |

## Bild (gemessen, ohne Plattform-Endcard)

| Metrik | Wert |
|---|---|
| luma_mean | 33.96 |
| black_p1 | 1.587 |
| white_p99 | 216.658 |
| contrast_std | 50.456 |
| clip_share | 0.008 |
| warmth_b_minus_r | 5.823 |
| sharpness | 626.893 |

Globale Palette: `#07050B` (66%) `#322F3D` (18%) `#686E88` (8%) `#D5C7C8` (6%) `#CD4853` (3%)

## Kamera (gemessen, 2D-Bildbewegung)

Zeitanteile: static 61%, push_in 18%, tracking_3d 16%, pan_right 3%, pull_out 2%

## Audio (gemessen)

| Metrik | Wert |
|---|---|
| lufs_integrated | -20.2 |
| peak_dbfs | -8.8 |
| lra_approx | 9.8 |
| speech_share | 0.542 |
| words | 119 |
| wpm_in_speech | 162 |
| wpm_overall | 88 |
| pause_median | 0.0 |
| music_tempo_bpm | 166.7 |
| music_key | B Moll |
| key_conf | 0.375 |
| stereo_side_mid_ratio | 0.0177 |

Impacts (Tiefbass-Onsets): 

## Shot-Liste (gemessen) mit Kamera-Klasse und Helligkeit

| # | Start | Dauer | Kamera | Zoom %/s | Luma | Palette |
|---|---|---|---|---|---|---|
| 0 | 0.00 | 2.70 | static | 0.14 | 34.1 | `#05040B` `#25252C` `#44444B` |
| 1 | 2.70 | 4.00 | static | 0.71 | 14.1 | `#030209` `#3A2520` `#796C61` |
| 2 | 6.70 | 3.00 | push_in | 2.07 | 41.6 | `#080506` `#47362B` `#FDF6E0` |
| 3 | 9.70 | 1.83 | static | -0.11 | 26.6 | `#040205` `#201917` `#EDF9F8` |
| 4 | 11.53 | 5.83 | static | 1.01 | 38.7 | `#2B384F` `#030207` `#171F33` |
| 5 | 17.37 | 3.33 | static | 0.5 | 8.9 | `#030205` `#1D1A21` `#474348` |
| 6 | 20.70 | 3.17 | tracking_3d | 15.04 | 24.6 | `#040414` `#30383D` `#79767A` |
| 7 | 23.87 | 2.33 | static | -0.1 | 21.3 | `#0F0F11` `#18181B` `#2D2E30` |
| 8 | 26.20 | 1.83 | tracking_3d | -1.03 | 42.9 | `#040309` `#332E32` `#68605E` |
| 9 | 28.03 | 2.40 | pan_right | 0.98 | 43.7 | `#050408` `#282B2F` `#4B5B58` |
| 10 | 30.43 | 0.27 | – | – | 93.3 | `#0C0B0B` `#3A3733` `#F4EBE5` |
| 11 | 30.70 | 0.70 | tracking_3d | 0.82 | 39.6 | `#040407` `#1F2429` `#3D4449` |
| 12 | 31.40 | 2.63 | push_in | 5.29 | 13.6 | `#030207` `#1D2327` `#4C5556` |
| 13 | 34.03 | 2.00 | static | -0.06 | 18.1 | `#0D0D10` `#151517` `#29292B` |
| 14 | 36.03 | 5.50 | push_in | 3.65 | 14.8 | `#030207` `#222430` `#555662` |
| 15 | 41.53 | 2.00 | pull_out | -1.74 | 17.1 | `#04020A` `#362829` `#64686F` |
| 16 | 43.53 | 3.70 | static | -0.03 | 36.9 | `#030308` `#383D4E` `#212431` |
| 17 | 47.23 | 4.00 | tracking_3d | 4.41 | 45.3 | `#06040F` `#7C082B` `#AFAFD7` |
| 18 | 51.23 | 2.00 | static | 0.0 | 18.4 | `#0E0E11` `#1F1F22` `#444447` |
| 19 | 53.23 | 1.83 | static | -0.36 | 59.1 | `#06030A` `#D9CAC9` `#2D2139` |
| 20 | 55.07 | 2.33 | static | -0.12 | 69.7 | `#05030A` `#DBCDCF` `#1A1F3C` |
| 21 | 57.40 | 0.80 | tracking_3d | 4.66 | 80.9 | `#5D629B` `#0D0516` `#DC7087` |
| 22 | 58.20 | 2.17 | tracking_3d | 3.15 | 82.4 | `#18071E` `#E77388` `#6B6DA6` |
| 23 | 60.37 | 5.87 | static | 1.1 | 38.5 | `#030207` `#2A364D` `#171F32` |
| 24 | 66.23 | 3.33 | push_in | 1.81 | 56.8 | `#030307` `#292A30` `#B3B3B6` |
| 25 | 69.57 | 2.00 | static | 0.49 | 9.1 | `#030206` `#211D21` `#4B494E` |
| 26 | 71.57 | 10.07 | static | -0.78 | 33.9 | `#04040B` `#333D38` `#7E8876` |
| 27 | 81.63 | 4.10 | – | – | – |  |

## Transkript

Lokal: `ref-07-transkript.md` (18 Segmente; Drittinhalt, nicht im öffentlichen Repo).
