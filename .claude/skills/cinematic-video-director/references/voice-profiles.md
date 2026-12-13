# Stimmprofile

Quelle: `analysis/voices/voices-ref-02.json` (Segment-f0, Silben/s, Spektral-Zentroid), Transkripte (Whisper medium).

## Referenz (gemessen, allgemeine Eigenschaften, kein Klon)
- **Erzähler:** Deutsch ohne Akzent, ruhiger Bariton. f0-Median 106–132 Hz. Zentroid ≈ 1,7–2,0 kHz. 131–172 WPM (Median 149).
  - Sachlich-spannend, kurze Hauptsätze, fallende Satzmelodie am Ende, kaum Raumanteil.
- **Masken-Figuren:** stark bearbeitet, tief und gedämpft. f0 nicht stabil messbar (Pitch-Shift und Filter). Sehr kurze Sätze (2–5 Wörter), leiser als der Erzähler (−4…−6 dB RMS).

## Besetzung A – ElevenLabs (ab Episode 001 v2, mit Freigabe des Nutzers)

Modell `eleven_v4`, deutsche Library-Stimmen (keine Klone). Regieanweisung als Inline-Tag auf Deutsch vor dem Text, z. B. `[leise, angespannt]`. Die Tags werden nicht mitgesprochen.
Einbindung: Engine `file`, Dateien `audio/voice_el/raw/<shot>_<k>.mp3`, dann wie gewohnt FX und Lautheit über `generate_voice.py`.

| Rolle | ElevenLabs-Stimme (voice_id) | FX | Messung (Testzeile) |
|---|---|---|---|
| Erzähler | Jonathan – German Storyteller (`mkTT6GIqKagxXjLjSDZf`) | `narrator_v3` | f0 121 Hz (Referenz ≈ 124), WER 0 |
| KUNO | Bastian – Clear, Deep (`l1MmkbjOiSIpNzsgSH4R`) | `mask_deep` | f0 ≈ 94 Hz, WER 0 mit Maske |
| SOL | Timon – Energetic and Clear (`0i5UT3fATBWphA0jBZug`) | `mask_deep` | f0 ≈ 164 Hz, WER 0 mit Maske |
| MARA | Nexa – The System (`HkESLncErpfXT5IWi6vH`) | `mask_chrome` | f0 ≈ 135 Hz, WER 0 mit Maske |

Verworfen: „Hans – Deep German Audiobook“ (f0 98 Hz, zu tief für die Referenz) und „Markus – Narrator“ (114 Hz).
Kosten Episode 001: ≈ 1.400 Credits für 33 Zeilen à 2 Takes plus 10 Testtakes, mit MCP-Rabatt im Cent-Bereich.
Ablauf: eine Flow-ID pro Episode, je Zeile `creative_generate_speech` (2 Takes), danach Statusabfrage. Die signierte `thumbnail_url` ist rund 2,5 h gültig, also sofort herunterladen. Signierte URLs nie committen.

## Besetzung B – lokal (Fallback ohne Bezahldienst, Benchmark `scripts/voice_benchmark.py`)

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
