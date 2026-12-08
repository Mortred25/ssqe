"""
app.py
Antarmuka web sistem pencarian ayat Al-Qur'an berbasis kata kunci
dengan metode Search-Sort Quranic Extraction (SSQE).

Menjalankan aplikasi:
    python app.py
Kemudian buka http://127.0.0.1:5000 pada peramban.
"""

import re
from functools import lru_cache

from flask import Flask, abort, jsonify, render_template, request
from markupsafe import Markup, escape

from ssqe import SSQE
from ssqe.normalisasi import VARIAN
from ssqe.preprocessing import praproses

app = Flask(__name__)


@app.template_filter("angka_arab")
def angka_arab(nilai) -> str:
    """Mengubah angka Latin menjadi angka Arab-Indik untuk penanda ayat."""
    return str(nilai).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


@app.template_filter("ribuan")
def ribuan(nilai) -> str:
    """Format angka dengan pemisah ribuan gaya Indonesia (6.236)."""
    return f"{int(nilai):,}".replace(",", ".")

_POLA_KATA = re.compile(r"[A-Za-z]+")


@lru_cache(maxsize=50_000)
def _akar_kata(kata: str) -> tuple:
    """Token hasil praproses untuk satu kata (kosong bila stop word)."""
    return tuple(praproses(kata))


@app.template_filter("sorot_kata")
def sorot_kata(teks: str, token) -> Markup:
    """
    Menyorot kata pada terjemahan yang akar katanya cocok dengan token
    kata kunci, termasuk bentuk berimbuhan (mis. "bersabarlah" untuk "sabar").
    Kata dicocokkan dengan praproses yang sama seperti saat pencarian.
    """
    target = set(token or [])
    if not teks or not target:
        return Markup(escape(teks or ""))

    # Penyaring cepat sebelum stemming: akar kata (atau varian ejaannya)
    # hampir selalu muncul utuh di dalam kata berimbuhan, kecuali huruf
    # pertamanya yang dapat berubah (memukul -> pukul). Kata yang tidak
    # memuat potongan tersebut tidak perlu di-stem, sehingga render halaman
    # tetap cepat walaupun cache stemming masih kosong.
    potongan_akar = set()
    for t in target:
        for bentuk in [t] + [v for v, k in VARIAN.items() if k == t]:
            potongan_akar.add(bentuk[1:4] if len(bentuk) > 1 else bentuk)

    potongan = []
    posisi = 0
    for m in _POLA_KATA.finditer(teks):
        potongan.append(escape(teks[posisi:m.start()]))
        kata = m.group(0)
        kecil = kata.lower()
        if any(p in kecil for p in potongan_akar) and target.intersection(_akar_kata(kecil)):
            potongan.append(Markup("<mark>") + escape(kata) + Markup("</mark>"))
        else:
            potongan.append(escape(kata))
        posisi = m.end()
    potongan.append(escape(teks[posisi:]))
    return Markup("").join(potongan)


# Mesin dimuat sekali saat aplikasi dijalankan.
# Pembangunan indeks pertama kali memerlukan waktu beberapa menit,
# selanjutnya indeks dibaca dari berkas cache data/indeks.pkl
mesin = SSQE()

# Contoh kata kunci yang ditawarkan pada halaman awal
CONTOH_KUNCI = [
    "sabar", "riba", "salat", "zakat", "sedekah",
    "hari kiamat", "orang yang beriman", "menuntut ilmu",
    "berbakti kepada orang tua", "menepati janji",
]


@app.route("/", methods=["GET"])
def beranda():
    """Menampilkan halaman utama beserta hasil pencarian."""
    kata_kunci = request.args.get("q", "")
    algoritma = request.args.get("algo", "merge")

    if algoritma not in ("merge", "quick"):
        algoritma = "merge"

    hasil = None
    if kata_kunci or request.args.get("banding") == "1":
        hasil = mesin.cari(kata_kunci, algoritma=algoritma, batas=20,
                          bandingkan=request.args.get("banding") == "1")

    return render_template(
        "index.html",
        kata_kunci=kata_kunci,
        algoritma=algoritma,
        hasil=hasil,
        total_ayat=len(mesin.ayat),
        total_token=len(mesin.indeks),
        contoh=CONTOH_KUNCI,
    )


@app.route("/ayat/<int:surah>/<int:ayat>", methods=["GET"])
def detail_ayat(surah: int, ayat: int):
    """Menampilkan satu ayat beserta konteks ayat di sekitarnya."""
    target = mesin.ambil_ayat(surah, ayat)
    if target is None:
        abort(404)

    konteks = mesin.ambil_konteks(surah, ayat, jangkauan=3)
    semua = mesin.ambil_surah(surah)

    return render_template(
        "detail.html",
        target=target,
        konteks=konteks,
        jumlah_ayat=len(semua),
        kata_kunci=request.args.get("q", ""),
        algoritma=request.args.get("algo", "merge"),
    )


@app.route("/surah/<int:surah>", methods=["GET"])
def detail_surah(surah: int):
    """Menampilkan seluruh ayat pada satu surah."""
    daftar = mesin.ambil_surah(surah)
    if not daftar:
        abort(404)

    return render_template(
        "surah.html",
        daftar=daftar,
        surah=surah,
        nama=daftar[0]["surah_name"],
        sorot=request.args.get("ayat", type=int),
        kata_kunci=request.args.get("q", ""),
    )


@app.route("/daftar-surah", methods=["GET"])
def daftar_surah():
    """Menampilkan indeks 114 surah."""
    return render_template("daftar.html", surah=mesin.daftar_surah())


@app.route("/api/cari", methods=["GET"])
def api_cari():
    """Titik akhir JSON untuk keperluan pengujian dan integrasi."""
    kata_kunci = request.args.get("q", "")
    algoritma = request.args.get("algo", "merge")
    try:
        batas = int(request.args.get("limit", 20))
    except ValueError:
        batas = 20

    if algoritma not in ("merge", "quick"):
        algoritma = "merge"

    return jsonify(mesin.cari(kata_kunci, algoritma=algoritma, batas=batas))


@app.errorhandler(404)
def tidak_ditemukan(_):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
