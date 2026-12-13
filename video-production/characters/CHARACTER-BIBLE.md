# Character Bible – Serie „PROTOTYP“

**Konsistenz-Prinzip:** Jede Figur ist *ein* prozedurales 3D-Modell (`blender_kit.figure(name, mask=…)`). Es gibt keine Bildgenerierung pro Szene. Gesicht, Augenfarbe, Kleidung und Proportionen können sich daher technisch nicht verändern: kein Morphing, keine zusätzlichen Finger, kein Kostümwechsel.

Die Referenzblätter rendert `character_sheet.py` direkt aus diesem Modell (`renders/sheet_<name>.jpg`):
- Ansichten: vorn, 3/4, Seite, hinten, Close-up
- Emotionen als Körperhaltung

**Emotionen ohne Mimik:** Wie bei den Referenzfiguren tragen alle Masken. Emotion entsteht über:
1. Haltung (Pose)
2. Kamera (Nähe, Push-in)
3. Licht (Masken-LED, Gegenlicht)
4. Stimme

Gemeinsame Basis (alle drei):
- Größe 1,75 m, stilisierter Körper (Skin-Modifier), schlank-athletisch
- Schwarzer Hoodie RGB (0.012, 0.012, 0.015) ≈ `#030304`, Kapuze tief mit Gesichtsöffnung, Kragenwulst
- Keine Logos, keine Schrift, keine Waffen

---

## KUNO – der Planer
| | |
|---|---|
| Maske | **Origami**: weiß-elfenbeinfarbene, facettierte Fläche `#EBE8E0`, Rauigkeit 0,45, schwarze Dreiecksaugen, Mittelfalz |
| Persönlichkeit | trocken, ruhig, denkt drei Schritte voraus; Humor durch Untertreibung |
| Hintergrund | ehemaliger Sicherheitstechniker; kennt Kamerasysteme von innen |
| Motivation | Beweisen, dass man ohne Gewalt gewinnen kann; loyal zu Mara |
| Typische Haltung | aufrecht, Gewicht mittig, Arme ruhig („stand“); zeigt beim Erklären („point“) |
| Wiedererkennung | hellste Maske im Bild, kantige Silhouette |
| Stimme | Coqui thorsten-VITS, −3 Halbtöne, Masken-Filter („mask_deep“), ruhig, 1,02× Tempo |
| Signaturmoment | „Wir spielen ihnen einfach die letzten vier Minuten nochmal vor.“ |

## SOL – die Fahrerin/der Fahrer (bewusst offen)
| | |
|---|---|
| Maske | **Signal**: orange Strickmaske `#F2470A` (Wellen-Bump), schwarzes Visierband, **Cyan-LED-Augenbalken** (emissiv, Stärke 18) |
| Persönlichkeit | ungeduldig, impulsiv, mutig; stellt die Fragen, die der Zuschauer stellt |
| Hintergrund | Rennstrecken-Mechaniker, kennt jedes Auto am Klang |
| Motivation | einmal das schnellste Auto der Welt fahren |
| Typische Haltung | sprungbereit, Knie leicht gebeugt, Hände vorn („ready“); unruhige Kamera (Shake 1,0–1,6) |
| Wiedererkennung | einzige Farbmaske mit Licht, im Dunkeln sofort lesbar |
| Stimme | Piper karlsson-low, −2 Halbtöne, „mask_deep“ |
| Signaturmoment | „Und wessen Gesicht?“ |

## MARA – die Ingenieurin
| | |
|---|---|
| Maske | **Chrom (v2)**: gebürstetes Chrom (Metall 1,0, Rauigkeit 0,2), schmale, schwach kalt-weiß leuchtende Schlitzaugen (Emission 2,5, `#BFE0FF`); fängt Lichter als Fläche und spiegelt die Umgebung weich |
| Persönlichkeit | schweigsam, präzise, kontrolliert, darunter tiefe Kränkung |
| Hintergrund | Chefkonstrukteurin von ONYX bei VANTEK; drei Jahre Arbeit, dann entlassen, Name aus den Plänen gelöscht |
| Motivation | holt sich zurück, was sie gebaut hat. Das ist kein Diebstahl, sondern eine Rückholung (Staffel-Frage) |
| Typische Haltung | still, langsame Gänge, trägt die Tasche („bag“); in Close-ups frontal, Kamera ruhig (linear Push-in) |
| Wiedererkennung | Spiegelmaske; reflektiert Scheinwerfer, wenn ONYX aufwacht |
| Stimme | Coqui css10 (weiblich), −2 Halbtöne, „mask_chrome“ (leichter Chorus, metallische Präsenz) |
| Signaturmoment | „Ich hab es gebaut.“ |

## ONYX – das Auto (Figur!)
| | |
|---|---|
| Modell | CarConcept (Khronos glTF Sample Assets, CC-BY 4.0, Eric Chadwick / Darmstadt Graphics Group), neu lackiert |
| Lack | fast schwarz RGB (0.008, 0.009, 0.011), Klarlack |
| Persönlichkeit | „schläft“ unter der Plane; erwacht mit Scheinwerfern, sobald es Mara erkennt |
| Daten (fiktiv) | 1.400 PS, 0–100 km/h in 1,9 s, 4 E-Motoren, Gesichtserkennung statt Schlüssel |

## VANTEK – der Gegenspieler (Firma)
Fiktiver Hersteller. Rotes, emissives Logo (Rajdhani Bold) `#F21F1A`. Kalt, industriell, Testhalle 4.

---

## Konsistenz-Check (automatisch + manuell)
- **Konstruktiv:** Masken-Materialien und Hoodie-Farbe sind Konstanten in `blender_kit.py`. Jede Plate nutzt dieselbe `figure()`-Funktion, daher ist Identität per Code garantiert (kein pixelbasierter Check nötig). `tests/test_consistency.py` prüft, dass die Masken-Konstanten dieser Bibel entsprechen.
- **Manuell:** Kontaktbogen aller Plates. Prüfen: richtige Maske je Figur, Tasche nur bei Mara (außer bei Positionswechsel), Kapuze immer auf.
