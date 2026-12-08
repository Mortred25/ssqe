"""
normalisasi.py
Normalisasi varian ejaan serapan Arab pada korpus terjemahan Al-Qur'an.

Latar belakang:
    Stemmer Bahasa Indonesia umum (Sastrawi) bekerja pada morfologi
    Bahasa Indonesia dan tidak mengenali bahwa pasangan kata serapan Arab
    seperti "ibadat" dan "ibadah", atau "rahmat" dan "rahmah", merujuk
    pada akar makna yang sama. Akibatnya kata kunci "peribadatan"
    tereduksi menjadi "ibadat" dan gagal dicocokkan dengan ayat yang
    memuat "beribadah" yang tereduksi menjadi "ibadah".

    Lapisan normalisasi ini diterapkan setelah proses stemming untuk
    menyatukan varian tersebut ke satu bentuk kanonik, sehingga cakupan
    (recall) pencarian meningkat tanpa mengorbankan presisi.

Penambahan varian baru cukup dilakukan pada kamus VARIAN di bawah.
"""

from typing import Dict, List

# Pemetaan varian -> bentuk kanonik
VARIAN: Dict[str, str] = {
    # akhiran -at / -ah pada serapan Arab
    "ibadat": "ibadah",
    "rahmat": "rahmah",
    "hikmat": "hikmah",
    "sunat": "sunah",
    "sunnat": "sunah",
    "sunnah": "sunah",
    "nikmat": "nikmah",
    "amanat": "amanah",
    "berkat": "berkah",
    "syariat": "syariah",
    "musyawarat": "musyawarah",
    "jamaat": "jamaah",
    "makrifat": "makrifah",
    # varian penulisan umum
    "shalat": "salat",
    "sholat": "salat",
    "solat": "salat",
    "sholeh": "saleh",
    "soleh": "saleh",
    "shodaqoh": "sedekah",
    "sedekat": "sedekah",
    "zakah": "zakat",
    "quran": "alquran",
    "qur": "alquran",
    "kuran": "alquran",
    "alquran": "alquran",
    "azab": "azab",
    "adzab": "azab",
    "kiamah": "kiamat",
    "taubat": "tobat",
    "taqwa": "takwa",
    "tawakkal": "tawakal",
    "rezeki": "rezeki",
    "rizki": "rezeki",
    "rejeki": "rezeki",
    "syaitan": "setan",
    "syetan": "setan",
    "iblis": "iblis",
    "nabiyullah": "nabi",
    "rasulullah": "rasul",
    "mukmin": "iman",
    "mukminin": "iman",
    "kafirun": "kafir",
    "musyrik": "syirik",
    "munafik": "nifak",
}


def normalisasi_kata(kata: str) -> str:
    """Mengembalikan bentuk kanonik dari satu kata."""
    return VARIAN.get(kata, kata)


def normalisasi(token: List[str]) -> List[str]:
    """Menerapkan normalisasi varian pada seluruh token."""
    return [normalisasi_kata(t) for t in token]
