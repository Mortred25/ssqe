"""
test_blackbox.py
Pengujian Blackbox terhadap sistem SSQE (revisi setelah Seminar Kemajuan 1).

Pengujian berfokus pada kesesuaian keluaran terhadap masukan tanpa
memeriksa struktur kode internal. Kasus uji disusun dengan teknik
Equivalence Partitioning: setiap kebutuhan fungsional (FR-01 s.d. FR-10)
diuji minimal dengan satu kelas masukan valid dan, bila ada, satu kelas
masukan tidak valid. Kebutuhan non-fungsional yang dapat diukur otomatis
(NFR-02 dan NFR-04) juga diuji.

Sebagian besar kasus diuji melalui antarmuka web (Flask test client),
sehingga yang diperiksa adalah halaman yang diterima pengguna, bukan
hanya keluaran fungsi mesin pencari.

Menjalankan pengujian:
    python tests/test_blackbox.py
Keluaran berupa tabel hasil uji yang dapat langsung dilampirkan
pada laporan tugas akhir.
"""

import html
import os
import re
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import app as aplikasi  # noqa: E402
from ssqe.preprocessing import praproses  # noqa: E402

mesin = aplikasi.mesin
klien = aplikasi.app.test_client()
kasus_uji = []


def uji(kode, kebutuhan, kelas, skenario, harapan, fungsi):
    """Menjalankan satu kasus uji dan mencatat hasilnya."""
    mulai = time.perf_counter()
    try:
        lulus, catatan = fungsi()
    except Exception as e:  # pragma: no cover
        lulus, catatan = False, f"Eksepsi: {e}"
    durasi = time.perf_counter() - mulai

    kasus_uji.append(
        {
            "kode": kode,
            "kebutuhan": kebutuhan,
            "kelas": kelas,
            "skenario": skenario,
            "harapan": harapan,
            "hasil": "Valid" if lulus else "Tidak Valid",
            "catatan": catatan,
            "durasi": round(durasi, 4),
        }
    )


def halaman(url):
    """Mengambil halaman web dan mengembalikan (status, teks HTML)."""
    r = klien.get(url)
    return r.status_code, r.data.decode("utf-8")


def jumlah_hasil(teks_html):
    m = re.search(r"<strong>([\d.]+) ayat</strong> ditemukan", teks_html)
    return int(m.group(1).replace(".", "")) if m else 0


# =========================================================================== #
# FR-01  Pengguna dapat memasukkan kata kunci dan menjalankan pencarian
# =========================================================================== #
def tc01():
    status, h = halaman("/?q=sabar")
    n = jumlah_hasil(h)
    return status == 200 and n > 0, f"HTTP {status}, {n} ayat ditemukan"


uji("TC-01", "FR-01", "Valid", "Memasukkan kata kunci satu kata \"sabar\"",
    "Halaman menampilkan daftar ayat hasil pencarian", tc01)


def tc02():
    status, h = halaman("/?q=menafkahkan+harta+di+jalan+Allah")
    n = jumlah_hasil(h)
    return status == 200 and n > 0, f"HTTP {status}, {n} ayat ditemukan"


uji("TC-02", "FR-01", "Valid", "Memasukkan kata kunci berupa frasa \"menafkahkan harta di jalan Allah\"",
    "Halaman menampilkan daftar ayat hasil pencarian", tc02)


def tc03():
    a = mesin.cari("SABAR", batas=None)
    b = mesin.cari("sabar", batas=None)
    sama = [x["skor"] for x in a["hasil"]] == [x["skor"] for x in b["hasil"]]
    return sama and a["jumlah"] > 0, f"SABAR={a['jumlah']} ayat, sabar={b['jumlah']} ayat, urutan sama: {sama}"


uji("TC-03", "FR-01", "Valid", "Memasukkan kata kunci berhuruf kapital \"SABAR\"",
    "Hasil sama dengan kata kunci huruf kecil \"sabar\"", tc03)


def tc04():
    status, h = halaman("/?q=" + "sabar+" * 200)
    n = jumlah_hasil(h)
    return status == 200 and n > 0, f"HTTP {status}, {n} ayat ditemukan, tanpa error"


uji("TC-04", "FR-01", "Batas", "Memasukkan kata kunci sangat panjang (\"sabar\" diulang 200 kali)",
    "Sistem tetap menampilkan hasil tanpa error", tc04)


# =========================================================================== #
# FR-02  Sistem memvalidasi masukan dan menampilkan pesan yang sesuai
# =========================================================================== #
def tc05():
    r = mesin.cari("")
    status, h = halaman("/?q=")
    return (
        r["jumlah"] == 0 and r["pesan"] != "" and status == 200 and jumlah_hasil(h) == 0,
        f"Pesan: \"{r['pesan']}\"; halaman web tetap di beranda tanpa hasil",
    )


