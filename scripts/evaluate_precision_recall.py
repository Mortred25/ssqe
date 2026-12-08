"""
evaluate_precision_recall.py
Pengujian efektivitas pencarian SSQE dengan precision, recall, F1-score,
dan average precision terhadap data/ground_truth.json.

Menjalankan:
    python scripts/evaluate_precision_recall.py           # tabel ringkas
    python scripts/evaluate_precision_recall.py --json    # juga simpan data/hasil_evaluasi.json
"""

import json
import os
import sys
from collections import defaultdict

AKAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, AKAR)

from ssqe import SSQE  # noqa: E402
from ssqe.evaluasi import evaluasi_kueri  # noqa: E402


def main():
    with open(os.path.join(AKAR, "data", "ground_truth.json"), encoding="utf-8") as f:
        gt = json.load(f)["kueri"]

    mesin = SSQE()
    baris, per_kategori = [], defaultdict(list)

    for q, info in gt.items():
        r = mesin.cari(q, batas=None)
        hasil = [f"{a['surah']}:{a['ayat']}" for a in r["hasil"]]
        m = evaluasi_kueri(hasil, info["relevan"])
        m.update(kueri=q, kategori=info["kategori"], token=r["token"])
        baris.append(m)
        per_kategori[info["kategori"]].append(m)

    kol = ["P@5", "R@5", "F1@5", "P@10", "R@10", "F1@10", "AP", "recall_total"]
    print(f"{'Kata kunci':<28}{'|R|':>5}{'Hasil':>7}" + "".join(f"{c:>8}" for c in ["P@5", "R@5", "F1@5", "P@10", "R@10", "F1@10", "AP", "Rtot"]))
    for m in baris:
        print(f"{m['kueri']:<28}{m['jumlah_relevan']:>5}{m['jumlah_hasil']:>7}" + "".join(f"{m[c]:>8.2f}" for c in kol))
    rata = {c: sum(m[c] for m in baris) / len(baris) for c in kol}
    print(f"{'Rata-rata (MAP pada kolom AP)':<40}" + "".join(f"{rata[c]:>8.2f}" for c in kol))

    print("\nRata-rata per kategori kueri:")
    for kat, ms in per_kategori.items():
        print(f"  {kat:<28} n={len(ms):<3}" + "  ".join(f"{c}={sum(m[c] for m in ms)/len(ms):.2f}" for c in ["P@10", "AP", "recall_total"]))

    print("\nPeringkat ayat rujukan tambahan (None = tidak ditemukan sistem):")
    for q, info in gt.items():
        if info.get("rujukan_tambahan"):
            m = next(x for x in baris if x["kueri"] == q)
            print(f"  {q:<28}" + ", ".join(f"{x}->{m['peringkat_relevan'][x]}" for x in info["rujukan_tambahan"]))

    if "--json" in sys.argv:
        with open(os.path.join(AKAR, "data", "hasil_evaluasi.json"), "w", encoding="utf-8") as f:
            json.dump({"per_kueri": baris, "rata_rata": rata,
                       "per_kategori": {k: {c: sum(m[c] for m in v) / len(v) for c in kol} | {"n": len(v)} for k, v in per_kategori.items()}},
                      f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
