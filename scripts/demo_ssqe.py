"""
demo_ssqe.py
Menampilkan cara kerja metode SSQE langkah demi langkah di terminal.

Skrip ini TIDAK membuat algoritma baru. Setiap tahap memanggil fungsi asli
dari modul ssqe (preprocessing, engine, sorting), lalu mencetak apa yang
terjadi di dalamnya, sehingga alur Searching dan Sorting dapat diamati saat
bimbingan atau sidang.

Penggunaan (dari folder proyek):
    python scripts/demo_ssqe.py                     -> contoh "zaitun"
    python scripts/demo_ssqe.py "riba"
    python scripts/demo_ssqe.py "menuntut ilmu" --algo quick
    python scripts/demo_ssqe.py "sabar" --algo merge --tampil 10

Jejak (trace) pengurutan hanya dicetak lengkap bila kandidat <= --maks-trace
(bawaan 12) agar layar tidak penuh. Di atas itu hanya ringkasannya.
"""

import argparse
import math
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ssqe.engine import SSQE                                   # noqa: E402
from ssqe import sorting                                       # noqa: E402
from ssqe.preprocessing import (                               # noqa: E402
    case_folding, tokenisasi, hapus_stopword, stemming, praproses,
)
from ssqe.normalisasi import normalisasi                       # noqa: E402

GARIS = "=" * 78


def judul(teks):
    print(f"\n{GARIS}\n  {teks}\n{GARIS}")


def label(item):
    return f"{item['surah']}:{item['ayat']}"


def fmt(daftar):
    """Format daftar ayat kandidat: [skor (surah:ayat), ...]."""
    return "[" + ", ".join(f"{d['skor']:.3f} ({label(d)})" for d in daftar) + "]"


# --------------------------------------------------------------------------- #
# Merge Sort dengan jejak. Strukturnya sama persis dengan sorting.merge_sort,
# dan proses penggabungannya memanggil fungsi asli sorting._merge.
# --------------------------------------------------------------------------- #
def merge_sort_trace(data, kunci, tingkat=0, cetak=True):
    ind = "    " * tingkat
    if len(data) <= 1:
        if cetak:
            print(f"{ind}elemen tunggal {fmt(data)}")
        return data[:]
    tengah = len(data) // 2
    if cetak:
        print(f"{ind}BAGI   {fmt(data)}")
        print(f"{ind}       -> kiri {len(data[:tengah])} elemen, kanan {len(data[tengah:])} elemen")
    kiri = merge_sort_trace(data[:tengah], kunci, tingkat + 1, cetak)
    kanan = merge_sort_trace(data[tengah:], kunci, tingkat + 1, cetak)
    hasil = sorting._merge(kiri, kanan, kunci)               # fungsi asli
    if cetak:
        print(f"{ind}GABUNG {fmt(kiri)} + {fmt(kanan)}")
        print(f"{ind}    =  {fmt(hasil)}")
    return hasil


# --------------------------------------------------------------------------- #
# Quick Sort dengan jejak. Strukturnya sama persis dengan sorting.quick_sort,
# dan pemilihan pivot serta partisinya memanggil fungsi asli
# sorting._pilih_pivot dan sorting._partisi.
# --------------------------------------------------------------------------- #
def quick_sort_trace(data, kunci, cetak=True):
    hasil = data[:]
    tumpukan = [(0, len(hasil) - 1)]
    langkah = 0
    while tumpukan:
        awal, akhir = tumpukan.pop()
        if awal >= akhir:
            continue
        langkah += 1
        tengah = (awal + akhir) // 2
        tiga = (kunci(hasil[awal]), kunci(hasil[tengah]), kunci(hasil[akhir]))
        idx_pivot = sorting._pilih_pivot(hasil, awal, akhir, kunci)   # fungsi asli
        nilai_pivot = kunci(hasil[idx_pivot])
        batas = sorting._partisi(hasil, awal, akhir, kunci)           # fungsi asli
        if cetak:
            print(f"Langkah {langkah}: rentang indeks {awal}-{akhir}")
            print(f"   pivot = median dari ({tiga[0]:.3f}, {tiga[1]:.3f}, {tiga[2]:.3f}) = {nilai_pivot:.3f}")
            print(f"   setelah partisi, pivot berada di indeks {batas} (posisi akhirnya)")
            print(f"   {fmt(hasil)}")
        tumpukan.append((awal, batas - 1))
        tumpukan.append((batas + 1, akhir))
    return hasil, langkah


