import os, sys, tempfile, unittest
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import ban_hoc

T = datetime(2026, 12, 9, 16, 0)  # thứ Tư, ngoài giờ gia sư


def bai(ten="Toán", loai="toan", phut=10, **k):
    return dict(loai=loai, ten=ten, phut=phut, chu_de=None, **k)


class TestBanHoc(unittest.TestCase):
    def setUp(self):
        self.thu_muc = tempfile.TemporaryDirectory()
        self.addCleanup(self.thu_muc.cleanup)
        self.tep = os.path.join(self.thu_muc.name, "ban_hoc.json")

    def moi(self, *cac_bai):
        d = ban_hoc.doc(self.tep)
        ban_hoc.luu_hang(d, list(cac_bai))
        return d

    def test_doc_tep_thieu_tra_mac_dinh(self):
        self.assertEqual(ban_hoc.doc(self.tep),
                         {"hang": [], "buoi": None, "xuong": {}, "xuong_cu": None})

    def test_doc_tep_hong_tra_mac_dinh(self):
        with open(self.tep, "w") as f:
            f.write("{khong phai json")
        self.assertEqual(ban_hoc.doc(self.tep)["hang"], [])

    def test_luu_hang_cap_id_va_so_0(self):
        d = self.moi(bai())
        self.assertRegex(d["hang"][0]["id"], r"^[0-9a-f]{6}$")
        self.assertEqual(d["hang"][0]["giay_ngoi"], 0)
        self.assertIsNone(d["hang"][0]["xong_luc"])

    def test_luu_hang_giu_giay_ngoi_cua_pi(self):
        d = self.moi(bai())
        d["hang"][0]["giay_ngoi"] = 300
        ma = d["hang"][0]["id"]
        ban_hoc.luu_hang(d, [dict(bai(ten="Toán 2", phut=12), id=ma, giay_ngoi=0, xong_luc="x")])
        h = d["hang"][0]
        self.assertEqual((h["giay_ngoi"], h["xong_luc"], h["ten"]), (300, None, "Toán 2"))

    def test_luu_hang_khong_xoa_bai_da_xong(self):
        d = self.moi(bai(ten="A"), bai(ten="B"))
        ban_hoc.bat_dau(d, T)
        xong = ban_hoc.danh_dau_xong(d, d["hang"][0]["id"], T)
        ban_hoc.luu_hang(d, [dict(bai(ten="C"), id=xong["id"])])
        self.assertEqual([b["ten"] for b in d["hang"]], ["A", "C"])
        self.assertEqual(d["hang"][0]["id"], xong["id"])
        self.assertIsNotNone(d["hang"][0]["xong_luc"])
        self.assertNotEqual(d["hang"][1]["id"], xong["id"])

    def test_luu_hang_tu_choi(self):
        for sai in [bai(loai="ve"), bai(phut=0), bai(phut=121), bai(ten=""),
                    bai(ten="x" * 121), bai(loai="viet_doan"), bai(phut=True)]:
            with self.assertRaises(ValueError):
                ban_hoc.luu_hang(ban_hoc.doc(self.tep), [sai])

    def test_luu_hang_viet_doan_can_chu_de(self):
        d = ban_hoc.doc(self.tep)
        ban_hoc.luu_hang(d, [dict(bai(loai="viet_doan", phut=15), chu_de="Con mèo")])
        self.assertEqual(d["hang"][0]["chu_de"], "Con mèo")

    def test_bat_dau_chi_mot_lan_va_can_co_bai(self):
        d = ban_hoc.doc(self.tep)
        self.assertFalse(ban_hoc.bat_dau(d, T))
        ban_hoc.luu_hang(d, [bai()])
        self.assertTrue(ban_hoc.bat_dau(d, T))
        self.assertEqual(d["buoi"], {"bat_dau": "2026-12-09T16:00:00", "vang_tu": None})
        self.assertFalse(ban_hoc.bat_dau(d, T))

    def test_xong_hai_lan_khong_nhay_bai(self):
        d = self.moi(bai(ten="A"), bai(ten="B"))
        ban_hoc.bat_dau(d, T)
        id1 = d["hang"][0]["id"]
        self.assertEqual(ban_hoc.danh_dau_xong(d, id1, T)["id"], id1)
        self.assertIsNone(ban_hoc.danh_dau_xong(d, id1, T))
        self.assertIsNone(d["hang"][1]["xong_luc"])
        self.assertEqual(ban_hoc.bai_dang_lam(d)["ten"], "B")

    def test_xong_bai_cuoi_ket_thuc_buoi(self):
        d = self.moi(bai())
        ban_hoc.bat_dau(d, T)
        ban_hoc.danh_dau_xong(d, d["hang"][0]["id"], T)
        self.assertIsNone(d["buoi"])
        self.assertIsNone(ban_hoc.bai_dang_lam(d))

    def test_tom_tat_dem_theo_ngay_choi(self):
        d = self.moi(bai(ten="A"), bai(ten="B"))
        d["hang"][0]["xong_luc"] = "2026-12-10T00:30:00"
        t = ban_hoc.tom_tat(d, datetime(2026, 12, 10, 1, 0), "06:30", True, False)
        self.assertEqual((t["sao"], t["thu_tu"], t["tong"]), (1, 2, 2))
        self.assertEqual(len(t["hang"]), 1)
        t = ban_hoc.tom_tat(d, datetime(2026, 12, 10, 7, 0), "06:30", True, False)
        self.assertEqual((t["sao"], t["thu_tu"], t["tong"]), (0, 1, 1))

    def test_tom_tat_het_bai(self):
        d = self.moi(bai())
        t = ban_hoc.tom_tat(d, T, "06:30", True, False)
        self.assertFalse(t["het_bai"])
        d["hang"][0]["xong_luc"] = "2026-12-09T15:00:00"
        t = ban_hoc.tom_tat(d, T, "06:30", True, False)
        self.assertTrue(t["het_bai"])
        self.assertIsNone(t["dang_lam"])
        t = ban_hoc.tom_tat(ban_hoc.doc(self.tep), T, "06:30", True, False)
        self.assertFalse(t["het_bai"])

    def test_dang_dem(self):
        d = self.moi(bai())
        ban_hoc.bat_dau(d, T)
        dem = lambda c, g: ban_hoc.tom_tat(d, T, "06:30", c, g)["dang_dem"]
        self.assertTrue(dem(True, False))
        self.assertFalse(dem(None, False))
        self.assertFalse(dem(False, False))
        self.assertFalse(dem(True, True))
        d["buoi"] = None
        self.assertFalse(dem(True, False))
        d2 = ban_hoc.doc(self.tep)
        d2["buoi"] = {"bat_dau": "2026-12-09T16:00:00", "vang_tu": None}
        self.assertFalse(ban_hoc.tom_tat(d2, T, "06:30", True, False)["dang_dem"])

    def test_don_cu_7_ngay(self):
        d = self.moi(bai(ten="cu"), bai(ten="moi"), bai(ten="chua"))
        d["hang"][0]["xong_luc"] = "2026-12-01T10:00:00"
        d["hang"][1]["xong_luc"] = "2026-12-03T10:00:00"
        ban_hoc.don_cu(d, T)
        self.assertEqual([b["ten"] for b in d["hang"]], ["moi", "chua"])

    def test_luu_xuong(self):
        d = ban_hoc.doc(self.tep)
        ban_hoc.luu_xuong(d, "abc123", ["Câu 1."], False)
        self.assertEqual(d["xuong"]["abc123"], {"sentences": ["Câu 1."], "completed": False})
        for cau in (["a"] * 9, ["x" * 201]):
            with self.assertRaises(ValueError):
                ban_hoc.luu_xuong(d, "abc123", cau, False)

    def test_ghi_roi_doc_lai(self):
        d = self.moi(bai())
        ban_hoc.ghi(d, self.tep)
        self.assertEqual(ban_hoc.doc(self.tep), d)
        self.assertFalse(os.path.exists(self.tep + ".tmp"))


if __name__ == "__main__":
    unittest.main()
