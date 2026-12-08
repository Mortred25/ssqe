# Sistem Pencarian Ayat Al-Qur'an Berbasis Kata Kunci

Implementasi metode **Search-Sort Quranic Extraction (SSQE)** untuk tugas akhir
Program Studi S1 Rekayasa Perangkat Lunak, Fakultas Informatika, Universitas Telkom.

---

## Cara Menjalankan

```bash
# 1. Pasang dependensi
pip install -r requirements.txt

# 2. Unduh dan susun korpus terjemahan (sekali saja, butuh koneksi internet)
python scripts/build_corpus.py

# 3. Jalankan aplikasi web
python app.py
```

Buka `http://127.0.0.1:5000` pada peramban.

> **Catatan:** pencarian pertama kali akan membangun inverted index dari
> 6.236 ayat dan memakan waktu sekitar 1–2 menit. Indeks disimpan ke
> `data/indeks.pkl` sehingga proses berikutnya langsung siap pakai.

### Mode lain

```bash
python cli.py                      # mode interaktif di terminal
python cli.py "orang yang sabar"   # sekali jalan
python tests/test_blackbox.py      # pengujian blackbox
python scripts/benchmark_sorting.py  # perbandingan Merge vs Quick Sort
python scripts/demo_ssqe.py "zaitun"  # jejak langkah searching dan sorting
```

---

## Struktur Proyek

```
ssqe/
├── app.py                        Aplikasi web Flask
├── cli.py                        Antarmuka baris perintah
├── requirements.txt
├── data/
│   ├── quran_id.json             Korpus 6.236 ayat terjemahan Bahasa Indonesia
│   └── indeks.pkl                Cache inverted index (dibuat otomatis)
├── scripts/
│   ├── build_corpus.py           Pengunduh dan penyusun korpus
│   ├── benchmark_sorting.py      Pengukuran kinerja algoritma pengurutan
│   └── demo_ssqe.py              Demo langkah demi langkah metode SSQE
├── ssqe/
│   ├── preprocessing.py          Tokenisasi, stop word, stemming, normalisasi
│   ├── normalisasi.py            Kamus varian ejaan serapan Arab
│   ├── sorting.py                Merge Sort dan Quick Sort (implementasi manual)
│   └── engine.py                 Inti metode SSQE
├── templates/index.html          Antarmuka pengguna
├── static/style.css              Gaya tampilan responsif
└── tests/test_blackbox.py        22 kasus uji blackbox
```

---

## Alur Metode SSQE

| Tahap | Proses | Berkas |
|---|---|---|
| 1 | Pengguna memasukkan kata kunci | `templates/index.html` |
| 2 | Case folding dan tokenisasi | `preprocessing.py` |
| 3 | Penghapusan stop word | `preprocessing.py` |
| 4 | Stemming ke bentuk akar kata | `preprocessing.py` |
| 5 | Normalisasi varian serapan Arab | `normalisasi.py` |
| 6 | Full-text matching pada inverted index | `engine.py` |
| 7 | Pembobotan relevansi dengan TF-IDF | `engine.py` |
| 8 | Pengurutan menurun (Merge/Quick Sort) | `sorting.py` |
| 9 | Penyajian hasil beserta surah dan nomor ayat | `templates/index.html` |

**Formula skor relevansi:**

```
Skor(t,d) = TF(t,d) × IDF(t) × (1 + cakupan)

TF(t,d)   = frekuensi token t pada ayat d ÷ panjang ayat d
IDF(t)    = log(N ÷ df(t)),  N = 6.236 ayat
cakupan   = jumlah token kunci yang cocok ÷ total token kunci
```

Normalisasi TF terhadap panjang ayat mencegah ayat panjang otomatis unggul
hanya karena memuat lebih banyak kata. Faktor cakupan memberi prioritas pada
ayat yang mencocokkan lebih banyak token dari kata kunci yang dimasukkan.

---

## Pemetaan ke Kebutuhan (revisi setelah Seminar Kemajuan 1)

| Kode | Kebutuhan | Diimplementasikan di | Diuji oleh |
|---|---|---|---|
| FR-01 | Memasukkan kata kunci dan menjalankan pencarian | `_form.html`, `engine.cari()` | TC-01 s.d. TC-04 |
| FR-02 | Validasi masukan dan pesan | `engine.cari()` | TC-05 s.d. TC-08 |
| FR-03 | Hasil terurut berdasarkan relevansi | `engine.py`, `sorting.py` | TC-09, TC-10 |
| FR-04 | Kelengkapan informasi hasil | `index.html` | TC-11 |
| FR-05 | Pilihan algoritma pengurutan | `_form.html`, `app.py` | TC-12, TC-13 |
| FR-06 | Sorotan kata yang cocok | filter `sorot_kata` di `app.py` | TC-14 |
| FR-07 | Pesan dan saran bila tidak ditemukan | `index.html` | TC-15 |
| FR-08 | Detail ayat beserta konteksnya | `/ayat/<surah>/<ayat>` | TC-16, TC-17 |
| FR-09 | Daftar surah dan penyaringan | `/daftar-surah`, `daftar.html` | TC-18 (+ manual) |
| FR-10 | Reset pencarian | tombol Reset di `_form.html` | TC-19 |
| NFR-01 | Mudah digunakan, font nyaman dibaca | `static/style.css` | manual |
| NFR-02 | Waktu respons di bawah 3 detik | inverted index di `engine.py` | TC-20 |
| NFR-03 | Berjalan di peramban umum | HTML/CSS standar | manual |
| NFR-04 | Toleransi variasi bentuk dan ejaan | `preprocessing.py`, `normalisasi.py` | TC-21, TC-22 |
| NFR-05 | Layout responsif | media query di `style.css` | manual |

