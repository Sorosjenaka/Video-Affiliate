# Video-Affiliate: S-POV2 Studio Pipeline (Locked V3 Standard)

Repositori produksi resmi **Video Pendek Affiliate Indonesia (`9:16`, `<= 1 menit 40 detik`)** berstandar studio untuk TikTok Affiliate, Reels, FB Pro, dan YouTube Shorts.

Sistem ini menggabungkan **65% ilustrasi `S-POV2` Stickman `2K` dari Google Flow (`Nano Banana 2.1`)** + **35% Live Motion Graphics berbasis kode (`Playwright Chromium + GSAP 3.15 + SVG + 3D Glassmorphism`)** + **Foto Produk Asli (Cutout Bersih 0% Halo)** + **Mid-Roll Soft CTA & Open-Loop Brake** + **Suara Jakarta `1.00x` Natural + Word-Synced Karaoke** + **Musik `Tone.js` 48kHz Stereo + `earshot` Film Kit**.

> **WAJIB UNTUK AGENT CUKI (LANGKAH #0):**
> Sebelum menulis 1 baris kode atau membuat 1 gambar untuk episode baru, **TONTON & LIHAT LANGSUNG** referensi master V3 di folder `golden-reference/`:
> - Video Master V3 (`87.90s` / `1:27`, `-14.1 LUFS`, `TP -2.0 dBTP`, `BLACK=0 FREEZE=0`): `golden-reference/03_SAMPLE_SHORT_9x16_V3_AFFILIATE_MIDROLL_MASTER.mp4`
> - Contact Sheet 4x4: `golden-reference/04_QA_CONTACT_SHEET_V3_9x16.jpg`
> - Papan Style & Arsitektur: `golden-reference/02_STYLE_AND_ARCHITECTURE_BOARD.png`
> - Contoh Thumbnail 16:9: `golden-reference/01_THUMBNAIL_16x9_HIGH_CTR.png`
> - Contoh Cutout Produk Asli: `golden-reference/product_cutouts/product_cutouts_check.jpg`

---

## Cara Pakai Cepat Untuk Agent Cuki

1. Buka [`00_CUKI_MASTER_PRODUCTION_PROMPT.md`](00_CUKI_MASTER_PRODUCTION_PROMPT.md).
2. Salin seluruh blok prompt, isi **Nama Produk**, **Harga Kisaran**, dan **Masalah Penonton**.
3. Pastikan akun **Google Flow** sudah login di browser Agent Cuki, dan `.env.local` berisi `GEMINI_API_KEY` (lihat `.env.example`).
4. Kirim prompt ke Cuki. Cuki akan mengeksekusi end-to-end dari riset foto produk asli, generate `2K` Google Flow + Pixel-QC, rekaman VO `1.00x` + Word-Sync, Tone.js + earshot, render GSAP 2-worker, hingga Hardgate QA.

---

## 10 Hukum Besi V3 (HARAM DILANGGAR!)

| # | Aturan Keras | Alasan |
| :-: | :--- | :--- |
| **1** | **Durasi maksimal `<= 1 menit 40 detik` (`<= 100s`)** | Ideal `70-92 detik`. Haram melewati `1:40`. |
| **2** | **HARAM tutup video dengan *"Cek keranjang kuning"*** | CTA ditaruh di **TENGAH (`~50%-65%`)** -> langsung ditahan pakai **Open-Loop Brake** (*"Tapi bentar, jangan langsung checkout dulu!"*) -> lanjut tips **Anti-Zonk** -> **Full-Circle Ending** tanpa ngemis klik di akhir! |
| **3** | **WAJIB Foto Produk Asli (HARAM ikon SVG/kartun)** | Cari foto produk asli resolusi tajam via Google Search, potong background bersih 0% white halo, dan tampilkan perbandingan barang asli vs barang murah zonk. |
| **4** | **HARAM ucapkan kata *"POV"* di dalam Voiceover** | Langsung sapa penonton secara natural pakai `"Lu..."`. |
| **5** | **Tempo suara `1.00x` manusia normal (HARAM `atempo`)** | Intonasi manusia Jakarta santai, jelas, 6 mode emosi per beat. Jangan pernah dipercepat. |
| **6** | **Subtitle karaoke sinkron per kata ke audio asli** | Wajib pakai Gemini Audio Word Alignment (`word_sync_v3.json`), bukan tebakan durasi rata-rata. |
| **7** | **Motion Graphics real code (`GSAP 3.15 + SVG + 3D Glass`)** | Haram bikin kotak datar PIL/slideshow statis. |
| **8** | **Audio `Tone.js` 48kHz Stereo + `earshot` Film Kit** | HARAM pakai `Tone.Freeverb` (wajib `Tone.FeedbackDelay`). Wajib ada minimal `1x` Dead Silence Drop (`0.65-0.70s`) dengan arsitektur `Build -> Drop -> Hit`. |
| **9** | **Google Flow wajib `2K Resolusi ditingkatkan`** | `1536x2752` (9:16) & `2752x1536` (16:9). HARAM download `1K`. Wajib Pixel-QC preview sebelum klik unduh `2K`. |
| **10** | **Hardgate QA Zero-Defect sebelum kirim ke Boss** | Lolos `07_qa_hardgate_audit.py` (`-14.0 +/- 0.5 LUFS`, `TP <= -1.2 dBTP`, `BLACK=0`, `FREEZE=0`) + inspeksi visual 4x4 contact sheet + tonton langsung `.mp4` final. |

---

## Peta Struktur Repositori

```text
Video-Affiliate/
├── README.md                                       # Ringkasan & 10 Hukum Besi V3
├── 00_CUKI_MASTER_PRODUCTION_PROMPT.md             # PROMPT SIAP COPAS untuk Cuki
├── 01_CHANNEL_PLAYBOOK_AND_V3_LAWS.md              # Psikologi 5s Lock-In, @usevolume, Branding & Hukum V3
├── 02_GOOGLE_FLOW_SPOV2_STYLE_BIBLE.md             # Style S-POV2 Stickman, Hukum 2K & Pixel-QC Flow
├── 03_AUDIO_TONEJS_EARSHOT_AND_VOICE_GUIDE.md      # VO 1.00x, Word-Sync, Tone.js, earshot & -14 LUFS
├── 04_REAL_PRODUCT_CUTOUT_AND_MIDROLL_GUIDE.md     # Foto Produk Asli, Zero-Halo Cutout & Struktur Mid-Roll
├── 05_QA_HARDGATE_CHECKLIST.md                     # SOP Audit Akhir Zero-Defect
├── .env.example                                    # Template API Key (salin ke .env.local)
├── requirements.txt                                # Dependensi Python & CLI
├── vendor/                                         # Aset offline siap pakai (zero missing dependency!)
│   ├── fonts/ (Anton.ttf, ArchivoBlack.ttf)
│   └── js/    (gsap.min.js, Tone.js)
├── pipeline-templates/                             # 7 Skrip Produksi Siap Pakai (100% Portable)
│   ├── 01_fetch_and_cutout_product_template.py
│   ├── 02_generate_vo_and_word_sync_template.py
│   ├── 03_render_tone_bgm_and_earshot_sfx.py
│   ├── 04_mix_master_audio_template.py
│   ├── 05_render_short_v3_gsap_template.py
│   ├── 06_make_thumbnail_and_board_template.py
│   └── 07_qa_hardgate_audit.py
└── golden-reference/                               # Master V3 Teruji (WAJIB dibuka Cuki!)
    ├── 01_THUMBNAIL_16x9_HIGH_CTR.png
    ├── 02_STYLE_AND_ARCHITECTURE_BOARD.png
    ├── 03_SAMPLE_SHORT_9x16_V3_AFFILIATE_MIDROLL_MASTER.mp4
    ├── 04_QA_CONTACT_SHEET_V3_9x16.jpg
    ├── word_sync_v3_example.json
    ├── plates/ (4 vertical 2K + 1 thumb 2K + google_flow_prompts.json)
    └── product_cutouts/ (3 cutout produk nyata + product_cutouts_check.jpg)
```

---

## Setup Singkat Environment (Sekali Jalan)

```bash
pip install -r requirements.txt
python -m playwright install chromium
cp .env.example .env.local
# Isi GEMINI_API_KEY di .env.local (jangan pernah commit .env.local!)
```

Pastikan CLI berikut tersedia di `PATH`:
- `ffmpeg` & `ffprobe`
- `earshot` (untuk generate Film Kit + foley diegetik)
- Akun **Google Flow** (`https://flow.google.com`) sudah login di browser Agent Cuki.
