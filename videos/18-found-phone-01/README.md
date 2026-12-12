# FOUND PHONE · Part 1

Neue englische Folge (eigene Story, eigene Szene): Nachts an der Bushaltestelle liegt ein fremdes Handy (pinke Hülle, Hasen-Sticker, „Lily“). „Dad“ schreibt, eine unbekannte Nummer ruft an: „That's not my dad.“ Dann kommt ein Mann, der auf Lilys Sperrbildschirm zu sehen ist, während „Dad“ weiter schreibt, obwohl der Mann die Hände in den Taschen hat. Der letzte Bus hält. Umfrage am Ende: **GIVE IT TO HIM** oder **GET ON THE BUS**.

| Datei | Inhalt |
|---|---|
| `renders/found-phone-01.mp4` | Video 1080×1920, 30 fps, H.264/AAC, Untertitel eingebrannt, 98 s |
| `renders/found-phone-01.srt` | Untertitel separat |
| `index.html`, `timeline.js` | editierbare Quelle (Szene, Texte, Zeiten, Geräusche) |
| `assets/voice_en/` | Stimmen (ElevenLabs eleven_v4) + `words.json` (Wort-Zeiten aus den ElevenLabs-Zeitstempeln) |
| `assets/voice_en/takes/` | Hörprobe Lily (Take A wurde verwendet) |
| `scripts/sfx.py` | alle Geräusche selbst synthetisiert (Klingelton, Bus, Bremse, Tür, Nacht …) |
| `build.sh` | kompletter Neubau (ohne Zugangsdaten) |
| `CAPTION.md` | Caption + Hinweis zur KI-Kennzeichnung |

Stimmen: Ich = „Cole – Casual, Calm“, Lily (am Telefon, Filter im Mix) = „Adina – Neutral and Clear“ (Teen Girl), der Mann = „Silas – Weathered Villain“.

Vorschau einer Stelle: `node scripts/serve.js` → `http://localhost:8123/?t=60` · Kontrollbilder: `node scripts/stills.js <ordner> 1 20 60`
