# Lomba Tracker

Daftar lomba mahasiswa yang berlangsung, akan datang dan selesai, disusun per bulan: https://lomba.fadhilrusydi.com/

Gratis, tanpa AI saat berjalan, dan diperbarui otomatis tiap Senin pagi.

## Cara kerja
1. `scripts/update.py` membaca KabarLomba, Ajang Lomba dan HaloKampus, lalu memperbarui `data/crawl.json`.
2. `scripts/normalize.py` merapikan judul, kategori dan link, memeriksa datanya, lalu menulis `site/data/lomba.json`.
3. `scripts/pages.py` membuat satu halaman dan satu berkas kalender per lomba, serta `sitemap.xml`. Hasilnya tidak disimpan di repo.
4. GitHub Actions menjalankan semuanya, menguji hasilnya, lalu menerbitkan folder `site` ke GitHub Pages.

Label Gratis atau Berbayar dibaca dari kalimat di sumber oleh `registration_fee()` di `scripts/rules.py`. Kalau tidak jelas, atau hanya tahap awalnya yang gratis, labelnya dikosongkan.

Kalau satu situs gagal dibaca, lomba lamanya tetap ada. Kalau datanya rusak, situs lama tetap tampil.

## Menjalankan di laptop
    pip install -r requirements.txt
    python scripts/update.py
    python scripts/normalize.py
    python scripts/pages.py
    python -m unittest discover tests
    python -m http.server 8000 --directory site

Buka http://localhost:8000. Membuka `index.html` langsung tidak akan memuat datanya.

## Menambah lomba sendiri
Untuk lomba yang tidak ada di tiga sumber, misalnya dari Instagram. Buka https://github.com/Fadhilstat/lomba-tracker/edit/main/data/manual.json, isi di antara kurung siku, lalu Commit changes. Situs terbit ulang sendiri dalam beberapa menit.

    [
      {
        "judul": "Nama Lomba 2027",
        "tenggat": "2027-01-31",
        "kategori": ["Data science", "Poster"],
        "link": "https://alamat-pendaftaran"
      }
    ]

- Lomba berikutnya ditulis setelah koma: `}, {`.
- Kategori: Data science, Statistika, Analisis data, Infografis, Poster, Karya tulis ilmiah, Esai, Business plan, Business case, Hackathon, Olimpiade sains.
- Boleh ditambah `penyelenggara`, `sumber` (halaman pengumuman), `bukti` (kalimat tanggal di sumber), `biaya` (`gratis` atau `berbayar`), `resmi` (`true` kalau tenggatnya sudah dicek di halaman panitia), serta `catatan` bersama `catatan_en`.
- Jangan menulis nomor WhatsApp atau link grup, repo ini publik.
- Kalau ada yang salah tulis, situs lama tetap tampil dan log Actions menyebutkan apa yang salah. Kalau lomba yang sama nanti ditemukan otomatis, yang manual dilewati.

## Memperbaiki satu lomba
Tambahkan alamat halaman sumbernya di `data/overrides.json`:
- `drop` untuk menghapus lomba.
- `fix` untuk mengganti `title`, `deadline`, `categories`, `link`, `fee` (`gratis` atau `berbayar`) atau `note`.

Jangan mengubah `site/data/lomba.json` langsung, karena isinya ditulis ulang tiap minggu.

## Gambar
Piala dan medali dirender khusus untuk situs ini. Sumbernya `design/scene.py`.

## Mengubah tampilan
- Letak berkas: gaya di `site/gaya` (`dasar` dipakai semua halaman, `depan` halaman depan, `lomba` halaman lomba, `gerak` dan `tenang` untuk animasi), skrip di `site/js` (`inti` dipakai semua halaman), kerangka halaman lomba di `scripts/lomba.html`.
- Warna: ganti `--brand` di `site/gaya/dasar.css`, warna lain dihitung dari sana.
- Jarak: `--gap`, `--pad`, `--sec` dan `--tepi`, kelipatan 4.
- Teks baru: tulis dalam bahasa Indonesia dengan `T('...')` atau `data-t`, lalu tambahkan padanannya di `site/js/en.js`. Uji gagal kalau ada yang terlewat.
- Setelah mengubah tampilan: `python tests/tampilan.py` memeriksa 30 bentuk layar dalam dua bahasa.

## Domain
`lomba.fadhilrusydi.com`, CNAME ke `fadhilstat.github.io` di Cloudflare (DNS only), dipasang di Settings > Pages.

## Lisensi font
Figtree, SIL Open Font License. Lihat `site/fonts/LICENSE.txt`.
