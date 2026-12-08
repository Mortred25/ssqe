"""Uji fitur tambahan; jalankan python -m unittest tests.test_perbandingan."""
import unittest

from app import app, mesin
from ssqe.perbandingan import analisis_sorting
from ssqe.sorting import merge_sort, quick_sort


class TestPerbandingan(unittest.TestCase):
    def test_data_skor_sama(self):
        data = [{"surah": 1, "ayat": i, "skor": 1.0} for i in range(1, 9)]
        p = analisis_sorting(data)
        self.assertTrue(p["skor_sama"] and p["ayat_sama"])
        self.assertEqual(p["jumlah_ikat"], 8)
        self.assertGreater(p["jumlah_beda"], 0)
        self.assertEqual(merge_sort(data), data)
        self.assertEqual(p["metrik"]["quick"]["banding"], 28)
        self.assertEqual(p["metrik"]["merge"]["gabung"], 7)

    def test_konsistensi_korpus(self):
        for q in ("zaitun", "sabar", "hari kiamat"):
            with self.subTest(q=q):
                a = mesin.cari(q, batas=None)
                b = mesin.cari(q, batas=None, bandingkan=True)
                self.assertEqual(a["hasil"], b["hasil"])
                p = b["perbandingan"]
                self.assertEqual(p["jumlah"], b["jumlah"])
                self.assertTrue(p["ayat_sama"] and p["skor_sama"])
                self.assertEqual(p["sampel"], min(8, b["jumlah"]))
                for nama in ("merge", "quick"):
                    akhir = p["jejak"][nama][-1]["kelompok"][0]
                    skor = [x["skor"] for x in akhir]
                    self.assertEqual(skor, sorted(skor, reverse=True))

    def test_halaman(self):
        klien = app.test_client()
        for algo in ("merge", "quick"):
            r = klien.get("/", query_string={"q": "sabar", "algo": algo, "banding": 1})
            self.assertEqual(r.status_code, 200)
            h = r.get_data(as_text=True)
            self.assertIn('id="sort-data"', h)
            self.assertIn("Perbandingan algoritma", h)
            self.assertIn("Visualisasi langkah sorting", h)
        self.assertNotIn('id="sort-data"', klien.get("/?q=sabar").get_data(as_text=True))
        self.assertIn("Kata kunci tidak boleh kosong", klien.get("/?banding=1").get_data(as_text=True))
        self.assertNotIn('id="sort-data"', klien.get("/?q=kompiuterisasi&banding=1").get_data(as_text=True))

    def test_api_tetap(self):
        r = app.test_client().get("/api/cari?q=riba&algo=quick")
        self.assertEqual(r.status_code, 200)
        self.assertNotIn("perbandingan", r.get_json())
        self.assertEqual(r.get_json()["jumlah"], 6)


if __name__ == "__main__":
    unittest.main()
