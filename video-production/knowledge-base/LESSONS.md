# Wissensbasis – Erkenntnisse pro Produktion

Jede Zeile: **Befund → Ursache → Lösung → Beleg**. Neue Erkenntnisse kommen nach oben. Bewährte Einstellungen stehen in den Presets. Eine Einstellung wird nur ersetzt, wenn die neue messbar besser ist.

## Episode 001 „PROTOTYP“ (Dezember 2026)

### Stimmen
- **Maskenstimme unverständlich.** Whisper hörte „Es gibt keinen“ als „Sleept HTW!“ (WER 1,0).
  - Ursache: Pitch −6 HT plus harter Tiefpass bei 3,4 kHz plus Verzerrung.
  - Lösung: `mask_deep` v2 mit −3 HT, Präsenz +4 dB bei 2,6 kHz und Tiefpass erst bei 6 kHz.
  - Beleg: Ø WER über 3 Testsätze 0,75 → 0,00 (`generate_voice.py`, Kommentar).
- **Erzähler zu dunkel.** Thorsten-VITS hat ab Werk nur ≈ 1 % Energie bei 1–4 kHz, der Referenz-Mix 8–18 %.
  - Lösung: Erzähler-EQ v2 (Bass −3 dB, Präsenz +4,5 dB, Luft +2,5 dB).
  - Beleg: 1–4 kHz steigt von 1,1 % auf 4,1 %.
  - Offen: Der Rest ist eine Grenze des TTS-Modells.
- **Erzähler zu schnell.** Bei Tempo 1,12 ergaben sich 197 WPM, die Referenz liegt bei 131–172.
  - Lösung: Tempo 1,0.
- **Regel:** Jede neue Stimme bekommt vor der Produktion eine Whisper-Gegenprobe. Grenzwerte: WER ≤ 0,10 je Zeile, Spektrum im Referenzband.

### Audio-Mix
- **`pedalboard.Limiter` fügt Makeup-Gain hinzu** (Test: +5,25 dB). Ergebnis waren −12,1 LUFS statt −14.
  - Lösung: eigener Lookahead-Limiter (Minimum-Filter plus Glättung) und iterative Lautheitsregelung.
  - Beleg: −14,08 LUFS / −1,26 dBTP.
- **Stereo-Breite in `music.py` war invertiert** (Seite/Mitte 0,77).
  - Lösung: Formel korrigiert. Jetzt 0,002, die Referenz ist fast mono.
- **Musik-Synthese trifft das Referenzprofil:** Der Analyzer misst 161,5 BPM und D-Moll (Konfidenz 0,88), identisch mit den Referenzschätzern.

### 3D / Plates
- **Rückwand-Text gespiegelt.**
  - Ursache: Rotation `(π/2, 0, π)` bei einer Wand, die nach −Y zeigt.
  - Lösung: `(π/2, 0, 0)`.
- **Laserstrahlen in allen Plates.** Sie verursachten rote Unschärfe-Schleier im Vordergrund und einen weißen Balken.
  - Lösung: Laser nur in den Einbruchs-Plates (`laser=True`).
- **Außen-Close-ups im Gegenlicht.** Die Masken waren unlesbar.
  - Lösung: Key-Light (Laterne, warm) und Rim-Light (kühl) je Close-up.
  - Achtung: Zu viel warmes Key-Light macht schwarze Hoodies braun (Leistung 55 → 26).
- **Fassade zu hell und flach** (Albedo 0,42). Lösung: Albedo 0,16, Flutlicht halbiert.
- **Cycles CPU, 1296×2304 bei 40 spp:**
  - ≈ 2,5 min pro Plate ohne Last, ≈ 5 min mit parallelen Whisper/Coqui-Jobs.
  - Regel: Schwere Analysejobs nicht parallel zu finalen Renders starten.

### Pipeline
- Die Whisper-Wortzeiten dienen gleichzeitig als Verständlichkeits-QA. Die Skript-Schreibweise bleibt maßgeblich für die Untertitel.
- **Shot-Cache per Hash** (Spec + Plate-mtime + Code). Nur geänderte Shots werden neu gerendert.

### Stimmen (Runde 2)
- **Erzähler-Engine gewechselt: Coqui thorsten-vits → Piper pavoque-low.**
  - Thorsten (alt): von Haus aus zu dunkel, 1–4 kHz ≈ 1,6 % statt 9–18 %.
  - pavoque-low (gemessen): Band-Balance 0,14/0,56/0,26/0,04, f0 124 Hz, Tonhöhen-Spread 5,1 HT (Referenz 5,2), 173 WPM bei speed 1,0, WER 0.
  - Neue Kette `narrator_v3` mit nur sanftem EQ.
  - speed 0,93 → ≈ 160 WPM. Referenz-Median 149, Spanne 131–172.
