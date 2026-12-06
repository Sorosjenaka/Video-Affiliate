# 04 - Panduan Foto Produk Asli, Zero-Halo Cutout & Struktur Mid-Roll Anti-Zonk

Salah satu kesalahan paling fatal di video affiliate adalah memakai gambar ikon vektor generik atau menutup video dengan *"Cek keranjang kuning!"*. Dokumen ini mengunci standar V3 yang membuat video terasa nyata dan ditonton sampai detik terakhir.

---

## 1. Wajib Foto Produk Asli (HARAM Ikon SVG / Kartun)

1. **Cari 3 Foto Produk Nyata via Google Search**:
   - **Foto 1 (`hero_product`)**: Foto studio produk utama resolusi tajam (lebar ideal `>= 1000 px`) dengan sudut jelas yang memperlihatkan fitur unggulannya.
   - **Foto 2 (`cheap_zonk_compare`)**: Foto produk versi murahan/generik di pasaran yang sering bikin pembeli kecewa (misal bahan tipis/rata/plastik ringkih).
   - **Foto 3 (`detail_feature`)**: Foto sudut samping, engsel, tali, colokan, atau detail material yang akan disebut di segmen Anti-Zonk.
2. **Bersihkan Background Tanpa White Halo**:
   - Untuk foto e-commerce berlatar putih polos, jalankan `pipeline-templates/01_fetch_and_cutout_product_template.py` (memakai border flood-fill + erosi pinggiran `1px` + dekontaminasi warna tepi RGB agar 0% garis putih bocor saat diletakkan di kanvas gelap `#0B0E17`).
   - Untuk foto dengan latar ramai/ruangan, jalankan `rembg` dengan model `birefnet-general-lite` terlebih dahulu, lalu rapikan tepi transparansinya.
3. **CHECKPOINT 1 WAJIB (Inspeksi Mata)**:
   - Buka `products/product_cutouts_check.jpg` (semua cutout dirender di atas latar gelap obsidian).
   - Pastikan **0% halo putih**, **0% bagian produk ikut terpotong**, **0% watermark toko besar** menutupi produk. Lihat acuan bersihnya di `golden-reference/product_cutouts/product_cutouts_check.jpg`.

---

## 2. Struktur Panggung Mid-Roll (`Scene 6`, `~50%-65%` Durasi)

Jangan lempar CTA di 3 detik terakhir! Bangun panggung studio di tengah video dengan urutan presisi:
1. **Produk Melayang di Panggung Studio (`B06A_DEMO`)**:
   - Foto produk asli berukuran besar melayang halus (animasi float GSAP/sinus) di atas glow disc hangat.
   - Saat narator menyebut Fitur #1 dan Fitur #2, munculkan **2 Tech Pointer Callout Cards** lengkap dengan garis SVG animasi yang menunjuk langsung ke bagian fisik foto produk!
2. **Soft CTA Santai (`B06B_MIDCTA` bagian awal)**:
   - Munculkan kartu glassmorphism emas di bawah produk berisi foto thumbnail mini produk + rating/label jujur + kisaran harga (*"Rp 30 RIBUAN"*) + teks halus *"CEK KERANJANG KUNING"*.
   - Nada suara harus santai seperti teman memberi rekomendasi, **bukan** teriak sales.
3. **Open-Loop Stop Brake (`B06B_MIDCTA` bagian akhir)**:
   - Tepat `0.1s` setelah menyebut keranjang kuning, ganti banner bawah dengan **Kartu Peringatan Merah Berkedip**:
     - *"BENTAR! JANGAN ASAL CHECKOUT DULU!"*
   - Sinkronkan dengan SFX `cut_hit_sub` + `shutter_snap`! Ini menghentikan penonton yang baru mau scroll pergi karena rasa takut salah beli (*Loss Aversion*).

---

## 3. Segmen Anti-Zonk (`Scene 7`, `~65%-82%` Durasi)

Setelah menahan penonton dengan Open-Loop Brake, bayar janji tersebut dengan edukasi pembeli yang jujur:
1. **Kartu Merah Atas (`X ZONK`)**: Tampilkan foto asli versi murahan/salah + 2 poin cacat nyatanya + stempel merah **`ZONK`** menghantam tepat saat narator menyebut kata cacatnya.
2. **Kartu Hijau Emerald Bawah (`V PILIH INI`)**: Tampilkan foto asli versi yang benar + detail foto ke-3 + 2 syarat wajib yang harus dicek di halaman toko sebelum checkout.

Efek psikologisnya ganda:
- Retensi video tetap tinggi sampai menit akhir.
- Penonton merasa kamu benar-benar melindungi dompet mereka -> kepercayaan & rasio klik keranjang kuning melonjak drastis!

---

## 4. Penutup Full-Circle (`Scene 8`, `~82%-100%` Durasi)

- Tutup dengan plate `P4_VICTORY_CLOSING.jpg` bernuansa hangat/lega + 1 kartu callback yang menyambungkan hasil akhir balik ke masalah di detik `0:01` (contoh: di V3, callback ke *"JAM 14:00 WIB - ENERGI 91% - 0 KOPI"*).
- **HARAM menambahkan tombol *"Cek keranjang kuning"* atau teks *"Klik link sekarang"* di Scene 8!** Biarkan penonton menutup video dengan rasa puas dan klik keranjang kuning secara sukarela dari rasa percaya.
