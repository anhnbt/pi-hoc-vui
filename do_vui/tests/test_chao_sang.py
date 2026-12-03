import os, runpy, sys, types, unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import loa

GOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


class GiaVieneu:
    """Giả giọng đọc: không tạo tệp nào."""
    def infer(self, cau):
        return cau

    def save(self, am, tep):
        pass


class TestPhatQuaLoaChung(unittest.TestCase):
    """chao_sang.py và chuc_ngu_ngon.py phát qua loa.phat để không đè lên câu nhắc của Mắt Nhà."""

    def chay(self, ten):
        gia = types.ModuleType("vieneu")
        gia.Vieneu = GiaVieneu
        with mock.patch.dict(sys.modules, {"vieneu": gia}), \
                mock.patch.object(loa, "phat") as phat, \
                mock.patch("subprocess.run") as chay_lenh, \
                mock.patch("time.sleep"):
            runpy.run_path(os.path.join(GOC, ten), run_name="__main__")
        chay_lenh.assert_not_called()  # không gọi aplay thẳng
        return [c.args[0] for c in phat.call_args_list]

    def test_chao_sang(self):
        self.assertEqual(self.chay("chao_sang.py"), [f"/tmp/chao_sang_{i}.wav" for i in range(3)])

    def test_chuc_ngu_ngon(self):
        tep = [f"/tmp/chuc_ngu_ngon_{i}.wav" for i in range(5)]
        self.assertEqual(self.chay("chuc_ngu_ngon.py"), tep[:4] + [tep[3], tep[4]])


if __name__ == "__main__":
    unittest.main()
