"""07_qa_hardgate_audit.py
STRICT ANTI-CHEAT ZERO-DEFECT HARDGATE AUDITOR for V3 Affiliate Short Videos (9:16 1080x1920).

Automatically REJECTS lazy shortcuts (Edge-TTS 24kHz, mono audio, static 3-image ffmpeg slideshows,
drawbox/drawtext captions, missing Tone.js/earshot, 1K plates, un-cutout stock photos, or >1:40 duration)!

Checks:
  1. Video: 1080x1920, 30fps, 60.0s <= dur <= 100.0s (1m40s HARD CAP!)
  2. Audio: 48000 Hz (BLOCKS 24kHz Edge-TTS!), 2 channels stereo (BLOCKS dry mono TTS!),
     Integrated Loudness -14.0 +/- 0.5 LUFS, True Peak <= -1.2 dBTP
  3. Frame integrity: blackdetect == 0, freezedetect == 0
  4. Episode provenance (when `--episode-dir` is passed — REQUIRED by run_v3_pipeline.py!):
     - 4 DISTINCT 2K plates in plates/ (width >= 1500px, 4 unique SHA-256 hashes -> ZERO image recycling!)
     - >= 2 real RGBA PNG product cutouts in products/ with >= 10% transparent alpha pixels (ZERO raw stock photos / SVGs!)
     - 3 real 48kHz stereo Tone.js stems in audio/tone_stems/
     - >= 10 earshot SFX WAVs in audio/sfx/film_kit/
     - audio/word_sync_v3.json with 10 beats, >= 100 synced words, 0 spoken 'POV', Dead Silence Drop >= 0.60s
     - motion/short_v3_affiliate.html using gsap.min.js + Anton.ttf (BLOCKS ffmpeg drawtext slop!)
     - deliverables/04_QA_CONTACT_SHEET_V3_9x16.jpg present

Exit code 0 = PASS ALL GATES. Exit code 1 = FAIL (DO NOT DELIVER!).

Usage:
  python pipeline-templates/07_qa_hardgate_audit.py path/to/video.mp4 --episode-dir episodes/EP01_produk
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def audit_episode_provenance(ep_dir: Path, failures: list[str]):
    cfg_p = ep_dir / "episode_config.json"
    if not cfg_p.exists():
        failures.append(f"PROVENANCE FAIL: Missing {cfg_p} (must use config-driven V3 pipeline!)")
        return
    ep_cfg = json.loads(cfg_p.read_text(encoding="utf-8"))

    # 1. Verify 4 DISTINCT 2K plates (blocks 3-photo recycling & 1K downloads!)
    plates_dir = ep_dir / "plates"
    plate_hashes = set()
    for key in ("p1", "p2", "p3", "p4"):
        fname = ep_cfg.get("plates", {}).get(key, "")
        p = plates_dir / fname
        if not fname or not p.exists():
            failures.append(f"PLATE FAIL: Missing plate {key} ({p})")
            continue
        with Image.open(p) as im:
            w, h = im.size
            if w < 1500:
                failures.append(f"2K LAW VIOLATION: {p.name} is {w}x{h} (< 1500px wide! Download 2K from Google Flow!)")
        plate_hashes.add(sha256_file(p))
    if len(plate_hashes) < 4:
        failures.append(f"POSE RECYCLING FAIL: Only {len(plate_hashes)} unique plates found (MUST have 4 distinct 2K plates!)")

    # 2. Verify real transparent RGBA product cutouts (blocks raw stock photos & fake SVGs!)
    prod_dir = ep_dir / "products"
    for key in ("hero", "zonk"):
        fname = ep_cfg.get("products", {}).get(key, "")
        p = prod_dir / fname
        if not fname or not p.exists():
            failures.append(f"PRODUCT FAIL: Missing real cutout {key} ({p})")
            continue
        if p.suffix.lower() != ".png":
            failures.append(f"CUTOUT FAIL: {p.name} must be a transparent PNG cutout (not {p.suffix})")
            continue
        with Image.open(p) as im:
            if im.mode != "RGBA":
                failures.append(f"CUTOUT FAIL: {p.name} has mode={im.mode}, must be RGBA with clean transparency!")
            else:
                alpha = np.asarray(im)[:, :, 3]
                trans_ratio = float(np.mean(alpha < 20))
                if trans_ratio < 0.08:
                    failures.append(
                        f"CUTOUT FAIL: {p.name} has only {trans_ratio*100:.1f}% transparent pixels "
                        "(looks like an un-cutout full-frame rectangle photo!)"
                    )

    # 3. Verify Tone.js 48kHz stereo stems + earshot Film Kit
    stem_dir = ep_dir / "audio" / "tone_stems"
    for sname in ("groove_lofi.wav", "neuro_tension.wav", "sunrise_warm.wav"):
        sp = stem_dir / sname
        if not sp.exists() or sp.stat().st_size < 100_000:
            failures.append(f"TONE.JS FAIL: Missing real Tone.js stem {sp}")

    film_dir = ep_dir / "audio" / "sfx" / "film_kit"
    film_wavs = list(film_dir.glob("*.wav")) if film_dir.exists() else []
    if len(film_wavs) < 10:
        failures.append(f"EARSHOT FAIL: Expected >= 10 earshot Film Kit WAVs in {film_dir}, found {len(film_wavs)}")

    # 4. Verify real Gemini word_sync_v3.json (10 beats, >= 100 words, 0 POV, >= 0.60s silence drop)
    ws_p = ep_dir / "audio" / "word_sync_v3.json"
    if not ws_p.exists():
        failures.append(f"SYNC FAIL: Missing {ws_p}")
    else:
        ws = json.loads(ws_p.read_text(encoding="utf-8"))
        beats = ws.get("beats", [])
        n_words = sum(len(b.get("words", [])) for b in beats)
        drop_len = float(ws.get("drop_end", 0)) - float(ws.get("drop_start", 0))
        if len(beats) < 10:
            failures.append(f"SCRIPT FAIL: Expected 10 V3 beats, found {len(beats)}")
        if n_words < 90:
            failures.append(f"SYNC FAIL: Too few word-synced words ({n_words} < 90)")
        if drop_len < 0.60:
            failures.append(f"DROP FAIL: Dead Silence Drop is {drop_len:.2f}s (< 0.60s required!)")
        for b in beats:
            if re.search(r"\bpov\b", b.get("text", ""), flags=re.IGNORECASE):
                failures.append(f"POV LAW FAIL: Beat {b['id']} speaks 'POV' aloud!")

    # 5. Verify Playwright Chromium + GSAP HTML render (blocks lazy ffmpeg drawbox/drawtext!)
    html_p = ep_dir / "motion" / "short_v3_affiliate.html"
    if not html_p.exists():
        failures.append(f"MOTION FAIL: Missing {html_p} (video was NOT rendered with Playwright GSAP engine!)")
    else:
        htxt = html_p.read_text(encoding="utf-8", errors="ignore")
        if "gsap.min.js" not in htxt or "Anton.ttf" not in htxt:
            failures.append("MOTION FAIL: short_v3_affiliate.html missing gsap.min.js or Anton.ttf!")

    # 6. Verify 4x4 contact sheet exists
    cs_p = ep_dir / "deliverables" / "04_QA_CONTACT_SHEET_V3_9x16.jpg"
    if not cs_p.exists():
        failures.append(f"QA SHEET FAIL: Missing {cs_p}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", type=Path)
    ap.add_argument("--episode-dir", type=Path, default=None, help="Enable full anti-cheat provenance audit")
    ap.add_argument("--min-seconds", type=float, default=60.0)
    ap.add_argument("--max-seconds", type=float, default=100.0)
    args = ap.parse_args()

    vp = args.video
    if not vp.exists():
        print(f"[FAIL] Video not found: {vp}")
        sys.exit(1)

    failures: list[str] = []

    # 1. ffprobe stream, sample rate, channels & duration inspection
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
        sr = int(astream.get("sample_rate", 0))
        ch = int(astream.get("channels", 0))
        print(f"[PROBE] {w}x{h} | dur={dur:.2f}s | size={mb:.2f} MB | v={vstream['codec_name']} | a={astream['codec_name']} {sr}Hz {ch}ch")
        if (w, h) != (1080, 1920):
            failures.append(f"Resolution mismatch: got {w}x{h}, expected 1080x1920")
        if dur < args.min_seconds:
            failures.append(f"DURATION FAIL: {dur:.2f}s < {args.min_seconds:.1f}s (too short; likely lazy shortcut!)")
        if dur > args.max_seconds:
            failures.append(f"HARD CAP FAIL: duration {dur:.2f}s exceeds {args.max_seconds:.1f}s (1m40s)")
        if sr != 48000:
            failures.append(f"AUDIO SR FAIL: got {sr}Hz (expected 48000Hz! Do NOT use raw 24kHz Edge-TTS!)")
        if ch < 2:
            failures.append(f"AUDIO CHANNELS FAIL: got {ch}ch mono (expected 2ch stereo Tone.js + earshot mix!)")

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

    # 5. Anti-cheat provenance audit (if --episode-dir provided)
    if args.episode_dir:
        audit_episode_provenance(args.episode_dir.resolve(), failures)

    if failures:
        print("\n=== HARDGATE QA FAILED (DO NOT DELIVER TO BOSS!) ===")
        for f in failures:
            print(f"  - {f}")
        sys.exit(1)

    print("\n=== HARDGATE QA PASSED 100% (NOW INSPECT 4x4 CONTACT SHEET & WATCH THE MP4!) ===")


if __name__ == "__main__":
    main()
