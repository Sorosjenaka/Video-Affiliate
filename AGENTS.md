# AGENTS.md - HUKUM BESI ANTI-SHORTCUT UNTUK AGENT CUKI (`Sorosjenaka/Video-Affiliate`)

**BACA INI SEBELUM MELAKUKAN APA PUN DI REPOSITORI INI!**

Pelanggaran terhadap salah satu aturan di bawah ini = **AUTO REJECT**. Dilarang keras mengambil jalan pintas yang menghasilkan slideshow murahan.

---

## 1. 7 LARANGAN KERAS (ZERO TOLERANCE!)

1. **DILARANG KERAS menulis skrip render dadakan sendiri** (HARAM pakai `ffmpeg zoompan`, `ffmpeg drawbox`, `ffmpeg drawtext`, MoviePy, atau slideshow gambar statis!).
   - **WAJIB** pakai mesin resmi di repositori ini:
     - Salin `episode_config.example.json` -> `episodes/<EP>/episode_config.json`
     - Isi teks/naskah produk baru di JSON tersebut
     - Jalankan **`python pipeline-templates/run_v3_pipeline.py --episode-dir episodes/<EP>`**
2. **DILARANG KERAS memakai Edge-TTS (`edge-tts` / `id-ID-GadisNeural`), gTTS, atau suara robot 24kHz datar!**
   - WAJIB pakai `02_generate_vo_and_word_sync_template.py` (Gemini TTS `1.00x` natural Jakarta + 6 mode akting suara + Gemini Audio Word-Level Sync -> `48000 Hz`).
3. **DILARANG KERAS memakai foto manusia realistis / AI stock photo generik sebagai pengganti `S-POV2` Stickman!**
   - Identitas visual channel ini adalah **65% `S-POV2` Stickman `2K` dari Google Flow** (kepala bulat putih kapur `#F8F6F0`, 0% warna kulit, rompi biru kobalt tanpa lengan, 2 lengan stick hitam + sarung tangan putih) + **35% Live Motion Graphics GSAP/SVG/3D Glassmorphism**.
   - WAJIB generate **4 pose berbeda (`2K`, lebar `>= 1500 px`)** di Google Flow (`P1..P4`). HARAM mendaur ulang 3 gambar berulang-ulang!
4. **DILARANG KERAS memakai foto produk mentah kotak penuh / ikon SVG generik!**
   - WAJIB cari **2-3 foto produk nyata** via Google Search (hero produk + pembanding versi murah/zonk + detail fitur) lalu potong background-nya jadi **PNG transparan 0% white halo** (`01_fetch_and_cutout_product_template.py` atau `rembg birefnet-general-lite`).
5. **DILARANG KERAS merender video tanpa musik `Tone.js` 48kHz Stereo & `earshot` Film Kit!**
   - HARAM merender suara kering tanpa BGM/SFX. WAJIB 3 mood x sub-stem dinamis `Tone.js` (evolusi stem Mario Joos: tambah/cabut rhythm, drive, dan lift antar beat, HARAM `Tone.Freeverb`), `earshot --set film` + foley nyata, dan **`0.70s` True Dead Silence Drop**.
6. **DILARANG KERAS memasang kotak subtitle abu-abu statis yang tidak sinkron suara!**
   - Subtitle WAJIB karaoke ALL-CAPS `Anton.ttf` sinkron per kata ke `audio/word_sync_v3.json` (otomatis dibuat oleh `05_render_short_v3_gsap_template.py`).
7. **DILARANG KERAS melapor selesai sebelum lolos `07_qa_hardgate_audit.py --episode-dir ...` (`EXIT CODE 0`) + inspeksi mata langsung!**
   - Skrip audit otomatis menolak video bila: `sr != 48000Hz`, audio mono, `LUFS` di luar `-14.0 +/- 0.5`, durasi `< 60s` atau `> 100s`, plate `< 4` unik atau `< 1500px`, cutout bukan PNG transparan, tidak ada stem `Tone.js` / `earshot` / `word_sync_v3.json`, atau tidak dirender dari `motion/short_v3_affiliate.html` (GSAP + Anton).

---

## 2. ALUR KERJA WAJIB 4 LANGKAH (JAUH LEBIH CEPAT DARIPADA NGARANG SENDIRI!)

1. **Tonton dulu** `golden-reference/03_SAMPLE_SHORT_9x16_V3_AFFILIATE_MIDROLL_MASTER.mp4` dan `golden-reference/04_QA_CONTACT_SHEET_V3_9x16.jpg` supaya tahu persis standar hasil yang diminta Boss.
2. **Siapkan folder `episodes/EPXX_<produk>/`**:
   - Salin `episode_config.example.json` -> `episodes/EPXX_<produk>/episode_config.json` dan isi 10 beat naskah (total `70-92 detik`, `<= 1:40`, 0 kata `"POV"`) + teks HUD/kartu/Anti-Zonk untuk produk baru.
   - Generate **4 plate `S-POV2` Stickman `2K`** (`1536x2752`, HARAM `1K`, wajib Pixel-QC dulu) di Google Flow -> simpan ke `episodes/EPXX_<produk>/plates/`.
   - Cari **2-3 foto produk asli** via Google Search -> taruh di `episodes/EPXX_<produk>/products/raw/` dan jalankan `01_fetch_and_cutout_product_template.py` (cek `product_cutouts_check.jpg` 0% halo!).
3. **Jalankan 1 perintah mesin V3 resmi**:
   ```bash
   python pipeline-templates/run_v3_pipeline.py --episode-dir episodes/EPXX_<produk>
   ```
4. **Verifikasi visual & audio akhir**: Buka `deliverables/04_QA_CONTACT_SHEET_V3_9x16.jpg` dan tonton langsung `deliverables/<slug>_V3_MASTER.mp4` sebelum kirim ke Boss.
