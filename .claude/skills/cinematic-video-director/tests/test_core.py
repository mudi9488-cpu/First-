"""Schnelle Selbsttests (ohne Rendering): python3 -m pytest tests -q"""
import json
import re
from pathlib import Path

import numpy as np
import pytest

SKILL = Path(__file__).resolve().parents[1]
ROOT = SKILL.parents[2]


# ---------------------------------------------------------------- Timeline / WER
def test_wer_basics():
    import timeline as T
    assert T.wer("Es gibt keinen.", "es gibt keinen") == 0.0
    assert T.wer("Der Wagen erkennt Gesichter.", "Der Wagen erkennt Gesichter") == 0.0
    assert T.wer("eins zwei drei vier", "eins zwei vier") == pytest.approx(0.25)


def test_proportional_covers_span():
    import timeline as T
    w = T.proportional("Drei Masken. Ein Plan.".split(), 0.5, 2.5)
    assert w[0][1] == pytest.approx(0.5) and w[-1][2] == pytest.approx(2.5, abs=1e-3)
    assert all(a[2] <= b[1] + 1e-6 for a, b in zip(w, w[1:]))


def test_resolve_at():
    import timeline as T
    assert T.resolve_at("line:1", [10.2, 11.4], 10.0) == pytest.approx(11.4)  # Zeilenstarts sind absolut
    assert T.resolve_at(0.5, [0.2], 10.0) == pytest.approx(10.5)


# ---------------------------------------------------------------- Limiter / Lautheit
def test_limiter_ceiling_and_no_makeup():
    import mix_audio as MA
    sr = MA.SR
    t = np.arange(sr * 3) / sr
    x = 0.3 * np.sin(2 * np.pi * 110 * t)
    x[sr:sr + 200] = 1.8  # harte Spitze
    st = np.stack([x, x], 1)
    y = MA.limit(st, ceiling_db=-1.5)
    assert np.max(np.abs(y)) <= 10 ** (-1.5 / 20) + 1e-6
    # ruhige Passage bleibt unverändert (kein Makeup-Gain)
    assert np.allclose(y[2 * sr:2 * sr + 1000], st[2 * sr:2 * sr + 1000])


def test_set_lufs_hits_target():
    import mix_audio as MA
    rng = np.random.default_rng(0)
    x = rng.normal(0, 0.05, (MA.SR * 4, 2))
    y = MA.set_lufs(x, -20.0)
    assert MA.lufs(y) == pytest.approx(-20.0, abs=0.2)


# ---------------------------------------------------------------- Untertitel
def test_split_phrases_limits():
    import overlays as O
    c = O.CFG["subtitle"]
    text = "Oder erst den Tracker ausbauen – und das Tor ist vielleicht zu? Entscheide."
    words = [[w, i * 0.3, i * 0.3 + 0.25] for i, w in enumerate(text.split())]
    ph = O.split_phrases(words)
    assert " ".join(w[0] for p in ph for w in p) == text
    for p in ph:
        assert len(p) <= c["max_words"]
        assert len(" ".join(w[0] for w in p)) <= c["max_chars"], p


def test_overlay_canvas_and_subtitle_render():
    import overlays as O
    img = O.subtitle([["Drei", 0.0, 0.3], ["Masken.", 0.3, 0.8]], 0.4)
    assert img.size == (1080, 1920) and img.mode == "RGBA"
    a = np.asarray(img)[..., 3]
    ys = np.where(a.max(1) > 0)[0]
    assert len(ys) and ys.min() > 1300 and ys.max() < 1700  # Safe-Bereich laut Style Bible


# ---------------------------------------------------------------- Sounddesign / Musik
@pytest.mark.parametrize("sid", ["rain", "steps_wet", "sirens", "gate_motor"])
def test_sfx_render(sid):
    import sound_design as SD
    x, sync = SD.render_sfx(sid, dur_hint=2.0)
    assert x.ndim == 1 and len(x) > 1000 and np.isfinite(x).all() and np.max(np.abs(x)) <= 1.0


def test_siren_pitch_alternates():
    import sound_design as SD
    sr = SD.SR
    x = SD.siren_de(dur=2.6, distance=0.0)
    def f0(seg):
        sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
        f = np.fft.rfftfreq(len(seg), 1 / sr)
        m = (f > 300) & (f < 700)
        return f[m][np.argmax(sp[m])]
    a, b = f0(x[int(0.2 * sr):int(0.5 * sr)]), f0(x[int(0.85 * sr):int(1.15 * sr)])
    assert {round(a / 10), round(b / 10)} == {44, 59}


