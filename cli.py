"""
cli.py
Antarmuka baris perintah untuk menguji mesin SSQE tanpa menjalankan
server web. Berguna saat demo dan saat mengambil tangkapan layar
untuk lampiran laporan.

Penggunaan:
    python cli.py                      -> mode interaktif
    python cli.py "orang yang sabar"   -> sekali jalan
    python cli.py "riba" --algo quick --limit 5
"""

import argparse
import sys

from ssqe import SSQE


def tampilkan(hasil: dict) -> None:
    if hasil["pesan"]:
        print(f"\n  {hasil['pesan']}\n")
        return

    print(f"\n  Token kata kunci : {', '.join(hasil['token'])}")
    print(f"  Ayat ditemukan   : {hasil['jumlah']}")
    print(f"  Waktu proses     : {hasil['waktu']} detik")
    print(f"  Algoritma sort   : {hasil['algoritma']}")
    print("  " + "-" * 70)

    for i, a in enumerate(hasil["hasil"], 1):
        print(f"\n  {i}. QS. {a['surah_name']} [{a['surah']}]: {a['ayat']}"
              f"   (skor {a['skor']:.4f})")
        teks = a["teks"]
        # Bungkus teks pada lebar 70 karakter
        baris, panjang = [], 0
        kata_saat_ini = []
        for kata in teks.split():
            if panjang + len(kata) + 1 > 70:
                baris.append(" ".join(kata_saat_ini))
                kata_saat_ini, panjang = [], 0
            kata_saat_ini.append(kata)
            panjang += len(kata) + 1
        if kata_saat_ini:
            baris.append(" ".join(kata_saat_ini))
        for b in baris:
            print(f"     {b}")
    print()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Pencarian ayat Al-Qur'an dengan metode SSQE"
    )
    parser.add_argument("kata_kunci", nargs="?", help="kata kunci pencarian")
    parser.add_argument("--algo", default="merge", choices=["merge", "quick"],
                        help="algoritma pengurutan (default: merge)")
    parser.add_argument("--limit", type=int, default=10,
                        help="jumlah ayat yang ditampilkan (default: 10)")
    args = parser.parse_args()

    print("Memuat korpus dan indeks...")
    mesin = SSQE()
    print(f"Siap. {len(mesin.ayat)} ayat termuat, {len(mesin.indeks)} token unik dalam indeks.")

    if args.kata_kunci:
        tampilkan(mesin.cari(args.kata_kunci, algoritma=args.algo, batas=args.limit))
        return

    print("Ketik kata kunci lalu tekan Enter. Ketik 'keluar' untuk berhenti.\n")
    while True:
        try:
            q = input("cari > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if q.lower() in ("keluar", "exit", "quit"):
            break
        tampilkan(mesin.cari(q, algoritma=args.algo, batas=args.limit))


if __name__ == "__main__":
    sys.exit(main())
