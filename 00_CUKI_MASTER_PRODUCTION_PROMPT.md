# 00 - MASTER PROMPT SIAP COPAS UNTUK AGENT CUKI (CONFIG-DRIVEN V3 ENGINE - ANTI SHORTCUT!)

Salin seluruh teks di dalam kotak di bawah ini, isi bagian **`[DATA PRODUK BARU]`**, lalu kirim langsung ke **Agent Cuki** (setelah akun Google Flow diloginkan di browser Cuki).

---

```text
Cuki, pull pembaruan terbaru dari repositori GitHub ini dulu sebelum mulai apa pun:
https://github.com/Sorosjenaka/Video-Affiliate

### LANGKAH #0 (WAJIB & TIDAK BISA DITAWAR!)
1. BACA `AGENTS.md` dan seluruh panduan `01`..`06` (termasuk `06_MARIO_JOOS_RETENTION_CHECKLIST.md` untuk Kill-Test Implied Repetition, Non-Progressive Scene, Wide Appeal, dan Evolusi Stem Tone.js!) di repo ini.
2. TONTON LANGSUNG video master referensi:
   - `golden-reference/03_SAMPLE_SHORT_9x16_V3_AFFILIATE_MIDROLL_MASTER.mp4`
   - `golden-reference/04_QA_CONTACT_SHEET_V3_9x16.jpg`
   - `golden-reference/product_cutouts/product_cutouts_check.jpg`
3. **LARANGAN KERAS ANTI-SHORTCUT**:
   - HARAM bikin skrip ffmpeg slideshow / `zoompan` / `drawbox` / `drawtext` sendiri!
   - HARAM pakai `edge-tts` / suara robot `24000 Hz` / audio mono tanpa musik!
   - HARAM pakai foto manusia realistis generik atau mendaur ulang 3 gambar berulang!
   - HARAM pakai foto produk kotak penuh tanpa cutout transparan!
   - **KAMU WAJIB memakai mesin resmi `episode_config.json` + `python pipeline-templates/run_v3_pipeline.py --episode-dir <dir>`!**

---

### DATA PRODUK BARU YANG HARUS KAMU PRODUKSI SEKARANG:
- **Folder Episode**: `episodes/EP[NOMOR]_[slug_produk]`
- **Nama Produk Affiliate**: `[TULIS NAMA PRODUK, misal: Lipstik Matte Transferproof / Kipas Mini Turbo / Stand Laptop Aluminium]`
- **Kisaran Harga**: `[misal: Rp 40 ribuan]`
- **Pilihan Suara Gemini TTS**: `[Fenrir untuk cowok Jakarta santai / Kore atau Aoede untuk cewek Jakarta santai - WAJIB Gemini TTS 1.00x, HARAM Edge-TTS!]`
- **Masalah Nyata Penonton**: `[misal: Pakai lipstik malah bikin muka keliatan pucat & bibir pecah-pecah]`
- **Poin Anti-Zonk (Versi Zonk vs Versi Bagus)**: `[misal: Warna asal ikut viral nggak cocok undertone + tekstur kering vs cek undertone nadi + formula velvet tipis di-layer]`

---

### EKSEKUSI WAJIB 4 TAHAP (GUNAKAN MESIN RESMI REPO!)

#### TAHAP 1 - SIAPKAN `episode_config.json` (10-BEAT V3, DURASI `70-92 DETIK`, MAX `1:40`)
1. Salin `episode_config.example.json` ke `episodes/EP[NOMOR]_[slug]/episode_config.json`.
2. Edit seluruh teks di dalam JSON itu untuk produk baru:
   - 10 beat naskah persis (`B01_HOOK` -> `B02_SWAGGER` -> `B03A_BUILD` -> `B03B_SNAP` dengan `pre_gap: 0.70` -> `B04_SHOCK` -> `B05_REALIZE` -> `B06A_DEMO` -> `B06B_MIDCTA` -> `B07_ANTIZONK` -> `B08_CLOSING`).
   - Total `165-210` kata (~`72-92 detik`, **WAJIB `60s <= dur <= 99s`**).
   - **HARAM ucapkan kata `"POV"`** di beat mana pun.
   - `B06B_MIDCTA` wajib taruh *"keranjang kuning"* di TENGAH lalu langsung rem dengan *"Tapi bentar, jangan langsung checkout dulu!"* (`Law of Friction` + `Loss Aversion`, nol urgensi gimmick palsu!).
   - `B07_ANTIZONK` wajib pakai `Law of Contrast` + `Loss Aversion` konkret (sebut jelas rugi apa yang dialami pembeli jika asal pilih versi murah).
   - `B08_CLOSING` wajib full-circle nyambung balik ke `B01_HOOK` dengan sentuhan `Law of Identity` & `Perceived Value` (gambarkan jadi sosok/kondisi seperti apa mereka besok, **0% ngemis klik di akhir!**).
   - Edit seluruh label HUD, grafik lab, pointer produk, kartu Anti-Zonk, dan kata highlight `karaoke` agar 100% cocok dengan produknya.

#### TAHAP 2 - GENERATE 4 PLATE `S-POV2` STICKMAN `2K` DI GOOGLE FLOW (WAJIB 4 POSE BEDA!)
Buka Google Flow (`https://flow.google.com/`, `Nano Banana 2.1`, `Potret 9:16`, `x1`), ikuti `02_GOOGLE_FLOW_SPOV2_STYLE_BIBLE.md`:
- Gaya WAJIB **`S-POV2` Stickman**: kepala bulat putih kapur `#F8F6F0` (0% warna kulit, 0 hidung, 0 telinga), rompi Biru Kobalt `#2563EB` tanpa lengan kain, tepat 2 lengan stick hitam + sarung tangan putih, 0% teks di gambar.
- Buat **4 plate unik berbeda pose** (`P1`, `P2`, `P3`, `P4`) -> wajib Pixel-QC preview dulu -> klik unduh **HANYA `2K Resolusi ditingkatkan`** (`1536x2752`, HARAM `1K`!) -> simpan ke `episodes/EP[NOMOR]_[slug]/plates/` sesuai nama di `episode_config.json`.

