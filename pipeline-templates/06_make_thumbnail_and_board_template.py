"""06_make_thumbnail_and_board_template.py
Generate a clean High-CTR 16:9 Thumbnail (1920x1080) from a ZERO-TEXT Google Flow 2K plate
using bundled Anton.ttf + ArchivoBlack.ttf (ZERO AI text, ZERO clickbait arrows/boxes!).

Usage:
  python pipeline-templates/06_make_thumbnail_and_board_template.py \
      --episode-dir episodes/EP01_produk \
      --line1 "TIDUR 7 JAM" --line2 "TETAP" --line3 "LELAH?" --sub "JEBAKAN JAM 1 PAGI"
"""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
FONT_ANTON = REPO_ROOT / "vendor" / "fonts" / "Anton.ttf"
FONT_ARCHIVO = REPO_ROOT / "vendor" / "fonts" / "ArchivoBlack.ttf"


def fit_cover(im: Image.Image, tw: int, th: int) -> Image.Image:
    w, h = im.size
    scale = max(tw / w, th / h)
    nw, nh = int(round(w * scale)), int(round(h * scale))
    im2 = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = (nh - th) // 2
    return im2.crop((x0, y0, x0 + tw, y0 + th))


def draw_text_outline(draw: ImageDraw.ImageDraw, pos, text, font, fill, stroke_fill=(8, 10, 16, 255), stroke_w=8, shadow_off=(6, 8)):
    x, y = pos
    draw.text((x + shadow_off[0], y + shadow_off[1]), text, font=font, fill=(0, 0, 0, 210), stroke_width=stroke_w, stroke_fill=(0, 0, 0, 210))
    draw.text((x, y), text, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode-dir", type=Path, default=REPO_ROOT / "episodes" / "EP01_sample")
    ap.add_argument("--line1", default="TIDUR 7 JAM")
    ap.add_argument("--line2", default="TETAP")
    ap.add_argument("--line3", default="LELAH?")
    ap.add_argument("--sub", default="JEBAKAN JAM 1 PAGI")
    args = ap.parse_args()

    plates_dir = args.episode_dir / "plates"
    out_dir = args.episode_dir / "deliverables"
    out_dir.mkdir(parents=True, exist_ok=True)

    raw_path = plates_dir / "T1_THUMB_RAW_16x9.jpg"
    if not raw_path.exists():
        raw_path = plates_dir / "T1_THUMB_RAW_16x9.png"
    if not raw_path.exists():
        raise FileNotFoundError(f"Missing 2K Flow thumbnail plate: {plates_dir / 'T1_THUMB_RAW_16x9.jpg'}")

    im = Image.open(raw_path).convert("RGBA")
    if im.size[0] < 2500:
        print(f"[WARNING] Raw plate width={im.size[0]}px (< 2500px)! Verify Google Flow 2K download policy!", flush=True)
    im = fit_cover(im, 1920, 1080)

    # Clean editorial dark scrim on left 48% ONLY for crisp contrast
    grad = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for x in range(0, 960):
        t = 1.0 - (x / 960.0)
        alpha = int(205 * (t ** 1.45))
        gd.line([(x, 0), (x, 1080)], fill=(9, 12, 20, alpha))
    im = Image.alpha_composite(im, grad)
    draw = ImageDraw.Draw(im)

    f_l1 = ImageFont.truetype(str(FONT_ANTON), 156)
    f_l2 = ImageFont.truetype(str(FONT_ANTON), 182)
    f_sub = ImageFont.truetype(str(FONT_ARCHIVO), 44)

    x_left = 86
    draw.rectangle([x_left, 195, x_left + 12, 720], fill=(230, 57, 70, 255))
    tx = x_left + 38
    draw_text_outline(draw, (tx, 175), args.line1.upper(), f_l1, fill=(248, 246, 240, 255), stroke_w=9)
    draw_text_outline(draw, (tx, 350), args.line2.upper(), f_l2, fill=(247, 190, 44, 255), stroke_w=10)
    draw_text_outline(draw, (tx, 535), args.line3.upper(), f_l2, fill=(230, 57, 70, 255), stroke_w=10)
    draw.rectangle([tx, 765, tx + 520, 770], fill=(247, 190, 44, 255))
    draw_text_outline(draw, (tx, 795), args.sub.upper(), f_sub, fill=(226, 232, 240, 255), stroke_w=5, shadow_off=(3, 4))

    out_path = out_dir / "01_THUMBNAIL_16x9_HIGH_CTR.png"
    im.convert("RGB").save(out_path, quality=95)
    print(f"[THUMBNAIL OK] {out_path} (1920x1080)", flush=True)


if __name__ == "__main__":
    main()
