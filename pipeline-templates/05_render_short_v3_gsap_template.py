"""Build & Render v3 Studio-Grade Affiliate Short (87.91s <= 1:40 HARD CAP!):
- Beats 1..5 (0:00 -> 32.26s): Verified v2 GSAP + SVG Hypnogram + EKG Flatline Drop + Swiss Slam + 460nm + 3D Cards
- Scene 6 (32.26s -> 58.85s): REAL 1920px 3D Contoured Blackout Sleep Mask Studio Stage + Animated Tech Pointers
  + MID-ROLL Soft CTA ('Keranjang Kuning') + Open Loop Stop Banner ('Bentar! Jangan Asal Checkout Dulu')
- Scene 7 (58.85s -> 72.02s): Honest Anti-Zonk Real-Photo Comparison (Real cheap mask vs Real 3D Blackout + strap)
- Scene 8 (72.02s -> 87.91s): True Full-Circle Morning Victory Ending tying back to 14:00 WIB & 0 Kopi (ZERO needy CTA!)
- 100% Real Tone.js 48kHz Stereo Score + 35 earshot SFX + 1.00x Natural VO + Real Audio Word-Synced Karaoke Captions!
"""
import argparse
import html as html_lib
import json
import subprocess
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
GSAP_JS = REPO_ROOT / "vendor" / "js" / "gsap.min.js"
FONT_ANTON = REPO_ROOT / "vendor" / "fonts" / "Anton.ttf"
FONT_ARCHIVO = REPO_ROOT / "vendor" / "fonts" / "ArchivoBlack.ttf"

# Episode directories (configured via --episode-dir in main())
BASE_DIR = REPO_ROOT / "episodes" / "EP01_sample"
PLATES_DIR = BASE_DIR / "plates"
PROD_DIR = BASE_DIR / "products"
V3_AUDIO = BASE_DIR / "audio"
V3_MOTION = BASE_DIR / "motion"
OUT_DIR = BASE_DIR / "deliverables"


def load_label_font(size: int):
    try:
        return ImageFont.truetype(str(FONT_ARCHIVO), size)
    except Exception:
        return ImageFont.load_default()

W, H, FPS = 1080, 1920, 30

def esc(s: str) -> str:
    return html_lib.escape(str(s), quote=True)


def build_karaoke_groups(meta: dict, ep_cfg: dict) -> list[dict]:
    kw_cfg = ep_cfg.get("karaoke", {})
    DANGER_WORDS = {str(x).lower() for x in kw_cfg.get("danger_words", [])}
    GOLD_WORDS = {str(x).lower() for x in kw_cfg.get("gold_words", [])}
    groups = []
    for beat in meta["beats"]:
        if beat["id"] == "B03B_SNAP":
            continue
        words = beat.get("words", [])
        i = 0
        while i < len(words):
            chunk, char_len = [], 0
            while i < len(words) and len(chunk) < 4:
                w = words[i]
                add_len = len(w["w"]) + (1 if chunk else 0)
                if chunk and (char_len + add_len > 21):
                    break
                chunk.append(w)
                char_len += add_len
                i += 1
                if w["w"].endswith((",", ".", "!", "?")):
                    break
            if not chunk:
                continue
            g_start = chunk[0]["s"] - 0.04
            g_end = chunk[-1]["e"] + 0.08
            w_list = []
            for item in chunk:
                wl = item["w"].lower()
                kind = "danger" if wl in DANGER_WORDS else ("gold" if wl in GOLD_WORDS else "normal")
                w_list.append({"w": item["w"].upper(), "s": item["s"], "e": item["e"], "k": kind})
            groups.append({"beat": beat["id"], "s": round(max(0.0, g_start), 3), "e": round(g_end, 3), "words": w_list})
    for idx in range(len(groups) - 1):
        if groups[idx]["e"] > groups[idx + 1]["s"]:
            groups[idx]["e"] = round(groups[idx + 1]["s"] - 0.01, 3)
    return groups


def generate_html(meta: dict, ep_cfg: dict) -> Path:
    tmap = {b["id"]: b for b in meta["beats"]}
    trig = meta["triggers"]
    groups = build_karaoke_groups(meta, ep_cfg)
    pl = ep_cfg["plates"]
    pr = ep_cfg["products"]
    sc = ep_cfg["scenes"]
    s1, s2, s3a, s3b, s4, s5, s6, s7, s8 = (
        sc["s1"], sc["s2"], sc["s3a"], sc["s3b"], sc["s4"], sc["s5"], sc["s6"], sc["s7"], sc["s8"]
    )
    axis_rows = s3a.get("axis_rows", ["HIGH", "MID-HI", "MID-LO", "OPTIMAL"])
    detail_img_html = ""
    if pr.get("detail") and (PROD_DIR / pr["detail"]).exists():
        detail_img_html = f'<img src="{(PROD_DIR / pr["detail"]).as_uri()}" style="max-height:86px;opacity:0.95;" />' 

    cfg = {
        "total_s": meta["total_s"],
        "drop_s": meta["drop_start"],
        "drop_e": meta["drop_end"],
        "t_b2": round(tmap["B02_SWAGGER"]["start"] - 0.08, 3),
        "t_b3a": round(tmap["B03A_BUILD"]["start"] - 0.08, 3),
        "t_b4": round(tmap["B04_SHOCK"]["start"] - 0.06, 3),
        "t_b5": round(tmap["B05_REALIZE"]["start"] - 0.06, 3),
        "t_s6": meta["demo_start"],
        "t_s7": meta["antizonk_start"],
        "t_s8": meta["closing_start"],
        "trig": trig,
        "groups": groups,
        "s1_top_status": s1["top_status"],
    }

    html = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8" />
<script src="{GSAP_JS.as_uri()}"></script>
<style>
@font-face {{ font-family: 'Anton'; src: url('{FONT_ANTON.as_uri()}') format('truetype'); }}
@font-face {{ font-family: 'ArchivoBlack'; src: url('{FONT_ARCHIVO.as_uri()}') format('truetype'); }}

* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 1080px; height: 1920px; overflow: hidden;
  background: #080b12; color: #F8F6F0;
  font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
  -webkit-font-smoothing: antialiased;
}}
#stage {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #080b12; perspective: 1400px; }}
.scene {{ position: absolute; inset: 0; width: 1080px; height: 1920px; overflow: hidden; opacity: 0; visibility: hidden; }}
.plate-wrap {{ position: absolute; inset: -140px; width: 1360px; height: 2200px; will-change: transform, filter; }}
.plate-img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.scrim-top {{ position: absolute; top: 0; left: 0; right: 0; height: 420px; background: linear-gradient(180deg, rgba(6,9,16,0.78) 0%, rgba(6,9,16,0.34) 55%, rgba(6,9,16,0) 100%); pointer-events: none; }}
.scrim-bot {{ position: absolute; bottom: 0; left: 0; right: 0; height: 820px; background: linear-gradient(0deg, rgba(6,9,16,0.92) 0%, rgba(6,9,16,0.58) 46%, rgba(6,9,16,0) 100%); pointer-events: none; }}

