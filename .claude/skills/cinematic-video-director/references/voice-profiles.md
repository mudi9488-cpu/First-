# Stimmprofile

Quelle: `analysis/voices/voices-ref-02.json` (Segment-f0, Silben/s, Spektral-Zentroid), Transkripte (Whisper medium).

## Referenz (gemessen, allgemeine Eigenschaften, kein Klon)
- **Erzähler:** Deutsch ohne Akzent, ruhiger Bariton. f0-Median 106–132 Hz. Zentroid ≈ 1,7–2,0 kHz. 131–172 WPM (Median 149).
  - Sachlich-spannend, kurze Hauptsätze, fallende Satzmelodie am Ende, kaum Raumanteil.
- **Masken-Figuren:** stark bearbeitet, tief und gedämpft. f0 nicht stabil messbar (Pitch-Shift und Filter). Sehr kurze Sätze (2–5 Wörter), leiser als der Erzähler (−4…−6 dB RMS).

## Unsere Besetzung (lizenzierte lokale TTS, Benchmark `scripts/voice_benchmark.py`)

| Rolle | Engine / Modell | Lizenz | FX | Messung |
|---|---|---|---|---|
| Erzähler | Piper `pavoque-low` (speed 0,93) | MIT-Engine, Stimme frei laut Repo | `narrator_v3` | f0 124 Hz, Spread 5,1 HT, WER 0 |
| KUNO | Coqui `thorsten/vits` (pitch −3) | Apache-2.0 / CC0-Datensatz | `mask_deep` v2 | WER 0 nach FX-Test |
| SOL | Piper `karlsson-low` (pitch −2) | s. Piper-Release | `mask_deep` v2 | – |
| MARA | Coqui `css10/vits-neon` (pitch −2) | s. Modellkarte | `mask_chrome` | – |

## Regeln
- **Jede Stimme vor dem Einsatz mit der Whisper-Gegenprobe prüfen:** WER ≤ 0,10. Abweichungen stehen in `edit/timeline.json → qa.lines`.
- Masken-FX dürfen die Präsenz (2–3 kHz) nie wegfiltern. Ein harter Tiefpass < 4 kHz hat zu WER 0,75 geführt.
- Kurze Masken-Sätze brauchen Kontext oder Anrede.
- **Keine Stimmklone realer Personen.** ElevenLabs und andere Bezahldienste nur mit ausdrücklicher Freigabe.
