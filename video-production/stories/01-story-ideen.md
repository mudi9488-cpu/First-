# Story-Entwicklung – 10 Ideen → 3 Konzepte → 1 Produktion

Grundlage: die Formel aus `analysis/storytelling/storytelling-analyse.md` (interaktive Mitmach-Serie:
Rückblick auf die Zuschauerwahl → Komplikation → Auto-/Technik-Fakten → Eskalation → neue A/B-Wahl).
Alle Ideen sind **eigenständig** (eigene Welt, eigene Crew, eigene Fahrzeuge, keine realen Marken),
übernehmen aber Ton, Tempo, Zielgruppe (junge, auto- und heistaffine TikTok-Zuschauer, DE) und die Mitmach-Mechanik.

Bewertung 1–10, Spalten: Hook · Emotion · Originalität · Spannung · Verständlichkeit · Visuelles Potenzial ·
Überraschung · Bindung · Stiltreue · Umsetzbarkeit (mit unserer CPU-Blender-Pipeline). Ø = Mittelwert.

| # | Arbeitstitel | Logline | H | E | O | S | V | Vis | Ü | B | Stil | Ums | Ø |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **PROTOTYP** | Drei Maskierte holen in der Nacht vor der Weltpremiere einen Hyper-Prototyp aus dem Werk – doch das Auto erkennt eine von ihnen: Sie hat es gebaut. | 9 | 9 | 8 | 9 | 9 | 9 | 9 | 9 | 9 | 8 | **8,8** |
| 2 | PARKHAUS 7 | Crew sitzt nach Ladenschluss im 7. Stock eines Parkhauses fest; jede Folge = eine Etage tiefer, Polizei kommt von unten. | 8 | 5 | 8 | 8 | 10 | 7 | 6 | 9 | 8 | 10 | 7,9 |
| 3 | OPAS WAGEN | Ein Enkel holt mit zwei Freunden den gestohlenen Oldtimer seines Großvaters aus einer illegalen Nacht-Auktion zurück. | 7 | 10 | 7 | 7 | 9 | 7 | 7 | 8 | 7 | 7 | 7,6 |
| 4 | LETZTE FÄHRE | Ein gesuchtes Auto auf der letzten Nachtfähre über die Grenze – die Polizei ist mit an Bord. | 8 | 6 | 7 | 8 | 8 | 8 | 7 | 7 | 7 | 6 | 7,2 |
| 5 | TUNNEL | Stromausfall im längsten Stadttunnel: zwei Crews, ein Ausgang, 3 Minuten bis das Licht zurückkommt. | 8 | 5 | 7 | 9 | 7 | 8 | 7 | 7 | 8 | 7 | 7,3 |
| 6 | DER FAHRER | Ein Fluchtfahrer, der für jeden fährt – heute merkt er unterwegs, dass der Kunde sein Bruder ist. | 7 | 8 | 6 | 7 | 8 | 6 | 8 | 7 | 6 | 7 | 7,0 |
| 7 | ZEHN MINUTEN | Echtzeit-Serie: jede Folge zeigt exakt eine Minute einer Flucht, Zeitstempel durchgehend im Bild. | 8 | 4 | 7 | 8 | 7 | 6 | 5 | 8 | 7 | 8 | 6,8 |
| 8 | SCHNEEPASS | Verfolgung über einen gesperrten Alpenpass im Schneesturm, Räumfahrzeug als Gegenspieler. | 7 | 5 | 7 | 8 | 8 | 9 | 6 | 7 | 6 | 4 | 6,7 |
| 9 | DIE KOPIE ZURÜCK | Eine Crew merkt, dass eine Nachahmer-Crew in ihren Masken Taten begeht – und jagt sie. | 7 | 6 | 6 | 7 | 6 | 7 | 7 | 7 | 8 | 7 | 6,8 |
| 10 | DATENKOFFER | Ein Kurier soll einen Koffer übergeben; unterwegs piept der Koffer – er enthält einen Countdown. | 7 | 4 | 5 | 8 | 8 | 6 | 6 | 7 | 7 | 8 | 6,6 |

**Begründungen der Spitzenwerte (kurz)**
- *PROTOTYP*: Hook ist eine verbotene Neugier („Dieses Auto gibt es offiziell nicht“) – sofort verständlich in einem Bild
  (abgedecktes Auto, rote Laserlinien). Fiktives Hypercar → Auto-Fan-Fakten (PS, 0–100) ohne Markenrechte.
  Emotionale Fallhöhe durch Reveal mit Setup/Payoff (Gesichtserkennung). Passt 1:1 zur Nacht-/Industrie-Ästhetik
  und zu unserem verfügbaren 3D-Auto (CarConcept, CC-BY 4.0).
- *PARKHAUS 7*: beste Umsetzbarkeit (ein Set, wiederverwendbar) und klarste Raumlogik, aber wenig Emotion.
- *OPAS WAGEN*: stärkste Emotion und „Robin-Hood“-Moral, aber schwächerer Hook, Oldtimer-Modell fehlt.

## Top 3 – ausgearbeitet

### A) PROTOTYP (gewählt)
- **Welt**: Werksgelände eines fiktiven Herstellers („VANTEK“), Testhalle 4, Regen, Nacht vor der Weltpremiere.
- **Crew** (eigene Figuren, siehe `characters/`): KUNO (Origami-Maske, Planer, trocken), SOL (orange Strickmaske
  mit LED-Augen, Fahrer, ungeduldig), MARA (Chrom-Maske, schweigsam – das Geheimnis der Staffel).
- **Staffelfrage**: Warum will Mara genau dieses Auto? → Antwort in Folge 1 (Reveal), neue Frage: Was hat VANTEK
  im Auto versteckt?
- **Folge 1**: Einbruch ohne Gewalt (Kameras auf Endlosschleife statt Zerstörung – „smarter als die Referenz“),
  Reveal des Autos, Problem (keine Schlüssel, Gesichtserkennung), Fehler im Plan (auf dem Monitor regnet es,
  draußen nicht mehr), Twist (Auto erkennt Mara), Wahl A/B.
- **Folgen 2–4 (Skizze)**: A „durchs Tor“ → Verfolgung, VANTEK kann das Auto fernsteuern / B „Tracker ausbauen“ →
  im Tracker ist eine Speicherkarte mit Beweisen, die VANTEK belasten … Finale: Mara übergibt die Beweise öffentlich.

### B) PARKHAUS 7 (Reserve, ideal als Low-Budget-Staffel)
Etage pro Folge, je ein neues Auto pro Ebene, Countdown-HUD, Wahl „Rampe oder Aufzug“. Stärken: Set-Wiederverwendung.

### C) OPAS WAGEN (Reserve, emotionalste Staffel)
Nacht-Auktion in einer alten Werkstatt; das Herz der Story ist ein Foto im Handschuhfach.

## Entscheidung
PROTOTYP gewinnt (Ø 8,8): höchste Werte in Hook, Überraschung, Bindung und Stiltreue; produzierbar mit der
vorhandenen Pipeline; enthält ein echtes emotionales Zentrum, das den Referenzen fehlt (dort sind Figuren nur
Funktionsträger). Inhaltliche Leitplanke: keine realistischen Einbruchs-/Waffen-Anleitungen, keine Gewalt gegen
Personen, Technik bleibt fiktiv (Gesichtserkennung, Kamera-Schleife als Erzählmittel, nicht als Anleitung).
