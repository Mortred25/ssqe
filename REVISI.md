# Catatan Revisi Seminar Kemajuan 1

Catatan reviewer:
1. Perkuat pemahaman alasan penggunaan metode
2. Pastikan functional requirement, lakukan blackbox testing ulang
3. Perbanyak kueri pencarian

## Perubahan kode

- `app.py`: filter `sorot_kata` untuk menyorot kata pada terjemahan yang
  akar katanya cocok dengan kata kunci (FR-06). Sebelumnya fitur ini disebut
  di laporan tetapi belum ada di kode.
- `templates/_form.html` dan `static/style.css`: tombol Reset (FR-10).
  Sebelumnya juga disebut di laporan tetapi belum ada di kode.
- `templates/index.html`: terjemahan ditampilkan melalui `sorot_kata`.
- `tests/test_blackbox.py`: ditulis ulang, 22 kasus uji dengan equivalence
  partitioning, sebagian besar lewat Flask test client.
  `python tests/test_blackbox.py --json` menyimpan `tests/hasil_blackbox.json`.
- `ssqe/evaluasi.py`, `scripts/evaluate_precision_recall.py`,
  `data/ground_truth.json`: perangkat pengujian efektivitas 20 kata kunci.
  Ketiga berkas ini disebut di laporan tetapi tidak ada di zip, jadi disusun ulang.

## PENTING sebelum dipakai di laporan

`data/ground_truth.json` adalah DRAF penilaian relevansi. Periksa setiap
kata kunci: baca 20 ayat di kolom `dinilai`, pastikan daftar `relevan`
sesuai penilaianmu dan kriteria di `maksud`. Kalau ada yang diubah, jalankan
ulang `python scripts/evaluate_precision_recall.py --json` lalu sesuaikan
Tabel 4.8 dan angka di subbab 4.8.2, 4.9.1, 4.9.2, dan abstrak.

Jalankan juga `python tests/test_blackbox.py` di laptopmu, karena angka waktu
TC-20 di Tabel 4.4 diukur di mesin lain.
