# DESIGN: Lomba Tracker
Updated: 2026-12-25 | Status: v1

## Direction
- Kalender dinding Indonesia: pita merah cetak, angka besar, hari Minggu dan libur nasional merah.
- Yang dihindari: kartu bertumpuk, gradien, emoji, huruf kapital berjarak, titik status.
## Tokens
Semua warna dan font ada di `:root` pada `site/index.html`, untuk mode terang dan gelap.
| Token | Dipakai untuk |
|---|---|
| red | Pita bulan dan bulan yang dipilih |
| day | Hari libur, hari Minggu, dan tenggat 3 hari lagi atau kurang |
| act | Tombol Daftar dan link |
| face | Archivo, satu keluarga huruf; angka dan bulan memakai lebar 75% |
## Screens
Satu halaman: bulan, cari, kategori, kalender, daftar lomba, tahun, tentang data, cek tanggal.
State: memuat, gagal memuat, bulan kosong, pencarian kosong, perkiraan, sudah tutup.
## Accessibility
- Kontras AA, fokus keyboard terlihat, target sentuh minimal 44 px, animasi mengikuti reduced-motion.
