"""Analisis dua algoritma terhadap kandidat yang sama, tanpa mengubah ranking."""
from collections import Counter
from statistics import median
from time import perf_counter_ns

from .sorting import ALGORITMA


def _ringkas(a):
    return {"rujukan": f'{a["surah"]}:{a["ayat"]}', "skor": a["skor"]}


def _id(a):
    return a["surah"], a["ayat"]


def analisis_sorting(data, ulangan=5):
    """Median waktu sorting saja; statistik dan jejak diukur terpisah."""
    waktu = {nama: [] for nama in ALGORITMA}
    for i in range(ulangan):
        # Gilir urutan eksekusi untuk mengurangi bias urutan pengukuran.
        nama_algo = list(ALGORITMA) if i % 2 == 0 else list(reversed(ALGORITMA))
        for nama in nama_algo:
            mulai = perf_counter_ns()
            ALGORITMA[nama](data)
            waktu[nama].append((perf_counter_ns() - mulai) / 1_000_000)

    hasil, metrik, jejak = {}, {}, {}
    sampel = data[:8]
    for nama, fungsi in ALGORITMA.items():
        statistik = dict(banding=0, bagi=0, gabung=0, partisi=0, tukar=0)
        hasil[nama] = fungsi(data, statistik=statistik)
        metrik[nama] = {**statistik, "ms": median(waktu[nama])}
        langkah = []

        def catat(judul, kelompok, pivot):
            langkah.append({"judul": judul,
                            "kelompok": [[_ringkas(a) for a in grup] for grup in kelompok],
                            "pivot": _ringkas(pivot)["rujukan"] if pivot is not None else None})

        catat("Data awal sampel", [sampel], None)
        akhir = fungsi(sampel, jejak=catat)
        catat("Hasil akhir sampel", [akhir], None)
        jejak[nama] = langkah

    posisi_quick = {_id(a): i for i, a in enumerate(hasil["quick"])}
    beda = []
    for i, a in enumerate(hasil["merge"]):
        j = posisi_quick[_id(a)]
        if i != j:
            beda.append({**_ringkas(a), "merge": i + 1, "quick": j + 1})
    skor = Counter(a["skor"] for a in data)
    return {"jumlah": len(data), "ulangan": ulangan, "metrik": metrik,
            "skor_sama": [a["skor"] for a in hasil["merge"]] == [a["skor"] for a in hasil["quick"]],
            "ayat_sama": {_id(a) for a in hasil["merge"]} == {_id(a) for a in hasil["quick"]},
            "jumlah_ikat": sum(n for n in skor.values() if n > 1),
            "jumlah_beda": len(beda), "contoh_beda": beda[:8],
            "sampel": len(sampel), "jejak": jejak}
