# 00 - MASTER PROMPT SIAP COPAS UNTUK AGENT CUKI (PRODUKSI VIDEO AFFILIATE V3 END-TO-END)

Salin seluruh teks di dalam kotak di bawah ini, isi bagian **`[DATA PRODUK BARU]`**, lalu kirim langsung ke **Agent Cuki** (setelah akun Google Flow diloginkan di browser Cuki).

---

```text
Cuki, pull/baca seluruh repositori GitHub ini dulu sebelum mulai apa pun:
https://github.com/Sorosjenaka/Video-Affiliate

### LANGKAH #0 (WAJIB SEBELUM MENULIS 1 BARIS KODE ATAU GENERATE 1 GAMBAR!)
1. Baca seluruh panduan di repo:
   - `README.md`
   - `01_CHANNEL_PLAYBOOK_AND_V3_LAWS.md`
   - `02_GOOGLE_FLOW_SPOV2_STYLE_BIBLE.md`
   - `03_AUDIO_TONEJS_EARSHOT_AND_VOICE_GUIDE.md`
   - `04_REAL_PRODUCT_CUTOUT_AND_MIDROLL_GUIDE.md`
   - `05_QA_HARDGATE_CHECKLIST.md`
2. BUKA, LIHAT, DAN TONTON LANGSUNG golden reference V3 agar visual, tempo, suara, musik, dan kualitas motion graphics kamu 100% setara atau lebih baik:
   - `golden-reference/03_SAMPLE_SHORT_9x16_V3_AFFILIATE_MIDROLL_MASTER.mp4`
   - `golden-reference/04_QA_CONTACT_SHEET_V3_9x16.jpg`
   - `golden-reference/02_STYLE_AND_ARCHITECTURE_BOARD.png`
   - `golden-reference/product_cutouts/product_cutouts_check.jpg`
   - `golden-reference/plates/google_flow_prompts.json`

---

### DATA PRODUK BARU YANG HARUS KAMU PRODUKSI SEKARANG:
- **Kode Episode**: `episodes/EP[NOMOR]_[slug_produk]`
- **Nama Produk Affiliate**: `[TULIS NAMA PRODUK, misal: Kipas Mini Turbo Portable / Lampu Tidur Sensor Gerak / Stand Laptop Aluminium Lipat]`
- **Kisaran Harga**: `[misal: Rp 40 ribuan / Rp 75 ribuan]`
- **Masalah Nyata Penonton (Pain Point)**: `[misal: Leher pegal & laptop gampang panas pas kerja / Kamar gelap bikin kesandung pas ke kamar mandi jam 2 pagi]`
- **Poin Anti-Zonk (Cacat versi murah vs versi bagus)**: `[misal: Versi murah plastik goyang & gampang patah vs versi aluminium engsel kaku]`
- **Referensi Link / Kata Kunci Foto Produk**: `[Opsional: tempel link produk atau biarkan Cuki cari foto produk asli resolusi tinggi via Google Search]`

---

### TAHAP 1 - NASKAH 10-BEAT V3 (STRUKTUR MID-ROLL CTA + OPEN LOOP + ANTI-ZONK + FULL-CIRCLE)
Susun naskah bahasa Indonesia gaya ngobrol teman Jakarta (`"lu"`, 0% gaya iklan TV, 0% klise AI, 0% em-dash):
1. **BATAS DURASI KERAS**: Total video final **WAJIB `70 - 95 detik` (HARAM melewati `1 menit 40 detik` / `100s`!)**. Target panjang naskah: `165 - 210` kata saja.
2. **HARAM MENGUCAPKAN KATA `"POV"`** di dalam naskah/voiceover.
3. **WAJIB 10 BEAT PRESISI**:
   - `B01_HOOK` (0-6s): Pukul langsung rasa sakit/kebiasaan penonton (`"Lu..."`).
   - `B02_SWAGGER` (6-12s): Sindir kebiasaan salah/pede penonton dengan nada santai menggoda.
   - `B03A_BUILD` (12-18s): Bongkar kenapa cara lama mereka gagal (tegangan naik + lab SVG).
   - `B03B_SNAP` (setelah `0.70s` TRUE DEAD SILENCE DROP!): 2-3 kata pendek tajam (*"Salah total."* / *"Bikin makin parah."*).
   - `B04_SHOCK` (19-26s): Fakta penyebab sebenarnya dengan emosi kaget/serius.
   - `B05_REALIZE` (26-32s): 2 kalimat dingin penuh kesadaran (*"Bukan X. Tapi Y."*).
   - `B06A_DEMO` (32-48s): Munculkan **FOTO PRODUK ASLI** di panggung studio + jelaskan 2 fitur fisik nyata pakai panah/pointer animasi.
   - `B06B_MIDCTA` (48-58s): **MID-ROLL SOFT CTA** di tengah video (*"Harganya cuma Rp [X] ribuan, link yang beneran bagus udah gw taruh di keranjang kuning..."*) -> **LANGSUNG REM PAKAI OPEN-LOOP BRAKE** (*"Tapi bentar, jangan langsung checkout dulu!"*).
   - `B07_ANTIZONK` (58-72s): Tunjukkan **FOTO ASLI BARANG MURAH ZONK vs BARANG BAGUS** + 1-2 kriteria wajib cek biar penonton nggak ketipu saat beli.
   - `B08_CLOSING` (72-88s): Balik ke hasil nyata di kehidupan penonton + **FULL-CIRCLE ENDING** yang nyambung balik ke kalimat detik `0:01`. **HARAM mengakhiri video dengan "Cek keranjang kuning"!**

---

### TAHAP 2 - FOTO PRODUK ASLI + ZERO-HALO CUTOUT (HARAM IKON SVG!)
1. Gunakan Google Search untuk mencari **3 foto produk asli resolusi tajam** (foto hero produk utama, foto pembanding versi murah/zonk, dan foto detail fitur/bahan).
2. Proses lewat `pipeline-templates/01_fetch_and_cutout_product_template.py` (atau `rembg` model `birefnet-general-lite` jika background foto bukan putih polos) -> hasilkan `products/product_cutouts_check.jpg`.
3. **CHECKPOINT 1 (WAJIB INSPEKSI MATA)**: Buka `product_cutouts_check.jpg`. Pastikan **0% white halo**, tidak ada bagian produk terpotong, dan tidak ada watermark toko mengganggu.

---

### TAHAP 3 - GENERATE 4 PLATE VERTICAL `9:16` + 1 THUMBNAIL `16:9` DI GOOGLE FLOW (`2K` WAJIB!)
Gunakan akun Google Flow yang sudah login (`https://flow.google.com/`, model `Nano Banana 2.1`, `x1`), ikuti ketat **`02_GOOGLE_FLOW_SPOV2_STYLE_BIBLE.md`**:
1. Kunci anatomi **`S-POV2` Stickman**: kepala bulat putih kapur `#F8F6F0`, **0% warna kulit peach, 0 hidung, 0 telinga**, rompi hoodie Biru Kobalt `#2563EB` **TANPA lengan kain**, **tepat 2 lengan garis stick hitam + sarung tangan kartun putih**, **0% teks/angka/logo** di dalam raw image.
2. Buat 4 plate vertikal `9:16` (4 pose berbeda, 0% daur ulang):
   - `P1_HOOK_FP_POV.jpg` (First-Person `FP-GLOVES` mengalami masalah nyata)
   - `P2_SWAGGER.jpg` (Pose sok pede/santai dengan kebiasaan salah)
   - `P3_SHOCK_TRAP.jpg` (Pose kaget/tertekan terkena akar masalah)
   - `P4_VICTORY_CLOSING.jpg` (Pose lega/berhasil di akhir cerita, dengan produk relevan terlihat natural di latar/meja)
   - Opsional `T1_THUMB_RAW_16x9.jpg` (jika perlu thumbnail 16:9 untuk YT/FB Pro: 46% kiri ruang gelap kosong, 54% kanan stickman waist-up utuh).
