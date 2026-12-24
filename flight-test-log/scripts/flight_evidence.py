"""Read-only evidence inventory and same-phase cycle calculations for flight logs."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys


def ffmpeg_exe():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError, OSError):
        return None


def video_info(exe, path):
    if not exe:
        return {"probe_warning": "未找到 ffmpeg，视频参数待核"}
    try:
        # -i without an output prints stream info and then exits nonzero.
        info = subprocess.run(
            [exe, "-nostdin", "-hide_banner", "-protocol_whitelist", "file", "-i", str(path.resolve())],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            timeout=30, encoding="utf-8", errors="replace"
        ).stderr
    except (OSError, subprocess.TimeoutExpired):
        return {"probe_warning": "视频元数据读取失败"}
    stream = next((s for s in info.splitlines() if "Stream #" in s and "Video: " in s
                   and "attached pic" not in s), None)
    if not stream:
        return {"probe_warning": "没有识别到视频流"}
    fields = {
        "duration": (info, r"Duration:\s*(\d+:\d+:\d+(?:\.\d+)?)"),
        "encoded_size": (stream, r"\b(\d{2,}x\d{2,})\b"),
        "stream_fps": (stream, r"([\d.]+) fps\b"),
        "capture_fps_tag": (info, r"com\.android\.capture\.fps\s*:\s*([\d.]+)"),
    }
    result = {k: m[1] for k, (src, pat) in fields.items() if (m := re.search(pat, src))}
    result["audio_stream"] = bool(re.search(r"Stream #.*Audio:", info))
    return result


def inventory(paths):
    camera = {".mp4", ".mov", ".mkv", ".m4v", ".avi", ".webm", ".mts"}
    still = {".jpg", ".jpeg", ".png", ".heic", ".webp", ".tiff", ".avif"}
    exe = ffmpeg_exe() if any(f.suffix.lower() in camera for f in paths) else None
    seen, counts, rows = {}, Counter(), []
    for path in paths:
        ext = path.suffix.lower()
        kind = "V" if ext in camera else "P" if ext in still else "F"
        counts[kind] += 1
        item = {"id": f"{kind}{counts[kind]:02d}", "file": path.name}
        rows.append(item)
        try:
            if not path.is_file():
                raise FileNotFoundError
            item["bytes"] = path.stat().st_size
            if item["bytes"] == 0:
                item["error"] = "空文件"
                continue
            digest = hashlib.sha256()
            with path.open("rb") as src:
                for chunk in iter(lambda: src.read(1024 * 1024), b""):
                    digest.update(chunk)
            fingerprint = digest.hexdigest()
            item["sha256"] = fingerprint
            if fingerprint in seen:
                item["identical_to"] = seen[fingerprint]
            else:
                seen[fingerprint] = item["id"]
            if kind == "V":
                item.update(video_info(exe, path))
        except OSError as exc:
            item["error"] = type(exc).__name__
    return rows


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_subparsers(dest="mode", required=True)
    modes.add_parser("media", help="按输入顺序盘点原件").add_argument("files", type=Path, nargs="+")
    modes.add_parser("cycles", help="连续同相位峰，按真实秒数输入").add_argument("peaks", type=float, nargs="+")
    args = cli.parse_args()
    if args.mode == "media":
        out = inventory(args.files)
        status = int(any("error" in item or "probe_warning" in item for item in out))
    else:
        t = args.peaks
        if len(t) < 2 or any(x < 0 or not math.isfinite(x) for x in t):
            cli.error("至少需要两次同相位峰的有效非负时间戳")
        dt = [y - x for x, y in zip(t, t[1:])]
        if min(dt) <= 0:
            cli.error("时间戳需严格递增")
        elapsed = t[-1] - t[0]
        out = {"start_s": t[0], "end_s": t[-1], "complete_cycles": len(dt),
               "elapsed_s": round(elapsed, 6), "intervals_s": [round(x, 6) for x in dt],
               "segment_mean_hz": round(len(dt) / elapsed, 3)}
        status = 0
    print(json.dumps(out, ensure_ascii=False, indent=2, allow_nan=False))
    return status


if __name__ == "__main__":
    sys.exit(main())