def main():
    ap = argparse.ArgumentParser(description="Demo langkah demi langkah metode SSQE")
    ap.add_argument("kata_kunci", nargs="?", default="zaitun")
    ap.add_argument("--algo", choices=["merge", "quick", "keduanya"], default="keduanya")
    ap.add_argument("--tampil", type=int, default=7, help="jumlah hasil akhir yang dicetak")
    ap.add_argument("--maks-trace", type=int, default=12, help="batas kandidat untuk jejak lengkap")
    args = ap.parse_args()

    print("Memuat korpus dan inverted index ...")
    mesin = SSQE()
    peta = {a["id"]: a for a in mesin.ayat}
    N = len(mesin.ayat)

    # ------------------------------------------------------------------ #
    judul("TAHAP 1  PRAPROSES KATA KUNCI  (ssqe/preprocessing.py)")
    q = args.kata_kunci
    print(f"Masukan                 : \"{q}\"")
    print(f"Case folding            : \"{case_folding(q)}\"")
    t1 = tokenisasi(q);        print(f"Tokenisasi              : {t1}")
    t2 = hapus_stopword(t1);   print(f"Hapus stop word         : {t2}")
    t3 = stemming(t2);         print(f"Stemming (Sastrawi)     : {t3}")
    t4 = hapus_stopword(t3);   print(f"Hapus stop word (ulang) : {t4}")
    token = normalisasi(t4);   print(f"Normalisasi varian      : {token}")
    assert token == praproses(q)
    if not token:
        print("\nTidak ada token bermakna yang dapat dicari.")
        return

    # ------------------------------------------------------------------ #
    judul("TAHAP 2  SEARCHING DENGAN INVERTED INDEX  (engine._cari_kandidat)")
    print(f"Inverted index berisi {len(mesin.indeks)} token unik dari {N} ayat.")
    print("Sistem TIDAK membaca 6.236 ayat satu per satu, tetapi langsung membuka")
    print("baris token pada indeks (posting list).\n")
    for t in token:
        posting = mesin.indeks.get(t, {})
        contoh = ", ".join(f"{peta[d]['surah']}:{peta[d]['ayat']}(tf={f})"
                           for d, f in sorted(posting.items())[:8])
        lebih = " ..." if len(posting) > 8 else ""
        print(f"  token \"{t}\" -> {len(posting)} ayat: {contoh}{lebih}")
    kandidat = mesin._cari_kandidat(token)                     # fungsi asli
    if not kandidat:
        print("\nTidak ditemukan ayat yang memuat kata kunci.")
        return
    print(f"\nKandidat (gabungan semua token, operasi OR): {len(kandidat)} ayat")
    print("Urutan kandidat masih urutan MUSHAF, belum urutan relevansi.")

    # ------------------------------------------------------------------ #
    judul("TAHAP 3  SKOR RELEVANSI TF-IDF  (engine._hitung_skor)")
    print("Skor(d) = [ jumlah( tf(t,d)/|d| x idf(t) ) ] x (1 + cakupan)")
    print(f"idf(t)  = ln(N / df(t)),  N = {N}\n")
    for t in token:
        if t in mesin.idf:
            df = len(mesin.indeks[t])
            print(f"  idf(\"{t}\") = ln({N} / {df}) = {mesin.idf[t]:.3f}")
    berskor = []
    for doc_id in sorted(kandidat):                            # urutan mushaf
        kec = kandidat[doc_id]
        skor = round(mesin._hitung_skor(kec, doc_id, len(token)), 6)   # fungsi asli
        a = peta[doc_id]
        berskor.append({"surah": a["surah"], "ayat": a["ayat"], "surah_name": a["surah_name"],
                        "teks": a["teks"], "skor": skor, "panjang": mesin.panjang_dok[doc_id],
                        "cocok": kec})
    if len(berskor) <= args.maks_trace:
        print(f"\n  {'Ayat':<8}{'|d|':>5}  {'token cocok (tf)':<26}{'cakupan':>8}{'skor':>9}")
        for b in berskor:
            cocok = ", ".join(f"{t}({f})" for t, f in b["cocok"].items())
            cak = len(b["cocok"]) / len(token)
            print(f"  {label(b):<8}{b['panjang']:>5}  {cocok:<26}{cak:>8.2f}{b['skor']:>9.3f}")
    else:
        print(f"\n  {len(berskor)} kandidat diberi skor (tabel tidak dicetak karena terlalu panjang).")

    kunci = lambda x: x["skor"]
    cetak = len(berskor) <= args.maks_trace

    # ------------------------------------------------------------------ #
    hasil_akhir = None
    if args.algo in ("merge", "keduanya"):
        judul("TAHAP 4a  SORTING DENGAN MERGE SORT  (sorting.merge_sort)")
        print("Data awal (urutan mushaf):", fmt(berskor) if cetak else f"{len(berskor)} elemen")
        print()
        t0 = time.perf_counter()
        hm = merge_sort_trace(berskor, kunci, cetak=cetak)
        dt = (time.perf_counter() - t0) * 1000
        assert [x["skor"] for x in hm] == [x["skor"] for x in sorting.merge_sort(berskor, kunci)]
        print(f"\nSelesai. Hasil identik dengan sorting.merge_sort(). ({dt:.2f} ms termasuk mencetak)")
        hasil_akhir = hm

    if args.algo in ("quick", "keduanya"):
        judul("TAHAP 4b  SORTING DENGAN QUICK SORT  (sorting.quick_sort)")
        print("Data awal (urutan mushaf):", fmt(berskor) if cetak else f"{len(berskor)} elemen")
        print()
        hq, n_langkah = quick_sort_trace(berskor, kunci, cetak=cetak)
        assert [x["skor"] for x in hq] == [x["skor"] for x in sorting.quick_sort(berskor, kunci)]
        print(f"\nSelesai dalam {n_langkah} langkah partisi. Hasil identik dengan sorting.quick_sort().")
        if hasil_akhir is not None:
            sama_skor = [x["skor"] for x in hasil_akhir] == [x["skor"] for x in hq]
            sama_ayat = [label(x) for x in hasil_akhir] == [label(x) for x in hq]
            print(f"Urutan skor Merge Sort vs Quick Sort sama : {sama_skor}")
            print(f"Urutan ayat Merge Sort vs Quick Sort sama : {sama_ayat}"
                  + ("" if sama_ayat else "  (beda pada ayat yang skornya sama; Quick Sort tidak stabil)"))
        hasil_akhir = hasil_akhir or hq

    # ------------------------------------------------------------------ #
    judul("TAHAP 5  HASIL AKHIR (urutan relevansi)")
    for i, a in enumerate(hasil_akhir[:args.tampil], 1):
        teks = a["teks"] if len(a["teks"]) <= 90 else a["teks"][:87] + "..."
        print(f"{i:>2}. QS {a['surah_name']} [{label(a)}]  skor {a['skor']:.3f}")
        print(f"    {teks}")

    # cek konsistensi dengan alur lengkap engine.cari()
    algo = "quick" if args.algo == "quick" else "merge"
    resmi = mesin.cari(q, algoritma=algo, batas=None)
    assert [x["skor"] for x in resmi["hasil"]] == [x["skor"] for x in hasil_akhir]
    print(f"\nCek: hasil sama dengan SSQE.cari(\"{q}\") yang dipakai aplikasi web.")


if __name__ == "__main__":
    main()
