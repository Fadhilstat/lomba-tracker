# SECURITY: Lomba Tracker
- Tidak ada akun, kata sandi, token atau data pribadi pengunjung.
- Nomor WhatsApp dan kontak pribadi panitia tidak disimpan. Link WhatsApp ditolak oleh `normalize.py`.
- Halaman mentah, poster dan teks artikel tidak disimpan di repo.
- Semua teks dari situs lain di-escape sebelum tampil. Link hanya boleh http atau https.
- GitHub Actions hanya memakai GITHUB_TOKEN bawaan.
- Wajib persetujuan pemilik: sumber baru, token baru, domain, dan mengirim pesan ke siapa pun.
- Halaman yang terbit hanya boleh menjalankan skrip milik sendiri. Aturannya (Content-Security-Policy) ditulis `guard()` di `scripts/pages.py` saat terbit, lengkap dengan sidik jari tiap skrip di dalam halaman. Skrip baru di dalam HTML otomatis ikut terdaftar; atribut seperti `onclick` ditolak uji.
- Alat di `.github/workflows/lomba.yml` dan pustaka di `requirements.txt` dikunci ke versi tepat. Menaikkan versi harus disengaja.
- Domain fadhilrusydi.com terverifikasi di GitHub Pages lewat catatan TXT `_github-pages-challenge-Fadhilstat`. Jangan hapus catatan itu.
