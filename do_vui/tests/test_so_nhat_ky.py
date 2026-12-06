import datetime, os, sys, tempfile, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import so_nhat_ky

D = datetime.datetime


class TestSoNhatKy(unittest.TestCase):
    def setUp(self):
        self.thu_muc = tempfile.TemporaryDirectory()
        self.cn = so_nhat_ky.mo(os.path.join(self.thu_muc.name, "t.db"))
        self.addCleanup(self.thu_muc.cleanup)
        self.addCleanup(self.cn.close)

    def test_ghi_doc_dem_theo_khoang(self):
        so_nhat_ky.ghi_dem(self.cn, D(2026, 12, 1, 10, 0, 0), 1, 0, 1)
        so_nhat_ky.ghi_dem(self.cn, D(2026, 12, 1, 10, 10, 0), 1, 1, 2)
        so_nhat_ky.ghi_dem(self.cn, D(2026, 12, 2, 10, 0, 0), 0, 0, 0)
        kq = so_nhat_ky.doc_dem(self.cn, D(2026, 12, 1), D(2026, 12, 2))
        self.assertEqual(kq, [(D(2026, 12, 1, 10, 0, 0), 1, 0, 1),
                              (D(2026, 12, 1, 10, 10, 0), 1, 1, 2)])
        nhip = so_nhat_ky
        nhip.ghi_nhip_choi(self.cn, D(2026, 12, 1, 9, 0, 0), "do_vui", 12.5)
        self.assertEqual(nhip.doc_nhip_choi(self.cn, D(2026, 12, 1), D(2026, 12, 2)),
                         [(D(2026, 12, 1, 9, 0, 0), "do_vui", 12.5)])

    def test_doc_su_kien_loc_theo_loai(self):
        so_nhat_ky.ghi_su_kien(self.cn, D(2026, 12, 1, 8), "ngu", "x")
        so_nhat_ky.ghi_su_kien(self.cn, D(2026, 12, 1, 9), "day")
        tu, den = D(2026, 12, 1), D(2026, 12, 2)
        self.assertEqual(len(so_nhat_ky.doc_su_kien(self.cn, tu, den)), 2)
        self.assertEqual(so_nhat_ky.doc_su_kien(self.cn, tu, den, "ngu"),
                         [(D(2026, 12, 1, 8), "ngu", "x")])

    def test_don_cu_xoa_dong_truoc_moc(self):
        so_nhat_ky.ghi_dem(self.cn, D(2026, 11, 1), 1, 1, 2)
        so_nhat_ky.ghi_su_kien(self.cn, D(2026, 11, 1), "a")
        so_nhat_ky.ghi_nhip_choi(self.cn, D(2026, 11, 1), "x", 1.0)
        so_nhat_ky.ghi_dem(self.cn, D(2026, 12, 1), 1, 0, 1)
        so_nhat_ky.don_cu(self.cn, D(2026, 12, 1))
        tu, den = D(2026, 1, 1), D(2027, 1, 1)
        self.assertEqual(len(so_nhat_ky.doc_dem(self.cn, tu, den)), 1)
        self.assertEqual(so_nhat_ky.doc_su_kien(self.cn, tu, den), [])
        self.assertEqual(so_nhat_ky.doc_nhip_choi(self.cn, tu, den), [])


if __name__ == "__main__":
    unittest.main()