.glass {{
  background: rgba(13, 18, 32, 0.76); backdrop-filter: blur(22px) saturate(150%);
  border: 1.5px solid rgba(255, 255, 255, 0.14);
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255,255,255,0.12);
  border-radius: 26px;
}}
.glass-gold {{
  background: rgba(14, 18, 30, 0.86); backdrop-filter: blur(24px) saturate(160%);
  border: 2px solid rgba(247, 190, 44, 0.68);
  box-shadow: 0 24px 64px rgba(0,0,0,0.65), 0 0 38px rgba(247,190,44,0.20);
  border-radius: 26px;
}}
.glass-crimson {{
  background: rgba(34, 11, 18, 0.85); backdrop-filter: blur(24px);
  border: 2px solid rgba(230, 57, 70, 0.68);
  box-shadow: 0 24px 64px rgba(0,0,0,0.65), 0 0 42px rgba(230,57,70,0.25);
  border-radius: 28px;
}}
.glass-emerald {{
  background: rgba(10, 26, 48, 0.86); backdrop-filter: blur(24px);
  border: 2px solid rgba(52, 211, 153, 0.66);
  box-shadow: 0 24px 64px rgba(0,0,0,0.65), 0 0 42px rgba(52,211,153,0.22);
  border-radius: 28px;
}}
.dot {{ display: inline-block; width: 14px; height: 14px; border-radius: 50%; flex-shrink: 0; }}
.dot-red {{ background: #FF3B4E; box-shadow: 0 0 14px #FF3B4E; }}
.dot-cyan {{ background: #38BDF8; box-shadow: 0 0 14px #38BDF8; }}
.dot-gold {{ background: #F7BE2C; box-shadow: 0 0 14px #F7BE2C; }}
.dot-green {{ background: #34D399; box-shadow: 0 0 14px #34D399; }}
.grid-bg {{
  position: absolute; inset: -120px;
  background-image: linear-gradient(rgba(148,163,184,0.07) 1.5px, transparent 1.5px),
                    linear-gradient(90deg, rgba(148,163,184,0.07) 1.5px, transparent 1.5px);
  background-size: 64px 64px;
}}

/* SCENE 1 */
#s1-dash {{ position: absolute; top: 185px; left: 64px; right: 64px; padding: 24px 28px; display: flex; align-items: center; justify-content: space-between; gap: 22px; }}
.ring-box {{ position: relative; width: 118px; height: 118px; flex-shrink: 0; }}
.ring-val {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; font-family: 'Anton', sans-serif; font-size: 38px; line-height: 1; }}
.ring-lbl {{ font-family: 'Segoe UI', sans-serif; font-size: 13px; font-weight: 800; color: #94A3B8; letter-spacing: 1.5px; margin-top: 2px; }}
.s1-meta {{ flex: 1; display: flex; flex-direction: column; gap: 10px; }}
.s1-top-row {{ display: flex; align-items: center; gap: 12px; font-family: 'ArchivoBlack', sans-serif; font-size: 22px; color: #E2E8F0; }}
.s1-pills {{ display: flex; gap: 12px; }}
.mini-pill {{ display: inline-flex; align-items: center; gap: 8px; padding: 8px 16px; border-radius: 12px; font-size: 20px; font-weight: 800; }}
.pill-ok {{ background: rgba(16,185,129,0.18); border: 1.5px solid rgba(52,211,153,0.45); color: #6EE7B7; }}
.pill-warn {{ background: rgba(239,68,68,0.20); border: 1.5px solid rgba(255,59,78,0.55); color: #FDA4AF; }}

/* SCENE 2 */
#s2-stack {{ position: absolute; right: 92px; top: 410px; width: 356px; display: flex; flex-direction: column; gap: 16px; transform-style: preserve-3d; perspective: 900px; }}
.caf-card {{ padding: 20px 22px; transform-origin: right center; border-radius: 22px; }}
.caf-head {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }}
.caf-app {{ display: flex; align-items: center; gap: 10px; font-size: 16px; font-weight: 800; letter-spacing: 1.2px; color: #F7BE2C; }}
.caf-time {{ font-size: 15px; font-weight: 700; color: #94A3B8; }}
.caf-title {{ font-family: 'ArchivoBlack', sans-serif; font-size: 23px; color: #F8F6F0; margin-bottom: 6px; }}
.caf-sub {{ font-size: 18px; font-weight: 700; color: #CBD5E1; }}
.caf-bar-bg {{ margin-top: 12px; height: 10px; border-radius: 99px; background: rgba(255,255,255,0.12); overflow: hidden; }}
.caf-bar-fill {{ height: 100%; border-radius: 99px; background: linear-gradient(90deg, #F59E0B, #EF4444); width: 0%; }}

/* SCENE 3A */
#s3a {{ background: radial-gradient(circle at 75% 18%, rgba(56,189,248,0.16), transparent 45%), radial-gradient(circle at 22% 62%, rgba(230,57,70,0.18), transparent 48%), #080C16; }}
#s3a-wrap {{ position: absolute; top: 155px; left: 56px; right: 56px; display: flex; flex-direction: column; gap: 22px; }}
#s3a-header {{ display: flex; align-items: center; justify-content: space-between; padding: 22px 28px; }}
.brain-box {{ display: flex; align-items: center; gap: 20px; }}
.s3a-score-num {{ font-family: 'Anton', sans-serif; font-size: 108px; line-height: 0.92; color: #FF3B4E; text-shadow: 0 0 32px rgba(255,59,78,0.42); font-variant-numeric: tabular-nums; }}
.s3a-chart-card {{ padding: 28px 28px 24px 28px; }}
.chart-top-bar {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px; }}
.legend-row {{ display: flex; gap: 20px; font-size: 18px; font-weight: 800; }}
.alert-strip {{ padding: 18px 26px; border-radius: 18px; background: rgba(230, 57, 70, 0.18); border: 2px solid rgba(255, 59, 78, 0.72); display: flex; align-items: center; justify-content: space-between; font-family: 'ArchivoBlack', sans-serif; font-size: 23px; color: #FF6B7B; }}

/* DROP & SCENE 3B */
#s-drop {{ background: #04060A; display: flex; align-items: center; justify-content: center; }}
#s3b {{ background: #F6F3EC; }}
.ticker-band {{ position: absolute; left: -60px; right: -60px; height: 112px; background: #0A0D15; border-top: 8px solid #E63946; border-bottom: 8px solid #E63946; display: flex; align-items: center; overflow: hidden; }}
.ticker-band.top {{ top: 120px; transform: rotate(-2.5deg); }}
.ticker-band.bot {{ bottom: 130px; transform: rotate(-2.5deg); }}
.ticker-track {{ white-space: nowrap; font-family: 'ArchivoBlack', sans-serif; font-size: 34px; letter-spacing: 5px; color: #F7BE2C; }}
#s3b-center {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; }}
.mask-line {{ overflow: hidden; padding: 6px 24px; }}
.slam-word {{ font-family: 'Anton', sans-serif; font-size: 255px; line-height: 0.94; letter-spacing: 4px; display: block; }}
.slam-dark {{ color: #0B0E17; text-shadow: 10px 12px 0 rgba(11,14,23,0.14); }}
.slam-red {{ color: #E63946; text-shadow: 10px 12px 0 rgba(230,57,70,0.22); }}

/* SCENE 4 */
#s4-hud {{ position: absolute; top: 175px; left: 56px; right: 56px; padding: 24px 28px; }}
.mel-bar-wrap {{ margin-top: 16px; height: 42px; border-radius: 14px; background: rgba(6, 10, 20, 0.85); border: 2px solid rgba(56,189,248,0.45); overflow: hidden; position: relative; }}
#s4-mel-fill {{ height: 100%; width: 100%; border-radius: 10px; background: linear-gradient(90deg, #0EA5E9, #38BDF8); }}
#s4-mel-text {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: space-between; padding: 0 20px; font-family: 'ArchivoBlack', sans-serif; font-size: 21px; color: #FFFFFF; text-shadow: 0 2px 6px rgba(0,0,0,0.8); }}

/* SCENE 5 */
#s5 {{ background: radial-gradient(circle at 25% 25%, rgba(230,57,70,0.20), transparent 46%), radial-gradient(circle at 78% 72%, rgba(37,99,235,0.25), transparent 50%), #070B14; }}
#s5-stage {{ position: absolute; top: 175px; left: 56px; right: 56px; display: flex; flex-direction: column; gap: 30px; perspective: 1400px; }}
.card-3d {{ padding: 36px 36px; position: relative; overflow: hidden; transform-style: preserve-3d; }}
.card-tag {{ display: inline-flex; align-items: center; gap: 10px; font-family: 'ArchivoBlack', sans-serif; font-size: 21px; letter-spacing: 1.5px; padding: 8px 18px; border-radius: 99px; margin-bottom: 18px; }}
.card-title {{ font-family: 'Anton', sans-serif; font-size: 106px; line-height: 0.96; letter-spacing: 1.5px; }}
#s5-stamp {{ position: absolute; right: 34px; top: 38px; border: 7px solid #FF3B4E; border-radius: 18px; padding: 10px 26px; font-family: 'Anton', sans-serif; font-size: 56px; color: #FF3B4E; letter-spacing: 4px; opacity: 0; background: rgba(20, 6, 10, 0.78); box-shadow: 0 0 32px rgba(255,59,78,0.45); }}
#s5-slash {{ position: absolute; left: 32px; top: 235px; height: 14px; width: 0px; background: linear-gradient(90deg, #F7BE2C, #FF3B4E); border-radius: 99px; box-shadow: 0 0 20px rgba(247,190,44,0.7); }}

/* ============================================================
   NEW SCENE 6: REAL 1920px PRODUCT STUDIO STAGE + MID-ROLL CTA + OPEN LOOP!
   ============================================================ */
#s6 {{
  background: radial-gradient(circle at 50% 38%, rgba(247,190,44,0.22) 0%, rgba(37,99,235,0.14) 36%, rgba(8,12,22,1) 74%);
}}
#s6-head-pill {{
  position: absolute; top: 155px; left: 56px;
  padding: 14px 26px; border-radius: 99px;
  display: inline-flex; align-items: center; gap: 12px;
  font-family: 'ArchivoBlack', sans-serif; font-size: 21px; letter-spacing: 1px; color: #F7BE2C;
}}
#s6-pedestal {{
  position: absolute; top: 290px; left: 56px; right: 56px; height: 590px;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  perspective: 1200px;
}}
#s6-glow-disc {{
  position: absolute; bottom: 52px; width: 640px; height: 90px; border-radius: 50%;
  background: radial-gradient(ellipse at center, rgba(247,190,44,0.42) 0%, rgba(56,189,248,0.14) 45%, transparent 72%);
  filter: blur(18px);
}}
#s6-hero-mask {{
  width: 840px; height: auto; display: block;
  filter: drop-shadow(0 36px 46px rgba(0,0,0,0.85)) drop-shadow(0 0 28px rgba(247,190,44,0.16));
  will-change: transform;
}}
/* Interactive Tech Pointer Callout Cards */
.ptr-card {{
  position: absolute; padding: 14px 20px; border-radius: 18px;
  background: rgba(12, 18, 34, 0.90); backdrop-filter: blur(18px);
  border: 2px solid rgba(56,189,248,0.68);
  box-shadow: 0 18px 42px rgba(0,0,0,0.65);
  opacity: 0;
}}
.ptr-title {{ font-family: 'ArchivoBlack', sans-serif; font-size: 21px; color: #7DD3FC; display: flex; align-items: center; gap: 8px; }}
.ptr-sub {{ font-size: 17px; font-weight: 700; color: #E2E8F0; margin-top: 3px; }}

/* Mid-Roll Soft CTA Strip (shows at ~52s, retracts when Open Loop Stop slams at 56.6s!) */
#s6-mid-bar {{
  position: absolute; top: 935px; left: 56px; right: 92px;
  padding: 20px 26px; display: flex; align-items: center; justify-content: space-between; gap: 16px;
  opacity: 0;
}}
#s6-cta-btn {{
  padding: 16px 26px; border-radius: 18px; position: relative; overflow: hidden;
  background: linear-gradient(135deg, #FCD34D 0%, #F59E0B 100%);
  color: #0B0E17; border: 3px solid #0B0E17;
  font-family: 'ArchivoBlack', sans-serif; font-size: 23px;
  display: inline-flex; align-items: center; gap: 10px; flex-shrink: 0;
  box-shadow: 0 12px 32px rgba(245,158,11,0.42);
}}
#s6-stop-banner {{
  position: absolute; top: 930px; left: 56px; right: 92px;
  padding: 24px 28px;
  display: flex; align-items: center; justify-content: center; gap: 18px;
  opacity: 0;
}}

/* ============================================================
   NEW SCENE 7: HONEST ANTI-ZONK REAL-PHOTO COMPARISON!
   ============================================================ */
#s7 {{
  background: radial-gradient(circle at 22% 24%, rgba(230,57,70,0.22), transparent 44%),
              radial-gradient(circle at 78% 72%, rgba(52,211,153,0.18), transparent 48%),
              #070B14;
}}
#s7-wrap {{
  position: absolute; top: 155px; left: 52px; right: 86px;
  display: flex; flex-direction: column; gap: 26px;
  perspective: 1400px;
}}
.cmp-card {{
  padding: 24px 26px; position: relative; overflow: hidden;
  display: flex; align-items: center; gap: 22px;
}}
.cmp-photo-box {{
  width: 280px; height: 225px; border-radius: 20px; flex-shrink: 0;
  background: rgba(6, 10, 20, 0.72); border: 1.5px solid rgba(255,255,255,0.12);
  display: flex; align-items: center; justify-content: center; padding: 14px;
  position: relative;
}}
.cmp-photo-box img {{ max-width: 100%; max-height: 100%; object-fit: contain; filter: drop-shadow(0 14px 22px rgba(0,0,0,0.75)); }}
.cmp-info {{ flex: 1; display: flex; flex-direction: column; gap: 10px; }}
.cmp-badge {{
  display: inline-flex; align-items: center; gap: 8px; align-self: flex-start;
  padding: 6px 14px; border-radius: 99px; font-family: 'ArchivoBlack', sans-serif; font-size: 18px;
}}
.cmp-h {{ font-family: 'Anton', sans-serif; font-size: 46px; line-height: 1.02; letter-spacing: 1px; }}
.cmp-pt {{ font-size: 20px; font-weight: 800; display: flex; align-items: center; gap: 10px; line-height: 1.25; }}
#s7-zonk-stamp {{
  position: absolute; left: 26px; bottom: 20px;
  border: 5px solid #FF3B4E; border-radius: 12px; padding: 4px 16px;
  font-family: 'Anton', sans-serif; font-size: 38px; color: #FF3B4E; letter-spacing: 3px;
  background: rgba(24, 6, 10, 0.88); transform: rotate(-9deg) scale(1.8); opacity: 0;
}}

/* ============================================================
   NEW SCENE 8: TRUE FULL-CIRCLE MORNING VICTORY ENDING (ZERO NEEDY CTA!)
   ============================================================ */
#s8-top {{
  position: absolute; top: 140px; left: 56px;
  padding: 14px 24px; border-radius: 99px;
  display: inline-flex; align-items: center; gap: 12px;
  font-family: 'ArchivoBlack', sans-serif; font-size: 22px; color: #F8F6F0;
}}
#s8-callback {{
  position: absolute; top: 925px; left: 52px; width: 525px;
  padding: 20px 24px; display: flex; align-items: center; gap: 20px;
  opacity: 0;
}}

/* KARAOKE CAPTIONS (Safe Zone Y: 1200..1390) */
#cap-zone {{ position: absolute; left: 60px; right: 90px; top: 1200px; height: 190px; display: flex; align-items: center; justify-content: center; pointer-events: none; z-index: 50; }}
#cap-line {{ display: flex; flex-wrap: wrap; justify-content: center; align-items: center; column-gap: 26px; row-gap: 8px; text-align: center; }}
.kw {{
  font-family: 'Anton', sans-serif; font-size: 74px; line-height: 1.06; letter-spacing: 1.4px; color: #F8F6F0;
  -webkit-text-stroke: 12px #070A12; paint-order: stroke fill;
  filter: drop-shadow(0 8px 0 rgba(0,0,0,0.88)); display: inline-block; transform-origin: center center;
}}
.kw.active-gold {{ color: #F7BE2C; transform: scale(1.09) translateY(-4px); filter: drop-shadow(0 8px 0 rgba(0,0,0,0.92)) drop-shadow(0 0 22px rgba(247,190,44,0.55)); }}
.kw.active-danger {{ color: #FF3B4E; transform: scale(1.11) translateY(-4px); filter: drop-shadow(0 8px 0 rgba(0,0,0,0.92)) drop-shadow(0 0 24px rgba(255,59,78,0.62)); }}
.kw.active-normal {{ color: #38BDF8; transform: scale(1.07) translateY(-3px); filter: drop-shadow(0 8px 0 rgba(0,0,0,0.92)) drop-shadow(0 0 20px rgba(56,189,248,0.45)); }}
.kw.spoken-gold {{ color: #FDE68A; }}
.kw.spoken-danger {{ color: #FDA4AF; }}

#flash-layer {{ position: absolute; inset: 0; pointer-events: none; z-index: 60; opacity: 0; background: #FFFFFF; }}
#grain-layer {{ position: absolute; inset: 0; pointer-events: none; z-index: 55; opacity: 0.04; }}
</style>
</head>
<body>
<div id="stage">

  <!-- SCENE 1: FP-POV HOOK -->
  <div id="s1" class="scene">
    <div id="s1-plate" class="plate-wrap"><img class="plate-img" src="{(PLATES_DIR / pl['p1']).as_uri()}" /></div>
    <div class="scrim-top"></div><div class="scrim-bot"></div>
    <div id="s1-dash" class="glass">
      <div class="ring-box">
        <svg width="118" height="118" viewBox="0 0 118 118">
          <circle cx="59" cy="59" r="48" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="11" />
          <circle id="s1-ring" cx="59" cy="59" r="48" fill="none" stroke="#FF3B4E" stroke-width="11" stroke-linecap="round" stroke-dasharray="301.6" stroke-dashoffset="60" transform="rotate(-90 59 59)" />
        </svg>
        <div class="ring-val"><span id="s1-pct" style="color:#FF3B4E;">88%</span><span class="ring-lbl">{esc(s1["ring_label"])}</span></div>
      </div>
      <div class="s1-meta">
        <div class="s1-top-row"><span class="dot dot-red"></span><span id="s1-clock">{esc(s1["top_status"])}</span></div>
        <div class="s1-pills"><div class="mini-pill pill-ok">{esc(s1["pill_ok"])}</div><div class="mini-pill pill-warn">{esc(s1["pill_warn"])}</div></div>
      </div>
    </div>
  </div>

  <!-- SCENE 2: SWAGGER COFFEE -->
  <div id="s2" class="scene">
    <div id="s2-plate" class="plate-wrap"><img class="plate-img" src="{(PLATES_DIR / pl['p2']).as_uri()}" /></div>
    <div class="scrim-top"></div><div class="scrim-bot"></div>
    <div id="s2-stack">
      <div id="caf1" class="glass caf-card" style="opacity:0;">
        <div class="caf-head"><div class="caf-app"><span class="dot dot-gold"></span> {esc(s2["card1_app"])}</div><div class="caf-time">{esc(s2["card1_time"])}</div></div>
        <div class="caf-title">{esc(s2["card1_title"])}</div><div class="caf-sub">{esc(s2["card1_sub"])}</div>
        <div class="caf-bar-bg"><div id="caf1-bar" class="caf-bar-fill"></div></div>
      </div>
      <div id="caf2" class="glass-crimson caf-card" style="opacity:0;">
        <div class="caf-head"><div class="caf-app" style="color:#FDA4AF;"><span class="dot dot-red"></span> {esc(s2["card2_app"])}</div><div class="caf-time">{esc(s2["card2_time"])}</div></div>
        <div class="caf-title">{esc(s2["card2_title"])}</div><div class="caf-sub">{esc(s2["card2_sub"])}</div>
        <div class="caf-bar-bg"><div id="caf2-bar" class="caf-bar-fill"></div></div>
      </div>
    </div>
  </div>

  <!-- SCENE 3A: SLEEP HYPNOGRAM LAB -->
  <div id="s3a" class="scene">
    <div id="s3a-grid" class="grid-bg"></div>
    <div id="s3a-wrap">
      <div id="s3a-header" class="glass">
        <div class="brain-box">
          <svg width="112" height="112" viewBox="0 0 112 112">
            <circle cx="56" cy="56" r="52" fill="rgba(230,57,70,0.12)" stroke="rgba(255,59,78,0.45)" stroke-width="2.5" />
            <circle id="brain-pulse" cx="56" cy="56" r="34" fill="none" stroke="#FF3B4E" stroke-width="2.5" opacity="0.6" />
            <path d="M40 76 C28 76 22 65 26 55 C22 46 28 34 39 34 C43 26 54 25 56 32 C58 25 69 26 73 34 C84 34 90 46 86 55 C90 65 84 76 72 76 C66 80 58 78 56 72 C54 78 46 80 40 76 Z" fill="rgba(56,189,248,0.16)" stroke="#F8F6F0" stroke-width="3.5" stroke-linejoin="round" />
            <path d="M56 32 L56 72 M41 46 C46 49 48 55 43 60 M71 46 C66 49 64 55 69 60" stroke="#38BDF8" stroke-width="2.8" fill="none" stroke-linecap="round"/>
            <circle cx="56" cy="54" r="7" fill="#FF3B4E" />
          </svg>
          <div>
            <div style="display:flex;align-items:center;gap:10px;font-size:18px;font-weight:800;color:#94A3B8;letter-spacing:1.4px;"><span class="dot dot-red"></span> {esc(s3a["kicker"])}</div>
            <div style="font-family:'ArchivoBlack',sans-serif;font-size:32px;color:#F8F6F0;margin-top:4px;">{esc(s3a["title"])}</div>
            <div style="font-size:19px;font-weight:700;color:#FDA4AF;margin-top:4px;">{esc(s3a["subtitle"])}</div>
          </div>
        </div>
        <div id="s3a-num" class="s3a-score-num">84%</div>
      </div>
      <div class="glass s3a-chart-card">
        <div class="chart-top-bar">
          <div style="font-family:'ArchivoBlack',sans-serif;font-size:21px;color:#E2E8F0;">{esc(s3a["chart_title"])}</div>
          <div class="legend-row"><span style="color:#34D399;">{esc(s3a["legend_ideal"])}</span><span style="color:#FF3B4E;">{esc(s3a["legend_actual"])}</span></div>
        </div>
        <svg width="910" height="475" viewBox="0 0 910 475">
          <defs><filter id="glowRed"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
          <rect x="135" y="20"  width="755" height="92" rx="10" fill="rgba(255,59,78,0.06)" />
          <rect x="135" y="124" width="755" height="92" rx="10" fill="rgba(247,190,44,0.05)" />
          <rect x="135" y="228" width="755" height="92" rx="10" fill="rgba(56,189,248,0.05)" />
          <rect x="135" y="332" width="755" height="106" rx="10" fill="rgba(52,211,153,0.10)" stroke="rgba(52,211,153,0.32)" stroke-dasharray="8 6" stroke-width="2" />
          <text x="12" y="74"  fill="#FDA4AF" font-size="22" font-weight="800">{esc(axis_rows[0])}</text>
          <text x="12" y="178" fill="#FDE68A" font-size="22" font-weight="800">{esc(axis_rows[1])}</text>
          <text x="12" y="282" fill="#7DD3FC" font-size="22" font-weight="800">{esc(axis_rows[2])}</text>
          <text x="12" y="392" fill="#34D399" font-size="22" font-weight="900">{esc(axis_rows[3])}</text>
          <path d="M 145 72 C 210 72, 235 390, 325 395 C 415 400, 440 185, 515 185 C 585 185, 615 385, 705 385 C 795 385, 835 160, 880 120" fill="none" stroke="#34D399" stroke-width="4" stroke-dasharray="10 8" opacity="0.65" />
          <line x1="135" y1="322" x2="890" y2="322" stroke="#FF3B4E" stroke-width="2.5" stroke-dasharray="5 5" opacity="0.55" />
          <text x="560" y="310" fill="#FF3B4E" font-size="18" font-weight="800">{esc(s3a["fail_label"])}</text>
          <path id="actual-curve" d="M 145 78 C 205 78, 240 245, 310 248 C 375 250, 405 110, 475 118 C 540 126, 575 268, 645 256 C 710 245, 740 96, 805 104 C 845 110, 865 210, 880 198" fill="none" stroke="#FF3B4E" stroke-width="9" stroke-linecap="round" filter="url(#glowRed)" />
          <circle id="curve-dot" cx="145" cy="78" r="14" fill="#FFFFFF" stroke="#FF3B4E" stroke-width="6" />
        </svg>
      </div>
      <div id="s3a-alert" class="alert-strip" style="opacity:0;"><span>{esc(s3a["alert_left"])}</span><span style="color:#F8F6F0;">{esc(s3a["alert_right"])}</span></div>
    </div>
  </div>

  <!-- DEAD SILENCE DROP -->
  <div id="s-drop" class="scene">
    <svg width="920" height="320" viewBox="0 0 920 320">
      <path id="ekg-path" d="M 40 160 L 240 160 L 275 160 L 305 68 L 340 250 L 372 125 L 405 160 L 880 160" fill="none" stroke="#FF3B4E" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" />
      <circle id="ekg-dot" cx="460" cy="160" r="12" fill="#FF3B4E" />
    </svg>
  </div>

  <!-- SCENE 3B: SALAH TOTAL SLAM -->
  <div id="s3b" class="scene">
    <div class="ticker-band top"><div id="tick-top" class="ticker-track">{esc(s3b["ticker_top"])}</div></div>
    <div id="s3b-center"><div class="mask-line"><span id="slam-w1" class="slam-word slam-dark">{esc(s3b["slam_line1"])}</span></div><div class="mask-line"><span id="slam-w2" class="slam-word slam-red">{esc(s3b["slam_line2"])}</span></div></div>
    <div class="ticker-band bot"><div id="tick-bot" class="ticker-track">{esc(s3b["ticker_bot"])}</div></div>
  </div>

  <!-- SCENE 4: MIDNIGHT BLUE LIGHT -->
  <div id="s4" class="scene">
    <div id="s4-plate" class="plate-wrap"><img class="plate-img" src="{(PLATES_DIR / pl['p3']).as_uri()}" /></div>
    <div class="scrim-top"></div><div class="scrim-bot"></div>
    <svg style="position:absolute;top:410px;left:350px;width:500px;height:420px;pointer-events:none;opacity:0.55;" viewBox="0 0 500 420">
      <path id="wave1" d="M 420 40 Q 340 90, 360 140 T 260 220 T 140 310 T 30 390" fill="none" stroke="#38BDF8" stroke-width="5" stroke-dasharray="18 14" />
      <path id="wave2" d="M 460 80 Q 380 130, 400 180 T 300 260 T 180 350 T 70 410" fill="none" stroke="#7DD3FC" stroke-width="3.5" stroke-dasharray="14 14" />
    </svg>
    <div id="s4-hud" class="glass">
      <div style="display:flex;align-items:center;justify-content:space-between;">
        <div style="display:flex;align-items:center;gap:12px;font-family:'ArchivoBlack',sans-serif;font-size:23px;color:#7DD3FC;"><span class="dot dot-cyan"></span> {esc(s4["hud_title"])}</div>
        <div id="s4-delta" style="font-family:'Anton',sans-serif;font-size:34px;color:#FF3B4E;">-0%</div>
      </div>
      <div class="mel-bar-wrap"><div id="s4-mel-fill"></div><div id="s4-mel-text"><span>{esc(s4["meter_label"])}</span><span id="s4-mel-pct">100%</span></div></div>
    </div>
  </div>

  <!-- SCENE 5: 3D MYTH VS TRUTH -->
  <div id="s5" class="scene">
    <div id="s5-grid" class="grid-bg"></div>
    <div id="s5-stage">
      <div id="s5-c1" class="glass-crimson card-3d" style="opacity:0;">
        <div class="card-tag" style="background:rgba(255,59,78,0.22);color:#FDA4AF;border:1.5px solid rgba(255,59,78,0.5);"><span class="dot dot-red"></span> {esc(s5["myth_tag"])}</div>
        <div class="card-title" style="color:#F8F6F0;">{esc(s5["myth_line1"])}</div><div class="card-title" style="color:#FF3B4E;">{esc(s5["myth_line2"])}</div>
        <div id="s5-slash"></div><div id="s5-stamp">{esc(s5["myth_stamp"])}</div>
      </div>
      <div id="s5-c2" class="glass-emerald card-3d" style="opacity:0;">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:24px;">
          <div style="flex:1;">
            <div class="card-tag" style="background:rgba(52,211,153,0.18);color:#6EE7B7;border:1.5px solid rgba(52,211,153,0.45);"><span class="dot dot-green"></span> {esc(s5["fact_tag"])}</div>
            <div class="card-title" style="color:#F8F6F0;font-size:88px;">{esc(s5["fact_line1"])}</div><div class="card-title" style="color:#F7BE2C;font-size:94px;">{esc(s5["fact_line2"])}</div>
          </div>
          <div style="position:relative;width:190px;height:190px;flex-shrink:0;">
            <svg width="190" height="190" viewBox="0 0 190 190">
              <circle cx="95" cy="95" r="76" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="16" />
              <circle id="s5-ring" cx="95" cy="95" r="76" fill="none" stroke="#34D399" stroke-width="16" stroke-linecap="round" stroke-dasharray="477.5" stroke-dashoffset="390" transform="rotate(-90 95 95)" />
            </svg>
            <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;">
              <span id="s5-pct" style="font-family:'Anton',sans-serif;font-size:62px;color:#34D399;line-height:1;">18%</span>
              <span style="font-size:15px;font-weight:800;color:#CBD5E1;letter-spacing:1.2px;">{esc(s5["ring_label"])}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- ==================== NEW SCENE 6: REAL PRODUCT STUDIO STAGE + MID-ROLL CTA + OPEN LOOP ==================== -->
  <div id="s6" class="scene">
    <div id="s6-grid" class="grid-bg"></div>
    <div id="s6-head-pill" class="glass"><span class="dot dot-gold"></span> {esc(s6["head_pill"])}</div>

    <div id="s6-pedestal">
      <div id="s6-glow-disc"></div>
      <!-- REAL 1920px MATTE-BLACK 3D CONTOURED SLEEP MASK PHOTO (ZERO FAKE SVG ICON!) -->
      <img id="s6-hero-mask" src="{(PROD_DIR / pr['hero']).as_uri()}" />

      <!-- SVG Animated Leader Lines onto Real Physical Product Features -->
      <svg style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;" viewBox="0 0 968 590">
        <!-- Pointer 1: Deep 3D Concave Eye Cup (left cup ~ x=340, y=300) -->
        <g id="ptr1-svg" opacity="0">
          <circle cx="330" cy="295" r="18" fill="none" stroke="#38BDF8" stroke-width="4" />
          <circle cx="330" cy="295" r="7" fill="#FFFFFF" />
          <polyline points="315,280 235,110 120,110" fill="none" stroke="#38BDF8" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" />
        </g>
        <!-- Pointer 2: Contoured Nose Bridge Seal (center-bottom ~ x=484, y=355) -->
        <g id="ptr2-svg" opacity="0">
          <circle cx="484" cy="360" r="18" fill="none" stroke="#F7BE2C" stroke-width="4" />
          <circle cx="484" cy="360" r="7" fill="#FFFFFF" />
          <polyline points="498,374 585,485 680,485" fill="none" stroke="#F7BE2C" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" />
        </g>
      </svg>

      <!-- Callout Card 1: Concave 3D Eye Cup -->
      <div id="ptr1-card" class="ptr-card" style="left: 10px; top: 36px; width: 390px;">
        <div class="ptr-title"><span class="dot dot-cyan"></span> {esc(s6["ptr1_title"])}</div>
        <div class="ptr-sub">{esc(s6["ptr1_sub"])}</div>
      </div>

      <!-- Callout Card 2: Contoured Nose Seal -->
      <div id="ptr2-card" class="ptr-card" style="right: 26px; bottom: 26px; width: 390px; border-color: rgba(247,190,44,0.75);">
        <div class="ptr-title" style="color:#FDE68A;"><span class="dot dot-gold"></span> {esc(s6["ptr2_title"])}</div>
        <div class="ptr-sub">{esc(s6["ptr2_sub"])}</div>
      </div>
    </div>

    <!-- MID-ROLL SOFT CTA BAR (Detik ~52s -> Retracts when Open Loop Stop slams at 56.6s!) -->
    <div id="s6-mid-bar" class="glass-gold">
      <div>
        <div style="font-size:17px;font-weight:800;color:#F7BE2C;letter-spacing:1px;">{esc(s6["rating_line"])}</div>
        <div style="font-family:'Anton',sans-serif;font-size:48px;color:#34D399;line-height:1.05;margin-top:2px;">{esc(s6["price_text"])}</div>
      </div>
      <div id="s6-cta-btn">
        <span>{esc(s6["cta_btn"])}</span>
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none"><path d="M12 4v14m0 0l-6-6m6 6l6-6" stroke="#0B0E17" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></svg>
      </div>
    </div>

    <!-- OPEN LOOP STOP WARNING (Slams at 56.62s: "Tapi bentar, jangan langsung checkout dulu!") -->
    <div id="s6-stop-banner" class="glass-crimson">
      <div style="width:62px;height:62px;border-radius:16px;background:#FF3B4E;display:flex;align-items:center;justify-content:center;font-family:'Anton',sans-serif;font-size:42px;color:#FFF;flex-shrink:0;">!</div>
      <div>
        <div style="font-family:'ArchivoBlack',sans-serif;font-size:21px;color:#FDA4AF;letter-spacing:1px;">{esc(s6["stop_kicker"])}</div>
        <div style="font-family:'Anton',sans-serif;font-size:46px;color:#FFFFFF;line-height:1.05;letter-spacing:1px;">{esc(s6["stop_title"])}</div>
      </div>
    </div>
  </div>

  <!-- ==================== NEW SCENE 7: HONEST ANTI-ZONK REAL-PHOTO COMPARISON ==================== -->
  <div id="s7" class="scene">
    <div id="s7-grid" class="grid-bg"></div>
    <div id="s7-wrap">
      <div style="display:flex;align-items:center;gap:12px;font-family:'ArchivoBlack',sans-serif;font-size:24px;color:#F7BE2C;letter-spacing:1px;">
        <span class="dot dot-gold"></span> {esc(s7["header"])}
      </div>

      <!-- TOP CARD: REAL CHEAP FLAT MASK (AVOID!) -->
      <div id="s7-bad" class="glass-crimson cmp-card" style="opacity:0;">
        <div class="cmp-photo-box">
          <img src="{(PROD_DIR / pr['zonk']).as_uri()}" />
          <div id="s7-zonk-stamp">{esc(s7["bad_stamp"])}</div>
        </div>
        <div class="cmp-info">
          <div class="cmp-badge" style="background:rgba(255,59,78,0.24);color:#FDA4AF;border:1.5px solid rgba(255,59,78,0.55);">{esc(s7["bad_badge"])}</div>
          <div class="cmp-h" style="color:#FF6B7B;">{esc(s7["bad_title"])}</div>
          <div class="cmp-pt" style="color:#FECDD3;">{esc(s7["bad_pt1"])}</div>
          <div class="cmp-pt" style="color:#FECDD3;">{esc(s7["bad_pt2"])}</div>
        </div>
      </div>

      <!-- BOTTOM CARD: REAL 3D CONTOURED BLACKOUT MASK + SIDE STRAP (CHOOSE THIS!) -->
      <div id="s7-good" class="glass-emerald cmp-card" style="opacity:0;">
        <div class="cmp-photo-box" style="flex-direction:column;gap:8px;">
          <img src="{(PROD_DIR / 'hero_3d_mask_cutout.png').as_uri()}" style="max-height:112px;" />
          {detail_img_html}
        </div>
        <div class="cmp-info">
          <div class="cmp-badge" style="background:rgba(52,211,153,0.22);color:#6EE7B7;border:1.5px solid rgba(52,211,153,0.55);">{esc(s7["good_badge"])}</div>
          <div class="cmp-h" style="color:#34D399;">{esc(s7["good_title"])}</div>
          <div class="cmp-pt" style="color:#D1FAE5;">{esc(s7["good_pt1"])}</div>
          <div class="cmp-pt" style="color:#D1FAE5;">{esc(s7["good_pt2"])}</div>
        </div>
      </div>
    </div>
  </div>

  <!-- ==================== NEW SCENE 8: TRUE FULL-CIRCLE MORNING VICTORY ENDING ==================== -->
  <div id="s8" class="scene">
    <div id="s8-plate" class="plate-wrap"><img class="plate-img" src="{(PLATES_DIR / pl['p4']).as_uri()}" /></div>
    <div class="scrim-top"></div><div class="scrim-bot"></div>
    <div id="s8-top" class="glass"><span class="dot dot-green"></span> {esc(s8["top_pill"])}</div>

    <!-- Full-Circle Callback Card matching Scene 1's 14:00 WIB widget -> NOW 91% EMERALD & 0 KOPI! -->
    <div id="s8-callback" class="glass-emerald">
      <div class="ring-box" style="width:108px;height:108px;">
        <svg width="108" height="108" viewBox="0 0 118 118">
          <circle cx="59" cy="59" r="48" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="11" />
          <circle id="s8-ring" cx="59" cy="59" r="48" fill="none" stroke="#34D399" stroke-width="11" stroke-linecap="round" stroke-dasharray="301.6" stroke-dashoffset="27" transform="rotate(-90 59 59)" />
        </svg>
        <div class="ring-val"><span id="s8-pct" style="color:#34D399;font-size:36px;">91%</span><span class="ring-lbl">{esc(s8["ring_label"])}</span></div>
      </div>
      <div style="flex:1;display:flex;flex-direction:column;gap:8px;">
        <div style="font-family:'ArchivoBlack',sans-serif;font-size:21px;color:#6EE7B7;letter-spacing:0.6px;">{esc(s8["cb_kicker"])}</div>
        <div style="font-family:'Anton',sans-serif;font-size:40px;color:#FFFFFF;line-height:1;">{esc(s8["cb_title"])}</div>
        <div style="font-size:16px;font-weight:800;color:#CBD5E1;">{esc(s8["cb_sub"])}</div>
      </div>
    </div>
  </div>

  <!-- WORD-SYNCED KARAOKE CAPTIONS -->
  <div id="cap-zone"><div id="cap-line"></div></div>

  <svg id="grain-layer" width="1080" height="1920">
    <filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.78" numOctaves="2" stitchTiles="stitch"/></filter>
    <rect width="1080" height="1920" filter="url(#n)"/>
  </svg>
  <div id="flash-layer"></div>
</div>

<script>
const CFG = {json.dumps(cfg, ensure_ascii=False)};
const clamp = (v, lo=0, hi=1) => Math.max(lo, Math.min(hi, v));
const easeOutCubic = t => 1 - Math.pow(1 - clamp(t), 3);
const easeOutBack = t => {{ t = clamp(t); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); }};

const actualCurve = document.getElementById('actual-curve');
const curveLen = actualCurve.getTotalLength();
actualCurve.style.strokeDasharray = curveLen;
actualCurve.style.strokeDashoffset = curveLen;

const ekgPath = document.getElementById('ekg-path');
const ekgLen = ekgPath.getTotalLength();
ekgPath.style.strokeDasharray = ekgLen;

const scenes = ['s1','s2','s3a','s-drop','s3b','s4','s5','s6','s7','s8'].map(id => document.getElementById(id));
function showOnly(id) {{
  scenes.forEach(el => {{
    if (el.id === id) {{ el.style.opacity = 1; el.style.visibility = 'visible'; }}
    else {{ el.style.opacity = 0; el.style.visibility = 'hidden'; }}
  }});
}}

const capZone = document.getElementById('cap-zone');
const capLine = document.getElementById('cap-line');
const flashLayer = document.getElementById('flash-layer');
let lastGroupIdx = -2;

function renderKaraoke(t) {{
  if (t >= CFG.drop_s && t < CFG.t_b4) {{ capZone.style.opacity = 0; return; }}
  let gi = -1;
  for (let i = 0; i < CFG.groups.length; i++) {{
    if (t >= CFG.groups[i].s && t <= CFG.groups[i].e) {{ gi = i; break; }}
  }}
  if (gi === -1) {{ capZone.style.opacity = 0; return; }}
  capZone.style.opacity = 1;
  const g = CFG.groups[gi];
  if (gi !== lastGroupIdx) {{
    capLine.innerHTML = g.words.map((w, idx) => `<span class="kw" id="kw-${{idx}}">${{w.w}}</span>`).join('');
    lastGroupIdx = gi;
  }}
  const gp = easeOutBack(clamp((t - g.s) / 0.14));
  capLine.style.transform = `scale(${{(0.92 + 0.08 * gp).toFixed(4)}})`;
  g.words.forEach((w, idx) => {{
    const el = document.getElementById(`kw-${{idx}}`);
    if (!el) return;
    const isAct = (t >= w.s - 0.04 && t <= w.e + 0.05);
    const isPast = (t > w.e + 0.05);
    el.className = 'kw' + (
      isAct ? (w.k === 'danger' ? ' active-danger' : (w.k === 'gold' ? ' active-gold' : ' active-normal'))
            : (isPast ? (w.k === 'danger' ? ' spoken-danger' : (w.k === 'gold' ? ' spoken-gold' : '')) : '')
    );
  }});
}}

window.renderAt = function(t) {{
  flashLayer.style.opacity = 0;
  flashLayer.style.background = '#FFFFFF';

  if (t < CFG.t_b2) {{
    showOnly('s1');
    const dur = CFG.t_b2, u = clamp(t / dur);
    const pIn = easeOutCubic(clamp(t / 0.35));
    const scale = t < 0.35 ? (1.14 - 0.11 * pIn) : (u < 0.56 ? (1.03 + 0.04 * (u / 0.56)) : (1.10 + 0.05 * ((u - 0.56) / 0.44)));
    const heavy = (t >= 3.85 && t <= 4.75) ? Math.sin(((t - 3.85) / 0.90) * Math.PI) : 0;
    document.getElementById('s1-plate').style.transform = `translate3d(${{(Math.sin(t*1.4)*8).toFixed(1)}}px, ${{(Math.cos(t*1.1)*6).toFixed(1)}}px, 0) scale(${{scale.toFixed(4)}})`;
    document.getElementById('s1-plate').style.filter = heavy > 0.02 ? `brightness(${{(1 - 0.28 * heavy).toFixed(3)}}) blur(${{(heavy * 2.5).toFixed(2)}}px)` : 'none';
    const dp = easeOutBack(clamp((t - 0.15) / 0.40));
    document.getElementById('s1-dash').style.transform = `translateY(${{((1 - dp) * -60).toFixed(1)}}px)`;
    document.getElementById('s1-dash').style.opacity = clamp(t / 0.25);
    const pct = Math.round(88 - 65 * easeOutCubic(clamp((t - 0.50) / (dur - 1.1))));
    const ringCol = pct > 55 ? '#34D399' : (pct > 35 ? '#F7BE2C' : '#FF3B4E');
    document.getElementById('s1-pct').textContent = `${{pct}}%`;
    document.getElementById('s1-pct').style.color = ringCol;
    const rEl = document.getElementById('s1-ring');
    rEl.style.stroke = ringCol;
    rEl.style.strokeDashoffset = (301.6 * (1 - pct / 100)).toFixed(1);
    document.getElementById('s1-clock').textContent = CFG.s1_top_status;
  }}
  else if (t < CFG.t_b3a) {{
    showOnly('s2');
    const lt = t - CFG.t_b2, dur = CFG.t_b3a - CFG.t_b2, u = clamp(lt / dur);
    const whip = lt < 0.20 ? (1 - easeOutCubic(lt / 0.20)) : 0;
    const isBeres = t >= CFG.trig.b2_beres - 0.05;
    const z = isBeres ? (1.14 + 0.04 * clamp((t - CFG.trig.b2_beres) / 0.5)) : (1.02 + 0.06 * u);
    document.getElementById('s2-plate').style.transform = `translate3d(${{(whip*180 + (isBeres?18:0)).toFixed(1)}}px, ${{(Math.sin(lt*1.6)*5).toFixed(1)}}px, 0) scale(${{z.toFixed(4)}})`;
    document.getElementById('s2-plate').style.filter = whip > 0.05 ? `blur(${{(whip*6).toFixed(1)}}px)` : 'none';
    const c1 = document.getElementById('caf1'), p1 = easeOutBack(clamp((t - (CFG.trig.b2_santai - 0.08)) / 0.34));
    c1.style.opacity = clamp((t - (CFG.trig.b2_santai - 0.08)) / 0.16);
    c1.style.transform = `translateX(${{((1 - p1) * 140).toFixed(1)}}px) rotateY(${{(-14 + (1 - p1) * -12).toFixed(1)}}deg) rotateZ(1.2deg)`;
    document.getElementById('caf1-bar').style.width = `${{(52 * easeOutCubic(clamp((t - CFG.trig.b2_santai) / 0.65))).toFixed(1)}}%`;
    const c2 = document.getElementById('caf2'), p2 = easeOutBack(clamp((t - (CFG.trig.b2_kopi - 0.10)) / 0.34));
    c2.style.opacity = clamp((t - (CFG.trig.b2_kopi - 0.10)) / 0.16);
    c2.style.transform = `translateX(${{((1 - p2) * 140).toFixed(1)}}px) rotateY(${{(-14 + (1 - p2) * -12).toFixed(1)}}deg) rotateZ(1.2deg)`;
    document.getElementById('caf2-bar').style.width = `${{(96 * easeOutCubic(clamp((t - CFG.trig.b2_kopi) / 0.70))).toFixed(1)}}%`;
    if (lt < 0.08) flashLayer.style.opacity = (1 - lt / 0.08) * 0.25;
  }}
  else if (t < CFG.drop_s) {{
    showOnly('s3a');
    const lt = t - CFG.t_b3a, dur = CFG.drop_s - CFG.t_b3a, prog = clamp(lt / (dur * 0.90));
    document.getElementById('s3a-grid').style.transform = `translate3d(${{(-lt*26)%64}}px, ${{(lt*16)%64}}px, 0)`;
    document.getElementById('brain-pulse').setAttribute('r', (32 * (1 + 0.16 * Math.sin(lt * 7.5))).toFixed(1));
    const score = Math.round(84 - 66 * easeOutCubic(prog));
    const numEl = document.getElementById('s3a-num');
    numEl.textContent = `${{score}}%`;
    numEl.style.color = score > 52 ? '#38BDF8' : (score > 30 ? '#F7BE2C' : '#FF3B4E');
    const drawP = easeOutCubic(prog);
    actualCurve.style.strokeDashoffset = (curveLen * (1 - drawP)).toFixed(1);
    const pt = actualCurve.getPointAtLength(Math.max(1, curveLen * drawP));
    const dot = document.getElementById('curve-dot');
    dot.setAttribute('cx', pt.x.toFixed(1)); dot.setAttribute('cy', pt.y.toFixed(1));
    dot.setAttribute('r', (12 + 3.5 * Math.sin(lt * 14)).toFixed(1));
    const al = document.getElementById('s3a-alert');
    al.style.opacity = clamp((prog - 0.35) / 0.12);
    al.style.transform = `translateY(${{((1 - easeOutBack(clamp((prog - 0.35) / 0.22))) * 24).toFixed(1)}}px)`;
    document.getElementById('s3a-wrap').style.transform = `scale(${{(1 + 0.045 * prog).toFixed(4)}})`;
  }}
  else if (t < CFG.drop_e) {{
    showOnly('s-drop');
    const u = clamp((t - CFG.drop_s) / (CFG.drop_e - CFG.drop_s));
    ekgPath.style.strokeDashoffset = (ekgLen * (1 - clamp(u * 1.6))).toFixed(1);
    ekgPath.style.opacity = u < 0.65 ? 1 : (1 - (u - 0.65) / 0.35);
    document.getElementById('ekg-dot').setAttribute('r', (14 - 8 * u).toFixed(1));
  }}
  else if (t < CFG.t_b4) {{
    showOnly('s3b');
    const lt = t - CFG.drop_e, dur = CFG.t_b4 - CFG.drop_e;
    const shake = Math.max(0, 1 - lt / 0.28);
    document.getElementById('slam-w1').style.transform = `translateY(${{((1 - easeOutCubic(clamp(lt / 0.16))) * 260).toFixed(1)}}px)`;
    document.getElementById('slam-w2').style.transform = `translateY(${{((1 - easeOutCubic(clamp((lt - 0.06) / 0.18))) * 260).toFixed(1)}}px)`;
    document.getElementById('s3b-center').style.transform = `translate3d(${{(Math.sin(lt*95)*24*shake).toFixed(1)}}px, ${{(Math.cos(lt*115)*16*shake).toFixed(1)}}px, 0) scale(${{(1 + 0.075 * clamp(lt / dur)).toFixed(4)}})`;
    document.getElementById('tick-top').style.transform = `translateX(${{(-lt * 280) % 700}}px)`;
    document.getElementById('tick-bot').style.transform = `translateX(${{((lt * 260) % 700) - 700}}px)`;
    if (lt < 0.10) {{ flashLayer.style.background = '#FF3B4E'; flashLayer.style.opacity = (1 - lt / 0.10) * 0.38; }}
  }}
  else if (t < CFG.t_b5) {{
    showOnly('s4');
    const lt = t - CFG.t_b4, dur = CFG.t_b5 - CFG.t_b4, u = clamp(lt / dur);
    const isMati = t >= CFG.trig.b4_mati - 0.05;
    const shake = isMati ? Math.max(0, 1 - (t - CFG.trig.b4_mati) / 0.26) : (lt < 0.16 ? (1 - lt / 0.16) * 0.5 : 0);
    const z = isMati ? (1.13 + 0.05 * clamp((t - CFG.trig.b4_mati) / 1.5)) : (1.02 + 0.06 * u);
    document.getElementById('s4-plate').style.transform = `translate3d(${{(Math.sin(lt*80)*18*shake).toFixed(1)}}px, 0, 0) scale(${{z.toFixed(4)}})`;
    document.getElementById('s4-plate').style.filter = `brightness(${{(1 + 0.06 * Math.sin(lt * 26)).toFixed(3)}})`;
    document.getElementById('wave1').style.strokeDashoffset = (lt * 240).toFixed(1);
    document.getElementById('wave2').style.strokeDashoffset = (lt * 195).toFixed(1);
    const mProg = easeOutCubic(clamp((t - CFG.t_b4) / Math.max(0.5, CFG.trig.b4_mati - CFG.t_b4 + 0.35)));
    const mel = Math.round(100 - 78 * mProg);
    document.getElementById('s4-mel-pct').textContent = `${{mel}}%`;
    document.getElementById('s4-delta').textContent = `${{mel - 100}}%`;
    const fill = document.getElementById('s4-mel-fill');
    fill.style.width = `${{mel}}%`;
    fill.style.background = mel > 55 ? 'linear-gradient(90deg, #0EA5E9, #38BDF8)' : 'linear-gradient(90deg, #DC2626, #FF3B4E)';
    if (isMati && (t - CFG.trig.b4_mati) < 0.14) {{ flashLayer.style.background = '#38BDF8'; flashLayer.style.opacity = (1 - clamp((t - CFG.trig.b4_mati) / 0.14)) * 0.34; }}
  }}
  else if (t < CFG.t_s6) {{
    showOnly('s5');
    const lt = t - CFG.t_b5;
    document.getElementById('s5-grid').style.transform = `translate3d(${{(-lt*28)%64}}px, ${{(lt*18)%64}}px, 0)`;
    const c1 = document.getElementById('s5-c1'), c1p = easeOutBack(clamp(lt / 0.38));
    const stP = clamp((lt - 0.68) / 0.18), recoil = (stP > 0 && stP < 1) ? Math.sin(stP * Math.PI) * -6 : 0;
    c1.style.opacity = clamp(lt / 0.18);
    c1.style.transform = `rotateX(${{((1 - c1p) * 20 + recoil).toFixed(2)}}deg) translateY(${{((1 - c1p) * 60).toFixed(1)}}px)`;
    document.getElementById('s5-slash').style.width = `${{(680 * easeOutCubic(clamp((lt - 0.55) / 0.25))).toFixed(1)}}px`;
    const stamp = document.getElementById('s5-stamp');
    if (lt >= 0.66) {{
      const sp = easeOutBack(clamp((lt - 0.66) / 0.22));
      stamp.style.opacity = clamp((lt - 0.66) / 0.08);
      stamp.style.transform = `rotate(11deg) scale(${{(2.0 - 1.0 * sp).toFixed(3)}})`;
    }} else stamp.style.opacity = 0;
    const c2t = t - (CFG.trig.b5_otak - 0.10), c2 = document.getElementById('s5-c2');
    if (c2t > 0) {{
      const c2p = easeOutBack(clamp(c2t / 0.42));
      c2.style.opacity = clamp(c2t / 0.18);
      c2.style.transform = `rotateX(${{((1 - c2p) * -22).toFixed(2)}}deg) translateY(${{((1 - c2p) * 80).toFixed(1)}}px)`;
      const rVal = Math.round(18 + 73 * easeOutCubic(clamp((c2t - 0.25) / 1.9)));
      document.getElementById('s5-pct').textContent = `${{rVal}}%`;
      document.getElementById('s5-ring').style.strokeDashoffset = (477.5 * (1 - rVal / 100)).toFixed(1);
    }} else c2.style.opacity = 0;
  }}

  // ================ NEW SCENE 6: REAL PRODUCT STUDIO + MID-ROLL CTA + OPEN LOOP! ================
  else if (t < CFG.t_s7) {{
    showOnly('s6');
    const lt = t - CFG.t_s6;
    document.getElementById('s6-grid').style.transform = `translate3d(${{(-lt*22)%64}}px, ${{(lt*14)%64}}px, 0)`;

    // Real 1920px 3D Sleep Mask floats smoothly with subtle 3D breathing & slight zoom on features!
    const ent = easeOutBack(clamp(lt / 0.55));
    const floatY = Math.sin(lt * 2.2) * 10;
    const rotY = Math.sin(lt * 1.1) * 7;
    const rotX = Math.cos(lt * 1.3) * 4;
    const zoomFeat = (t >= CFG.trig.b6_cekung - 0.2 && t < CFG.trig.b6_cta - 0.3) ? 1.07 : 1.0;
    document.getElementById('s6-hero-mask').style.transform =
      `translate3d(0, ${{(floatY + (1 - ent) * 90).toFixed(1)}}px, 0) rotateY(${{rotY.toFixed(2)}}deg) rotateX(${{rotX.toFixed(2)}}deg) scale(${{((0.82 + 0.18 * ent) * zoomFeat).toFixed(4)}})`;

    // Pointer 1: Concave 3D Eye Cup
    const p1t = t - (CFG.trig.b6_cekung - 0.12);
    const p1e = easeOutBack(clamp(p1t / 0.35));
    document.getElementById('ptr1-svg').setAttribute('opacity', clamp(p1t / 0.22).toFixed(2));
    const c1 = document.getElementById('ptr1-card');
    c1.style.opacity = clamp(p1t / 0.18);
    c1.style.transform = `translateY(${{((1 - p1e) * -28).toFixed(1)}}px)`;

    // Pointer 2: Nose Bridge Seal
    const p2t = t - (CFG.trig.b6_hidung - 0.12);
    const p2e = easeOutBack(clamp(p2t / 0.35));
    document.getElementById('ptr2-svg').setAttribute('opacity', clamp(p2t / 0.22).toFixed(2));
    const c2 = document.getElementById('ptr2-card');
    c2.style.opacity = clamp(p2t / 0.18);
    c2.style.transform = `translateY(${{((1 - p2e) * 28).toFixed(1)}}px)`;

    // MID-ROLL SOFT CTA BAR (appears smoothly around 50s -> hides when Open Loop Stop slams at 56.6s!)
    const isStop = t >= CFG.trig.b6_stop - 0.08;
    const midBar = document.getElementById('s6-mid-bar');
    const stopBan = document.getElementById('s6-stop-banner');
    if (!isStop) {{
      const ct = t - (CFG.trig.b6_cta - 2.2);
      if (ct > 0) {{
        const cp = easeOutBack(clamp(ct / 0.40));
        midBar.style.opacity = clamp(ct / 0.20);
        midBar.style.transform = `translateY(${{((1 - cp) * 45).toFixed(1)}}px)`;
        const btnPulse = t >= CFG.trig.b6_cta ? (1 + 0.045 * Math.sin((t - CFG.trig.b6_cta) * 9)) : 1.0;
        document.getElementById('s6-cta-btn').style.transform = `scale(${{btnPulse.toFixed(4)}})`;
      }} else {{
        midBar.style.opacity = 0;
      }}
      stopBan.style.opacity = 0;
    }} else {{
      // OPEN LOOP BRAKE: "Tapi bentar, jangan langsung checkout dulu!"
      midBar.style.opacity = 0;
      const st = t - (CFG.trig.b6_stop - 0.08);
      const sp = easeOutBack(clamp(st / 0.28));
      const shk = Math.max(0, 1 - st / 0.26) * Math.sin(st * 90) * 14;
      stopBan.style.opacity = clamp(st / 0.10);
      stopBan.style.transform = `translateX(${{shk.toFixed(1)}}px) scale(${{(0.88 + 0.12 * sp).toFixed(4)}})`;
      if (st < 0.10) {{ flashLayer.style.background = '#FF3B4E'; flashLayer.style.opacity = (1 - st / 0.10) * 0.26; }}
    }}
  }}

  // ================ NEW SCENE 7: HONEST ANTI-ZONK REAL-PHOTO COMPARISON ================
  else if (t < CFG.t_s8) {{
    showOnly('s7');
    const lt = t - CFG.t_s7;
    document.getElementById('s7-grid').style.transform = `translate3d(${{(-lt*26)%64}}px, ${{(lt*16)%64}}px, 0)`;

    const bad = document.getElementById('s7-bad');
    const bp = easeOutBack(clamp(lt / 0.42));
    bad.style.opacity = clamp(lt / 0.18);
    bad.style.transform = `rotateX(${{((1 - bp) * 18).toFixed(2)}}deg) translateY(${{((1 - bp) * 50).toFixed(1)}}px)`;

    // 'X ZONK' stamp right when "pengap / bocor" hits!
    const zt = t - (CFG.trig.b7_bocor - 0.10);
    const zStamp = document.getElementById('s7-zonk-stamp');
    if (zt > 0) {{
      const zp = easeOutBack(clamp(zt / 0.22));
      zStamp.style.opacity = clamp(zt / 0.08);
      zStamp.style.transform = `rotate(-9deg) scale(${{(1.9 - 0.9 * zp).toFixed(3)}})`;
    }} else zStamp.style.opacity = 0;

    // Bottom Emerald Card slides in right on "Pastikan yang lu pilih..."
    const gt = t - (CFG.trig.b7_pilih - 0.15);
    const good = document.getElementById('s7-good');
    if (gt > 0) {{
      const gp = easeOutBack(clamp(gt / 0.44));
      good.style.opacity = clamp(gt / 0.18);
      good.style.transform = `rotateX(${{((1 - gp) * -18).toFixed(2)}}deg) translateY(${{((1 - gp) * 65).toFixed(1)}}px)`;
    }} else good.style.opacity = 0;
  }}

  // ================ NEW SCENE 8: FULL-CIRCLE MORNING VICTORY ENDING (ZERO NEEDY CTA!) ================
  else {{
    showOnly('s8');
    const lt = t - CFG.t_s8, dur = CFG.total_s - CFG.t_s8, u = clamp(lt / dur);
    const z = 1.02 + 0.08 * u;
    const px = 18 * u;
    document.getElementById('s8-plate').style.transform = `translate3d(${{px.toFixed(1)}}px, 8px, 0) scale(${{z.toFixed(4)}})`;
    if (lt < 0.30) {{ flashLayer.style.background = '#FEF3C7'; flashLayer.style.opacity = (1 - lt / 0.30) * 0.50; }}

    const tp = easeOutCubic(clamp(lt / 0.35));
    document.getElementById('s8-top').style.opacity = tp;
    document.getElementById('s8-top').style.transform = `translateY(${{((1 - tp) * -22).toFixed(1)}}px)`;

    // Full-Circle Callback Card right on "Besok jam dua siang..." (NO keranjang kuning begging!)
    const cbT = t - (CFG.trig.b8_besok - 0.20);
    const cb = document.getElementById('s8-callback');
    if (cbT > 0) {{
      const cbp = easeOutBack(clamp(cbT / 0.44));
      cb.style.opacity = clamp(cbT / 0.18);
      cb.style.transform = `translateX(${{((1 - cbp) * -80).toFixed(1)}}px) scale(${{(0.92 + 0.08 * cbp).toFixed(4)}})`;
      const rp = easeOutCubic(clamp(cbT / 1.4));
      const val = Math.round(23 + 68 * rp);
      document.getElementById('s8-pct').textContent = `${{val}}%`;
      document.getElementById('s8-ring').style.strokeDashoffset = (301.6 * (1 - val / 100)).toFixed(1);
    }} else cb.style.opacity = 0;
  }}

  renderKaraoke(t);
}};
window.renderAt(0);
</script>
</body>
</html>
"""
    html_p = V3_MOTION / "short_v3_affiliate.html"
    html_p.write_text(html, encoding="utf-8")
    return html_p


def run_spotcheck(html_p: Path, meta: dict):
    from playwright.sync_api import sync_playwright
    trig = meta["triggers"]
    sample_ts = [
        ("6A_REAL_DEMO",  trig["b6_hidung"] + 1.10),
        ("6B_MID_CTA",    trig["b6_cta"] + 1.20),
        ("6C_STOP_HOOK",  trig["b6_stop"] + 0.65),
        ("7_ANTIZONK",    trig["b7_pilih"] + 1.80),
        ("8A_MORNING",    meta["closing_start"] + 2.20),
        ("8B_FULLCIRCLE", trig["b8_besok"] + 2.50),
    ]
    cw, ch = 360, 640
    grid = Image.new("RGB", (cw * 3, ch * 2), (8, 11, 18))
    gd = ImageDraw.Draw(grid)
    f_lbl = load_label_font(20)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        page.goto(html_p.as_uri(), wait_until="load")
        page.evaluate("document.fonts.ready")
        for idx, (lbl, ts) in enumerate(sample_ts):
            page.evaluate(f"window.renderAt({ts:.3f})")
            jpg_p = V3_MOTION / f"spot_{lbl}.jpg"
            page.screenshot(path=str(jpg_p), type="jpeg", quality=92)
            im = Image.open(jpg_p).resize((cw, ch), Image.Resampling.LANCZOS)
            r, c = divmod(idx, 3)
            grid.paste(im, (c * cw, r * ch))
            gd.rectangle([c * cw + 6, r * ch + 6, c * cw + 260, r * ch + 38], fill=(0, 0, 0))
            gd.text((c * cw + 12, r * ch + 8), f"{lbl} ({ts:.1f}s)", font=f_lbl, fill=(247, 190, 44))
        browser.close()

    out_grid = V3_MOTION / "v3_new_scenes_spotcheck_3x2.jpg"
    grid.save(out_grid, quality=92)
    print(f"[SPOTCHECK V3 OK] {out_grid}", flush=True)


def _render_chunk(args_tuple):
    worker_id, html_uri, f_start, f_end, chunk_mp4 = args_tuple
    from playwright.sync_api import sync_playwright
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-threads", "2",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-tune", "animation", "-crf", "20", "-preset", "medium",
        "-pix_fmt", "yuv420p", str(chunk_mp4),
    ]
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        page.goto(html_uri, wait_until="load")
        page.evaluate("document.fonts.ready")
        n_tot = f_end - f_start
        for idx, fi in enumerate(range(f_start, f_end)):
            ts = fi / float(FPS)
            page.evaluate(f"window.renderAt({ts:.4f})")
            proc.stdin.write(page.screenshot(type="jpeg", quality=92))
            if idx % 200 == 0:
                print(f"  [W{worker_id}] {idx:4d}/{n_tot} ({ts:5.1f}s) | {(idx+1)/max(0.1,time.time()-t0):.1f} fps", flush=True)
        browser.close()
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"Worker {worker_id} ffmpeg failed rc={rc}")
    return str(chunk_mp4)


def run_full_render(html_p: Path, meta: dict):
    from concurrent.futures import ProcessPoolExecutor
    total_s = float(meta["total_s"])
    total_frames = int(round(total_s * FPS))
    mid = total_frames // 2
    slug = meta.get("episode_slug", BASE_DIR.name)
    out_mp4 = OUT_DIR / f"{slug}_V3_MASTER.mp4"
    master_wav = V3_AUDIO / "master_v3.wav"
    c1 = V3_MOTION / "_chunk1.mp4"
    c2 = V3_MOTION / "_chunk2.mp4"

    print(f"[RENDER V3 2-WORKERS] {W}x{H} @ {FPS}fps | {total_frames} frames ({total_s:.2f}s <= 100s)", flush=True)
    t0 = time.time()
    jobs = [
        (1, html_p.as_uri(), 0, mid, c1),
        (2, html_p.as_uri(), mid, total_frames, c2),
    ]
    with ProcessPoolExecutor(max_workers=2) as ex:
        list(ex.map(_render_chunk, jobs))

    # Seamless stream-copy concat + broadcast audio mux
    concat_txt = V3_MOTION / "_concat.txt"
    concat_txt.write_text(f"file '{c1.as_posix()}'\nfile '{c2.as_posix()}'\n", encoding="utf-8")
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-threads", "4",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-i", str(master_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-af", "volume=+0.1dB,highpass=f=36,lowpass=f=16000,alimiter=limit=0.78:attack=0.5:release=35:level=false",
        "-shortest",
        str(out_mp4),
    ], check=True)
    c1.unlink(missing_ok=True); c2.unlink(missing_ok=True); concat_txt.unlink(missing_ok=True)
    mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"[VIDEO V3 OK] {out_mp4} ({mb:.2f} MB in {time.time() - t0:.1f}s)", flush=True)

    # Extract 4x4 full QA Contact Sheet covering all 88s!
    sheet = OUT_DIR / "04_QA_CONTACT_SHEET_V3_9x16.jpg"
    sample_ts = [round(0.5 + i * ((total_s - 1.2) / 15.0), 2) for i in range(16)]
    cw, ch = 270, 480
    grid = Image.new("RGB", (cw * 4, ch * 4), (8, 11, 18))
    gd = ImageDraw.Draw(grid)
    f_ts = load_label_font(18)
    tmp_jpg = OUT_DIR / "_tmp_v3_qa.jpg"
    for idx, ts in enumerate(sample_ts):
        subprocess.run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-threads", "4",
            "-ss", f"{ts:.2f}", "-i", str(out_mp4), "-frames:v", "1", "-q:v", "2", str(tmp_jpg)
        ], check=True)
        fim = Image.open(tmp_jpg).resize((cw, ch), Image.Resampling.LANCZOS)
        r, c = divmod(idx, 4)
        grid.paste(fim, (c * cw, r * ch))
        gd.rectangle([c * cw + 6, r * ch + 6, c * cw + 96, r * ch + 36], fill=(0, 0, 0))
        gd.text((c * cw + 14, r * ch + 8), f"{ts:05.2f}s", font=f_ts, fill=(247, 190, 44))
    tmp_jpg.unlink(missing_ok=True)
    grid.save(sheet, quality=92)
    print(f"[QA SHEET V3 OK] {sheet}", flush=True)


def main():
    global BASE_DIR, PLATES_DIR, PROD_DIR, V3_AUDIO, V3_MOTION, OUT_DIR
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode-dir", type=Path, default=REPO_ROOT / "episodes" / "EP01_sample")
    ap.add_argument("--spotcheck", action="store_true")
    args = ap.parse_args()

    BASE_DIR = args.episode_dir.resolve()
    PLATES_DIR = BASE_DIR / "plates"
    PROD_DIR = BASE_DIR / "products"
    V3_AUDIO = BASE_DIR / "audio"
    V3_MOTION = BASE_DIR / "motion"
    OUT_DIR = BASE_DIR / "deliverables"
    V3_MOTION.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    cfg_p = BASE_DIR / "episode_config.json"
    if not cfg_p.exists():
        raise FileNotFoundError(f"Missing {cfg_p}! Clone episode_config.example.json first.")
    ep_cfg = json.loads(cfg_p.read_text(encoding="utf-8"))
    meta = json.loads((V3_AUDIO / "word_sync_v3.json").read_text(encoding="utf-8"))
    if float(meta["total_s"]) > 100.0:
        raise RuntimeError(f"HARD CAP VIOLATION: total_s={meta['total_s']}s exceeds 1m40s!")
    html_p = generate_html(meta, ep_cfg)
    if args.spotcheck:
        run_spotcheck(html_p, meta)
    else:
        run_full_render(html_p, meta)


if __name__ == "__main__":
    main()
