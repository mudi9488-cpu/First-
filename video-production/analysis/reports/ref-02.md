# ref-02

> Gemessen = Zahlen aus den Skripten. Beobachtet/Vermutung ist im Text markiert.

## Technik (gemessen)

| Eigenschaft | Wert |
|---|---|
| Dauer | 79.633 s |
| Auflösung | 576×1024 (9:16) |
| Framerate | 30.0 fps konstant |
| Video | h264 High, 639 kbit/s, yuv420p, bt709 |
| Audio | aac 44100 Hz, 2 ch, 128 kbit/s |
| Shots | 26 |
| Shotlänge Ø / Median | 3.063 s / 2.1 s |
| kürzester / längster | 0.267 s / 13.233 s |
| Schnitte/min | 18.8 |
| Anteil <1 s / 1–3 s / >3 s | 15% / 54% / 31% |

## Bild (gemessen, ohne Plattform-Endcard)

| Metrik | Wert |
|---|---|
| luma_mean | 81.645 |
| black_p1 | 1.883 |
| white_p99 | 236.773 |
| contrast_std | 73.347 |
| clip_share | 0.03 |
| warmth_b_minus_r | 3.42 |
| sharpness | 541.61 |

Globale Palette: `#04050B` (39%) `#59595E` (19%) `#282934` (17%) `#9E9A9B` (15%) `#DFD9D8` (10%)

## Kamera (gemessen, 2D-Bildbewegung)

Zeitanteile: static 73%, push_in 14%, tracking_3d 8%, pull_out 3%, handheld 1%

## Audio (gemessen)

| Metrik | Wert |
|---|---|
| lufs_integrated | -20.1 |
| peak_dbfs | -7.6 |
| lra_approx | 8.8 |
| speech_share | 0.472 |
| words | 98 |
| wpm_in_speech | 165 |
| wpm_overall | 78 |
| pause_median | 0.0 |
| music_tempo_bpm | 129.2 |
| music_key | C# Dur |
| key_conf | 0.419 |
| stereo_side_mid_ratio | 0.0068 |

Impacts (Tiefbass-Onsets): 8.85s, 9.97s, 22.11s, 57.95s, 66.18s

## Shot-Liste (gemessen) mit Kamera-Klasse und Helligkeit

| # | Start | Dauer | Kamera | Zoom %/s | Luma | Palette |
|---|---|---|---|---|---|---|
| 0 | 0.00 | 2.03 | pull_out | -2.17 | 44.3 | `#464A50` `#030407` `#171C27` |
| 1 | 2.03 | 1.50 | static | 0.22 | 105.8 | `#0C1425` `#E5EFF9` `#9AB6E2` |
| 2 | 3.53 | 5.33 | static | 1.14 | 77.0 | `#050408` `#999CA0` `#616369` |
| 3 | 8.87 | 5.70 | push_in | 3.02 | 74.7 | `#06060B` `#6B6C71` `#38343A` |
| 4 | 14.57 | 2.00 | static | -0.13 | 64.4 | `#656A72` `#070A1E` `#3D4148` |
| 5 | 16.57 | 2.47 | tracking_3d | -0.01 | 66.6 | `#08080E` `#3E434D` `#EFEEF0` |
| 6 | 19.03 | 2.17 | static | -0.02 | 31.8 | `#030307` `#474A52` `#24262F` |
| 7 | 21.20 | 0.63 | tracking_3d | -0.87 | 77.8 | `#040307` `#878C92` `#B0B4B9` |
| 8 | 21.83 | 5.00 | push_in | 3.44 | 126.2 | `#422B28` `#E2D0CD` `#7B5C57` |
| 9 | 26.83 | 2.50 | static | 0.16 | 74.4 | `#040206` `#8E8584` `#A8A5A5` |
| 10 | 29.33 | 2.37 | static | 0.09 | 13.6 | `#020208` `#244B6C` `#1C2637` |
| 11 | 31.70 | 1.80 | static | 0.0 | 92.1 | `#0B0A11` `#E9E7E9` `#4B4E58` |
| 12 | 33.50 | 4.00 | static | 0.13 | 90.0 | `#040413` `#F3EEE8` `#CDBEB6` |
| 13 | 37.50 | 1.67 | static | -0.72 | 71.6 | `#03030B` `#5E646E` `#323A4A` |
| 14 | 39.17 | 0.27 | – | – | 49.0 | `#030A11` `#172638` `#414D5D` |
| 15 | 39.43 | 0.27 | – | – | 48.0 | `#03080E` `#14202E` `#515F71` |
| 16 | 39.70 | 0.80 | static | -0.03 | 48.5 | `#030A11` `#17273B` `#454D5A` |
| 17 | 40.50 | 1.00 | static | 0.04 | 51.0 | `#030A10` `#152637` `#3D4E5D` |
| 18 | 41.50 | 2.50 | static | 0.15 | 58.4 | `#03030A` `#242D39` `#EEF0F3` |
| 19 | 44.00 | 5.70 | static | -0.0 | 97.5 | `#090709` `#A89D91` `#7B6D59` |
| 20 | 49.70 | 1.43 | tracking_3d | 0.07 | 73.4 | `#0A0919` `#B2AAA2` `#4A3C2D` |
| 21 | 51.13 | 1.03 | handheld | -0.34 | 124.9 | `#A59B8D` `#C3BCB3` `#7F6E56` |
| 22 | 52.17 | 1.83 | tracking_3d | -0.17 | 103.5 | `#090607` `#D9D2CB` `#4F2D22` |
| 23 | 54.00 | 8.33 | static | 1.24 | 57.5 | `#05040E` `#19223A` `#85888F` |
| 24 | 62.33 | 13.23 | static | -0.8 | 110.2 | `#36374A` `#0D0B17` `#F3EDED` |
| 25 | 75.57 | 4.07 | – | – | – |  |

## Transkript

Lokal: `ref-02-transkript.md` (22 Segmente; Drittinhalt, nicht im öffentlichen Repo).