- **Drehbuchdichte ist eine Serienkonstante.**
  - Referenzen (gemessen): Sprachanteil 39–61 % (Median 54 %), Sprechtempo in der Sprache 131–172 WPM.
  - Unser erster Entwurf: 171 Wörter / 71 s Sprache bei ~90 s, das ist zu dicht.
  - Regel: **≤ 150 Wörter pro 85 s**. Fakten, die ein Overlay schon zeigt (PS, 0–100), NICHT zusätzlich sprechen.
- Kurze Masken-Sätze ohne Kontext werden falsch verstanden („Es erkennt Gesichter“ → „aus erkennter Sichter“, WER 1,0).
  - Regel: Subjekt mit Kontext („Der Wagen erkennt Gesichter.“) oder Anrede („…, Kuno?“) einbauen.
- `timeline.py`-Bug: Proportionale Cache-Einträge (aus `--no-whisper`) wurden beim Whisper-Lauf nicht nachgeprüft. Behoben.
- `generate_voice.py`: Zeilen, die nicht mehr im Plan stehen, landen jetzt in `_obsolete/` statt die Sprachsumme zu verfälschen.

### Referenz-Querschnitt (compare_references.py)
- Serienkonstanten sind 1024p, 30 fps, Weiß p99 ≈ 226, LUFS ≈ −19, Sprachanteil ≈ 54 % und WPM ≈ 149.
- Pro Story variabel sind Helligkeit, Farbtemperatur, Anteil Push-in/Tracking und Anteil sehr kurzer Shots.
- **Lautheit:** Die Referenzen liegen bei −19 LUFS (Plattform-Transcode). Wir mastern bewusst auf −14 LUFS / −1 dBTP (Plattformstandard). Die Plattform normalisiert ohnehin, so bleibt mehr Dynamik-Headroom kontrollierbar.

### Verständlichkeit (Whisper-Gegenprobe, Runde 3)
- **Masken-Figuren mit 2–3 Wörtern scheitern ohne Kontext.**
  - „Ausschalten fällt auf.“ wurde zu „Aufschalten, Fick auf!“ (WER 0,67). „Abschalten fällt sofort auf.“ hat WER 0.
  - „Uhr läuft.“ wurde zu „odoise“. „Die Uhr läuft.“ hat WER 0.
  - „Es kennt dich?“ wurde zu „Es klingt wie“. „Der Wagen kennt dich?“ hat WER 0.
  - Regel: Artikel bzw. Subjekt immer mitsprechen, mindestens 4 Wörter.
- **Piper pavoque verschluckt Satzanfänge mit „Morgen“ und Komposita wie „Testhalle“.**
  - „Morgen früh …“ und „Halle vier.“ haben WER 0.
- **Ein isolierter Eigenname als ganzer Satz („Onyx.“) ist unverständlich.** In einen Satz einbetten: „Sie nennen ihn Onyx.“
  - Fantasienamen (Vantek, Onyx) bleiben bei Whisper mit WER 0,2–0,33. Für Menschen sind sie lesbar, weil Untertitel und Overlay den Namen zeigen.
- Die WER-Messung zählt Ziffern jetzt als Zahlwörter („12 Kameras“ = „Zwölf Kameras“). Vorher war der Mittelwert künstlich schlecht (0,27).

### Charakter-Look (Runde 3)
- **Die Chrom-Maske (Rauigkeit 0,06) las sich im fertigen Shot wie ein schwarzer Bildschirm.**
  - Ursache: Ein perfekter Spiegel zeigt nur das dunkle Kapuzeninnere.
  - Lösung v2: Rauigkeit 0,2 und leuchtende Schlitzaugen (Emission 2,5). Der A/B-Draft ist deutlich lesbarer.
  - Regel: Spiegelnde Masken nie unter Rauigkeit 0,15. Augen müssen in Close-ups immer eine Lichtquelle oder einen Kontrast haben.
- **Konsistenzregel umgesetzt:** Eine Figur-Änderung bedeutet ALLE Plates mit dieser Figur neu rendern (hier 11 Standbilder + Gehszene). Die alten Plates liegen in `plates/_v1/`.
  - Shots werden über die Plate-mtime automatisch invalidiert.

