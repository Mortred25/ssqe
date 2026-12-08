"""
engine.py
Inti metode Search-Sort Quranic Extraction (SSQE).

Alur kerja lengkap:
    1. Pengguna memasukkan kata kunci
    2. Kata kunci diproses (tokenisasi, stop word removal, stemming)
    3. Full-text matching terhadap indeks token seluruh ayat
    4. Ayat yang cocok dikumpulkan sebagai kandidat
    5. Setiap kandidat diberi skor relevansi dengan TF-IDF
    6. Kandidat diurutkan menurun dengan Merge Sort / Quick Sort
    7. Hasil dikembalikan beserta nomor surah dan nomor ayat
"""

import json
import math
import os
import pickle
import time
from collections import defaultdict
from typing import Dict, List, Optional

from .preprocessing import praproses
from .sorting import urutkan

_DIR = os.path.dirname(os.path.abspath(__file__))
PATH_KORPUS = os.path.join(_DIR, "..", "data", "quran_id.json")
PATH_INDEKS = os.path.join(_DIR, "..", "data", "indeks.pkl")


class SSQE:
    """Mesin pencarian ayat Al-Qur'an berbasis kata kunci."""

    def __init__(self, path_korpus: str = PATH_KORPUS, path_indeks: str = PATH_INDEKS):
        self.path_korpus = path_korpus
        self.path_indeks = path_indeks

        self.ayat: List[Dict] = []
        self.indeks: Dict[str, Dict[int, int]] = {}   # token -> {doc_id: frekuensi}
        self.panjang_dok: Dict[int, int] = {}          # doc_id -> jumlah token
        self.idf: Dict[str, float] = {}

        self._muat_korpus()
        self._siapkan_indeks()

    # ------------------------------------------------------------------ #
    # Persiapan data
    # ------------------------------------------------------------------ #
    def _muat_korpus(self) -> None:
        if not os.path.exists(self.path_korpus):
            raise FileNotFoundError(
                f"Korpus tidak ditemukan di {self.path_korpus}. "
                "Jalankan terlebih dahulu: python scripts/build_corpus.py"
            )
        with open(self.path_korpus, encoding="utf-8") as f:
            self.ayat = json.load(f)

        # Indeks bantu untuk penelusuran ayat per surah
        self._per_surah: Dict[int, List[Dict]] = defaultdict(list)
        for a in self.ayat:
            self._per_surah[a["surah"]].append(a)
        for daftar in self._per_surah.values():
            daftar.sort(key=lambda x: x["ayat"])

    # ------------------------------------------------------------------ #
    # Penelusuran ayat (untuk halaman detail)
    # ------------------------------------------------------------------ #
    def ambil_surah(self, surah: int) -> List[Dict]:
        """Mengembalikan seluruh ayat pada satu surah, terurut."""
        return self._per_surah.get(surah, [])

    def daftar_surah(self) -> List[Dict]:
        """Mengembalikan ringkasan seluruh 114 surah."""
        ringkasan = []
        for nomor in sorted(self._per_surah):
            daftar = self._per_surah[nomor]
            ringkasan.append(
                {
                    "surah": nomor,
                    "surah_name": daftar[0]["surah_name"],
                    "surah_arab": daftar[0].get("surah_arab", ""),
                    "jumlah_ayat": len(daftar),
                }
            )
        return ringkasan

    def ambil_ayat(self, surah: int, ayat: int) -> Optional[Dict]:
        """Mengembalikan satu ayat tertentu, atau None bila tidak ada."""
        for a in self._per_surah.get(surah, []):
            if a["ayat"] == ayat:
                return a
        return None

    def ambil_konteks(self, surah: int, ayat: int, jangkauan: int = 2) -> List[Dict]:
        """
        Mengembalikan ayat yang dituju beserta beberapa ayat sebelum dan
        sesudahnya, agar pengguna dapat membaca konteks bacaannya.
        """
        daftar = self._per_surah.get(surah, [])
        for i, a in enumerate(daftar):
            if a["ayat"] == ayat:
                awal = max(0, i - jangkauan)
                akhir = min(len(daftar), i + jangkauan + 1)
                return daftar[awal:akhir]
        return []

    def _siapkan_indeks(self) -> None:
        """Memuat indeks dari cache, atau membangunnya bila belum ada."""
        if os.path.exists(self.path_indeks):
            with open(self.path_indeks, "rb") as f:
                simpanan = pickle.load(f)
            if simpanan.get("jumlah_ayat") == len(self.ayat):
                self.indeks = simpanan["indeks"]
                self.panjang_dok = simpanan["panjang_dok"]
                self.idf = simpanan["idf"]
                return
        self.bangun_indeks()

    def bangun_indeks(self) -> None:
        """
        Membangun inverted index dari seluruh ayat dalam korpus.

        Indeks memetakan setiap token hasil stemming ke daftar ayat yang
        memuatnya beserta frekuensi kemunculannya, sehingga pencarian tidak
        perlu memindai 6.236 ayat satu per satu (linear search).
        """
        indeks: Dict[str, Dict[int, int]] = defaultdict(dict)
        panjang_dok: Dict[int, int] = {}

        for dokumen in self.ayat:
            token = praproses(dokumen["teks"])
            panjang_dok[dokumen["id"]] = len(token)

            frekuensi: Dict[str, int] = defaultdict(int)
            for t in token:
                frekuensi[t] += 1

            for t, f in frekuensi.items():
                indeks[t][dokumen["id"]] = f

        n = len(self.ayat)
        self.indeks = dict(indeks)
        self.panjang_dok = panjang_dok
        self.idf = {t: math.log(n / len(posting)) for t, posting in self.indeks.items()}

        os.makedirs(os.path.dirname(self.path_indeks), exist_ok=True)
        with open(self.path_indeks, "wb") as f:
            pickle.dump(
                {
                    "jumlah_ayat": n,
                    "indeks": self.indeks,
                    "panjang_dok": self.panjang_dok,
                    "idf": self.idf,
                },
                f,
            )

    # ------------------------------------------------------------------ #
    # Modul Search
    # ------------------------------------------------------------------ #
    def _cari_kandidat(self, token_kunci: List[str]) -> Dict[int, Dict[str, int]]:
        """
        Full-text matching: mengumpulkan seluruh ayat yang memuat minimal
        satu token kata kunci beserta frekuensi tiap token pada ayat itu.
        """
        kandidat: Dict[int, Dict[str, int]] = defaultdict(dict)
        for t in token_kunci:
            for doc_id, frekuensi in self.indeks.get(t, {}).items():
                kandidat[doc_id][t] = frekuensi
        return kandidat

    # ------------------------------------------------------------------ #
    # Modul Sort - perhitungan skor
    # ------------------------------------------------------------------ #
    def _hitung_skor(self, kecocokan: Dict[str, int], doc_id: int, jumlah_kunci: int) -> float:
        """
        Skor(t,d) = TF(t,d) x IDF(t)

        TF dinormalisasi terhadap panjang ayat agar ayat panjang tidak
        otomatis unggul, dan diberi bonus proporsional terhadap jumlah
        token kata kunci yang berhasil dicocokkan pada ayat tersebut.
        """
        panjang = max(self.panjang_dok.get(doc_id, 1), 1)
        skor = 0.0

        for t, frekuensi in kecocokan.items():
            tf = frekuensi / panjang
            skor += tf * self.idf.get(t, 0.0)

        cakupan = len(kecocokan) / jumlah_kunci if jumlah_kunci else 0
        return skor * (1 + cakupan)

    # ------------------------------------------------------------------ #
    # Alur lengkap SSQE
    # ------------------------------------------------------------------ #
    def cari(
        self,
        kata_kunci: str,
        algoritma: str = "merge",
        batas: Optional[int] = 20,
        bandingkan: bool = False,
    ) -> Dict:
        """
        Menjalankan pencarian lengkap sesuai metode SSQE.

        Mengembalikan dictionary berisi:
            query        - kata kunci asli
            token        - token hasil pra-pemrosesan
            jumlah       - total ayat yang cocok
            waktu        - waktu proses dalam detik
            algoritma    - algoritma pengurutan yang dipakai
            hasil        - daftar ayat terurut menurun berdasarkan skor
        """
        mulai = time.perf_counter()

        kerangka = {
            "query": kata_kunci,
            "token": [],
            "jumlah": 0,
            "waktu": 0.0,
            "algoritma": algoritma,
            "hasil": [],
            "pesan": "",
        }

        # Validasi masukan
        if kata_kunci is None or not kata_kunci.strip():
            kerangka["pesan"] = "Kata kunci tidak boleh kosong."
            kerangka["waktu"] = round(time.perf_counter() - mulai, 4)
            return kerangka

        # Tahap 2: pra-pemrosesan kata kunci
        token_kunci = praproses(kata_kunci)
        kerangka["token"] = token_kunci

        if not token_kunci:
            kerangka["pesan"] = (
                "Kata kunci tidak mengandung kata bermakna yang dapat dicari."
            )
            kerangka["waktu"] = round(time.perf_counter() - mulai, 4)
            return kerangka

        # Tahap 3 dan 4: full-text matching dan pengumpulan kandidat
        kandidat = self._cari_kandidat(token_kunci)

        if not kandidat:
            kerangka["pesan"] = "Tidak ditemukan ayat yang sesuai dengan kata kunci."
            kerangka["waktu"] = round(time.perf_counter() - mulai, 4)
            return kerangka

        # Tahap 5: pembobotan TF-IDF
        peta_ayat = {a["id"]: a for a in self.ayat}
        berskor = []
        for doc_id, kecocokan in kandidat.items():
            dokumen = peta_ayat[doc_id]
            berskor.append(
                {
                    "surah": dokumen["surah"],
                    "surah_name": dokumen["surah_name"],
                    "ayat": dokumen["ayat"],
                    "arab": dokumen.get("arab", ""),
                    "teks": dokumen["teks"],
                    "skor": round(self._hitung_skor(kecocokan, doc_id, len(token_kunci)), 6),
                    "kata_cocok": sorted(kecocokan.keys()),
                }
            )

        # Tahap 6: pengurutan menurun dengan Merge Sort / Quick Sort
        terurut = urutkan(berskor, algoritma=algoritma)

        kerangka["jumlah"] = len(terurut)
        kerangka["hasil"] = terurut[:batas] if batas else terurut
        kerangka["waktu"] = round(time.perf_counter() - mulai, 4)
        if bandingkan:
            from .perbandingan import analisis_sorting
            kerangka["perbandingan"] = analisis_sorting(berskor)
        return kerangka
