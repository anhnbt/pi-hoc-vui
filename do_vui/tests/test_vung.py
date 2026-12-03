import os, sys, tempfile, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import vung
import dem_nguoi

VUNG = {"con": [0, 0.5, 0.5, 0.5], "bo": [0.5, 0.5, 0.5, 0.5]}


class TestVung(unittest.TestCase):
    def test_chia_theo_canh_duoi(self):
        self.assertEqual(vung.chia([(0.25, 0.6, 0.2, 0.6)], VUNG), {"bo": 0, "con": 1, "tong": 1})

    def test_nguoi_ngoai_vung_chi_vao_tong(self):
        self.assertEqual(vung.chia([(0.25, 0.1, 0.2, 0.2)], VUNG), {"bo": 0, "con": 0, "tong": 1})

    def test_canh_duoi_lot_khoi_khung_van_dem(self):
        # hộp chạm đáy khung: cạnh dưới 0.8 + 0.3 = 1.1, kẹp về 1.0 nên vẫn trong vùng bố
        self.assertEqual(vung.chia([(0.75, 0.8, 0.3, 0.6)], VUNG), {"bo": 1, "con": 0, "tong": 1})
        # x lọt khỏi mép phải cũng kẹp về 1.0
        self.assertEqual(vung.chia([(1.05, 0.8, 0.3, 0.2)], VUNG), {"bo": 1, "con": 0, "tong": 1})
        self.assertEqual(vung.chia([(-0.05, 0.6, 0.3, 0.2)], VUNG), {"bo": 0, "con": 1, "tong": 1})

    def test_chua_chia_vung(self):
        self.assertEqual(vung.chia([(0.2, 0.5, 0.1, 0.1), (0.7, 0.5, 0.1, 0.1)], None),
                         {"bo": 0, "con": 0, "tong": 2})

    def test_canh_tinh_la_trong_va_dem_mot_lan(self):
        # điểm dưới (0.5, 0.75) nằm trên mép chung của hai vùng chồng nhau: chỉ tính "con"
        chong = {"con": [0, 0.5, 0.5, 0.5], "bo": [0.5, 0.5, 0.5, 0.5]}
        self.assertEqual(vung.chia([(0.5, 0.65, 0.2, 0.2)], chong), {"bo": 0, "con": 1, "tong": 1})
        self.assertEqual(vung.chia([(0.75, 0.65, 0.2, 0.2)], chong), {"bo": 1, "con": 0, "tong": 1})

    def test_ghi_doc_va_tu_choi_sai(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "vung.json")
            self.assertIsNone(vung.doc(p))
            vung.ghi(VUNG, p)
            self.assertEqual(vung.doc(p), VUNG)
            self.assertFalse(os.path.exists(p + ".tmp"))
            sai = [
                {"bo": [0, 0, 1, 1]},
                {"bo": [0, 0, 1, 1], "con": [0, 0, 0, 1]},
                {"bo": [0, 0, 1, 1], "con": [0, 0, 1, 0]},
                {"bo": [0, 0, 1, 1], "con": [0, 0, 1.5, 1]},
                {"bo": [0, 0, 1, 1], "con": [-0.1, 0, 1, 1]},
                {"bo": [0, 0, 1, 1], "con": [0, 0, 1]},
                {"bo": [0, 0, 1, 1], "con": [0, 0, 1, "x"]},
            ]
            for s in sai:
                with self.assertRaises(ValueError):
                    vung.ghi(s, p)
            with open(p, "w") as f:
                f.write("{hong")
            self.assertIsNone(vung.doc(p))

    def test_loc_trung_bo_khung_chong(self):
        hop = np.array([[100, 100, 50, 100], [102, 101, 50, 100]], dtype=np.float32)
        self.assertEqual(len(dem_nguoi.loc_trung(hop, np.array([0.9, 0.8]))), 1)
        hop = np.array([[100, 100, 50, 100], [400, 300, 50, 100]], dtype=np.float32)
        self.assertEqual(len(dem_nguoi.loc_trung(hop, np.array([0.9, 0.8]))), 2)


if __name__ == "__main__":
    unittest.main()
