"""
build_corpus.py
Mengunduh dan menyusun korpus terjemahan Al-Qur'an Bahasa Indonesia
(114 surah) menjadi satu berkas JSON tunggal: data/quran_id.json

Sumber data : https://github.com/rioastamal/quran-json
Format keluaran:
[
  {"id": 1, "surah": 1, "surah_name": "Al-Fatihah", "ayat": 1,
   "arab": "...", "teks": "..."},
  ...
]

Jalankan sekali saja:
    python scripts/build_corpus.py
"""

import json
import os
import sys
import time
import urllib.request

BASE_URL = "https://raw.githubusercontent.com/rioastamal/quran-json/master/surah/{}.json"
OUT_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "quran_id.json")


def fetch_surah(nomor: int) -> dict:
    """Mengunduh satu berkas surah dari repositori sumber."""
    url = BASE_URL.format(nomor)
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build() -> None:
    korpus = []
    doc_id = 0

    for nomor in range(1, 115):
        try:
            data = fetch_surah(nomor)[str(nomor)]
        except Exception as e:  # pragma: no cover
            print(f"[GAGAL] Surah {nomor}: {e}", file=sys.stderr)
            continue

        nama_latin = data["name_latin"]
        nama_arab = data["name"]
        terjemahan = data["translations"]["id"]["text"]
        teks_arab = data["text"]

        for no_ayat in sorted(terjemahan, key=lambda x: int(x)):
            doc_id += 1
            korpus.append(
                {
                    "id": doc_id,
                    "surah": nomor,
                    "surah_name": nama_latin,
                    "surah_arab": nama_arab,
                    "ayat": int(no_ayat),
                    # Teks Arab hanya untuk ditampilkan sebagai referensi,
                    # tidak diikutsertakan dalam proses pencarian
                    "arab": teks_arab.get(no_ayat, "").strip(),
                    "teks": terjemahan[no_ayat].strip(),
                }
            )

        print(f"[OK] Surah {nomor:>3} - {nama_latin:<20} ({len(terjemahan)} ayat)")
        time.sleep(0.05)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(korpus, f, ensure_ascii=False, indent=1)

    print(f"\nSelesai. Total {len(korpus)} ayat disimpan ke {os.path.abspath(OUT_PATH)}")


if __name__ == "__main__":
    build()
