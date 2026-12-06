# 05 - Checklist Zero-Defect Hardgate QA (Wajib Lulus 100% Sebelum Kirim)

**DILARANG KERAS** melapor video sudah selesai kepada Boss sebelum seluruh 4 gerbang di bawah ini lolos tanpa pengecualian.

---

## Gerbang 1 - Cutout & Asset Check (Checkpoint 1)

- [ ] Semua plate vertikal Google Flow (`P1..P4`) berdimensi **`2K`** (`1536x2752`, lebar `>= 1500 px`), **bukan `1K`**.
- [ ] Jika membuat Thumbnail `16:9`, raw plate berdimensi **`2K`** (`2752x1536`, lebar `>= 2500 px`), zero teks AI.
- [ ] Semua karakter stickman `S-POV2` lolos Pixel-QC: kepala putih kapur `#F8F6F0`, **0% warna kulit**, **0 hidung/telinga**, rompi kobalt tanpa lengan kain, **tepat 2 lengan garis hitam + sarung tangan putih**.
- [ ] `products/product_cutouts_check.jpg` sudah dilihat mata langsung: **foto produk asli**, **0% white halo**, tidak terpotong, tidak ada ikon SVG placeholder.

---

## Gerbang 2 - Spot-Check Layout Sebelum Render Penuh (Checkpoint 2)

- [ ] Jalankan `python pipeline-templates/05_render_short_v3_gsap_template.py --episode-dir <dir> --spotcheck`.
- [ ] Buka `motion/v3_new_scenes_spotcheck_3x2.jpg` dan cek:
  - [ ] Tidak ada teks/kartu HUD yang bertabrakan dengan wajah stickman atau dengan subtitle karaoke bawah.
  - [ ] Semua label angka/harga terbaca tajam dan tidak terpotong keluar kartu.
  - [ ] Zona kanan bawah & bawah aman dari tombol UI TikTok (`bottom >= 220px`).

---

## Gerbang 3 - Automated FFmpeg Hardgate (Checkpoint 3)

Jalankan:
```bash
python pipeline-templates/07_qa_hardgate_audit.py <path/to/video_final.mp4>
```

Semua angka di bawah ini WAJIB hijau (`exit code 0`):
- [ ] Resolusi tepat `1080x1920`, `30 fps`, `H.264 yuv420p`, `AAC 192k 48000 Hz`.
- [ ] **Durasi total `<= 100.0 detik` (`<= 1 menit 40 detik`)**.
- [ ] **Integrated Loudness**: `-14.0 +/- 0.5 LUFS`.
- [ ] **True Peak**: `<= -1.2 dBTP` (0 clipping!).
- [ ] **`blackdetect`**: `0` event.
- [ ] **`freezedetect`**: `0` event (nol jeda slideshow kaku!).

---

## Gerbang 4 - Inspeksi Mata & Telinga Langsung (Final Sign-Off)

- [ ] Buka **`04_QA_CONTACT_SHEET_V3_9x16.jpg`** (16 panel merata dari awal sampai akhir) dan periksa setiap panel satu per satu.
- [ ] **Tonton & dengarkan langsung file `.mp4` final** dari detik `0:00` sampai akhir:
  - [ ] Tidak ada kata `"POV"` diucapkan.
  - [ ] Tempo narator natural `1.00x`, subtitle karaoke mengejar tepat per kata tanpa meleset.
  - [ ] `Tone.js` terdengar jernih + semua foley `earshot` masuk tepat di frame aksi + Dead Silence Drop `0.70s` benar-benar hening total sebelum snap.
  - [ ] CTA *"keranjang kuning"* muncul santai di TENGAH -> langsung ditahan Open-Loop Brake -> lanjut Anti-Zonk -> tutup Full-Circle tanpa ngemis klik di detik terakhir.

Jika ditemukan **1 saja cacat**, catat, perbaiki langsung pada sumbernya, render ulang, dan ulangi Gerbang 3 & 4 sampai 100% bersih.
