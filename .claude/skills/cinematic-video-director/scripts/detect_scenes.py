#!/usr/bin/env python3
"""Schnitterkennung (PySceneDetect ContentDetector) + Shot-Statistik.

Usage: python3 detect_scenes.py <video> <out.json> [--threshold 27] [--min-len 0.25]
"""
import argparse
import statistics as st

from common import probe, save_json


def detect(video, threshold=27.0, min_len=0.25):
    from scenedetect import ContentDetector, detect as sd_detect
    info = probe(video)
    fps = info["fps"]
    scenes = sd_detect(str(video), ContentDetector(threshold=threshold,
                                                   min_scene_len=max(1, int(min_len * fps))))
    shots = [{"i": k, "start": round(a.get_seconds(), 3), "end": round(b.get_seconds(), 3),
              "dur": round(b.get_seconds() - a.get_seconds(), 3)} for k, (a, b) in enumerate(scenes)]
    if not shots:
        shots = [{"i": 0, "start": 0.0, "end": info["duration"], "dur": info["duration"]}]
    return info, shots


def stats(shots, duration):
    d = [s["dur"] for s in shots]
    return {"n_shots": len(d), "mean": round(st.mean(d), 3), "median": round(st.median(d), 3),
            "min": round(min(d), 3), "max": round(max(d), 3),
            "stdev": round(st.pstdev(d), 3), "cuts_per_min": round((len(d) - 1) / duration * 60, 1),
            "share_under_1s": round(sum(x < 1 for x in d) / len(d), 3),
            "share_1_to_3s": round(sum(1 <= x < 3 for x in d) / len(d), 3),
            "share_over_3s": round(sum(x >= 3 for x in d) / len(d), 3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--threshold", type=float, default=27.0)
    ap.add_argument("--min-len", type=float, default=0.25)
    a = ap.parse_args()
    info, shots = detect(a.video, a.threshold, a.min_len)
    s = stats(shots, info["duration"])
    save_json({"tech": info, "stats": s, "shots": shots}, a.out)
    print(a.out, s)


if __name__ == "__main__":
    main()
