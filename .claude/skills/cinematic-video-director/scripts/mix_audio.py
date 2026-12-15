#!/usr/bin/env python3
"""PHASE 10 – Audio: Sprache + Musik (Score) + SFX + Atmo -> Stems + Mix (presets/audio-mixing.json).

- Dialog-Bus: Zeilen exakt auf Timeline; Figuren in der Halle mit kurzem Raumhall, Erzähler trocken
- Musik-Bus: music.py rendert die Cues der Timeline; Sidechain-Ducking per Sprach-Hüllkurve
- SFX-Bus: IDs aus sfx-library.json, Sync-Punkt auf Ereigniszeit (riser: Sync auf nächsten Schnitt)
- Atmo-Bus: Betten je Plate-Gruppe mit Crossfades an Schnitten
- Master: Lautheit auf Ziel-LUFS, True-Peak-Limiter (4x Oversampling-Prüfung)
Ausgabe: <prod>/audio/mix/{dialog,music,sfx,ambience,mix}.wav + mix_report.json
Usage: python3 mix_audio.py <prod_dir>
"""
import json
import sys
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import resample_poly

sys.path.insert(0, str(Path(__file__).resolve().parent))
import music as M  # noqa: E402
import sound_design as SD  # noqa: E402
from common import load_json, save_json  # noqa: E402

SR = 48000
SKILL = Path(__file__).resolve().parents[1]
MIX = json.loads((SKILL / "presets/audio-mixing.json").read_text())


def place(bus, x, t, gain=1.0):
    i = int(round(t * SR))
    if i < 0:
        x = x[-i:]
        i = 0
    if i >= len(bus) or not len(x):
        return
    x = x[: len(bus) - i]
    if x.ndim == 1:
        bus[i:i + len(x)] += (x * gain)[:, None]
    else:
        bus[i:i + len(x)] += x * gain


def lufs(x):
    m = pyln.Meter(SR)
    try:
        return m.integrated_loudness(x)
    except Exception:
        return -70.0


def set_lufs(x, target):
    l = lufs(x)
    return x * 10 ** ((target - l) / 20) if l > -69 else x


def true_peak_db(x):
    up = resample_poly(x, 4, 1, axis=0)
    return 20 * np.log10(np.max(np.abs(up)) + 1e-12)


def limit(x, ceiling_db=-1.5, look=0.005):
    """Lookahead-Peak-Limiter: Verstärkung = min(1, Decke/Spitze), Minimum-Filter (2×Lookahead) + Glättung (Lookahead)
    -> Verstärkung erreicht ihr Minimum vor jeder Spitze, keine Übersteuerung, kein Makeup-Gain."""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    c = 10 ** (ceiling_db / 20)
    peak = np.max(np.abs(x), axis=1)
    g = np.minimum(1.0, c / np.maximum(peak, 1e-9))
    n = int(look * SR)
    g = minimum_filter1d(g, 2 * n + 1)
    g = uniform_filter1d(g, n + 1)
    return x * g[:, None]


def envelope(x, att=0.02, rel=0.35):
    mono = np.abs(x.mean(1)) if x.ndim > 1 else np.abs(x)
    hop = 240
    e = np.array([mono[i:i + hop].max() for i in range(0, len(mono), hop)])
    out = np.zeros_like(e)
    a, r = np.exp(-hop / (att * SR)), np.exp(-hop / (rel * SR))
    v = 0.0
    for k, s in enumerate(e):
        v = a * v + (1 - a) * s if s > v else r * v + (1 - r) * s
        out[k] = v
    return np.repeat(out, hop)[: len(mono)]


def group_of(spec):
    if spec.get("hud"):
        return "hud"
    p = spec.get("plate", "")
    if p.startswith(("ext_", "cu_kuno_ext", "cu_sol_ext", "cu_mara_ext", "crew_walk")) or p.endswith("_ext"):
        return "exterior_rain" if spec.get("rain") else "exterior_dry"
    return "interior"


def resolve_music(prod, plan):
    """Reihenfolge: plan.json music_file (str oder Liste, "procedural" = music.py) → Preset default_playlist.
    Pfade: relativ zur Produktion oder zum Repo-Root. Fehlende Dateien → Warnung + prozeduraler Fallback."""
    spec = plan.get("music_file", MIX["music"].get("default_playlist"))
    if not spec or spec == "procedural":
        return []
    spec = [spec] if isinstance(spec, str) else spec
    root = SKILL.parents[2]
    out = []
    for f in spec:
        cand = [prod / f, root / f]
        hit = next((c for c in cand if c.exists()), None)
        if hit is None:
            print(f"WARNUNG: Musikdatei fehlt: {f} → prozeduraler Score")
            return []
        out.append(hit)
    return out


def _decode(path, offset=0.0):
    import subprocess
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(offset), "-i", str(path), "-ar", str(SR), "-ac", "2", tmp.name], check=True)
        x, _ = sf.read(tmp.name, dtype="float32", always_2d=True)
    return x


