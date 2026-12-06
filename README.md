# Video-Affiliate: S-POV2 Studio Pipeline (Config-Driven V3 Standard)

Repositori produksi resmi **Video Pendek Affiliate Indonesia (`9:16`, `70-95 detik`, MAX `1 menit 40 detik`)** berstandar studio untuk TikTok Affiliate, Reels, FB Pro, dan YouTube Shorts.

Sistem ini bersifat **100% Config-Driven (`episode_config.json` -> `run_v3_pipeline.py`)** sehingga Agent Cuki tidak perlu menulis ulang kode HTML/GSAP atau terjebak membuat slideshow `ffmpeg` murahan.

> **WAJIB UNTUK AGENT CUKI (LANGKAH #0):**
> 1. Baca [`AGENTS.md`](AGENTS.md) (Hukum Besi Anti-Shortcut).
> 2. Tonton langsung referensi master V3 di `golden-reference/`:
>    - Video Master V3 (`87.90s`, `48kHz stereo`, `-14.0 LUFS`, `TP -2.0 dBTP`, `BLACK=0 FREEZE=0`): `golden-reference/03_SAMPLE_SHORT_9x16_V3_AFFILIATE_MIDROLL_MASTER.mp4`
>    - Contact Sheet 4x4: `golden-reference/04_QA_CONTACT_SHEET_V3_9x16.jpg`
>    - Papan Style & Arsitektur: `golden-reference/02_STYLE_AND_ARCHITECTURE_BOARD.png`
>    - Contoh Cutout Produk Asli: `golden-reference/product_cutouts/product_cutouts_check.jpg`

---

## Cara Pakai Cepat Untuk Agent Cuki (1 Perintah Resmi!)

1. Salin `episode_config.example.json` ke `episodes/EP01_produk/episode_config.json` dan ubah naskah 10-beat + teks HUD/Anti-Zonk untuk produk baru.
2. Generate **4 plate unik `S-POV2` Stickman `2K`** (`1536x2752`, HARAM `1K`, HARAM foto manusia realistis) di Google Flow -> simpan ke `episodes/EP01_produk/plates/`.
3. Cari **2-3 foto produk asli** via Google Search -> taruh di `episodes/EP01_produk/products/raw/` -> jalankan `01_fetch_and_cutout_product_template.py` dan cek `product_cutouts_check.jpg` (0% white halo).
4. Jalankan **1 perintah mesin V3 resmi**:
   ```bash
   python pipeline-templates/run_v3_pipeline.py --episode-dir episodes/EP01_produk --skip-cutout
   ```
   Perintah ini otomatis mengeksekusi Gemini TTS `1.00x` + Gemini Word-Level Sync + `Tone.js` 48kHz stereo + `earshot` Film Kit + Broadcast Mix `-14 LUFS` + Playwright Chromium GSAP 3.15 + Karaoke `Anton.ttf` + **Anti-Cheat Hardgate QA (`07_qa_hardgate_audit.py`)**.

Salin prompt siap pakai untuk dikirim langsung ke Cuki di [`00_CUKI_MASTER_PRODUCTION_PROMPT.md`](00_CUKI_MASTER_PRODUCTION_PROMPT.md).

---

## 10 Hukum Besi V3 + Proteksi Anti-Shortcut (`07_qa_hardgate_audit.py`)

| # | Aturan Keras | Diblokir Otomatis Jika Dilanggar |
| :-: | :--- | :--- |
| **1** | **Durasi `60 - 99 detik` (MAX `1:40`)** | Ditolak bila `< 60s` (shortcut) atau `> 100s`! |
| **2** | **Mid-Roll Soft-CTA + Open Loop + Anti-Zonk + Full-Circle** | Wajib struktur tepat 10 beat di `episode_config.json`. |
| **3** | **WAJIB Foto Produk Asli Cutout PNG Transparan** | Ditolak bila bukan `RGBA` PNG transparan (`< 8%` alpha)! |
| **4** | **WAJIB 4 Plate Unik `S-POV2` Stickman `2K`** | Ditolak bila `< 4` hash unik (daur ulang gambar) atau lebar `< 1500px` (`1K`)! |
| **5** | **WAJIB Gemini TTS `1.00x` `48000Hz` Stereo (HARAM Edge-TTS!)** | Ditolak bila audio `24000Hz` (Edge-TTS) atau mono `1ch`! |
| **6** | **HARAM ucapkan `"POV"` + Wajib Word-Synced Karaoke** | Ditolak bila ada kata `"POV"` atau `< 90` kata tersinkron! |
| **7** | **WAJIB Playwright Chromium + `GSAP 3.15` + `Anton.ttf`** | Ditolak bila tidak ada `motion/short_v3_affiliate.html` dengan `gsap.min.js` & `Anton.ttf`! |
| **8** | **WAJIB `Tone.js` 48kHz Stereo + `earshot` Film Kit + Drop `0.70s`** | Ditolak bila 3 stem `Tone.js`, `earshot` kit, atau drop `>= 0.60s` tidak ada! |
| **9** | **Mastering Broadcast `-14.0 +/- 0.5 LUFS`, `TP <= -1.2 dBTP`** | Ditolak bila `-20 LUFS` atau clipping! |
| **10** | **Zero Black/Freeze + Wajib Inspeksi Mata & Tonton MP4** | `blackdetect=0`, `freezedetect=0`, plus wajib cek `04_QA_CONTACT_SHEET_V3_9x16.jpg`! |

---

## Peta Struktur Repositori

```text
Video-Affiliate/
├── AGENTS.md                                       # Hukum Besi Anti-Shortcut (auto-read oleh Agent!)
├── CLAUDE.md                                       # Pointer aturan wajib untuk coding agent
├── README.md                                       # Ringkasan & Quick-Start 1-Perintah
├── episode_config.example.json                     # Template JSON 1-file untuk bikin episode baru!
├── 00_CUKI_MASTER_PRODUCTION_PROMPT.md             # PROMPT SIAP COPAS untuk Cuki
├── 01_CHANNEL_PLAYBOOK_AND_V3_LAWS.md              # Psikologi 5s Lock-In, @usevolume & Hukum V3
├── 02_GOOGLE_FLOW_SPOV2_STYLE_BIBLE.md             # Style S-POV2 Stickman, Hukum 2K & Pixel-QC Flow
├── 03_AUDIO_TONEJS_EARSHOT_AND_VOICE_GUIDE.md      # VO 1.00x, Word-Sync, Tone.js, earshot & -14 LUFS
├── 04_REAL_PRODUCT_CUTOUT_AND_MIDROLL_GUIDE.md     # Foto Produk Asli, Zero-Halo Cutout & Struktur Mid-Roll
├── 05_QA_HARDGATE_CHECKLIST.md                     # SOP Audit Akhir Zero-Defect
├── 06_MARIO_JOOS_RETENTION_CHECKLIST.md            # Mario Joos 6-Gate Retention (5-10s Value, Anti-Repetition, Wide Appeal, Evolving Stems)
├── .env.example                                    # Template API Key (salin ke .env.local)
├── requirements.txt                                # Dependensi Python & CLI
├── vendor/                                         # Aset offline siap pakai (Anton, ArchivoBlack, gsap, Tone.js)
├── pipeline-templates/                             # Mesin Config-Driven Siap Pakai (100% Portable)
│   ├── run_v3_pipeline.py                          # ORCHESTRATOR 1-PERINTAH END-TO-END!
│   ├── 01_fetch_and_cutout_product_template.py
│   ├── 02_generate_vo_and_word_sync_template.py
│   ├── 03_render_tone_bgm_and_earshot_sfx.py
│   ├── 04_mix_master_audio_template.py
│   ├── 05_render_short_v3_gsap_template.py
│   ├── 06_make_thumbnail_and_board_template.py
│   └── 07_qa_hardgate_audit.py                     # Strict Anti-Cheat Hardgate Auditor
└── golden-reference/                               # Master V3 Teruji (WAJIB ditonton Cuki!)
```

---

## Setup Environment (Sekali Jalan)

```bash
pip install -r requirements.txt
python -m playwright install chromium
cp .env.example .env.local
# Isi GEMINI_API_KEY di .env.local (jangan pernah commit .env.local!)
```

Pastikan CLI berikut tersedia di `PATH`: `ffmpeg`, `ffprobe`, `earshot`, dan akun **Google Flow** (`https://flow.google.com`) sudah login di browser Agent Cuki.