### Mix (Runde 3)
- **`music.adsr` stürzte ab**, wenn ein Musik-Abschnitt kürzer war als die Attack-Zeit. Behoben (Attack ≤ Notenlänge, Test ergänzt).
- **Impacts waren zu leise:** Sie lagen 5–7 dB unter dem 80-%-RMS-Perzentil, der Referenz-Analyzer erkannte 0 statt 3–8 Impacts.
  - Lösung: `impact_big` +7 dB mit lauterem Sub-Layer, `sub_drop` +4 dB, `hit_soft` +3 dB.
  - Jetzt liegen die Reveal-Impacts bei −14 dB RMS (p80 = −15,2) mit Tiefbass-Anteil 0,39–0,56 und werden erkannt. Lautheit und Peak des Masters bleiben unverändert.
  - Regel: **Reveal-Impacts müssen das p80 des Mixes überragen.** Nach jedem Mix mit `analyze_audio.py` prüfen.
- **Spektrum nach Stimmwechsel:** Mitten 1–4 kHz 0,128 (vorher 0,042), Bass 0,37. Beides liegt im Referenzkorridor.

### Runde 4 – Stereobreite
- Mono-Ambience und Mono-Hall ergaben side/mid ≈ 0,0002 (Referenz 0,004–0,034).
- Hebel in dieser Reihenfolge: dekorrelierte L/R-Ambience → Stereo-Hall auf Dialog → Whoosh-Pan ±0,3 → Ambience-Pegel +10 dB (≈ −34,6 LUFS).
- Ergebnis: 0,0053 (im Korridor), Gesamt-LUFS unverändert −14,1.
- s15_0 „Und wessen Gesicht?“ hörte Whisper als „…Gesichter?“ (WER 0,33), „Wessen Gesicht denn?“ als „Wissengesicht im…“. „Und welches Gesicht?“ ergab WER 0. Regel: Genitiv-Fragen („wessen“) mit Maskenfilter vermeiden.
- Shot-Cache: Animationsplates müssen über Bildanzahl und mtime in den Hash eingehen, sonst bleibt ein Shot gecacht, der während eines noch laufenden Plate-Renders entstanden ist (s03 hatte nur 74/96 Bilder).
- Export: nie mit `timeout` kapseln, denn ein abgebrochener Encode hinterlässt eine kürzere, aber abspielbare Datei (social nur 68 s). render_final prüft jetzt die Dauer und überspringt nur vollständige, aktuelle Exporte. ASS/SRT werden nur bei geändertem Inhalt geschrieben.

### Runde 5 – ElevenLabs-Stimmen (mit Freigabe)
- Der Connector meldete bei `account_get_usage` fehlende Berechtigung, Stimmensuche und Generierung funktionierten trotzdem. Nicht vorschnell „nicht verbunden“ melden, sondern ein zweites Tool probieren.
- `eleven_v4` mit deutschen Inline-Tags (`[leise, angespannt]`): Alle Testzeilen hatten WER 0, auch hinter `mask_deep`/`mask_chrome`. Piper/Coqui brauchten dafür Umformulierungen.
- Erzähler-Casting nach f0 gegen die Referenz (≈ 124 Hz): Jonathan 121 Hz ✓, Hans 98 Hz (zu tief), Markus 114 Hz.
- Download-Links sind signiert und laufen ab, also gleich nach der Statusabfrage laden. Pro Abfrage maximal 20 Sessions.

## Runde 6 – Musik mit mehr Action (Nutzerwunsch)
- Nutzerfeedback: Der prozedurale Score (Fläche + Taiko auf 1/3) wirkte zu ruhig. Die Referenz-Serie nutzt meist fertige Tracks eines Fremdkünstlers. Diese dürfen wir **nicht** verwenden, es sei denn, der Nutzer hat nachweislich die Rechte.
- music.py v2 hat jetzt einen Action-Layer:
  - Halbzeit-Trap-Drums mit Kick auf 1 und auf „und von 2“, Snare auf 3, Hi-Hats in 16teln und Wirbel im 4. Takt
  - verzerrter 808-Bass
  - Spiccato-Ostinato in 16teln
  - Riser vor main, swell und outro
  - Braam-Impact am Beginn jeder main- bzw. outro-Sektion
  - Die Stille-Sektion bleibt unberührt.
- Die Musik liegt jetzt 2 dB lauter (lufs_raw −19, im Mix ≈ −23,9 LUFS). Der Dialog bleibt bei −14, das Ducking bleibt aktiv.
- mix_audio.py liest optional `music_file` (und `music_offset`) aus plan.json, etwa für ElevenLabs Music oder einen lizenzierten Track. Die dramaturgische Stille aus den Cues wird automatisch eingestanzt (−30 dB, 60-ms-Rampen), am Ende folgt ein Fade von 1,5 s.
- ElevenLabs Music (eleven_music_v2_5, 90 s, instrumental): Schätzung 2.475 Credits ≈ 0,45 $ für 2 Varianten. Der Node liegt im Flow bereit (`j4OxU4hYEGIwMgCwri0K`). Er wird nur nach Freigabe gestartet, weil eine Musik-Generierung eine neue kostenpflichtige Aktion ist.

