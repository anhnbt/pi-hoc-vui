import os, sys, tempfile, unittest
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import gio_choi

CAI = {"gio_ngu": "21:00", "gio_day": "06:30", "choi_ngay_thuong": 30, "choi_cuoi_tuan": 60}
T2 = (2026, 11, 2)   # thứ Hai
T3 = (2026, 11, 3)
T7 = (2026, 11, 7)   # thứ Bảy


def d(gio, phut, giay=0, ngay=T2):
    return datetime(*ngay, gio, phut, giay)


class TestGioChoi(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.tep = os.path.join(self.tmp.name, "gio_choi.json")

    def tearDown(self):
        self.tmp.cleanup()

    def dh(self):
        return gio_choi.DongHo(self.tep)

    def test_nhip_cong_toi_da_30_giay(self):
        h = self.dh()
        h.nhip(d(15, 0, 0), CAI)
        self.assertEqual(h.nhip(d(15, 0, 10), CAI), 10)
        self.assertEqual(h.nhip(d(15, 0, 40), CAI), 30)
        self.assertEqual(h.nhip(d(15, 2, 40), CAI), 30)
        self.assertEqual(h.giay, 70)

    def test_nhip_dau_cong_0(self):
        h = self.dh()
        self.assertEqual(h.nhip(d(15, 0), CAI), 0)
        self.assertEqual(h.giay, 0)

    def test_dat_lai_luc_6g30(self):
        h = self.dh()
        h.nhip(d(6, 0, ngay=T2), CAI)
        h.nhip(d(6, 0, 20, ngay=T2), CAI)  # 6:00 T2 vẫn là ngày chơi T1
        self.assertEqual(h.giay, 20)
        self.assertEqual(gio_choi.ngay_choi(d(6, 29, 59, ngay=T2)).isoformat(), "2026-11-01")
        self.assertEqual(gio_choi.ngay_choi(d(6, 30, ngay=T2)).isoformat(), "2026-11-02")
        h.nhip(d(6, 29, 59), CAI)
        self.assertEqual(h.giay, 20 + 30)
        self.assertEqual(h.nhip(d(6, 30), CAI), 0)
        self.assertEqual(h.giay, 0)
        self.assertEqual(h.ngay.isoformat(), "2026-11-02")

    def test_het_gio_ngay_thuong_30_phut(self):
        h = self.dh()
        h.nhip(d(15, 0), CAI)
        h.giay = 1800
        self.assertEqual(gio_choi.trang_thai_khoa(d(15, 0), h, CAI)["khoa"], "het_gio")
        h.giay = 1500
        t = gio_choi.trang_thai_khoa(d(15, 0), h, CAI)
        self.assertIsNone(t["khoa"])
        self.assertTrue(t["sap_het"])
        self.assertEqual(t["con_phut"], 5)

    def test_cuoi_tuan_60_phut(self):
        h = self.dh()
        h.nhip(d(15, 0, ngay=T7), CAI)
        h.giay = 1800
        self.assertIsNone(gio_choi.trang_thai_khoa(d(15, 0, ngay=T7), h, CAI)["khoa"])
        h.giay = 3600
        self.assertEqual(gio_choi.trang_thai_khoa(d(15, 0, ngay=T7), h, CAI)["khoa"], "het_gio")

    def test_them_15_phut(self):
        h = self.dh()
        h.nhip(d(15, 0), CAI)
        h.giay = 1800
        h.them(15, d(15, 0), CAI)
        self.assertEqual(h.them_phut, 15)
        t = gio_choi.trang_thai_khoa(d(15, 0), h, CAI)
        self.assertIsNone(t["khoa"])
        self.assertEqual(t["con_phut"], 15)

    def test_di_ngu_tu_21g_toi_6g30(self):
        h = self.dh()
        k = lambda g, p, ngay=T2: gio_choi.trang_thai_khoa(d(g, p, ngay=ngay), h, CAI)["khoa"]
        self.assertIsNone(k(20, 59))
        self.assertEqual(k(21, 0), "di_ngu")
        self.assertEqual(k(2, 0, T3), "di_ngu")
        self.assertIsNone(k(6, 30, T3))

    def test_mo_khoa_het_hieu_luc_luc_6g30(self):
        h = self.dh()
        h.mo_khoa_hom_nay(d(21, 10), CAI)
        t = gio_choi.trang_thai_khoa(d(21, 10), h, CAI)
        self.assertIsNone(t["khoa"])
        self.assertFalse(t["sap_het"])
        h.nhip(d(7, 0, ngay=T3), CAI)
        h.nhip(d(7, 0, 20, ngay=T3), CAI)
        self.assertFalse(h.mo_khoa)
        self.assertEqual(h.giay, 20)

    def test_luu_va_doc_lai(self):
        h = self.dh()
        h.nhip(d(15, 0), CAI)
        h.nhip(d(15, 0, 10), CAI)
        h.them(5, d(15, 0, 10), CAI)
        h2 = self.dh()
        self.assertEqual((h2.giay, h2.them_phut), (10, 5))
        self.assertEqual(h2.ngay, h.ngay)

    def test_tep_hong_bat_dau_lai_tu_0(self):
        with open(self.tep, "w") as f:
            f.write("{khong phai json")
        h = self.dh()
        self.assertEqual((h.giay, h.them_phut, h.mo_khoa), (0, 0, False))
        self.assertEqual(h.nhip(d(15, 0), CAI), 0)


if __name__ == "__main__":
    unittest.main()