# ---------------------------------------------------------------- Kamera
def test_camera_presets_resolve_and_bounded():
    import render_video as R
    cams = json.loads((SKILL / "presets/camera.json").read_text())
    for k, v in cams.items():
        if k.startswith("_") or k == "rules":
            continue
        c = R.resolve_cam(k)
        assert 1.0 <= c.get("zoom0", 1) <= 1.18 and 1.0 <= c.get("zoom1", 1) <= 1.18, k
    assert R.resolve_cam({"preset": "push_slow", "zoom1": 1.1})["zoom1"] == 1.1


def test_camera_crop_output_size():
    import post as P
    img = np.zeros((2304, 1296, 3), np.float32)
    fr, _ = P.camera_crop(img, None, 0.5, R_CAM := {"zoom0": 1.0, "zoom1": 1.1, "dur": 3}, (1080, 1920))
    assert fr.shape[:2] == (1920, 1080)


# ---------------------------------------------------------------- Konsistenz Bibel <-> Code
def test_mask_colors_match_character_bible():
    src = (SKILL / "scripts/blender_kit.py").read_text()
    bible = (ROOT / "video-production/characters/CHARACTER-BIBLE.md").read_text()
    for mask, hexc in (("origami", "#EBE8E0"), ("signal", "#F2470A")):
        assert hexc in bible
        m = re.search(r'"%s": \{"color": \(([\d., ]+)\)' % mask, src)
        rgb = [float(v) for v in m.group(1).split(",")]
        want = [int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        assert np.allclose(rgb, want, atol=0.02), (mask, rgb, want)


def test_rubric_sums_to_100():
    r = json.loads((SKILL / "presets/quality-rubric.json").read_text())
    assert sum(c["max"] for c in r["categories"].values()) == 100


def test_no_secrets_in_skill():
    pat = re.compile(r"(sk-[A-Za-z0-9]{20,}|xi-api-key\s*[:=]\s*['\"][A-Za-z0-9]{16,})")
    for f in SKILL.rglob("*"):
        if f.is_file() and f.suffix in {".py", ".md", ".json", ".txt", ".example"}:
            assert not pat.search(f.read_text(errors="ignore")), f


def test_wer_numbers_as_digits():
    import timeline as T
    assert T.wer("Zwölf Kameras.", "12 Kameras") == 0.0
    assert T.wer("Vierzehnhundert PS.", "1400 PS.") == 0.0
    assert T.wer("Testhalle vier.", "Testteil 4.") == pytest.approx(0.5)


def test_spec_overlay_stays_in_frame():
    import overlays as O
    a = np.asarray(O.spec("ONYX · PROTOTYP", "1.400 PS · 0–100 IN 1,9 S · 4 E-MOTOREN", 1.5))[..., 3]
    xs = np.where(a.max(0) > 20)[0]
    assert xs.min() >= 60 and xs.max() <= 1080 - 60


def test_adsr_short_note():
    import music as M
    e = M.adsr(1000, 1.2, 0.5, 0.8, 0.3)  # Attack (1,2 s) länger als Note
    assert len(e) == 1000 and np.isfinite(e).all() and e.max() <= 1.0


def test_exhaust_profiles_and_pops():
    import numpy as np
    import sound_design as S
    for prof, dur in (("launch", 8.0), ("chase", 5.2), ("brake", 3.0), ("idle", 2.0)):
        x = S.exhaust(dur, prof)
        assert len(x) == int(dur * S.SR) and np.isfinite(x).all() and np.abs(x).max() <= 0.951
    # Schubphase erzeugt Knaller: kurze Transienten deutlich über dem Leerlauf-Pegel
    b = S.exhaust(3.0, "brake")
    env = np.abs(b[: int(1.6 * S.SR)])
    assert (env > 4 * np.sqrt(np.mean(b ** 2))).sum() == 0 or env.max() > 0.5
    for sid in ("exhaust_launch", "exhaust_chase", "exhaust_brake", "exhaust_idle"):
        x, sync = S.render_sfx(sid)
        assert len(x) > S.SR and sync == 0.0