## Runde 7 – Feste Nutzer-Musik
- Der Nutzer will in **jeder** Folge seine eigene Hintergrundmusik: Musik 4 (60,0 s), direkt danach Musik 5 (65,9 s), auf Videolänge gekürzt.
- Lautstärke „nicht zu laut, nicht zu leise“ heißt: Beide Dateien werden auf −19 LUFS angeglichen. Im Mix liegt die Musik bei ≈ −24 LUFS, die Sprache bei −14. Das entspricht dem Referenzabstand von etwa 10 dB, unter der Sprache ducked die Musik zusätzlich um 7 dB.
- Der Übergang hat 0,25 s Überblendung (gegen Klicks), am Ende kommt ein Fade-out von 1,5 s. Ist die Playlist zu kurz, wiederholt sich die letzte Datei.
- Die dramaturgische Stille vor dem Twist bleibt im Standard erhalten. Abschalten mit `plan.json → "music_silence_cue": false`.
- Spotify kommt als Musikquelle nicht in Frage: Die Dateien sind DRM-geschützt, und das Abo deckt keine Nutzung im Video. Lizenzierte Plattform-Sounds fügt man in der TikTok-App hinzu.

## Runde 8 – HyperFrames
- GSAP nie vom CDN laden, sondern lokal in `assets/gsap.min.js` (npm pack). Das CDN ist im Container gesperrt.
- `hyperframes check` meldet die Safe-Zones für TikTok, Reels und Shorts strenger als unsere Style Bible. Für die Endkarte liegen die Optionen deshalb bei y ≈ 1110 statt 1380, unterhalb von etwa 1500 px steht nichts Lesbares.
- Ein Render mit 4 s bei 1080×1920 dauert etwa 10 s, damit ist es deutlich schneller als PIL-Overlays mit Animation.

## Episode 002 „PROTOTYP – Teil 2“ (Dezember 2026)
- **Namens-Labels:** Ein OCR-Scan (rapidocr) aller 9 Referenzen fand **keine** Sprecher-Labels. Namen tauchen dort nur im Untertitel-Text auf. Die Labels gibt es auf Nutzerwunsch trotzdem, in Referenz-Typo: Cinzel in Großbuchstaben, 60 px, Tracking 8, 118 px über dem Untertitel, in der Figurenfarbe. Sie stehen 1,0–1,6 s beim Sprecherwechsel. Steuerung über `plan.json → "name_labels": true`. Bei 44 px waren sie zu klein.
- **Erzähler emotionaler und schneller:** ElevenLabs Phil mit `tempo: 1.12` (ffmpeg atempo nach dem Trim). Phil hatte unter den Testkandidaten den größten f0-Umfang (12 st) bei der besten WER, Jonathan aus Folge 1 kam auf 7 st.
- **Aussprache:** „Onyx“ wurde als „Ohne nichts“ erkannt. Abhilfe: im `say`-Feld „Onüx“ schreiben, `text` bleibt „Onyx“ für den Untertitel.
- **Cockpit-Licht:** Die Dash-Leiste mit 0,7 (Alarm 1,4) plus Seitenlicht 6 und Rim 3 reicht. Mehr Leistung ergibt einen türkisen Schleier über der Maske.
- **Polizei bei Nacht:** Weiße Karosserien lesen sich als Kisten. Funktioniert hat: Karosserie dunkel (0,12/0,13/0,15), Lichtbalken emissiv 25 und Point-Lights mit 40 000 W blau im Wechsel mit Rot.
- **Länge:** Der erste Schnitt war 63,7 s lang bei 79 % Sprachanteil. Stumme Atmo-Shots und längere min_durs brachten 81,9 s und 60 % Sprachanteil, also im Referenzbereich.
- **Offen:** Kontrast und Weißwert liegen unter der Referenz (p99 182 statt 226), Push-in-Anteil 58 % statt ≤ 39 %, kaum Shots unter 1 s. Für Folge 3: hellere Spitzlichter, mehr statische Einstellungen, 3–4 Akzentschnitte unter 1 s.

