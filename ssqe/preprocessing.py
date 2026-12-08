"""
preprocessing.py
Tahap pra-pemrosesan teks pada Modul Search metode SSQE.

Urutan proses (sesuai Bab III proposal):
    1. Case folding      - menyeragamkan huruf menjadi huruf kecil
    2. Tokenisasi        - memecah teks menjadi token kata
    3. Penghapusan stop word
    4. Stemming          - mereduksi kata ke bentuk akar
    5. Normalisasi varian - menyatukan varian ejaan serapan Arab

Catatan implementasi:
    NLTK tidak menyediakan stemmer untuk Bahasa Indonesia, sehingga
    proses stemming dan penyaringan stop word menggunakan pustaka
    Sastrawi yang dirancang khusus untuk morfologi Bahasa Indonesia.

    Tahap normalisasi varian merupakan penyesuaian khusus domain
    (lihat normalisasi.py) karena stemmer umum tidak mengenali kesamaan
    makna pasangan serapan Arab seperti "ibadat" dan "ibadah".
"""

import re
from functools import lru_cache
from typing import List

from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

from .normalisasi import normalisasi

# Inisialisasi sekali di tingkat modul (pembuatan objek relatif mahal)
_stemmer = StemmerFactory().create_stemmer()
_stopwords = set(StopWordRemoverFactory().get_stop_words())

# Pola token: hanya urutan huruf (angka dan tanda baca diabaikan)
_POLA_TOKEN = re.compile(r"[a-z]+")


def case_folding(teks: str) -> str:
    """Mengubah seluruh teks menjadi huruf kecil."""
    return teks.lower()


def tokenisasi(teks: str) -> List[str]:
    """Memecah teks menjadi daftar token kata."""
    return _POLA_TOKEN.findall(case_folding(teks))


def hapus_stopword(token: List[str]) -> List[str]:
    """Menghapus kata umum yang tidak bermakna dalam pencarian."""
    return [t for t in token if t not in _stopwords]


@lru_cache(maxsize=200_000)
def _stem_kata(kata: str) -> str:
    """Stemming satu kata, hasilnya di-cache agar proses indexing cepat."""
    return _stemmer.stem(kata)


def stemming(token: List[str]) -> List[str]:
    """Mereduksi setiap token ke bentuk akar katanya."""
    hasil = []
    for t in token:
        akar = _stem_kata(t)
        if akar:
            hasil.append(akar)
    return hasil


def praproses(teks: str) -> List[str]:
    """
    Menjalankan seluruh rangkaian pra-pemrosesan.

    >>> praproses("Orang-orang yang beribadah kepada Tuhannya")
    ['orang', 'ibadah', 'tuhan']
    """
    token = tokenisasi(teks)
    token = hapus_stopword(token)
    token = stemming(token)
    token = hapus_stopword(token)  # stemming dapat memunculkan stop word baru
    token = normalisasi(token)
    return token