#### TAHAP 3 - CARI FOTO PRODUK ASLI VIA GOOGLE SEARCH + CUTOUT TRANSPARAN (0% WHITE HALO!)
1. Cari **2-3 foto produk asli resolusi tajam** via Google Search (1 foto produk hero nyata, 1 foto produk pembanding versi murah/zonk nyata, opsional 1 foto detail/swatch nyata).
2. Simpan ke `episodes/EP[NOMOR]_[slug]/products/raw/`, jalankan:
   `python pipeline-templates/01_fetch_and_cutout_product_template.py --episode-dir episodes/EP[NOMOR]_[slug]`
   (Jika background foto bukan putih polos, potong dulu pakai `rembg` model `birefnet-general-lite`!).
3. Cek `products/product_cutouts_check.jpg` secara visual: pastikan PNG transparan 0% white halo & cocok dengan nama file di `episode_config.json`.

#### TAHAP 4 - JALANKAN 1 PERINTAH MESIN V3 RESMI + AUDIT ANTI-CHEAT!
Jalankan perintah resmi ini (OTOMATIS menjalankan Gemini VO `1.00x` + Word-Sync + Tone.js 48kHz Stereo + earshot Film Kit + Mix -14 LUFS + Playwright Chromium GSAP 3.15 + Anton Karaoke + Anti-Cheat Hardgate QA!):
```bash
python pipeline-templates/run_v3_pipeline.py --episode-dir episodes/EP[NOMOR]_[slug] --skip-cutout
```

### SYARAT WAJIB SEBELUM MELAPOR SELESAI KE BOSS:
1. `07_qa_hardgate_audit.py --episode-dir ...` WAJIB keluar **`HARDGATE QA PASSED 100%`** (`exit code 0`, `48000Hz 2ch`, `-14.0 +/- 0.5 LUFS`, `TP <= -1.2 dBTP`, `60s <= dur <= 100s`, `BLACK=0`, `FREEZE=0`, 4 plate `2K` unik, cutout RGBA asli, Tone.js + earshot + GSAP HTML terverifikasi).
2. Buka & cek `deliverables/04_QA_CONTACT_SHEET_V3_9x16.jpg` dan tonton langsung `deliverables/<slug>_V3_MASTER.mp4` dari awal sampai akhir.
3. Kirim ke Boss: video final `.mp4`, `04_QA_CONTACT_SHEET_V3_9x16.jpg`, output log `HARDGATE QA PASSED 100%`, plus caption singkat + 5 broad hashtag TikTok!
```
