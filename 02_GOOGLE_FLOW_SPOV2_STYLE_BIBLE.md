# 02 - Google Flow `S-POV2` Style Bible, Hukum `2K` & SOP Pixel-QC

Panduan wajib untuk menghasilkan ilustrasi stickman yang konsisten 100% dengan `golden-reference/plates/` menggunakan **Google Flow (`https://flow.google.com/`, model `Nano Banana 2.1`)**.

---

## 1. Kunci Anatomi `S-POV2` (HARAM MELENCENG!)

Setiap karakter stickman wajib mematuhi 7 spesifikasi ini:
1. **Kepala**: Bulat putih kapur murni (`#F8F6F0`), **0% warna kulit peach/beige**, **0 hidung**, **0 telinga**.
2. **Ekspresi Wajah**: Garis tinta hitam tegas, mata putih/berpupil besar yang super ekspresif (lelah/kantung mata, sok pede menyeringai, syok melotot, atau lega ceria).
3. **Pakaian Khas**: Rompi hoodie **Biru Kobalt (`#2563EB`) TANPA LENGAN KAIN** (*sleeveless hoodie vest*) di atas torso garis hitam. Aturan tanpa lengan kain ini mencegah AI menciptakan bug 3 lengan!
4. **Lengan & Tangan**: **TEPAT 2 lengan garis tinta hitam tipis** yang keluar langsung dari lubang bahu rompi, berakhir pada **sarung tangan kartun putih kapur 4-jari (`#F8F6F0`)**. Tidak boleh ada tangan melayang/terputus.
5. **Pencahayaan High-Contrast**: Latar gelap obsidian (`#0B0E17`) atau cahaya kontras tinggi dengan *rim-light* tajam (`#38BDF8` cyan layar, `#E63946` crimson bahaya, atau `#F7BE2C` emas pagi).
6. **Zero Text di Raw Image**: Selalu tutup prompt dengan `STRICTLY ZERO text, ZERO letters, ZERO numbers, ZERO logos, ZERO watermarks`. Semua teks dan UI digambar rapi oleh kode GSAP/HTML, bukan AI.
7. **Zona Aman Subtitle `9:16`**: Jaga subjek utama & wajah berada di `65%` atas-tengah frame agar area bawah (`bottom 25%`) tetap bersih untuk subtitle karaoke TikTok.

---

## 2. Daftar 4+1 Plate Wajib Per Episode

Setiap video affiliate membutuhkan **4 pose berbeda (`9:16`)** tanpa daur ulang 1 pose statis:
1. **`P1_HOOK_FP_POV.jpg` (`9:16`, `1536x2752`)**: Sudut pandang orang pertama (`FP-GLOVES`, 2 lengan stick hitam + sarung tangan putih di tepi bawah foreground) menghadapi masalah nyata di adegan pembuka.
2. **`P2_SWAGGER.jpg` (`9:16`, `1536x2752`)**: Medium shot stickman berdiri sok pede/santai melakukan kebiasaan lama yang salah.
3. **`P3_SHOCK_TRAP.jpg` (`9:16`, `1536x2752`)**: Sudut dramatis 3/4 atau close-up stickman kaget/tertekan terkena dampak akar masalah.
4. **`P4_VICTORY_CLOSING.jpg` (`9:16`, `1536x2752`)**: Pencahayaan hangat positif, stickman lega/berhasil di akhir cerita, dengan wujud produk terlihat natural di sekitar ruangan (bukan sebagai poster iklan).
5. *(Opsional untuk YT/FB Pro)* **`T1_THUMB_RAW_16x9.jpg` (`16:9`, `2752x1536`)**: Kiri `46%` ruang gelap kosong bersih untuk tipografi `Anton.ttf`; kanan `54%` stickman *waist-up* utuh (kedua siku 100% di dalam frame agar tidak terpotong).

Lihat contoh 5 prompt pemenang yang sudah lolos Pixel-QC di [`golden-reference/plates/google_flow_prompts.json`](golden-reference/plates/google_flow_prompts.json).

---

## 3. SOP Wajib Google Flow + Hukum Download `2K`

### A. Pengaturan Generate
- Rasio: `Potret (9:16)` untuk `P1..P4`, `Lanskap (16:9)` untuk `T1`.
- Model: **`Nano Banana 2.1`** (atau model gambar terbaik aktif di Flow), **`x1`** per prompt.

### B. Pixel-QC Preview SEBELUM Klik Unduh `2K`
Sebelum mengunduh 1 gambar pun, periksa preview-nya di layar Flow:
- [ ] Apakah ada warna kulit manusia (peach/beige)? -> Jika YA, **REJECT & REGENERATE**.
- [ ] Apakah ada 3 lengan, jari aneh, atau sarung tangan terputus? -> Jika YA, **REJECT & REGENERATE**.
- [ ] Apakah arah properti masuk akal secara fisik (misal layar HP menghadap wajah, bukan menghadap langit-langit)? -> Jika salah, ubah sudut kamera ke *3/4 angle* lalu regenerate.
- [ ] Apakah ada teks/huruf/angka ngaco buatan AI? -> Jika YA, **REJECT & REGENERATE**.

### C. Hukum Besi Download `2K` (HARAM `1K`!)
1. Klik menu Download pada kartu yang sudah lolos QC -> pilih **HANYA `2K` (`2K Resolusi ditingkatkan`)**.
2. **DILARANG KERAS** mengunduh `1K Ukuran asli` (`768x1376` / `1376x768`) karena akan burik saat di-zoom di kanvas `1080x1920`.
3. Beri jeda **`6-8 detik`** antar klik tombol `2K` untuk menghindari rate-limit (`Peningkatan resolusi gagal`).
4. **Catatan Teknis Otomasi Browser (Playwright)**: Jangan membungkus klik download `2K` Flow dengan `page.waitForEvent('download')` atau `dl.path()` karena Flow mengirim file lewat `blob:` yang bisa membuat `dl.path()` bernilai `null`. Cukup klik `2K Resolusi ditingkatkan` dan tunggu toast *"gambar Anda telah didownload"* selesai agar file tersimpan utuh di folder downloads browser.
5. Verifikasi dimensi file sebelum masuk folder `plates/`:
   - Plate `9:16`: wajib lebar `>= 1500 px` (standar Flow 2K: `1536x2752`).
   - Thumbnail `16:9`: wajib lebar `>= 2500 px` (standar Flow 2K: `2752x1536`).
