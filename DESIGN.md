# DESIGN: Lomba Tracker
Updated: 2026-12-25 | Status: v3

## Direction
- Podium: bidang merah studio, satu piala emas besar, medali tergantung dari tepi atas, huruf CHAMPION selebar layar.
- Kalimat utama: "Everyone can become a champion".
- Emas hanya muncul di gambar. Tidak ada kartu bertumpuk, emoji, huruf kecil kapital berjarak, atau titik status.
## Warna
Tiga warna dasar di `:root`: `--brand` merah, `--night` hitam, `--white`. Sisanya dihitung dengan `color-mix` dan `oklch`, jadi mengganti `--brand` mengubah seluruh situs.
| Token | Rumus | Dipakai untuk |
|---|---|---|
| paper, ink | putih dan hitam, dibalik di tema gelap | Latar dan teks daftar |
| soft, line, wash | 68, 16 dan 5 persen tinta di atas kertas | Teks sekunder, garis, latar bagian |
| brandlit, branddeep | merah sedikit lebih terang, merah 76% dengan hitam | Cahaya halaman depan |
| soon | merah, di tema gelap dicampur putih | Tenggat 3 hari lagi atau kurang |
| dim, seam | 78 dan 20 persen putih di atas hitam | Teks dan garis di blok hitam |
Porsi 60 kertas, 30 hitam, 10 merah. Kontras teks terendah 5,66 banding 1 di kedua tema.
Tema mengikuti perangkat, tombol di atas mengubahnya dan pilihannya diingat.
## Jarak
Kelipatan 4. `--gap` 16 (12 di ponsel), `--pad` 24 (20), `--sec` 64 (48), `--tepi` 24 sampai 96 mengikuti lebar layar.
## Rasio layar
- Halaman depan dihitung dari `--fs`, tinggi huruf CHAMPION, yang mengikuti sisi layar yang lebih sempit.
- Layar mendatar: kalimat dan tombol di kiri dan kanan piala. Layar berdiri: kalimat, piala, kata, tombol dari atas ke bawah.
- Daftar lomba 1 sampai 4 kolom mengikuti lebar daftarnya sendiri (container query).
- Tidak ada batas lebar halaman. Lekuk layar ponsel dihormati lewat `safe-area-inset`.
## Bahasa
Bahasa Indonesia bawaan, Inggris lewat tombol EN. Tanggal dan bulan ikut berubah. Judul lomba dan kutipan sumber tidak diterjemahkan.
Huruf: Archivo, satu keluarga; judul besar memakai lebar 62 sampai 84%.
## Gambar
Piala dan medali dibuat khusus untuk situs ini dengan Blender (`design/scene.py`), bukan foto stok. Hasilnya di `site/img`.
## Screens
Satu halaman: pita tenggat terdekat, halaman depan, tiga kelompok, kalimat pencari, daftar per bulan, musim lomba, tentang data, lomba tanpa tanggal.
- Kalimat pencari: "Carikan lomba [bidang] yang tutup [waktu]". Yang tutup hari ini, besok, atau diragukan tanggalnya ditaruh di belakang.
- Musim lomba: jumlah tenggat per bulan selama 12 bulan terakhir, termasuk bulan berjalan. Di bawah 20 lomba muncul peringatan data sedikit. Batang membuka arsip bulannya.
- Berlangsung: tenggat belum lewat dan gelombangnya sudah dibuka.
- Akan datang: gelombang yang belum dibuka dan perkiraan lomba tahunan.
- Selesai: tenggat sudah lewat, satu bulan per tampilan.
State: memuat, gagal memuat, kelompok kosong, pencarian kosong.
## Motion
Hanya `transform`, `translate`, `scale` dan `opacity`. Browser tanpa dukungan menampilkan halaman diam, begitu juga reduced-motion.
- Menggulir halaman depan: CHAM dan PION membuka ke samping, piala mendekat, medali naik (scroll-driven animation).
- Ganti kelompok, bulan atau kategori: daftar berganti halus dan garis merah bergeser (view transition).
- Batang musim lomba tumbuh saat terlihat. Medali berayun saat halaman dibuka dan saat disentuh kursor.
- Pita berjalan bisa dihentikan.
## Accessibility
- Kontras AA, fokus keyboard terlihat, target sentuh minimal 44 px.
