# Steckbrief: Manni dreht auf (Klasse D, „Problem, das nur Bass löst“)

Grundlage: sieben Referenzclips, je rund 61 s plus Abspann. Alle mit /watch angesehen, Drops am Bass gemessen.

## Beobachtet
| Clip | Drop | Zweiter Drop | Was er auslöst |
|---|---|---|---|
| Parkplatz | 0:40 | – | Auto hüpft in die Lücke |
| Ampel | 0:40,5 | – | Ampel wird grün |
| Autoaufzug | 0:35 | 0:56 | Aufzug fährt |
| Drive-in | 0:31 | 0:54 | Bestellung wird riesig |
| Schnee | 0:38,5 | 0:55 | Schnee fliegt weg |
| Tanken | 0:37 | am Ende | Auto dreht sich |
| Safari | 0:38 | – | Tiere tanzen |

- 0:00–0:08: ein Satz Lage, dann „Und am Ende …“ als Vorgriff auf den Schluss.
- 0:08–0:30: „Versuch eins“, „Versuch zwei“, dazwischen eine genervte Nebenfigur mit immer demselben letzten Wort.
- 0:26–0:36: Frage an die Zuschauer oder „Markier ihn“.
- Direkt vor dem Drop: Regler oder angehaltenes Bild, 0,5–1 s.
- Drop: sofort Nacht, buntes Licht, Farbwechsel je Schlag, hüpfendes Auto, alle tanzen, fast kein Sprecher, 6–12 s. Zähler im Bild.
- Danach Tag, Problem gelöst, neues Problem, letzter Zwischenruf.
- Bild: runde, glatte 3D-Figuren, offenes altes Auto, ein Wort je Untertitel, schräge Comicwörter oben, Schnitt alle 1–2 s.

## Vermutete Wirkung (nicht belegt)
Der Vorgriff und das Warten auf den Drop geben einen Grund dranzubleiben. Zur Haltequote gibt es keine Zahlen.

## Produktionsregeln
1. Der Bass muss etwas **körperlich bewegen** (Folge 1: Welle hebt die Fähre). Der Drop löst das Problem und macht es schlimmer.
2. Drop bei 0:30–0:40, 24 Schläge. Alle Schnitte darin auf dem Schlag: `['drop', n(4), …]`.
3. Schlussbild mit Text mindestens 2 s stehen lassen (`tail` 2,5).
4. Vor dem Drop Musik nur dünn und leise wie aus einem kleinen Radio (Hochpass 220 Hz), am Regler lauter, dann alles auf: mindestens 6 dB lauter und 10 dB mehr Bass als davor.
5. Zweiter, kürzerer Drop (12 Schläge) kurz vor Schluss führt an einen dritten Ort.
6. Schlusswort der Nebenfiguren ist „Freundchen!“. Nicht das Wort der Vorlage nehmen.
7. Pro Folge ein Running Gag, der im letzten Bild zurückkommt (Folge 1: Uwes Pommes und die Möwe).
8. **Zwei Tonfassungen:** `schnitt.py $P` schreibt `mix.wav` mit Lied, `schnitt.py $P lied_=eigen_ mix_eigen.wav` die freie Fassung. Einmal rendern, Ton austauschen.
9. Lied, `mix.wav` und die Lied-Fassung **nie ins Repo** (öffentlich, geschützte Musik). Ohne Lieddatei in der Sitzung: nur freie Fassung bauen und den Creator um das Lied bitten.
10. Themen der Vorlage meiden: Parkplatz, Ampel, Aufzug, Drive-in, Schnee, Tanken, Safari, Waschanlage.
