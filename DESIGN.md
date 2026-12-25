# DESIGN: Lomba Tracker
Updated: 2026-12-25 | Status: v6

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
## Logo
Orang di atas podium tiga batang: batang tengah dan kepalanya merah, dua batang lain sewarna teks. Ikon tab memakai bentuk yang sama, putih di atas merah. CHAMPION selalu kapital dengan tebal 900.
## Gambar
Piala dan medali dibuat khusus untuk situs ini dengan Blender (`design/scene.py`). Hasilnya di `site/img`. `bagikan.jpg` diambil dari panel depan.
## Screens
Halaman lomba (`/lomba/<id>/`): kartu putih berisi judul, tombol daftar, kategori, penyelenggara, biaya dan sumber; kartu gelap berisi sisa hari dan dua tombol kalender; lalu lomba lain yang masih buka. Halaman 404 memakai gaya yang sama.
Halaman depan: pita tenggat, menu, panel depan, tiga kelompok, sabuk kategori dan bulan, kalimat pencari, daftar per bulan, musim lomba, penutup.
- Kalimat pencari: yang tutup hari ini, besok, atau diragukan tanggalnya ditaruh di belakang. Semua yang cocok ada di etalase.
- Kotak cari dan sabuk kategori membuka kelompok pertama yang punya hasil.
- Musim lomba: jumlah tenggat per bulan selama 12 bulan terakhir. Di bawah 20 lomba muncul peringatan.
- Berlangsung: tenggat belum lewat dan gelombangnya sudah dibuka. Akan datang: gelombang yang belum dibuka dan perkiraan lomba tahunan. Selesai: tenggat sudah lewat.
- Lomba tanpa tanggal tidak ditampilkan. Penjelasan data ada di dialog lewat tombol kecil di penutup.
State: memuat, gagal memuat, kelompok kosong, pencarian kosong.
## Motion
Dua kurva: `--ease` untuk yang masuk, `--pindah` untuk yang berpindah. Yang disentuh tangan memakai pegas (`pegas()` di js/etalase.js), jadi bisa dipotong di tengah gerak.
| Bagian | Gerak |
|---|---|
| Etalase lomba | Satu kartu di tengah, tetangganya berputar menjauh, mengecil dan kabur. Warna gelap menyapu kartu saat lewat tengah. Bisa ditarik, dilempar, diklik sampingnya, atau pakai panah keyboard. Berputar sendiri tiap 5,2 detik, berhenti begitu disentuh |
| Piala | Naik saat dibuka, kilau lewat sekali, ikut kursor dengan pegas |
| Medali | Bandul: terdorong oleh gulir dan kursor, lalu diam sendiri |
| Tiga kelompok | Kartu masuk berurutan, medali turun, angka menggulung |
| Pita dan sabuk | Melambat halus saat disentuh kursor, melaju saat halaman digulir. Sabuk tergelar dari dua arah |
| Tab, bulan, menu | Penanda bergeser ke pilihan baru |
| Daftar | Ganti kelompok: baris masuk dari arah tab. Ganti kategori: baris yang tetap ada bergeser, yang baru muncul |
| Musim lomba | Batang dan angka bergerak dari nilai lama ke nilai baru |
| Tema | Membuka seperti lingkaran dari tombolnya |
- Tiap bagian masuk dengan caranya sendiri, sekali. Mengetik di kotak cari tidak memicu gerak.
- Tombol jeda di pita menghentikan semua gerak otomatis.
- Perangkat yang mematikan animasi (Windows: Accessibility > Visual effects) mendapat versi tenang: tidak ada yang bergerak sendiri, pergantian memudar singkat, dan tombol "Nyalakan gerak" di pita menyalakan semuanya serta diingat. Aturannya di dua lembar gaya, `#gerak` dan `#tenang`.
- Mode ringan: browser tanpa akselerasi grafis, atau yang terbukti tersendat, mendapat gerak yang sama tanpa blur, putaran 3D dan pudar. Bandingkan lewat `?gerak=penuh` dan `?gerak=ringan`.
- Supaya ringan: semua perhitungan berhenti saat benda diam, panel depan tidak memakai overflow bersudut bulat di atas benda bergerak, sabuk miring tidak dipotong setelah tergelar dan tanpa bayangan.
- Jangan bergantung pada `field-sizing`: lebar pil dihitung `lebarPil()` supaya sama di Safari dan Firefox.
## Accessibility
- Kontras AA, fokus keyboard terlihat, target sentuh minimal 44 px.
