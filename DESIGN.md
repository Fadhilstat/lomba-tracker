# DESIGN: Lomba Tracker
Updated: 2026-12-25 | Status: v2

## Direction
- Podium: bidang merah studio, satu piala emas besar, medali tergantung dari tepi atas, huruf CHAMPION selebar layar.
- Kalimat utama: "Everyone can become a champion".
- Emas hanya muncul di gambar. Tidak ada kartu bertumpuk, emoji, huruf kecil kapital berjarak, atau titik status.
## Tokens
Semua warna dan font ada di `:root` pada `site/index.html`, untuk mode terang dan gelap.
| Token | Dipakai untuk |
|---|---|
| red, redlit, reddeep | Halaman depan, garis kelompok yang dipilih, bulan yang dipilih |
| night | Pita berjalan, tiga kelompok, kaki halaman |
| ink, paper, soft, line, wash | Daftar lomba |
| soon | Tenggat 3 hari lagi atau kurang |
| face | Archivo, satu keluarga huruf; judul besar memakai lebar 62 sampai 84% |
## Gambar
Piala dan medali dibuat khusus untuk situs ini dengan Blender (`design/scene.py`), bukan foto stok. Hasilnya di `site/img`.
## Screens
Satu halaman: pita tenggat terdekat, halaman depan, tiga kelompok, daftar per bulan, tentang data, lomba tanpa tanggal.
- Berlangsung: tenggat belum lewat dan gelombangnya sudah dibuka.
- Akan datang: gelombang yang belum dibuka dan perkiraan lomba tahunan.
- Selesai: tenggat sudah lewat, satu bulan per tampilan.
State: memuat, gagal memuat, kelompok kosong, pencarian kosong.
## Motion
Pita berjalan bisa dihentikan dan berhenti sendiri saat disentuh kursor. Medali berayun sekali saat halaman dibuka. Semua gerak mati pada reduced-motion.
## Accessibility
- Kontras AA, fokus keyboard terlihat, target sentuh minimal 44 px.
