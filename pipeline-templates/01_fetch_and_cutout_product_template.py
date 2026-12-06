"""01_fetch_and_cutout_product_template.py
Download real e-commerce product photos (found via web search or direct URLs),
strip studio white backgrounds with anti-halo RGB edge decontamination (0% white halo on obsidian!),
and generate a Checkpoint 1 visual QC sheet on a dark studio canvas.

Usage:
  python pipeline-templates/01_fetch_and_cutout_product_template.py --episode-dir episodes/EP01_produk
"""
import argparse
import urllib.request
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
FONT_ARCHIVO = REPO_ROOT / "vendor" / "fonts" / "ArchivoBlack.ttf"

# Edit this list for your target affiliate product (real e-commerce studio photos ONLY! ZERO SVG icons!)
PRODUCT_URLS = [
    # ("hero_product.jpg", "https://.../real-hero-product-studio-photo.jpg"),
    # ("cheap_zonk_compare.jpg", "https://.../cheap-flat-comparison-photo.jpg"),
    # ("detail_closeup.png", "https://.../detail-closeup-or-strap.png"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36"
}


def remove_white_bg_clean(src_path: Path, dst_path: Path) -> Path:
    """Clean border flood-fill + anti-halo RGB edge decontamination for studio white-bg product shots.
    If the image already carries a clean transparent alpha channel (PNG), tight-crops it directly.
    For cluttered/lifestyle backgrounds, run `rembg` (birefnet-general-lite) before calling this script.
    """
    im = Image.open(src_path).convert("RGBA")
    arr = np.asarray(im, dtype=np.float32)
    h, w, _ = arr.shape
    rgb = arr[:, :, :3]

    # Case 1: Already transparent PNG
    if arr[:, :, 3].min() < 200:
        alpha = arr[:, :, 3]
        ys, xs = np.where(alpha > 20)
        if len(xs):
            pad = 12
            cropped = im.crop((max(0, xs.min() - pad), max(0, ys.min() - pad), min(w, xs.max() + pad), min(h, ys.max() + pad)))
            cropped.save(dst_path)
            print(f"  [PNG ALPHA KEPT] {dst_path.name} -> {cropped.size[0]}x{cropped.size[1]}", flush=True)
            return dst_path

    # Case 2: Border flood-fill on studio white/light-gray backdrop
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    sat = np.max(rgb, axis=2) - np.min(rgb, axis=2)
    is_white = (lum > 234) & (sat < 18)

    bg = np.zeros((h, w), dtype=bool)
    stack = [(0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)]
    for sy, sx in stack:
        if is_white[sy, sx]:
            bg[sy, sx] = True
    while stack:
        y, x = stack.pop()
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < h and 0 <= nx < w and not bg[ny, nx] and is_white[ny, nx]:
                bg[ny, nx] = True
                stack.append((ny, nx))

    fg_alpha = (~bg).astype(np.float32) * 255.0
    a_im = Image.fromarray(fg_alpha.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=1.0))
    a_arr = np.asarray(a_im, dtype=np.float32)
    # Tighten outer fringe (~1px erode) so bright white rim disappears cleanly on dark backgrounds
    a_clean = np.clip((a_arr - 95.0) * (255.0 / 160.0), 0.0, 255.0)

    out = arr.copy()
    rim = (a_clean > 0) & (a_clean < 245)
    alpha_n = np.clip(a_clean / 255.0, 0.08, 1.0)
    for c in range(3):
        ch = out[:, :, c]
        ch[rim] = np.clip((ch[rim] - 255.0 * (1.0 - alpha_n[rim])) / alpha_n[rim], 0.0, 255.0)
        out[:, :, c] = ch
    out[:, :, 3] = a_clean

    ys, xs = np.where(a_clean > 20)
    res = Image.fromarray(out.astype(np.uint8), "RGBA")
    if len(xs):
        pad = 14
        res = res.crop((max(0, xs.min() - pad), max(0, ys.min() - pad), min(w, xs.max() + pad), min(h, ys.max() + pad)))
    res.save(dst_path)
    print(f"  [CUTOUT OK] {dst_path.name} -> {res.size[0]}x{res.size[1]}", flush=True)
    return dst_path


def build_qc_sheet(cutout_paths: list[Path], out_jpg: Path):
    """Render all RGBA cutouts on obsidian #0B0E17 so any white halo or clipping jumps out immediately."""
    if not cutout_paths:
        return
    cols = min(3, len(cutout_paths))
    rows = (len(cutout_paths) + cols - 1) // cols
    cw, ch = 560, 440
    canvas = Image.new("RGBA", (cw * cols, ch * rows), (11, 14, 23, 255))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype(str(FONT_ARCHIVO), 20)
    except Exception:
        font = ImageFont.load_default()

    for idx, cp in enumerate(cutout_paths):
        r, c = divmod(idx, cols)
        x0, y0 = c * cw, r * ch
        draw.rectangle([x0 + 8, y0 + 8, x0 + cw - 8, y0 + ch - 8], outline=(45, 58, 86, 255), width=2)
        im = Image.open(cp).convert("RGBA")
        im.thumbnail((cw - 60, ch - 90), Image.Resampling.LANCZOS)
        px = x0 + (cw - im.width) // 2
        py = y0 + 54 + (ch - 70 - im.height) // 2
        canvas.alpha_composite(im, (px, py))
        draw.text((x0 + 20, y0 + 18), f"{cp.name} ({im.size[0]}x{im.size[1]})", font=font, fill=(247, 190, 44, 255))

    canvas.convert("RGB").save(out_jpg, quality=92)
    print(f"[CHECKPOINT 1 QC SHEET] {out_jpg} -> INSPECT VISUALLY BEFORE RENDER!", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode-dir", type=Path, default=REPO_ROOT / "episodes" / "EP01_sample")
    args = ap.parse_args()

    prod_dir = args.episode_dir / "products"
    prod_dir.mkdir(parents=True, exist_ok=True)

    cutouts = []
    # Download URLs configured in PRODUCT_URLS
    for fname, url in PRODUCT_URLS:
        raw_p = prod_dir / fname
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=25) as resp:
            raw_p.write_bytes(resp.read())
        print(f"[DOWNLOAD OK] {raw_p.name}", flush=True)
        cutouts.append(remove_white_bg_clean(raw_p, prod_dir / f"cutout_{raw_p.stem}.png"))

    # Also process any local raw product photos manually placed inside products/raw/
    raw_dir = prod_dir / "raw"
    if raw_dir.exists():
        for src in sorted(raw_dir.iterdir()):
            if src.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
                cutouts.append(remove_white_bg_clean(src, prod_dir / f"cutout_{src.stem}.png"))

    if not cutouts:
        print(f"[INFO] Add URLs to PRODUCT_URLS or drop real photos into {raw_dir}", flush=True)
        return

    build_qc_sheet(cutouts, prod_dir / "product_cutouts_check.jpg")


if __name__ == "__main__":
    main()