def load_music_file(paths, dur, cues, offset=0.0, silence_cue=True):
    """Musikdateien nacheinander (kurze Überblendung, damit kein Klick entsteht), jede Datei auf gleiche
    Lautheit, auf Videolänge geschnitten; ist die Playlist zu kurz, wird die letzte Datei wiederholt.
    Optional wird die dramaturgische Stille aus den Cues eingestanzt (−30 dB, 60-ms-Rampen). Ende: Fade 1,5 s."""
    paths = [paths] if not isinstance(paths, (list, tuple)) else list(paths)
    n = int(dur * SR)
    xf = int(MIX["music"].get("playlist_xfade", 0.25) * SR)
    parts = [set_lufs(_decode(p, offset if i == 0 else 0.0), MIX["music"].get("playlist_lufs_raw", -19)) for i, p in enumerate(paths)]
    x = parts[0]
    k = 1
    while len(x) < n + xf:
        y = parts[min(k, len(parts) - 1)]
        if xf and len(x) > xf and len(y) > xf:
            r = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
            x = np.concatenate([x[:-xf], x[-xf:] * (1 - r) + y[:xf] * r, y[xf:]])
        else:
            x = np.concatenate([x, y])
        k += 1
    x = x[:n]
    g = np.ones(n, np.float32)
    cs = sorted(cues)
    for i, (t0, kind) in enumerate(cs):
        if kind != "silence" or not silence_cue:
            continue
        t1 = cs[i + 1][0] if i + 1 < len(cs) else dur
        a, b, r = int(t0 * SR), int(t1 * SR), int(0.06 * SR)
        g[a:b] = 10 ** (-30 / 20)
        g[max(0, a - r):a] = np.linspace(1, g[a], len(g[max(0, a - r):a]))
        g[b:b + r] = np.linspace(g[min(b, n - 1)], 1, len(g[b:b + r]))
    fo = int(1.5 * SR)
    g[-fo:] *= np.linspace(1, 0, fo)
    return x * g[:, None]