uji("TC-05", "FR-02", "Tidak valid", "Menekan tombol Cari dengan kolom kosong",
    "Tidak ada pencarian dijalankan dan pesan peringatan diberikan", tc05)


def tc06():
    status, h = halaman("/?q=%20%20%20%20%20")
    pesan = "Kata kunci tidak boleh kosong."
    return status == 200 and pesan in h, f"Pesan tampil: \"{pesan}\""


uji("TC-06", "FR-02", "Tidak valid", "Memasukkan spasi saja",
    "Halaman menampilkan pesan \"Kata kunci tidak boleh kosong.\"", tc06)


def tc07():
    status, h = halaman("/?q=%40%23%24%25%5E%26*()!!")
    pesan = "Kata kunci tidak mengandung kata bermakna yang dapat dicari."
    return status == 200 and pesan in h, f"HTTP {status}, pesan tampil: \"{pesan}\""


uji("TC-07", "FR-02", "Tidak valid", "Memasukkan simbol \"@#$%^&*()!!\"",
    "Sistem tidak error dan menampilkan pesan bahwa kata kunci tidak bermakna", tc07)


def tc08():
    r = mesin.cari("yang dan di ke dari")
    status, h = halaman("/?q=yang+dan+di+ke+dari")
    return (
        r["token"] == [] and r["jumlah"] == 0 and "tidak mengandung kata bermakna" in h,
        f"Token tersisa: {r['token']}, pesan ditampilkan",
    )


uji("TC-08", "FR-02", "Tidak valid", "Memasukkan kata kunci yang seluruhnya stop word \"yang dan di ke dari\"",
    "Pencarian ditolak dan pesan ditampilkan, bukan seluruh korpus", tc08)


# =========================================================================== #
# FR-03  Hasil ditampilkan terurut menurun berdasarkan skor relevansi
# =========================================================================== #
def tc09():
    r = mesin.cari("orang yang beriman", batas=None)
    skor = [a["skor"] for a in r["hasil"]]
    terurut = all(skor[i] >= skor[i + 1] for i in range(len(skor) - 1))
    return terurut and len(skor) > 1, f"{len(skor)} ayat terurut menurun, skor tertinggi {skor[0]:.3f}"


uji("TC-09", "FR-03", "Valid", "Memeriksa urutan seluruh hasil kata kunci \"orang yang beriman\"",
    "Skor setiap ayat tidak lebih kecil dari skor ayat sesudahnya", tc09)


def tc10():
    r = mesin.cari("menafkahkan harta di jalan Allah", batas=None)
    cakupan = [len(a["kata_cocok"]) for a in r["hasil"]]
    teratas = cakupan[0]
    return teratas == max(cakupan), (
        f"Ayat teratas cocok {teratas} dari {len(r['token'])} token; cakupan maksimum di seluruh hasil {max(cakupan)}"
    )


uji("TC-10", "FR-03", "Valid", "Memasukkan frasa \"menafkahkan harta di jalan Allah\"",
    "Ayat teratas memuat jumlah token kata kunci terbanyak", tc10)


# =========================================================================== #
# FR-04  Setiap hasil memuat surah, nomor ayat, teks Arab, terjemahan, skor
# =========================================================================== #
def tc11():
    r = mesin.cari("riba")
    lengkap = all(
        all(a.get(k) not in (None, "") for k in ("surah", "surah_name", "ayat", "arab", "teks", "skor"))
        for a in r["hasil"]
    )
    status, h = halaman("/?q=riba")
    a = r["hasil"][0]
    tampil = f"Surah {a['surah']}, ayat {a['ayat']}" in h and a["surah_name"] in h
    return lengkap and tampil, (
        f"{len(r['hasil'])} hasil lengkap; contoh tampil: QS {a['surah_name']} [{a['surah']}:{a['ayat']}]"
    )


uji("TC-11", "FR-04", "Valid", "Memeriksa kelengkapan informasi hasil kata kunci \"riba\"",
    "Setiap hasil memuat nama surah, nomor surah, nomor ayat, teks Arab, terjemahan, dan skor", tc11)


# =========================================================================== #
# FR-05  Pengguna dapat memilih algoritma pengurutan
# =========================================================================== #
def tc12():
    a = mesin.cari("hari kiamat", algoritma="merge", batas=None)
    b = mesin.cari("hari kiamat", algoritma="quick", batas=None)
    sama = [x["skor"] for x in a["hasil"]] == [x["skor"] for x in b["hasil"]]
    _, hq = halaman("/?q=hari+kiamat&algo=quick")
    _, hm = halaman("/?q=hari+kiamat&algo=merge")
    label = "diurutkan dengan Quick Sort" in hq and "diurutkan dengan Merge Sort" in hm
    return sama and label, f"{a['jumlah']} ayat, urutan skor identik: {sama}; label algoritma sesuai pilihan"


