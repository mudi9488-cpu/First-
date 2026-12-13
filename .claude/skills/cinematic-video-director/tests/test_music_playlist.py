"""Nutzer-Playlist: Datei A, direkt danach B, auf Videolänge geschnitten, Stille-Cue und Fade-out."""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import mix_audio as MA  # noqa: E402


def _tone(path, f, dur):
    t = np.arange(int(dur * MA.SR)) / MA.SR
    sf.write(path, 0.3 * np.sin(2 * np.pi * f * t), MA.SR)


def test_playlist_order_length_and_silence(tmp_path):
    a, b = tmp_path / "a.wav", tmp_path / "b.wav"
    _tone(a, 220, 3.0)
    _tone(b, 880, 4.0)
    x = MA.load_music_file([a, b], 6.0, [(0.0, "main"), (4.0, "silence"), (4.6, "main")])
    assert x.shape == (int(6.0 * MA.SR), 2)

    def dom(t):  # dominante Frequenz um t
        seg = x[int(t * MA.SR):int((t + 0.2) * MA.SR), 0]
        return np.argmax(np.abs(np.fft.rfft(seg))) * MA.SR / len(seg)
    assert abs(dom(1.0) - 220) < 10 and abs(dom(3.5) - 880) < 10   # A zuerst, dann B
    loud = np.abs(x[int(1.0 * MA.SR):int(1.2 * MA.SR)]).max()
    quiet = np.abs(x[int(4.2 * MA.SR):int(4.4 * MA.SR)]).max()
    assert quiet < loud * 0.05                                      # Stille-Cue −30 dB
    assert np.abs(x[-10:]).max() < 1e-3                             # Fade-out am Ende


def test_playlist_loops_last_file_when_short(tmp_path):
    a = tmp_path / "a.wav"
    _tone(a, 440, 1.0)
    x = MA.load_music_file([a], 3.0, [])
    assert len(x) == int(3.0 * MA.SR) and np.abs(x[int(2.2 * MA.SR):int(2.4 * MA.SR)]).max() > 0.05
