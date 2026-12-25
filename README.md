# Lomba Tracker

Daftar lomba mahasiswa yang berlangsung, akan datang dan selesai, disusun per bulan: https://fadhilstat.github.io/lomba-tracker/

Gratis, tanpa AI saat berjalan, dan diperbarui otomatis tiap Senin pagi.

## Cara kerja
1. `scripts/update.py` membaca KabarLomba, Ajang Lomba dan HaloKampus, lalu memperbarui `data/crawl.json`.
2. `scripts/normalize.py` merapikan judul, kategori dan link, memeriksa datanya, lalu menulis `site/data/lomba.json`.
3. GitHub Actions menjalankan keduanya, menguji hasilnya, lalu menerbitkan folder `site` ke GitHub Pages.

Kalau satu situs gagal dibaca, lomba lamanya tetap ada. Kalau datanya rusak, situs lama tetap tampil.

## Menjalankan di laptop
    pip install -r requirements.txt
    python scripts/update.py
    python scripts/normalize.py
    python -m unittest discover tests
    python -m http.server 8000 --directory site

Buka http://localhost:8000. Membuka `index.html` langsung tidak akan memuat datanya.

## Memperbaiki satu lomba
Tambahkan alamat halaman sumbernya di `data/overrides.json`:
- `drop` untuk menghapus lomba.
- `fix` untuk mengganti `title`, `deadline`, `categories`, `link` atau `note`.

Jangan mengubah `site/data/lomba.json` langsung, karena isinya ditulis ulang tiap minggu.

## Gambar
Piala dan medali dirender khusus untuk situs ini. Sumbernya `design/scene.py`.

## Lisensi font
Archivo, SIL Open Font License. Lihat `site/fonts/LICENSE.txt`.
