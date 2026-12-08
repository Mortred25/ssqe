"""
benchmark_sorting.py
Membandingkan waktu eksekusi Merge Sort dan Quick Sort pada data skor
relevansi hasil pencarian. Keluaran dapat dilampirkan sebagai bukti
empiris pada bab hasil dan pembahasan.

Penggunaan:
    python scripts/benchmark_sorting.py
"""

import os
import random
import statistics
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ssqe.sorting import merge_sort, quick_sort  # noqa: E402

UKURAN = [100, 500, 1000, 2500, 5000, 6236]
PENGULANGAN = 5


def data_acak(n: int):
    return [{"skor": random.random()} for _ in range(n)]


def data_terurut(n: int):
    return [{"skor": i / n} for i in range(n, 0, -1)]


def ukur(fungsi, data) -> float:
    mulai = time.perf_counter()
    fungsi(data)
    return (time.perf_counter() - mulai) * 1000  # milidetik


def jalankan(nama_kasus: str, pembuat) -> None:
    print(f"\nKasus data: {nama_kasus}")
    print(f"{'n':>8}{'Merge Sort (ms)':>20}{'Quick Sort (ms)':>20}{'Selisih':>14}")
    print("-" * 62)

    for n in UKURAN:
        data = pembuat(n)
        waktu_merge = statistics.mean(ukur(merge_sort, data) for _ in range(PENGULANGAN))
        waktu_quick = statistics.mean(ukur(quick_sort, data) for _ in range(PENGULANGAN))
        lebih_cepat = "Quick" if waktu_quick < waktu_merge else "Merge"
        print(f"{n:>8}{waktu_merge:>20.3f}{waktu_quick:>20.3f}{lebih_cepat:>14}")


if __name__ == "__main__":
    random.seed(42)
    print("=" * 62)
    print("PERBANDINGAN KINERJA ALGORITMA PENGURUTAN PADA MODUL SORT SSQE")
    print(f"Rata-rata dari {PENGULANGAN} kali pengulangan")
    print("=" * 62)

    jalankan("skor acak", data_acak)
    jalankan("skor sudah terurut menurun (kasus terburuk quick sort)", data_terurut)

    print("\nCatatan: Merge Sort stabil pada O(n log n) untuk semua kasus,")
    print("sedangkan Quick Sort bergantung pada pemilihan pivot.\n")