## Runde 9 – Auto fährt wirklich + Auspuff (Nutzerfeedback zu Teil 2)
- **Schweben:** `import_car` hob den Wagen pauschal um 0,16 m an. Die Bounding-Box des glTF-Modells täuscht, die Reifen sitzen schon bei z = 0,16. Jetzt wird über die tiefste Vertex-Position geerdet, der Reifen berührt den Asphalt exakt. Kontaktspiegelung und Schatten schließen damit sauber an.
- **Fahren statt Standbild mit Push-in:** Fahrszenen sind jetzt Bildfolgen (`DRIVES` in `episode-002/scenes/ep2.py`):
  - Wagen und Kamera werden pro Frame gekeyt (Tracking) und linear interpoliert.
  - Räder drehen mit v/r (`K.car_wheels`/`K.spin_wheels`, Bremssättel bleiben stehen).
  - Cycles Motion Blur mit Shutter 0,5 zieht Asphalt, Mittelstreifen und Fenster in Streifen.
  - Dazu Federungs-Wippen, Nicken beim Bremsen und Kamerawagen-Vibration.
- **Fahrprofile:** cruise (24 m/s), brake (24 → 4 m/s), launch (2,4 s stehen, dann 3,4 m/s²), Polizei-Blitzer mit 3 Hz Wechsel.
- **Renderzeit** im anim-Profil (14 Samples, 67 %) bei 1080×1920 auf 4 CPUs: Straße ≈ 16 s pro Frame. Ein 22-s-Satz Fahrten braucht damit ≈ 3 h. Lange Sequenzen per `anim_offset` mehrfach nutzen (s01/s03, s07/s12b, s10/s10b).
- **Auspuff:** `sound_design.exhaust()` ist prozedural, aber physikalisch motiviert:
  - V8-Zündimpulse mit Crossplane-Unregelmäßigkeit erzeugen das Blubbern.
  - Topf-, Rohr- und Rassel-Resonatoren plus lastabhängige Sättigung.
  - Pops & Bangs entstehen im Schub (Gas weg über 2500 U/min).
  - Ein Soft-Limiter auf 3,5 × RMS sorgt dafür, dass einzelne Knaller den Pegel nicht drücken.
  - SFX-IDs: exhaust_launch / chase / cruise / far / brake / idle.

## Episode 003 – neue Serie „DAS COLLIER“ (Gentleman-Dieb, eigene Geschichte)
- **Rechte:** Kein Netflix-„Lupin“ (Name, Figuren, Handlung geschützt). Nur gemeinfreie Motive aus Maurice Leblancs Romanen (angekündigter Diebstahl, Ablenkung, Köder) mit eigener Crew und eigener Handlung.
- **Glas in Cycles (ohne Kaustik):** Glasvitrine schluckt Licht → `visible_shadow = False` am Glas. Flächenlichter erscheinen durch das Glas als weiße Rechtecke → `visible_transmission = False` an allen Lichtern, Deckel der Vitrine löschen.
- **Edelsteine:** Emission ≤ 0,7, sonst brennt der Stein nach dem Grade aus. Glanzpunkte über kleine Flächenlichter mit `visible_diffuse = False`.
- **Dunkle Matt-Stoffe (Samt):** `Specular IOR Level` ≈ 0,04, sonst wirken sie unter Spots grau.
- **Hochformat-Brennweite:** Der 36-mm-Sensor gilt für die Höhe; horizontal ≈ 20 mm. Drei Figuren nebeneinander brauchen 20 mm Brennweite.
- **Helle Requisiten (weiße Karte):** Der Grade `interior_dark` hebt sie aus. Schrift auf Papier bleibt erst mit `grade_overrides.exposure` ≈ −1,3 bis −1,5 und höherer Bloom-Schwelle (0,92) lesbar. Immer die Kontaktabzüge der fertigen Shots prüfen, nicht nur die Plates.
- **Länge/Rhythmus:** Das erste Drehbuch kam auf 75 s und 16,7 Schnitte/min. Sechs stumme Akzentschnitte (0,8 s, Zoom 1,3–1,75 auf ein Detail bereits vorhandener Plates) plus `min_dur`-Atempausen ergaben 84,8 s und 19,1 Schnitte/min, ohne einen einzigen neuen Render.
- **Grundriss-HUD:** neue HUD-Art `floorplan` in `render_video.py`. Sie nutzt `scenes/textures/blueprint.png` der Produktion, mit Scanlinie, Zählern (`hud_lines`) und blinkender Zielmarke.
- **ElevenLabs-Regie-Tags:** Englische Tags in eckigen Klammern (`[quietly, intense]`) funktionieren mit eleven_v4 und werden nicht mitgesprochen. Kosten für 28 Zeilen ≈ 550 Credits (MCP-Rabatt).
