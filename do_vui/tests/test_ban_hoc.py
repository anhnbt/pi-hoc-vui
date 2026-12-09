import os, sys, tempfile, unittest
from datetime import datetime, timedelta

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
        ban_hoc.luu_hang(d, [dict(bai(ten="C"), id=xong["id"]), bai(ten="D")])
        self.assertEqual([b["ten"] for b in d["hang"]], ["A", "D"])  # dòng mang mã bài đã xong bị bỏ qua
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
        cu_id, moi_id = d["hang"][0]["id"], d["hang"][1]["id"]
        d["xuong"][cu_id] = {"sentences": [], "completed": True}
        d["xuong"][moi_id] = {"sentences": [], "completed": True}
        d["hang"][0]["xong_luc"] = "2026-12-01T10:00:00"
        d["hang"][1]["xong_luc"] = "2026-12-03T10:00:00"
        ban_hoc.don_cu(d, T)
        self.assertEqual([b["ten"] for b in d["hang"]], ["moi", "chua"])
        self.assertNotIn(cu_id, d["xuong"])
        self.assertIn(moi_id, d["xuong"])

    def test_luu_hang_het_bai_chua_xong_thi_het_buoi(self):
        d = self.moi(bai())
        ban_hoc.bat_dau(d, T)
        ban_hoc.luu_hang(d, [])
        self.assertIsNone(d["buoi"])

    def test_doc_bo_bai_khong_id(self):
        ban_hoc.ghi({"hang": [{"ten": "x"}, {"id": 5}, "rac", {"id": "ab12cd", "ten": "ok"}]}, self.tep)
        d = ban_hoc.doc(self.tep)
        self.assertEqual([b["id"] for b in d["hang"]], ["ab12cd"])
        ban_hoc.luu_hang(d, [bai()])
        self.assertEqual(len(d["hang"]), 1)
        self.assertRegex(d["hang"][0]["id"], r"^[0-9a-f]{6}$")
        self.assertNotEqual(d["hang"][0]["id"], "ab12cd")

    def test_luu_hang_bo_qua_bai_vua_xong(self):
        # bố mẹ đang sửa hàng thì con làm xong A: bản gửi lên vẫn còn A, không được hồi sinh A
        d = self.moi(bai(ten="A"), bai(ten="B"))
        ban_hoc.bat_dau(d, T)
        id_a, id_b = d["hang"][0]["id"], d["hang"][1]["id"]
        ban_hoc.danh_dau_xong(d, id_a, T)
        ban_hoc.luu_hang(d, [dict(bai(ten="A"), id=id_a), dict(bai(ten="B"), id=id_b)])
        self.assertEqual([(b["id"], b["ten"]) for b in d["hang"]], [(id_a, "A"), (id_b, "B")])
        self.assertIsNotNone(d["hang"][0]["xong_luc"])
        self.assertIsNone(d["hang"][1]["xong_luc"])
        t = ban_hoc.tom_tat(d, T, "06:30", True, False)
        self.assertEqual((t["sao"], t["tong"]), (1, 2))

    def test_luu_hang_id_khong_phai_chuoi(self):
        for ma in (5, ["x"], {"a": 1}, True):
            with self.assertRaises(ValueError):
                ban_hoc.luu_hang(ban_hoc.doc(self.tep), [dict(bai(), id=ma)])
        d = ban_hoc.doc(self.tep)
        ban_hoc.luu_hang(d, [dict(bai(), id=None)])
        self.assertEqual(len(d["hang"]), 1)

    def test_buoc_buoi_khong_con_bai_ket_thuc(self):
        d = self.dang_hoc()
        d["hang"][0]["xong_luc"] = "2026-12-09T15:59:00"
        self.assertEqual(ban_hoc.buoc(d, T, True, False), ["ket_thuc"])
        self.assertIsNone(d["buoi"])

    def test_buoc_vang_tu_hong_dat_lai(self):
        d = self.dang_hoc()
        d["buoi"]["vang_tu"] = "khong phai gio"
        self.assertEqual(ban_hoc.buoc(d, T, False, False), [])
        self.assertEqual(d["buoi"]["vang_tu"], "2026-12-09T16:00:00")
        self.assertEqual(ban_hoc.buoc(d, T + timedelta(minutes=31), False, False), ["ket_thuc"])

    def test_don_cu_xoa_xuong_mo_coi(self):
        d = self.moi(bai(ten="con"))
        con_id = d["hang"][0]["id"]
        d["xuong"][con_id] = {"sentences": [], "completed": False}
        d["xuong"]["mo_coi"] = {"sentences": ["x"], "completed": False}
        ban_hoc.don_cu(d, T)
        self.assertEqual(list(d["xuong"]), [con_id])

    def dang_hoc(self):
        d = self.moi(bai())
        ban_hoc.bat_dau(d, T)
        return d

    def test_buoc_khong_buoi_khong_cong(self):
        d = self.moi(bai())
        self.assertEqual(ban_hoc.buoc(d, T, True, False), [])
        self.assertEqual(d["hang"][0]["giay_ngoi"], 0)

    def test_buoc_cong_10_giay(self):
        d = self.dang_hoc()
        ban_hoc.buoc(d, T, True, False)
        self.assertEqual(d["hang"][0]["giay_ngoi"], 10)
        ban_hoc.buoc(d, T, True, False)
        self.assertEqual(d["hang"][0]["giay_ngoi"], 20)

    def test_buoc_gio_gia_su_khong_cong(self):
        d = self.dang_hoc()
        ban_hoc.buoc(d, T, True, True)
        self.assertEqual(d["hang"][0]["giay_ngoi"], 0)

    def test_buoc_vang_dat_vang_tu_roi_xoa(self):
        d = self.dang_hoc()
        ban_hoc.buoc(d, T, False, False)
        self.assertEqual(d["buoi"]["vang_tu"], "2026-12-09T16:00:00")
        self.assertEqual(d["hang"][0]["giay_ngoi"], 0)
        ban_hoc.buoc(d, T + timedelta(seconds=10), False, False)
        self.assertEqual(d["buoi"]["vang_tu"], "2026-12-09T16:00:00")
        ban_hoc.buoc(d, T + timedelta(seconds=20), True, False)
        self.assertIsNone(d["buoi"]["vang_tu"])

    def test_buoc_vang_qua_30_phut_ket_thuc(self):
        d = self.dang_hoc()
        ban_hoc.buoc(d, T, False, False)
        moc = T + timedelta(minutes=30)
        self.assertEqual(ban_hoc.buoc(d, moc, False, False), [])
        self.assertIsNotNone(d["buoi"])
        self.assertEqual(ban_hoc.buoc(d, moc + timedelta(seconds=10), False, False), ["ket_thuc"])
        self.assertIsNone(d["buoi"])

    def test_buoc_mat_nha_none_khong_tinh_vang(self):
        d = self.dang_hoc()
        for i in range(0, 7200, 10):
            self.assertEqual(ban_hoc.buoc(d, T + timedelta(seconds=i), None, False), [])
        self.assertIsNotNone(d["buoi"])
        self.assertIsNone(d["buoi"]["vang_tu"])
        self.assertEqual(d["hang"][0]["giay_ngoi"], 0)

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
