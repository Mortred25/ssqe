"""
evaluasi.py
Metrik temu kembali informasi untuk mengukur efektivitas pencarian SSQE.

    Precision@K = |R ∩ H_K| / K   (K diganti jumlah hasil bila hasil < K)
    Recall@K    = |R ∩ H_K| / |R|
    F1@K        = 2PR / (P + R)
    AP          = rata-rata precision pada setiap posisi ayat relevan,
                  dibagi |R| (ayat relevan yang tidak ditemukan bernilai 0)
    Recall total = |R ∩ seluruh hasil| / |R|

R  : himpunan ayat relevan (ground truth)
H_K: K ayat teratas hasil sistem
"""

from typing import Dict, List, Sequence


def precision_at_k(hasil: Sequence[str], relevan: set, k: int) -> float:
    teratas = list(hasil)[:k]
    if not teratas:
        return 0.0
    return sum(1 for r in teratas if r in relevan) / len(teratas)


def recall_at_k(hasil: Sequence[str], relevan: set, k: int) -> float:
    if not relevan:
        return 0.0
    return sum(1 for r in list(hasil)[:k] if r in relevan) / len(relevan)


def f1(p: float, r: float) -> float:
    return 0.0 if p + r == 0 else 2 * p * r / (p + r)


def average_precision(hasil: Sequence[str], relevan: set) -> float:
    if not relevan:
        return 0.0
    ditemukan, jumlah = 0, 0.0
    for i, r in enumerate(hasil, 1):
        if r in relevan:
            ditemukan += 1
            jumlah += ditemukan / i
    return jumlah / len(relevan)


def evaluasi_kueri(hasil: List[str], relevan: List[str], daftar_k=(5, 10)) -> Dict:
    R = set(relevan)
    m = {"jumlah_relevan": len(R), "jumlah_hasil": len(hasil)}
    for k in daftar_k:
        p, r = precision_at_k(hasil, R, k), recall_at_k(hasil, R, k)
        m[f"P@{k}"], m[f"R@{k}"], m[f"F1@{k}"] = p, r, f1(p, r)
    m["AP"] = average_precision(hasil, R)
    m["recall_total"] = sum(1 for x in hasil if x in R) / len(R) if R else 0.0
    posisi = {x: i for i, x in enumerate(hasil, 1)}
    m["peringkat_relevan"] = {x: posisi.get(x) for x in relevan}
    return m