3. **WAJIB PIXEL-QC PREVIEW SEBELUM DOWNLOAD**: Cek apakah ada warna kulit, 3 lengan, sarung tangan melayang, atau teks bocor. Jika cacat, perbaiki prompt dan generate ulang SEBELUM unduh.
4. **HUKUM DOWNLOAD `2K` MUTLAK**: Klik **HANYA `2K Resolusi ditingkatkan`** (`1536x2752` untuk 9:16, `2752x1536` untuk 16:9). **HARAM unduh `1K`!** Beri jeda `6-8 detik` antar klik `2K` agar aman dari rate-limit. Jangan gunakan `page.waitForEvent('download')` pada blob Flow (biarkan browser menyelesaikan toast *"gambar Anda telah didownload"*).

---

### TAHAP 4 - AUDIO STUDIO: VO `1.00x` + GEMINI WORD-SYNC + `Tone.js` 48kHz + `earshot`
1. Jalankan adaptasi `pipeline-templates/02_generate_vo_and_word_sync_template.py`:
   - Suara `Fenrir` (`1.00x` natural pace, **HARAM `atempo`**), 6 mode emosi jelas per beat, nol kata `"POV"`.
   - Ekstrak timestamp kata presisi dari audio asli lewat Gemini Flash (`audio/word_sync_v3.json`).
   - Pastikan total durasi `<= 99.0 detik`.
