# 03 - Panduan Audio Studio: VO `1.00x`, Word-Sync, `Tone.js` 48kHz & `earshot`

Kualitas suara dan desain audio adalah pembeda terbesar antara konten AI murahan vs video berstandar studio yang enak ditonton sampai habis.

---

## 1. Hukum Voiceover `1.00x` Natural Jakarta

1. **HARAM Mempercepat Suara (`atempo`)**:
   - Jangan pernah memakai `atempo=1.10` atau lebih tinggi untuk mengejar durasi. Tempo yang dipaksa cepat membuat penonton lelah dan subtitle karaoke keteteran.
   - Kalau video kepanjangan di atas `1:40`, **pendekkan jumlah kata di naskah**, bukan mempercepat kecepatan bicaranya!
2. **HARAM Ucapkan Kata `"POV"`**:
   - Kata `"POV"` yang dibacakan keras di awal kalimat Bahasa Indonesia terdengar aneh dan kaku. Langsung masuk dengan sapaan `"Lu..."`.
3. **6 Mode Akting Suara per Beat** (suara `Fenrir` via Gemini TTS `gemini-3.1-flash-tts-preview` / `02_generate_vo_and_word_sync_template.py`):
   - **Hook (`B01`)**: Hangat, penasaran, santai mencondongkan badan.
   - **Swagger (`B02`)**: Sok pede, sedikit menyindir dengan senyum tipis.
   - **Build (`B03A`)**: Lebih rendah, dekat ke mic, melambat pelan membangun tegang.
   - **Snap (`B03B`)**: Tajam, kering, langsung meledak keluar dari hening `0.70s`.
   - **Shock (`B04`)**: Kaget dan mendesak, energi melonjak di kata kunci.
   - **Demo + Mid-Roll CTA + Brake (`B06A-B06B`)**: Santai & jujur seperti teman (bukan teriak sales), lalu rem mendadak penuh perhatian pada *"Tapi bentar, jangan langsung checkout dulu!"*.
   - **Anti-Zonk (`B07`)**: Jujur, tegas, melindungi dompet penonton.
   - **Closing (`B08`)**: Tenang, puas, menyambung balik ke kalimat pertama.

---

## 2. Exact Word-Level Subtitle Sync (`word_sync_v3.json`)

- **HARAM menebak timestamp kata secara linier** (membagi durasi clip rata per kata). Cara itu pasti meleset saat narator mengambil jeda napas.
- Skrip `02_generate_vo_and_word_sync_template.py` mengirim setiap WAV hasil rekaman ke Gemini Flash multimodal (`gemini-3.1-flash-lite-preview` / `gemini-flash-latest`, `temperature: 0.0`) untuk mengekstrak `start (s)` dan `end (e)` asli tiap kata.
- Aturan ejaan tampilan subtitle:
  - Angka & simbol tulis bersih untuk dibaca cepat (`3D`, `HP`, `100%`, `30` + `ribuan` sebagai 2 kata terpisah, jangan pernah `30000-an`!).
  - Potong grup karaoke maksimal `3-4` kata (`<= 21` karakter per baris) di zona aman TikTok (`bottom: 245px`).

---

## 3. Musik `Tone.js` 48kHz Stereo (HARAM `Tone.Freeverb`!)

Skrip `03_render_tone_bgm_and_earshot_sfx.py` merender 3 stem musik 48kHz stereo offline menggunakan `vendor/js/Tone.js` di Playwright headless Chromium:
1. **`groove_lofi.wav` (`94 BPM`, D minor)**: Rhodes FM hangat + bass bulat + rim/kick halus. Dipakai untuk **Hook, Swagger, dan Panggung Demo Produk**.
2. **`neuro_tension.wav` (`104 BPM`, C minor)**: Sub-drone + arp pulse + detak kick + glass ping. Dipakai untuk **Bedah Fakta, Shock Reveal, dan Edukasi Anti-Zonk**.
3. **`sunrise_warm.wav` (`90 BPM`, A major)**: Rhodes major9 cerah + bell melody lembut. Dipakai untuk **Penutup Full-Circle**.

> **PERINGATAN TEKNIS KRITIS**: **DILARANG keras memakai `Tone.Freeverb`** karena memicu error `AudioWorklet` saat dirender offline lewat `file://`. Gunakan rantai **`Tone.FeedbackDelay`** seperti di template `03_render_tone_bgm_and_earshot_sfx.py`.

---

## 4. `earshot` Film Kit + Foley Diegetik + Arsitektur `Build -> Drop -> Hit`

1. **Wajib Foley Diegetik Nyata**: Setiap benda atau aksi fisik di gambar/cerita wajib dipasangkan dengan suara `earshot` yang masuk akal (jam dinding berdetak, es batu di gelas kopi, notifikasi HP, klik/ketikan, pop UI, stempel, denting pagi). Jangan cuma menumpuk `whoosh` generik!
2. **Arsitektur Wajib `Build -> Drop -> Hit`**:
   - **Build (`1.5 - 3.6s` sebelum twist)**: tumpuk `heart_beat` + `riser_tension` + `sub_swell` + `riser`.
   - **Drop (`0.65 - 0.70s` sebelum `B03B_SNAP`)**: potong `bgm_bus` dan `sfx_bus` ke **0.0 (`-inf` hening total)** tepat berbarengan dengan layar hitam EKG Flatline!
   - **Hit (tepat saat `B03B_SNAP` meledak)**: `boom_deep` + `cut_hit_sub` + `sting`.
3. **Rem Perhatian Mid-Roll (`B06B_MIDCTA`)**: Tepat di kata *"Tapi bentar, jangan langsung checkout dulu!"*, tembak `cut_hit_sub` + `shutter_snap` agar penonton yang mau swipe langsung berhenti.

---

## 5. Mastering Broadcast Target

`04_mix_master_audio_template.py` + muxing `05_render_short_v3_gsap_template.py` mengunci standar audio broadcast:
- Sidechain VO ducking otomatis (`-56%` BGM saat narator bicara, naik halus saat jeda).
- Filter mastering: `loudnorm=I=-14.0:TP=-1.5:LRA=7:linear=true,highpass=f=36,lowpass=f=16000,alimiter=limit=0.78:attack=0.5:release=35:level=false`
- Output AAC mux: `192 kbps`, `48000 Hz`, stereo.
- Target lolos Hardgate: **`-14.0 +/- 0.5 LUFS`** dan **`True Peak <= -1.2 dBTP`** (referensi V3: `-14.1 LUFS`, `TP -2.0 dBTP`).
