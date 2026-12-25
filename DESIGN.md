# DESIGN: Lomba Tracker
Updated: 2026-12-25 | Status: v4

## Direction
- Panggung lembut: latar abu, kartu putih membulat, satu panel merah berisi piala dan medali. Satu keluarga dengan Auto DM milik pemilik.
- Kalimat utama: "Everyone can become a champion".
- Emas hanya muncul di gambar. Tidak ada emoji, huruf kecil kapital berjarak, titik status hiasan, atau angka karangan.
- Yang diambil dari acuan hanya idenya, tanpa aset, teks atau kode: menu pil, kartu dan tab yang bergeser (Auto DM), bingkai ganda dan korsel yang tepinya kabur (Start Agency), panel membulat dengan kotak cari dan kata raksasa pudar (Automotive), sabuk bersilang, kartu miring, pil di dalam kalimat dan teks yang menjernih (Aura AI).
## Warna
Tiga warna dasar di `:root`: `--brand` merah, `--night` hitam, `--white`. Sisanya dihitung dengan `color-mix` dan `oklch`, jadi mengganti `--brand` mengubah seluruh situs.
| Token | Dipakai untuk |
|---|---|
| bg, card, well, line | Latar halaman, kartu, isian di dalam kartu, garis |
| ink, soft | Teks utama dan sekunder |
| fill, fillink | Tombol dan tab yang aktif |
| feat, dim, seam | Kartu gelap, teks dan isiannya |
| brandlit, branddeep | Cahaya dan sisi gelap panel merah |
| soon | Tenggat 3 hari lagi atau kurang |
| ghost | Kata raksasa di penutup, hiasan saja |
Kontras teks terendah 4,62 di tema terang dan 5,05 di tema gelap. Tema mengikuti perangkat, tombol di atas mengubahnya dan pilihannya diingat.
## Bentuk dan jarak
- Radius: panel `--rp`, bingkai `--r` + `--bz`, kartu `--r`, isi `--ri`, tombol pil. Radius luar = radius dalam + bantalan.
- Jarak kelipatan 4: `--gap`, `--pad`, `--sec`, `--tepi`. Bayangan `--shadow` untuk kartu, `--float` untuk menu dan dialog.
## Rasio layar
- Isi panel depan mengikuti ukuran panelnya sendiri (container query). Mendatar: teks di kiri, piala di kanan. Berdiri (rasio di bawah 9/10): teks di atas, piala mengisi sisanya.
- Daftar lomba 1 sampai 4 kolom mengikuti lebar daftarnya. Tidak ada batas lebar halaman. `safe-area-inset` dihormati.
## Bahasa dan huruf
Bahasa Indonesia bawaan, Inggris lewat tombol EN. Judul lomba dan kutipan sumber tidak diterjemahkan. Huruf: Figtree, sama dengan Auto DM.
## Gambar
Piala dan medali dibuat khusus untuk situs ini dengan Blender (`design/scene.py`). Hasilnya di `site/img`. `bagikan.jpg` diambil dari panel depan.
## Screens
Satu halaman: pita tenggat, menu, panel depan, tiga kelompok, sabuk kategori dan bulan, kalimat pencari, daftar per bulan, musim lomba, penutup.
- Kalimat pencari: yang tutup hari ini, besok, atau diragukan tanggalnya ditaruh di belakang. Sembilan kartu pertama, sisanya lewat tombol.
- Kotak cari dan sabuk kategori membuka kelompok pertama yang punya hasil.
- Musim lomba: jumlah tenggat per bulan selama 12 bulan terakhir. Di bawah 20 lomba muncul peringatan.
- Berlangsung: tenggat belum lewat dan gelombangnya sudah dibuka. Akan datang: gelombang yang belum dibuka dan perkiraan lomba tahunan. Selesai: tenggat sudah lewat.
- Lomba tanpa tanggal tidak ditampilkan. Penjelasan data ada di dialog lewat tombol kecil di penutup.
State: memuat, gagal memuat, kelompok kosong, pencarian kosong.
## Motion
Hanya `transform`, `translate`, `rotate`, `scale`, `opacity`, `clip-path`, dan blur sampai 14 px yang berjalan sekali. Satu pengecualian: tinggi Detail saat dibuka. Satu kurva: `--ease`.
- Bagian yang mulai terlihat menjernih sekali. Tab dan penanda bulan bergeser. Baris daftar masuk berurutan.
- Medali dan tiket di panel depan ikut bergeser saat digulir. Piala, medali dan tiket mengikuti kursor dengan pegas, hanya pada perangkat bertetikus.
- Mengetik di kotak cari tidak memicu gerak. Satu tombol menghentikan semua pita. Reduced-motion menampilkan halaman diam.
- Supaya tetap 60 gambar per detik: panel depan tidak boleh memakai overflow bersudut bulat di atas benda bergerak, sabuk miring tidak dipotong dan tanpa bayangan, blur hanya pada teks dan kartu di tepi korsel.
## Accessibility
- Kontras AA, fokus keyboard terlihat, target sentuh minimal 44 px.