2. Jalankan `pipeline-templates/03_render_tone_bgm_and_earshot_sfx.py`:
   - Render 3 stem `Tone.js` 48kHz stereo (`groove_lofi`, `neuro_tension`, `sunrise_warm`) memakai `vendor/js/Tone.js` dan **`Tone.FeedbackDelay` (HARAM `Tone.Freeverb`!)**.
   - Generate `earshot --set film` + foley diegetik sesuai benda di video (sesuaikan `sfx_spec.json` dengan produknya!).
3. Jalankan adaptasi `pipeline-templates/04_mix_master_audio_template.py`:
   - Pasang sidechain VO ducking, **Dead Silence Drop `0.70s` hening total (`-inf`)** tepat sebelum `B03B_SNAP`, arsitektur `Build -> Drop -> Hit`, dan cue `cut_hit_sub + shutter_snap` di momen *"Tapi bentar, jangan langsung checkout dulu!"*.
   - Mastering broadcast `-14.0 LUFS`, `True Peak <= -1.5 dBTP`.

---

### TAHAP 5 - RENDER PLAYWRIGHT CHROMIUM + GSAP 3.15 + SVG + 3D GLASSMORPHISM (`1080x1920 @ 30fps`)
1. Clone & sesuaikan `pipeline-templates/05_render_short_v3_gsap_template.py` untuk produk baru ini (pakai `vendor/js/gsap.min.js`, `vendor/fonts/Anton.ttf`, `vendor/fonts/ArchivoBlack.ttf`, **HARAM bikin slideshow datar / kotak PIL**):
   - Scene 1-5: Plate Flow + Glassmorphism HUD + 3D Floating Cards + Lab SVG Diagram animasi + `0.70s` EKG Flatline Dead Drop + Swiss Polarity Slam + 3D Myth-vs-Fact Cards.
   - Scene 6 (`Mid-Roll`): Panggung Studio Produk dengan **FOTO PRODUK ASLI** melayang halus + 2 pointer fitur animasi + Banner Soft CTA *"Cek Keranjang Kuning"* + Rem Darurat Merah *"Bentar! Jangan Asal Checkout Dulu"*.
   - Scene 7 (`Anti-Zonk`): Kartu perbandingan 2 foto produk asli (`X ZONK` merah vs `V PILIH INI` hijau emerald).
   - Scene 8 (`Full-Circle`): Plate victory pagi/hasil + kartu callback ke detik `0:01` (**ZERO tombol/teks ngemis klik di akhir!**).
   - Subtitle karaoke ALL-CAPS di zona aman TikTok (`bottom: 245px`) sinkron per kata ke `word_sync_v3.json`.
2. **CHECKPOINT 2 (SPOT-CHECK)**: Jalankan `--spotcheck` dulu dan cek `motion/v3_new_scenes_spotcheck_3x2.jpg` secara visual. Perbaiki jika ada teks tumpang tindih atau gambar terpotong.
3. Jalankan render penuh 2-worker CPU-safe -> hasilkan `.mp4` (`CRF 20`, `AAC 192k 48kHz`) + `04_QA_CONTACT_SHEET_V3_9x16.jpg`.

---

### TAHAP 6 - HARDGATE QA ZERO-DEFECT (WAJIB SEBELUM MELAPOR SELESAI!)
1. Jalankan `python pipeline-templates/07_qa_hardgate_audit.py <video_final.mp4>` -> WAJIB `PASS 100%` (`dur <= 100s`, `-14.0 +/- 0.5 LUFS`, `TP <= -1.2 dBTP`, `BLACK=0`, `FREEZE=0`).
2. Inspeksi visual penuh `04_QA_CONTACT_SHEET_V3_9x16.jpg`.
3. **TONTON & DENGARKAN LANGSUNG** file `.mp4` final dari awal sampai akhir. Jika ada 1 saja cacat (subtitle telat, suara terlalu cepat, kata terpotong, foto buram/halo, musik bocor saat dead silence), perbaiki langsung dan render ulang sebelum melapor selesai!
4. Serahkan ke Boss: file `.mp4` final, `04_QA_CONTACT_SHEET_V3_9x16.jpg`, Thumbnail (jika dibuat), plus **Caption TikTok singkat + 5 Broad-Reach Hashtag** siap upload.
```
