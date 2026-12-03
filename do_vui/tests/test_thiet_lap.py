import os, sys, tempfile, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import thiet_lap


class TestThietLap(unittest.TestCase):
    def setUp(self):
        self.thu_muc = tempfile.TemporaryDirectory()
        self.addCleanup(self.thu_muc.cleanup)
        self.tep = os.path.join(self.thu_muc.name, "thiet_lap.json")

    def test_mac_dinh_khi_chua_co_tep(self):
        cai = thiet_lap.doc(self.tep)
        self.assertEqual(cai["choi_ngay_thuong"], 30)
        self.assertEqual(cai["gio_ngu"], "21:00")
        self.assertEqual(set(cai), set(thiet_lap.MAC_DINH))

    def test_tep_hong_dung_mac_dinh(self):
        with open(self.tep, "w") as f:
            f.write("{khong phai json")
        self.assertEqual(thiet_lap.doc(self.tep), thiet_lap.MAC_DINH)

    def test_ghi_roi_doc(self):
        thiet_lap.ghi({"choi_cuoi_tuan": 45}, self.tep)
        cai = thiet_lap.doc(self.tep)
        self.assertEqual(cai["choi_cuoi_tuan"], 45)
        self.assertEqual(cai["choi_ngay_thuong"], 30)

    def test_tu_choi_gia_tri_sai(self):
        with self.assertRaises(ValueError):
            thiet_lap.ghi({"gio_ngu": "25:00"}, self.tep)
        with self.assertRaises(ValueError):
            thiet_lap.ghi({"choi_ngay_thuong": -1}, self.tep)
        with self.assertRaises(ValueError):
            thiet_lap.ghi({"khoa_la": 1}, self.tep)
        with self.assertRaises(ValueError):
            thiet_lap.ghi({"pin": "1234"}, self.tep)
        self.assertFalse(os.path.exists(self.tep))

    def test_pin(self):
        self.assertFalse(thiet_lap.dung_pin(thiet_lap.doc(self.tep), "1234"))
        thiet_lap.dat_pin("1234", self.tep)
        cai = thiet_lap.doc(self.tep)
        self.assertTrue(thiet_lap.dung_pin(cai, "1234"))
        self.assertFalse(thiet_lap.dung_pin(cai, "0000"))
        with self.assertRaises(ValueError):
            thiet_lap.dat_pin("12a4", self.tep)
        with open(self.tep) as f:
            self.assertNotIn("1234", f.read())


if __name__ == "__main__":
    unittest.main()