def main(prod):
    prod = Path(prod)
    tl = load_json(prod / "edit/timeline.json")
    dur = tl["duration"] + MIX.get("end_pad", 0.6)
    n = int(dur * SR)
    out_dir = prod / "audio/mix"
    out_dir.mkdir(parents=True, exist_ok=True)
    buses = {k: np.zeros((n, 2), np.float32) for k in ("dialog", "music", "sfx", "ambience")}
    shots = {s["id"]: s for s in tl["shots"]}

    # ---------------- Dialog
    try:
        from pedalboard import Pedalboard, Reverb
        hall = Pedalboard([Reverb(room_size=0.35, damping=0.5, wet_level=MIX["dialog"]["hall_wet"], dry_level=1.0, width=1.0)])
    except Exception:
        hall = None
    for ln in tl["events"]["lines"]:
        x = SD.load_wav(prod / f"audio/voice/{ln['key']}.wav")
        sid = ln["key"].rsplit("_", 1)[0]
        if hall is not None and ln["who"] != "N" and group_of(shots[sid]["spec"]) == "interior":
            x = hall(np.stack([x, x]), SR).T  # Stereo-Hall: trockene Stimme mittig, Raum breit
        place(buses["dialog"], x, ln["start"], 10 ** (MIX["dialog"]["gain_db"] / 20))

    # ---------------- Musik
    cues = [(t, k) for t, k in tl["events"]["music"]]
    if not cues or cues[0][0] > 0.01:
        cues.insert(0, (0.0, "intro"))
    mpath = out_dir / "score.wav"
    plan = load_json(prod / "screenplay/plan.json")
    files = resolve_music(prod, plan)
    if files:  # Nutzer-Playlist / lizenzierte Musik statt prozeduralem Score
        mus = load_music_file(files, dur, cues, plan.get("music_offset", 0.0), plan.get("music_silence_cue", True))
        sf.write(mpath, mus, SR)
        print("Musik:", " → ".join(f.name for f in files))
    else:
        M.render(cues, dur, str(mpath), stems_dir=out_dir / "music_stems")
    mus, _ = sf.read(mpath, dtype="float32", always_2d=True)
    mus = set_lufs(mus[:n], MIX["music"]["lufs_raw"])
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    env = envelope(buses["dialog"])
    thr = MIX["music"]["duck_threshold"]
    depth = 10 ** (-MIX["music"]["duck_db"] / 20)
    duck = 1 - (1 - depth) * np.clip(env / thr, 0, 1)
    buses["music"] = mus * duck[:, None]

    # ---------------- SFX
    report_sfx = []
    for e in tl["events"]["sfx"]:
        spec = SD.LIB["sounds"][e["id"]]
        x, sync = SD.render_sfx(e["id"])
        t = e["t"]
        if spec.get("align") == "next_cut":
            sh = shots[e["shot"]]
            t = sh["start"] + sh["dur"]
        pan = spec.get("pan", (0.3 if len(report_sfx) % 2 else -0.3) if "whoosh" in e["id"] else 0.0)
        if pan and x.ndim == 1:  # gleichlautes Panning für Bewegungsgeräusche
            x = np.stack([x * np.sqrt((1 - pan) / 2) * 1.414, x * np.sqrt((1 + pan) / 2) * 1.414], 1)
        place(buses["sfx"], x, t - sync, 10 ** (MIX["sfx"]["gain_db"] / 20))
        report_sfx.append({"id": e["id"], "t": round(t, 3), "start": round(t - sync, 3)})
    # Sprache hat Vorrang: SFX (Motor, Auspuff-Knaller) unter Dialog leicht absenken, in Pausen voll
    sd = MIX["sfx"].get("duck_db", 0)
    if sd:
        dsfx = 1 - (1 - 10 ** (-sd / 20)) * np.clip(env / thr, 0, 1)
        buses["sfx"] = buses["sfx"] * dsfx[:, None]

    # ---------------- Atmo (Bett je Gruppe, 0,3 s Crossfade)
    amb_cache = {}
    xf = int(0.3 * SR)
    for s in tl["shots"]:
        gname = group_of(s["spec"])
        if s["spec"].get("music") == "silence":
            gname = "interior"
        if gname not in amb_cache:
            spec = dict(SD.LIB["ambience"][gname])
            gdb = spec.pop("gain_db", -30)
            gen = spec.pop("gen")
            g = SD.GENS[gen]
            # Stereo-Atmo: links/rechts aus verschiedenen Seeds (dekorreliert) -> natürliche Breite
            # (Referenz Seite/Mitte 0,004–0,034; vorher 0,000 = mono)
            import inspect
            if "seed" in inspect.signature(g).parameters:
                base = spec.pop("seed", 11)
                L, R = g(dur=dur, seed=base, **spec), g(dur=dur, seed=base + 101, **spec)
                n2 = min(len(L), len(R))
                amb = np.stack([0.8 * L[:n2] + 0.2 * R[:n2], 0.2 * L[:n2] + 0.8 * R[:n2]], 1)
            else:
                amb = g(dur=dur, **spec)
            amb_cache[gname] = amb * 10 ** (gdb / 20)
        a = amb_cache[gname]
        i0, i1 = int(s["start"] * SR), int((s["start"] + s["dur"]) * SR)
        seg = a[i0:i1 + xf].copy()
        if len(seg) > 2 * xf:
            ramp = np.linspace(0, 1, xf) if seg.ndim == 1 else np.linspace(0, 1, xf)[:, None]
            seg[:xf] *= ramp
            seg[-xf:] *= ramp[::-1]
        place(buses["ambience"], seg, s["start"] - (0.15 if s["start"] > 0 else 0))

    # ---------------- Master
    stems = {k: buses[k] for k in buses}
    mix = sum(stems.values())
    # Lautheit + Lookahead-Limiter iterativ (pedalboard.Limiter fügt Makeup-Gain hinzu -> nicht verwendet)
    for _ in range(4):
        mix = set_lufs(mix, MIX["master"]["lufs"])
        mix = limit(mix, MIX["master"]["limiter_db"])
        if abs(lufs(mix) - MIX["master"]["lufs"]) < 0.2:
            break
    tp = true_peak_db(mix)
    if tp > MIX["master"]["true_peak_db"]:
        mix *= 10 ** ((MIX["master"]["true_peak_db"] - tp - 0.05) / 20)
    # Fade-out am Ende
    fo = int(0.4 * SR)
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    sf.write(out_dir / "mix.wav", mix, SR, subtype="PCM_24")
    # Stems im gleichen Pegelverhältnis wie der Mix
    gain = np.sqrt(np.mean(mix ** 2)) / (np.sqrt(np.mean(sum(stems.values()) ** 2)) + 1e-12)
    for k, v in stems.items():
        sf.write(out_dir / f"{k}.wav", v * gain, SR, subtype="PCM_24")
    rep = {"lufs": round(float(lufs(mix)), 2), "true_peak_db": round(float(true_peak_db(mix)), 2),
           "dialog_lufs": round(float(lufs(stems["dialog"] * gain)), 2), "music_lufs": round(float(lufs(stems["music"] * gain)), 2),
           "sfx_lufs": round(float(lufs(stems["sfx"] * gain)), 2), "ambience_lufs": round(float(lufs(stems["ambience"] * gain)), 2),
           "music_cues": cues, "sfx": report_sfx, "duration": round(dur, 2)}
    save_json(rep, out_dir / "mix_report.json")
    print(json.dumps({k: v for k, v in rep.items() if k not in ("sfx", "music_cues")}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