Pengujian efektivitas: `python scripts/evaluate_precision_recall.py --json`
(20 kata kunci, ayat relevan di `data/ground_truth.json`).

---

## Catatan Penting untuk Sidang

Beberapa hal berikut berbeda dari yang tertulis di proposal. Siapkan
penjelasannya karena kemungkinan besar ditanyakan penguji.

**1. NLTK diganti Sastrawi.**
Proposal menyebut NLTK untuk tokenisasi dan stemming, tetapi NLTK tidak
menyediakan stemmer Bahasa Indonesia. Karena batasan masalah menetapkan
korpus berupa terjemahan Bahasa Indonesia, stemming dan stop word removal
menggunakan Sastrawi. Tokenisasi memakai ekspresi reguler yang lebih ringan
dan memadai untuk teks yang sudah bersih.

**2. Ada lapisan normalisasi varian yang tidak ada di proposal.**
Stemmer umum mereduksi "peribadatan" menjadi "ibadat" dan "beribadah"
menjadi "ibadah" — dua bentuk berbeda padahal maknanya sama. Modul
`normalisasi.py` menyatukan pasangan semacam ini beserta varian penulisan
umum (sholat/salat, rizki/rezeki). Ini justru bisa diangkat sebagai poin
kontribusi: penyesuaian khusus domain teks keagamaan Bahasa Indonesia.

**3. Pencarian memakai inverted index, bukan linear atau binary search.**
Kajian pustaka menyebut Linear Search dan Binary Search. Keduanya tidak
dipakai: linear search memindai 6.236 ayat setiap kueri, sedangkan binary
search tidak berlaku untuk pencocokan sebagian teks. Inverted index adalah
struktur standar pada sistem Information Retrieval dan yang membuat NFR-02
(respons di bawah 3 detik) tercapai dengan mudah. Sebaiknya bagian kajian
pustaka disesuaikan agar konsisten dengan implementasi.

**4. Merge Sort dan Quick Sort ditulis manual, bukan memakai `sorted()`.**
Karena algoritma pengurutan merupakan bagian dari metode yang diteliti,
keduanya diimplementasikan sendiri agar kompleksitasnya dapat diamati.
Hasil pengukuran ada di `scripts/benchmark_sorting.py`. Perlu disadari
bahwa pada skala 6.236 ayat perbedaan keduanya hanya beberapa milidetik,
jadi jangan mengklaim salah satunya membuat sistem "jauh lebih cepat".

**5. Teks Arab ditampilkan, padahal batasan masalah menyebut "tanpa teks Arab".**
Teks Arab hanya ditampilkan sebagai referensi bacaan; seluruh proses
pra-pemrosesan, pencocokan, dan TF-IDF tetap berjalan murni pada terjemahan
Bahasa Indonesia (lihat `engine.py`, hanya field `teks` yang diindeks).
Revisi batasan masalah menjadi: *"Proses pencarian dan pengolahan teks hanya
dilakukan pada terjemahan Al-Qur'an Bahasa Indonesia; teks Arab ditampilkan
sebagai referensi tanpa diikutsertakan dalam proses pencocokan kata kunci."*

**6. Blackbox testing hanya memvalidasi fungsionalitas.**
Rumusan masalah ketiga menanyakan seberapa efektif sistem menampilkan ayat
yang sesuai. Blackbox testing tidak mengukur itu — ia hanya memastikan
fungsi berjalan sesuai spesifikasi. Kalau penguji menekan soal efektivitas,
tambahkan evaluasi precision dan recall pada sejumlah kata kunci uji dengan
ayat relevan yang ditentukan terlebih dahulu oleh ahli, atau persempit
rumusan masalahnya menjadi kesesuaian fungsional.

---

## Sumber Data

Korpus terjemahan diambil dari repositori publik
`github.com/rioastamal/quran-json`, berisi 114 surah dan 6.236 ayat
lengkap dengan terjemahan Bahasa Indonesia.

## Fitur tambahan: Bandingkan Merge Sort & Quick Sort

1. Isi kata kunci (misalnya `zaitun`, `sabar`, atau `hari kiamat`).
2. Pilih algoritma untuk daftar hasil, kemudian klik **Bandingkan Merge Sort & Quick Sort** di bawah kolom pencarian. Tombol Cari biasa tetap tersedia tanpa biaya analisis tambahan.
3. Panel menunjukkan median waktu 5 kali sorting pada semua kandidat yang sama, jumlah perbandingan skor pada tahap merge/partisi (tidak termasuk pemilihan pivot), pembagian/penggabungan, partisi, pertukaran indeks berbeda, dan perubahan peringkat ayat berskor sama.
4. Visualisasi langkah menggunakan maksimal 8 kandidat pertama dari masukan aktual sorting. Ganti tab algoritma, gunakan Sebelumnya/Berikutnya, atau Putar otomatis. Ini adalah pengurutan ulang sampel, bukan rekaman seluruh pengurutan.

Waktu sorting tidak mencakup pencarian, pembobotan, pengumpulan statistik, atau render HTML. Pengukuran diulang dengan urutan algoritma bergantian; hasil waktu dapat berubah sesuai perangkat dan beban proses. Kedua algoritma tetap menggunakan skor TF-IDF yang sama dan daftar hasil tetap dibatasi 20 ayat. Merge Sort stabil terhadap urutan masukan aktual, yang untuk kueri beberapa token belum tentu urutan mushaf global. Quick Sort menggunakan salinan larik dan stack dalam implementasi ini.

Uji tambahan setelah memasang dependensi: `python -m unittest tests.test_perbandingan`. Laporan pengujian lama di `tests/hasil_blackbox.json` tetap merupakan hasil versi sebelumnya.