uji("TC-12", "FR-05", "Valid", "Memilih Merge Sort lalu Quick Sort untuk kata kunci \"hari kiamat\"",
    "Halaman menampilkan algoritma yang dipilih dan urutan skor keduanya identik", tc12)


def tc13():
    status, h = halaman("/?q=sabar&algo=bubble")
    return status == 200 and "diurutkan dengan Merge Sort" in h, (
        f"HTTP {status}, sistem kembali ke Merge Sort"
    )


uji("TC-13", "FR-05", "Tidak valid", "Mengirim nilai algoritma tidak dikenal (algo=bubble) melalui URL",
    "Sistem tidak error dan memakai Merge Sort sebagai bawaan", tc13)


# =========================================================================== #
# FR-06  Kata pada terjemahan yang cocok dengan kata kunci disorot
# =========================================================================== #
def tc14():
    _, h = halaman("/?q=sabar")
    disorot = [html.unescape(x) for x in re.findall(r"<mark>([^<]+)</mark>", h)]
    benar = all("sabar" in praproses(k) for k in disorot)
    berimbuhan = sorted({k.lower() for k in disorot if k.lower() != "sabar"})
    return len(disorot) > 0 and benar and len(berimbuhan) > 0, (
        f"{len(disorot)} kata disorot, termasuk bentuk berimbuhan: {', '.join(berimbuhan[:4])}"
    )


uji("TC-14", "FR-06", "Valid", "Memeriksa sorotan kata pada hasil kata kunci \"sabar\"",
    "Kata berakar \"sabar\", termasuk bentuk berimbuhan, disorot pada terjemahan", tc14)


# =========================================================================== #
# FR-07  Pesan dan saran kata kunci bila tidak ada hasil
# =========================================================================== #
def tc15():
    status, h = halaman("/?q=kompiuterisasi")
    pesan = "Tidak ditemukan ayat yang sesuai dengan kata kunci."
    saran = 'class="saran saran-terang"' in h and h.count("/?q=") >= 3
    return status == 200 and pesan in h and saran, f"Pesan tampil: \"{pesan}\", disertai saran kata kunci"


uji("TC-15", "FR-07", "Tidak valid", "Memasukkan kata yang tidak ada di korpus \"kompiuterisasi\"",
    "Halaman menampilkan pesan tidak ditemukan beserta saran kata kunci lain", tc15)


# =========================================================================== #
# FR-08  Detail ayat beserta ayat-ayat di sekitarnya
# =========================================================================== #
def tc16():
    status, h = halaman("/ayat/3/130")
    target = mesin.ambil_ayat(3, 130)
    konteks = [a["ayat"] for a in mesin.ambil_konteks(3, 130, jangkauan=3)]
    ada = status == 200 and target["teks"][:40] in html.unescape(h)
    return ada and konteks == list(range(127, 134)), (
        f"HTTP {status}, QS Ali 'Imran [3:130] tampil dengan konteks ayat {konteks[0]}-{konteks[-1]}"
    )


uji("TC-16", "FR-08", "Valid", "Membuka detail ayat QS Ali 'Imran [3]:130",
    "Ayat tampil beserta tiga ayat sebelum dan sesudahnya", tc16)


def tc17():
    s1, _ = halaman("/ayat/2/999")
    s2, _ = halaman("/ayat/115/1")
    s3, _ = halaman("/surah/0")
    return s1 == s2 == s3 == 404, f"/ayat/2/999 -> {s1}, /ayat/115/1 -> {s2}, /surah/0 -> {s3}"


uji("TC-17", "FR-08", "Tidak valid", "Membuka ayat atau surah yang tidak ada (2:999, 115:1, surah 0)",
    "Sistem menampilkan halaman tidak ditemukan (404), bukan error", tc17)


# =========================================================================== #
# FR-09  Daftar 114 surah dan penyaringan nama
# =========================================================================== #
def tc18():
    status, h = halaman("/daftar-surah")
    jumlah = len(re.findall(r"<li data-nama=", h))
    saring = 'id="saring"' in h
    s2, h2 = halaman("/surah/36")
    ayat_yasin = len(re.findall(r'<li id="ayat-', h2))
    return status == 200 and jumlah == 114 and saring and ayat_yasin == 83, (
        f"{jumlah} surah tampil, kolom saring tersedia; surah 36 memuat {ayat_yasin} ayat"
    )


uji("TC-18", "FR-09", "Valid", "Membuka halaman daftar surah dan surah Yasin",
    "Tampil 114 surah dengan kolom penyaring; surah Yasin tampil lengkap 83 ayat", tc18)


