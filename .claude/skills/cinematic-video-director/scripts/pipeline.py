#!/usr/bin/env python3
"""cinematic-video-director – Orchestrator der 15 Produktionsphasen mit Checkpoints.

Befehle:
  analyze <video...>              Referenzen analysieren (Phase 1), Style-Paletten + Querschnitt neu (Phase 2)
  status  <prod>                  Phasenstatus einer Produktion (was ist fertig, was veraltet)
  plates  <prod> [profile]        3D-Plates rendern (Phase 7/8; Szenen-Skripte unter <prod>/scenes/*.py)
  voice   <prod>                  Sprachproduktion (Phase 9)
  storyboard <prod>               Drehbuch + Storyboard-Tafel (Phase 4/6)
  edit    <prod>                  Timeline + Bild (Phase 11/12)
  mix     <prod>                  Musik + SFX + Mix (Phase 10)
  render  <prod>                  Untertitel + Exporte (Phase 15)
  qa      <prod>                  Referenzvergleich + Qualitätsbericht (Phase 13)
  prompts <prod> [--model m]      Bild-/Video-Prompts je Shot für externe Modelle (keine Generierung, keine Kosten)
  produce <prod>                  voice -> edit -> storyboard -> mix -> render -> qa
Jeder Schritt ist einzeln wiederholbar; gecachte Ergebnisse (Stimmen, Shots) werden wiederverwendet.
Log: <prod>/logs/pipeline.log (Zeit, Schritt, Dauer, Rückgabecode).
"""
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VP = HERE.parents[3] / "video-production"   # <repo>/.claude/skills/<skill>/scripts -> <repo>/video-production


def sh(prod, name, cmd, cwd=None):
    t = time.time()
    print(f"\n▶ {name}: {' '.join(map(str, cmd))}", flush=True)
    rc = subprocess.run([str(c) for c in cmd], cwd=cwd).returncode
    dt = time.time() - t
    if prod:
        (Path(prod) / "logs").mkdir(exist_ok=True)
        with open(Path(prod) / "logs/pipeline.log", "a") as f:
            f.write(json.dumps({"t": time.strftime("%Y-%m-%d %H:%M:%S"), "step": name, "sec": round(dt, 1), "rc": rc}) + "\n")
    if rc:
        sys.exit(f"✖ {name} fehlgeschlagen (rc {rc}) – Log oben; Schritt einzeln wiederholbar.")
    print(f"✔ {name} ({dt:.0f}s)")


def py(script):
    return [sys.executable, HERE / script]


def newer(a, b):
    """True, wenn Ziel b fehlt oder älter als irgendeine Quelle a ist."""
    b = Path(b)
    if not b.exists():
        return True
    return any(Path(x).exists() and Path(x).stat().st_mtime > b.stat().st_mtime for x in a)


def analyze(videos):
    for v in videos:
        v = Path(v)
        n = v.stem
        A = VP / "analysis"
        sh(None, f"Szenen {n}", py("detect_scenes.py") + [v, A / f"technical/scenes-{n}.json"])
        sh(None, f"Kontaktbogen {n}", py("extract_frames.py") + ["shots", v, A / f"technical/scenes-{n}.json", VP / f"references/contact-sheets/{n}-shots.jpg"])
        sh(None, f"Farbe {n}", py("analyze_colors.py") + [v, A / f"technical/scenes-{n}.json", A / f"visual/colors-{n}.json", "--exclude-tail", "4.2"])
        sh(None, f"Bewegung {n}", py("analyze_motion.py") + [v, A / f"technical/scenes-{n}.json", A / f"cinematic/motion-{n}.json", "--exclude-tail", "4.2"])
        wav = VP / f"references/extracted-audio/{n}.wav"
        sh(None, f"Audio extrahieren {n}", ["ffmpeg", "-y", "-loglevel", "error", "-i", v, "-ac", "2", "-ar", "44100", wav])
        sh(None, f"Transkript {n}", py("transcribe_audio.py") + [wav, A / f"voices/transcript-{n}.json"])
        sh(None, f"Audioanalyse {n}", py("analyze_audio.py") + [wav, A / f"music/audio-{n}.json", "--transcript", A / f"voices/transcript-{n}.json", "--exclude-tail", "4.2"])
        sh(None, f"Report {n}", py("report_reference.py") + [A, n, A / f"reports/{n}.md"])
    sh(None, "Style-Paletten", py("style_palettes.py") + [VP / "analysis", VP / "style-bible"])
    sh(None, "Querschnitt aller Referenzen", py("compare_references.py") + [VP / "analysis"])


def status(prod):
    p = Path(prod)
    rows = [("Plan", p / "screenplay/plan.json"), ("Stimmen", p / "audio/voice/lines.json"), ("Timeline", p / "edit/timeline.json"),
            ("Bild", p / "edit/picture.mp4"), ("Mix", p / "audio/mix/mix.wav"), ("Export", next(iter((p / "exports").glob("*_master.mp4")), p / "exports/-")),
            ("Vergleich", p / "quality-control/compare/report.md"), ("QA", p / "quality-control/qa_report.md")]
    prev = None
    for name, f in rows:
        state = "fehlt" if not f.exists() else ("VERALTET" if prev and prev.exists() and prev.stat().st_mtime > f.stat().st_mtime else "ok")
        print(f"{name:10s} {state:9s} {f}")
        prev = f if f.exists() else prev
    plates = list((p / "scenes/plates").glob("*.png"))
    print(f"Plates: {len([x for x in plates if not x.stem.endswith('_depth')])}")


def main():
    if len(sys.argv) < 2:
        print(__doc__); return
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "analyze":
        return analyze(args)
    prod = Path(args[0]).resolve()
    if cmd == "status":
        return status(prod)
    if cmd == "plates":
        prof = args[1] if len(args) > 1 else "still"
        for s in sorted((prod / "scenes").glob("*.py")):
            sh(prod, f"Plates {s.stem}", [sys.executable, s.name, "all", prof], cwd=prod / "scenes")
        return
    steps = {
        "voice": lambda: sh(prod, "Stimmen", py("generate_voice.py") + [prod / "screenplay/plan.json", prod / "audio/voice"]),
        "storyboard": lambda: sh(prod, "Storyboard", py("generate_storyboard.py") + [prod]),
        "edit": lambda: (sh(prod, "Timeline", py("timeline.py") + [prod]), sh(prod, "Bild", py("render_video.py") + [prod])),
        "mix": lambda: sh(prod, "Mix", py("mix_audio.py") + [prod]),
        "render": lambda: sh(prod, "Export", py("render_final.py") + [prod]),
        "qa": lambda: qa(prod),
        "prompts": lambda: sh(prod, "Prompts", py("generate_prompts.py") + [prod] + args[1:]),
    }
    if cmd == "produce":
        for k in ("voice", "edit", "storyboard", "mix", "render", "qa"):
            steps[k]()
        return status(prod)
    if cmd not in steps:
        sys.exit(f"Unbekannter Befehl {cmd}\n{__doc__}")
    steps[cmd]()


def qa(prod):
    nos = next((prod / "exports").glob("*_nosubs.mp4"))
    master = next((prod / "exports").glob("*_master.mp4"))
    sh(prod, "Referenzvergleich", py("compare_reference.py") + [prod, nos, prod / "audio/mix/mix.wav"])
    sh(prod, "QA", py("quality_check.py") + [prod, master])


if __name__ == "__main__":
    main()
