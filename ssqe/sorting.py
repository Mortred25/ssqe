"""
sorting.py
Modul Sort pada metode SSQE.

Berisi implementasi manual algoritma Merge Sort dan Quick Sort untuk
mengurutkan daftar ayat kandidat secara menurun (descending) berdasarkan
skor relevansi TF-IDF.

Implementasi ditulis manual (tidak memakai sorted() bawaan Python) karena
algoritma pengurutan merupakan bagian dari metode yang diteliti dan
kompleksitasnya perlu dapat diamati secara langsung.

Kompleksitas waktu:
    Merge Sort : O(n log n) pada kasus terbaik, rata-rata, dan terburuk
    Quick Sort : O(n log n) rata-rata, O(n^2) pada kasus terburuk
"""

from typing import Any, Callable, List

# Kunci pengurutan default: skor relevansi
_KUNCI_DEFAULT: Callable[[Any], float] = lambda item: item["skor"]


# --------------------------------------------------------------------------- #
# Merge Sort
# --------------------------------------------------------------------------- #
def merge_sort(data: List[Any], kunci: Callable = _KUNCI_DEFAULT, statistik=None, jejak=None) -> List[Any]:
    """
    Mengurutkan data secara menurun dengan strategi divide and conquer.

    Daftar dibagi dua secara rekursif sampai setiap bagian berisi satu
    elemen, kemudian digabungkan kembali dalam urutan yang benar.
    """
    if len(data) <= 1:
        return data[:]

    tengah = len(data) // 2
    if statistik is not None:
        statistik["bagi"] += 1
    if jejak is not None:
        jejak("Bagi menjadi dua bagian", [data[:tengah], data[tengah:]], None)
    kiri = merge_sort(data[:tengah], kunci, statistik, jejak)
    kanan = merge_sort(data[tengah:], kunci, statistik, jejak)
    hasil = _merge(kiri, kanan, kunci, statistik)
    if jejak is not None:
        jejak("Gabungkan bagian secara menurun", [hasil], None)
    return hasil


def _merge(kiri: List[Any], kanan: List[Any], kunci: Callable, statistik=None) -> List[Any]:
    """Menggabungkan dua sublist terurut menjadi satu list terurut menurun."""
    hasil = []
    i = j = 0

    if statistik is not None:
        statistik["gabung"] += 1
    while i < len(kiri) and j < len(kanan):
        if statistik is not None:
            statistik["banding"] += 1
        if kunci(kiri[i]) >= kunci(kanan[j]):
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1

    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


# --------------------------------------------------------------------------- #
# Quick Sort
# --------------------------------------------------------------------------- #
def quick_sort(data: List[Any], kunci: Callable = _KUNCI_DEFAULT, statistik=None, jejak=None) -> List[Any]:
    """
    Mengurutkan data secara menurun dengan pemilihan pivot dan partisi.

    Pivot dipilih dengan metode median of three untuk menekan kemungkinan
    terjadinya kasus terburuk O(n^2) pada data yang sudah hampir terurut.
    Implementasi iteratif dengan tumpukan eksplisit dipakai agar tidak
    menabrak batas kedalaman rekursi Python pada data berukuran besar.
    """
    hasil = data[:]
    tumpukan = [(0, len(hasil) - 1)]

    while tumpukan:
        awal, akhir = tumpukan.pop()
        if awal >= akhir:
            continue

        batas = _partisi(hasil, awal, akhir, kunci, statistik, jejak)
        tumpukan.append((awal, batas - 1))
        tumpukan.append((batas + 1, akhir))

    return hasil


def _pilih_pivot(data: List[Any], awal: int, akhir: int, kunci: Callable) -> int:
    """Memilih indeks pivot menggunakan metode median of three."""
    tengah = (awal + akhir) // 2
    kandidat = sorted([awal, tengah, akhir], key=lambda idx: kunci(data[idx]))
    return kandidat[1]


def _partisi(data: List[Any], awal: int, akhir: int, kunci: Callable, statistik=None, jejak=None) -> int:
    """
    Menempatkan pivot pada posisi akhirnya: elemen dengan skor lebih besar
    berada di sebelah kiri pivot, yang lebih kecil di sebelah kanan.
    """
    idx_pivot = _pilih_pivot(data, awal, akhir, kunci)
    if statistik is not None:
        statistik["partisi"] += 1
        statistik["tukar"] += int(idx_pivot != akhir)
    if jejak is not None:
        jejak("Pilih pivot (median of three)", [data[awal:akhir+1]], data[idx_pivot])
    data[idx_pivot], data[akhir] = data[akhir], data[idx_pivot]

    nilai_pivot = kunci(data[akhir])
    batas = awal

    for i in range(awal, akhir):
        if statistik is not None:
            statistik["banding"] += 1
        if kunci(data[i]) > nilai_pivot:
            if statistik is not None:
                statistik["tukar"] += int(i != batas)
            data[i], data[batas] = data[batas], data[i]
            batas += 1

    if statistik is not None:
        statistik["tukar"] += int(batas != akhir)
    data[batas], data[akhir] = data[akhir], data[batas]
    if jejak is not None:
        jejak("Partisi: skor > pivot | pivot | skor ≤ pivot",
              [data[awal:batas], [data[batas]], data[batas+1:akhir+1]], data[batas])
    return batas


# --------------------------------------------------------------------------- #
# Pemilih algoritma
# --------------------------------------------------------------------------- #
ALGORITMA = {
    "merge": merge_sort,
    "quick": quick_sort,
}


def urutkan(data: List[Any], algoritma: str = "merge", kunci: Callable = _KUNCI_DEFAULT) -> List[Any]:
    """Menjalankan algoritma pengurutan sesuai nama yang diberikan."""
    if algoritma not in ALGORITMA:
        raise ValueError(
            f"Algoritma '{algoritma}' tidak dikenal. Pilihan: {list(ALGORITMA)}"
        )
    return ALGORITMA[algoritma](data, kunci)
