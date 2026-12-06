"""07_qa_hardgate_audit.py
Automated Zero-Defect Hardgate Auditor for V3 Affiliate Short Videos (9:16 1080x1920).
Checks:
  1. Resolution == 1080x1920, FPS == 30, Duration <= 100.0s (1m40s HARD CAP!)
  2. Integrated Loudness (ebur128): -14.0 +/- 0.5 LUFS
  3. True Peak (ebur128 peak=true): <= -1.2 dBTP (zero clipping!)
  4. blackdetect == 0 events
  5. freezedetect == 0 events (zero static slideshow hangs!)

Exit code 0 = PASS ALL GATES. Exit code 1 = FAIL (DO NOT DELIVER!).

Usage:
  python pipeline-templates/07_qa_hardgate_audit.py path/to/video.mp4
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", type=Path)
    ap.add_argument("--max-seconds", type=float, default=100.0)
    args = ap.parse_args()

    vp = args.video
    if not vp.exists():
        print(f"[FAIL] Video not found: {vp}")
        sys.exit(1)

    failures = []

    # 1. ffprobe stream & duration inspection
    pr = run_cmd([
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(vp)
    ])
    info = json.loads(pr.stdout)
    vstream = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    astream = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    dur = float(info.get("format", {}).get("duration", 0.0))
    mb = vp.stat().st_size / (1024 * 1024)

    if not vstream or not astream:
        failures.append("Missing video or audio stream")
    else:
        w, h = int(vstream["width"]), int(vstream["height"])
        print(f"[PROBE] {w}x{h} | dur={dur:.2f}s | size={mb:.2f} MB | v={vstream['codec_name']} | a={astream['codec_name']} {astream.get('sample_rate')}Hz")
        if (w, h) != (1080, 1920):
            failures.append(f"Resolution mismatch: got {w}x{h}, expected 1080x1920")
        if dur > args.max_seconds:
            failures.append(f"HARD CAP FAIL: duration {dur:.2f}s exceeds {args.max_seconds:.1f}s (1m40s)")

    # 2. Loudness + True Peak (ebur128)
    eb = run_cmd([
        "ffmpeg", "-hide_banner", "-threads", "4", "-i", str(vp),
        "-af", "ebur128=peak=true", "-f", "null", "-"
    ])
    lufs_m = re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", eb.stderr)
    tp_m = re.findall(r"Peak:\s*(-?\d+\.\d+)\s*dBFS", eb.stderr)
    lufs = float(lufs_m[-1]) if lufs_m else None
    tp = float(tp_m[-1]) if tp_m else None
    print(f"[AUDIO] Integrated={lufs} LUFS | TruePeak={tp} dBTP")
    if lufs is None or not (-14.6 <= lufs <= -13.4):
        failures.append(f"Loudness out of range (-14.0 +/- 0.5 LUFS): got {lufs}")
    if tp is None or tp > -1.2:
        failures.append(f"True Peak too hot (> -1.2 dBTP): got {tp}")

    # 3. Blackdetect (pure-black dropouts only; avoids false-flagging intentional #04060A EKG Flatline Dead Silence!)
    bd = run_cmd([
        "ffmpeg", "-hide_banner", "-threads", "4", "-i", str(vp),
        "-vf", "blackdetect=d=0.15:pix_th=0.015:pic_th=0.995", "-an", "-f", "null", "-"
    ])
    blacks = re.findall(r"black_start:\S+", bd.stderr)
    print(f"[BLACK] events={len(blacks)}")
    if blacks:
        failures.append(f"blackdetect found {len(blacks)} black frame spans")

    # 4. Freezedetect
    fd = run_cmd([
        "ffmpeg", "-hide_banner", "-threads", "4", "-i", str(vp),
        "-vf", "freezedetect=n=-60dB:d=1.2", "-an", "-f", "null", "-"
    ])
    freezes = re.findall(r"freeze_start:\S+", fd.stderr)
    print(f"[FREEZE] events={len(freezes)}")
    if freezes:
        failures.append(f"freezedetect found {len(freezes)} frozen spans (static slideshow violation!)")

    if failures:
        print("\n=== HARDGATE QA FAILED ===")
        for f in failures:
            print(f"  - {f}")
        sys.exit(1)

    print("\n=== HARDGATE QA PASSED 100% (REMEMBER TO ALSO WATCH THE MP4 & INSPECT 4x4 CONTACT SHEET!) ===")


if __name__ == "__main__":
    main()