# =========================================================================== #
# FR-10  Pengguna dapat mengosongkan pencarian (reset)
# =========================================================================== #
def tc19():
    _, h = halaman("/?q=sabar")
    ada_reset = re.search(r'<a class="reset" href="/"', h) is not None
    status, h2 = halaman("/")
    kosong = 'value=""' in h2 and jumlah_hasil(h2) == 0
    return ada_reset and status == 200 and kosong, "Tombol Reset tersedia dan mengembalikan kolom kosong tanpa hasil"


uji("TC-19", "FR-10", "Valid", "Menekan tombol Reset setelah mencari \"sabar\"",
    "Kolom kata kunci kosong dan hasil sebelumnya hilang", tc19)


# =========================================================================== #
# NFR-02  Waktu respons tidak lebih dari 3 detik
# =========================================================================== #
KUERI_WAKTU = [
    "sabar", "riba", "zakat", "orang yang beriman", "hari kiamat",
    "berbakti kepada orang tua", "menuntut ilmu", "menepati janji",
    "anak yatim", "surga", "neraka", "Allah",
]


def tc20():
    waktu = {}
    for q in KUERI_WAKTU:
        mulai = time.perf_counter()
        halaman("/?q=" + q.replace(" ", "+"))
        waktu[q] = time.perf_counter() - mulai
    terlama = max(waktu, key=waktu.get)
    return max(waktu.values()) < 3.0, (
        f"{len(KUERI_WAKTU)} kueri; terlama \"{terlama}\" {waktu[terlama]:.3f} detik (termasuk render halaman)"
    )


uji("TC-20", "NFR-02", "Batas", "Mengukur waktu respons halaman untuk 12 kata kunci, termasuk \"Allah\"",
    "Setiap halaman hasil tampil dalam waktu kurang dari 3 detik", tc20)


# =========================================================================== #
# NFR-04  Toleransi terhadap variasi bentuk dan ejaan kata
# =========================================================================== #
def tc21():
    a = mesin.cari("beribadah", batas=None)
    b = mesin.cari("ibadah", batas=None)
    c = mesin.cari("peribadatan", batas=None)
    sama = a["jumlah"] == b["jumlah"] == c["jumlah"] > 0
    return sama, f"beribadah={a['jumlah']}, ibadah={b['jumlah']}, peribadatan={c['jumlah']}"


uji("TC-21", "NFR-04", "Valid", "Memasukkan variasi imbuhan \"beribadah\", \"ibadah\", \"peribadatan\"",
    "Ketiganya menghasilkan himpunan ayat yang sama", tc21)


def tc22():
    pasangan = [("sholat", "salat"), ("rizki", "rezeki"), ("rahmat", "rahmah")]
    catatan, lulus = [], True
    for x, y in pasangan:
        a, b = mesin.cari(x, batas=None), mesin.cari(y, batas=None)
        ok = a["token"] == b["token"] and a["jumlah"] == b["jumlah"] > 0
        lulus = lulus and ok
        catatan.append(f"{x}/{y}={a['jumlah']}/{b['jumlah']}")
    return lulus, ", ".join(catatan)


uji("TC-22", "NFR-04", "Valid", "Memasukkan varian ejaan serapan Arab (sholat/salat, rizki/rezeki, rahmat/rahmah)",
    "Setiap pasangan varian menghasilkan ayat yang sama", tc22)


# --------------------------------------------------------------------------- #
# Ringkasan
# --------------------------------------------------------------------------- #
def cetak_laporan():
    lebar = 124
    print("\n" + "=" * lebar)
    print("LAPORAN PENGUJIAN BLACKBOX - SISTEM PENCARIAN AYAT AL-QUR'AN (SSQE)")
    print("=" * lebar)
    print(f"{'Kode':<8}{'Kebutuhan':<11}{'Kelas':<13}{'Skenario Uji':<70}{'Hasil':<13}{'Waktu (s)':>9}")
    print("-" * lebar)

    for k in kasus_uji:
        print(
            f"{k['kode']:<8}{k['kebutuhan']:<11}{k['kelas']:<13}{k['skenario'][:68]:<70}"
            f"{k['hasil']:<13}{k['durasi']:>9}"
        )

    print("-" * lebar)
    for k in kasus_uji:
        print(f"  {k['kode']}: {k['catatan']}")

    lulus = sum(1 for k in kasus_uji if k["hasil"] == "Valid")
    total = len(kasus_uji)
    print("-" * lebar)
    print(f"Kasus uji valid : {lulus} dari {total}")
    print(f"Persentase      : {lulus / total * 100:.2f}%")
    print("=" * lebar + "\n")

    return lulus == total


if __name__ == "__main__":
    berhasil = cetak_laporan()
    if "--json" in sys.argv:
        import json
        tujuan = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hasil_blackbox.json")
        with open(tujuan, "w", encoding="utf-8") as f:
            json.dump(kasus_uji, f, ensure_ascii=False, indent=2)
    sys.exit(0 if berhasil else 1)
