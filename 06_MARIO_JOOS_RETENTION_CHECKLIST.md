# 06 - Mario Joos 6-Gate Retention Checklist (Khusus Short Affiliate `70-95s`)

Adaptasi ketat kerangka retensi **Mario Joos** untuk video pendek affiliate `9:16` (`<= 1:40`). Jalankan 6 gerbang ini sebelum mengunci `episode_config.json`!

---

## 1. Tiga Level Video (Mechanical, Experiential, Narrative)
- **Mechanical**: Premis 0:00 sampai 1:28 nyambung secara logis. Penonton tidak pernah merasa iklan produk masuk secara dipaksakan.
- **Experiential (Setiap Blok `5-10 Detik`)**: Setiap 1 dari 10 beat (`B01`..`B08`) wajib memberi **nilai praktis baru** atau **emosi baru** yang berbeda dari beat sebelumnya.
- **Narrative (Sebab-Akibat)**: `B01` (gejala) memicu `B02` (cara salah) -> dibongkar di `B03-B05` (akar masalah) -> dijawab di `B06A` (produk asli) -> dilindungi di `B07` (Anti-Zonk) -> ditutup lunas di `B08` (Full-Circle).

## 2. Kill-Test *Implied Repetition* & *Non-Progressive Scenes*
- **Nol *Implied Repetition***: Jangan mengulang makna yang sama di dua beat berbeda (contoh salah: `B06A` bilang *"masker ini empuk"* lalu `B07` cuma bilang lagi *"pilih yang empuk"*). Setiap beat wajib membawa informasi BARU yang lebih dalam!
- **Nol *Non-Progressive Scenes***: Cek `BEFORE` vs `AFTER` tiap beat. Jika posisi paham penonton sebelum dan sesudah beat itu sama saja, pangkas kalimatnya!

## 3. Filter *Wide Appeal* (Bahasa Luas, Nol Jargon Mengasingkan)
- Potong istilah teknis/kimia/kosmetik/gadget yang cuma dimengerti kalangan sempit, atau langsung terjemahkan dalam 3 kata ke dampak nyatanya di tubuh/dompet penonton.
- Jangan lempar *inside joke* atau referensi tren yang cepat basi atau tidak nyambung dengan produknya.

## 4. Visual Craft (*"The Audience Knows"*)
- Penonton langsung tahu kalau sebuah video dibuat asal-asalan (slideshow statis 3 foto, kotak teks abu-abu).
- Wajib 100% mesin resmi `run_v3_pipeline.py` (4 plate `S-POV2` Stickman `2K` unik + foto produk asli cutout 0% halo + GSAP/SVG/3D Glassmorphism + Word-Synced `Anton.ttf`).

## 5. Evolusi Musik Multi-Layer (`Tone.js` Stem Addition/Removal) + Dual SFX
- Skrip `03_render_tone_bgm_and_earshot_sfx.py` + `04_mix_master_audio_template.py` sudah otomatis menjalankan **Mario Joos Stem Evolution**:
  - `B01_HOOK`: `groove_base` saja (intim & fokus ke hook).
  - `B02_SWAGGER`: **`+groove_rhythm` masuk** (energi naik saat menyindir kebiasaan salah).
  - `B03A_BUILD`: `neuro_base` -> **`+neuro_drive` naik** -> **`0.70s` True Dead Silence Drop (`-inf`)**.
  - `B04_SHOCK`: Full `neuro_base + neuro_drive`.
  - `B05_REALIZE`: **Cabut `neuro_drive`**, sisakan `neuro_base` dingin agar kalimat kesadaran menohok.
  - `B06A_DEMO`: `groove_base` -> **`+groove_rhythm` masuk** di fitur & Mid-Roll CTA -> **cabut rhythm** tepat di rem *"Tapi bentar, jangan langsung checkout dulu!"*.
  - `B07_ANTIZONK`: `neuro_base + neuro_drive` (nada protektif waspada).
  - `B08_CLOSING`: `sunrise_base` -> **`+sunrise_lift` mengembang** tepat di Full-Circle Callback.
- Padukan **Diegetic SFX** (foley fisik sesuai barang) + **Non-Diegetic SFX** (`earshot` Film Kit).

## 6. Dual Enjoyment (*Hedonic* + *Eudaimonic*) & *Peak-End Rule*
- **Hedonic**: Enak dilihat & didengar (visual 2K tajam, animasi mulus, musik berevolusi, suara 1.00x hidup).
- **Eudaimonic**: Penonton merasa tercerahkan & terlindungi dari salah beli (tips Anti-Zonk yang beneran berguna walau mereka belum checkout hari ini).
- **Peak-End Rule**: Peak terkuat di `0.70s` Dead Silence -> Snap Reveal (`B03B`) + Rem Open-Loop (`B06B`); End paling memuaskan di `B08` Full-Circle (0% ngemis klik di akhir).
