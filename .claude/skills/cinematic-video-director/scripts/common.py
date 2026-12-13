"""Gemeinsame Helfer für alle Skripte des Skills."""
import json
import subprocess
from pathlib import Path


def probe(path):
    """ffprobe -> dict mit den wichtigsten technischen Eckdaten."""
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format",
                          "-show_streams", str(path)], capture_output=True, text=True, check=True)
    d = json.loads(out.stdout)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    num, den = map(int, v["avg_frame_rate"].split("/"))
    return {
        "file": str(path), "duration": round(float(d["format"]["duration"]), 3),
        "size_bytes": int(d["format"]["size"]), "bitrate_total": int(d["format"].get("bit_rate", 0)),
        "width": v["width"], "height": v["height"], "fps": round(num / den, 3) if den else None,
        "frames": int(v.get("nb_frames", 0)), "vcodec": v["codec_name"], "profile": v.get("profile"),
        "pix_fmt": v.get("pix_fmt"), "color_space": v.get("color_space"),
        "color_transfer": v.get("color_transfer"), "vbitrate": int(v.get("bit_rate", 0)),
        "acodec": a and a["codec_name"], "sample_rate": a and int(a["sample_rate"]),
        "channels": a and a["channels"], "abitrate": a and int(a.get("bit_rate", 0)),
    }


def save_json(obj, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=1))


def load_json(path):
    return json.loads(Path(path).read_text())


def hexcol(rgb):
    return "#%02X%02X%02X" % tuple(int(round(c)) for c in rgb)
