"""run_v3_pipeline.py
ONE-COMMAND CONFIG-DRIVEN ORCHESTRATOR FOR AGENT CUKI.
Runs the complete V3 Affiliate Studio Pipeline end-to-end from `<episode-dir>/episode_config.json`
so Cuki NEVER has to hand-code ffmpeg slideshows or rewrite 1,000 lines of HTML/GSAP!

Before running this command, prepare inside `<episode-dir>/`:
  1. `episode_config.json` (cloned from `episode_config.example.json` & customized for your product)
  2. `plates/` containing 4 DISTINCT 2K Google Flow S-POV2 vertical plates (width >= 1500px)
  3. `products/` containing transparent zero-halo PNG cutouts (`hero`, `zonk`, `detail`)
     (or drop raw studio photos into `products/raw/` and run `01_fetch_and_cutout_product_template.py` first!)

Usage:
  python pipeline-templates/run_v3_pipeline.py --episode-dir episodes/EP01_lipstik
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TPL_DIR = REPO_ROOT / "pipeline-templates"


def run_step(label: str, cmd: list[str]):
    print(f"\n{'=' * 72}\n[PIPELINE] {label}\n{'=' * 72}", flush=True)
    r = subprocess.run(cmd)
    if r.returncode != 0:
        raise RuntimeError(f"Step failed ({label}) with exit code {r.returncode}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode-dir", type=Path, required=True)
    ap.add_argument("--env-file", type=Path, default=None)
    ap.add_argument("--skip-cutout", action="store_true", help="Skip step 01 if products/*.png cutouts are already ready")
    args = ap.parse_args()

    ep_dir = args.episode_dir.resolve()
    cfg_path = ep_dir / "episode_config.json"
    if not cfg_path.exists():
        raise FileNotFoundError(
            f"Missing {cfg_path}!\n"
            f"Copy {REPO_ROOT / 'episode_config.example.json'} -> {cfg_path} and edit it for your product."
        )
    ep_cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    slug = ep_cfg.get("episode_slug", ep_dir.name)
    py = sys.executable

    if not args.skip_cutout and (ep_dir / "products" / "raw").exists():
        run_step("STEP 01 - Real Product Cutout & QC Sheet", [
            py, str(TPL_DIR / "01_fetch_and_cutout_product_template.py"), "--episode-dir", str(ep_dir)
        ])

    vo_cmd = [py, str(TPL_DIR / "02_generate_vo_and_word_sync_template.py"), "--episode-dir", str(ep_dir)]
    if args.env_file:
        vo_cmd += ["--env-file", str(args.env_file)]
    run_step("STEP 02 - 1.00x Natural Gemini VO + Exact Word-Level Sync", vo_cmd)

    run_step("STEP 03 - Tone.js 48kHz Stereo Stems + earshot Film Kit", [
        py, str(TPL_DIR / "03_render_tone_bgm_and_earshot_sfx.py"), "--episode-dir", str(ep_dir)
    ])

    run_step("STEP 04 - Stereo Mix + 0.70s Dead Silence Drop + -14 LUFS Mastering", [
        py, str(TPL_DIR / "04_mix_master_audio_template.py"), "--episode-dir", str(ep_dir)
    ])

    run_step("STEP 05A - Visual Spot-Check (3x2 Keyframes)", [
        py, str(TPL_DIR / "05_render_short_v3_gsap_template.py"), "--episode-dir", str(ep_dir), "--spotcheck"
    ])

    run_step("STEP 05B - Full 1080x1920 @ 30fps Playwright Chromium + GSAP 3.15 Render", [
        py, str(TPL_DIR / "05_render_short_v3_gsap_template.py"), "--episode-dir", str(ep_dir)
    ])

    out_mp4 = ep_dir / "deliverables" / f"{slug}_V3_MASTER.mp4"
    run_step("STEP 07 - STRICT ANTI-CHEAT HARDGATE QA AUDIT", [
        py, str(TPL_DIR / "07_qa_hardgate_audit.py"), str(out_mp4), "--episode-dir", str(ep_dir)
    ])

    print(f"\n[DONE] Video V3 Master passed 100% hardgates: {out_mp4}", flush=True)
    print(f"[NEXT] INSPECT {ep_dir / 'deliverables' / '04_QA_CONTACT_SHEET_V3_9x16.jpg'} AND WATCH THE MP4 BEFORE DELIVERING!", flush=True)


if __name__ == "__main__":
    main()
