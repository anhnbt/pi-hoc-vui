import datetime, json, os, sys, tempfile, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import bao_cao, so_nhat_ky

D = datetime.datetime
NGAY = datetime.date(2026, 12, 3)  # thứ Năm


def phut(h, m, ngay=NGAY, giay=0):
    return D.combine(ngay, datetime.time(h, m)) + datetime.timedelta(seconds=giay)


class TestBaoCao(unittest.TestCase):
    def setUp(self):
        self.thu_muc = tempfile.TemporaryDirectory()
        self.cn = so_nhat_ky.mo(os.path.join(self.thu_muc.name, "t.db"))
        self.kq = os.path.join(self.thu_muc.name, "kq.jsonl")

    def tearDown(self):
        self.cn.close()
        self.thu_muc.cleanup()

    def dem(self, tu, den, bo=0, con=0, buoc=10):
        t = tu
        while t < den:
            so_nhat_ky.ghi_dem(self.cn, t, bo, con, bo + con)
            t += datetime.timedelta(seconds=buoc)

    def doan(self, bc, loai):
        return [d for d in bc["doan"] if d["loai"] == loai]

    def test_dem_bai_ban_hoc(self):
        so_nhat_ky.ghi_su_kien(self.cn, phut(18, 0), "ban_hoc_bat_dau", "")
        so_nhat_ky.ghi_su_kien(self.cn, phut(18, 20), "ban_hoc_xong", "Toán|20|18")
        so_nhat_ky.ghi_su_kien(self.cn, phut(18, 50), "ban_hoc_xong", "Văn|30|28")
        self.assertEqual(bao_cao.ngay(self.cn, NGAY, self.kq)["tong"]["ban_hoc_bai"], 2)
        self.assertEqual(bao_cao.tuan(self.cn, NGAY, self.kq)["tong"]["ban_hoc_bai"], 2)

    def test_hoc_va_hoc_co(self):
        self.assertEqual(NGAY.weekday(), 3)
        self.dem(phut(18, 0), phut(20, 30), con=1, buoc=30)
        bc = bao_cao.ngay(self.cn, NGAY, self.kq)
        hoc = self.doan(bc, "hoc")
        co = self.doan(bc, "hoc_co")
        self.assertEqual([(d["tu"], d["den"]) for d in co], [("18:30", "20:00")])
        self.assertEqual([(d["tu"], d["den"]) for d in hoc], [("18:00", "18:30"), ("20:00", "20:30")])
        self.assertEqual(bc["tong"]["hoc_co"], 90)
        self.assertEqual(bc["tong"]["hoc"], 150)
        self.assertEqual(bc["ngay"], "2026-12-03")

    def test_choi_gop_nhip(self):
        for i in range(4):
            so_nhat_ky.ghi_nhip_choi(self.cn, phut(17, 0, giay=30 * i), "do_vui", 30)
        so_nhat_ky.ghi_nhip_choi(self.cn, phut(17, 10), "do_vui", 30)
        so_nhat_ky.ghi_nhip_choi(self.cn, phut(17, 11), "be", 20)
        bc = bao_cao.ngay(self.cn, NGAY, self.kq)
        choi = self.doan(bc, "choi")
        self.assertEqual([(d["tu"], d["den"], d["ghi_chu"]) for d in choi],
                         [("17:00", "17:01", "Đố vui"), ("17:10", "17:10", "Đố vui"),
                          ("17:11", "17:11", "Bé tập nói")])
        self.assertEqual(bc["tong"]["choi"], 3)  # (150 + 20) giây ~ 2,8 phút

    def test_ngu_tu_nut_thang_doan(self):
        self.dem(phut(20, 30), phut(21, 30), con=0)
        so_nhat_ky.ghi_su_kien(self.cn, phut(21, 5), "ngu", "")
        so_nhat_ky.ghi_su_kien(self.cn, phut(6, 20, NGAY + datetime.timedelta(days=1)), "day", "")
        bc = bao_cao.ngay(self.cn, NGAY, self.kq)
        ngu = self.doan(bc, "ngu")
        self.assertEqual(len(ngu), 1)
        self.assertEqual((ngu[0]["tu"], ngu[0]["den"], ngu[0]["ghi_chu"]), ("21:05", "06:20", ""))
        self.assertEqual(bc["tong"]["ngu"], 9 * 60 + 15)
        self.assertEqual([(s["gio"], s["loai"]) for s in bc["su_kien"]], [("21:05", "ngu"), ("06:20", "day")])

    def test_ngu_doan_khi_khong_bam(self):
        self.dem(phut(20, 0), phut(20, 40), con=1, buoc=30)
        self.dem(phut(20, 40), phut(21, 10), con=0, buoc=30)
        bc = bao_cao.ngay(self.cn, NGAY, self.kq)
        ngu = self.doan(bc, "ngu")
        self.assertEqual(len(ngu), 1)
        self.assertEqual((ngu[0]["tu"], ngu[0]["ghi_chu"]), ("20:40", "đoán"))
        self.assertEqual(ngu[0]["den"], "06:30")

    def test_khong_ngu_neu_khong_doan_duoc(self):
        self.dem(phut(20, 0), phut(21, 0), con=1, buoc=30)
        bc = bao_cao.ngay(self.cn, NGAY, self.kq)
        self.assertEqual(self.doan(bc, "ngu"), [])

    def test_khong_biet_khi_mat_du_lieu(self):
        self.dem(phut(15, 0), phut(15, 10), bo=1, buoc=30)
        self.dem(phut(15, 30), phut(15, 40), bo=1, buoc=30)
        bc = bao_cao.ngay(self.cn, NGAY, self.kq)
        kb = self.doan(bc, "khong_biet")
        self.assertEqual([(d["tu"], d["den"]) for d in kb], [("15:09", "15:30")])
        bo = self.doan(bc, "bo_ngoi")
        self.assertEqual([(d["tu"], d["den"]) for d in bo], [("15:00", "15:10"), ("15:30", "15:40")])

    def test_khong_co_mau_nao(self):
        bc = bao_cao.ngay(self.cn, NGAY, self.kq)
        self.assertEqual(bc["doan"], [])
        self.assertEqual(bc["tong"]["do_vui_dung"], 0)
        self.assertEqual(bc["tong"]["do_vui_tong"], 0)

    def test_do_vui_tu_ket_qua(self):
        with open(self.kq, "w", encoding="utf-8") as f:
            f.write(json.dumps({"id": "a", "dung": True, "ngay": "2026-12-03"}) + "\n")
            f.write(json.dumps({"id": "b", "dung": False, "ngay": "2026-12-03"}) + "\n")
            f.write(json.dumps({"id": "c", "dung": True, "ngay": "2026-12-02"}) + "\n")
            f.write("hỏng\n")
        bc = bao_cao.ngay(self.cn, NGAY, self.kq)
        self.assertEqual((bc["tong"]["do_vui_dung"], bc["tong"]["do_vui_tong"]), (1, 2))

    def test_tong_tuan(self):
        for lui in (0, 1, 2):
            ngay = NGAY - datetime.timedelta(days=lui)
            self.dem(phut(16, 0, ngay), phut(17, 0, ngay), con=1, buoc=30)
            so_nhat_ky.ghi_su_kien(self.cn, phut(21, 0, ngay), "ngu", "")
            so_nhat_ky.ghi_su_kien(self.cn, phut(6, 30 + 0, ngay + datetime.timedelta(days=1)) - datetime.timedelta(minutes=30 * lui), "day", "")
        tuan = bao_cao.tuan(self.cn, NGAY, self.kq)
        self.assertEqual(len(tuan["ngay"]), 7)
        self.assertEqual(tuan["ngay"][0]["ngay"], "2026-11-27")
        self.assertEqual(tuan["ngay"][-1]["ngay"], "2026-12-03")
        self.assertEqual(tuan["tong"]["hoc"], 180)
        # 9h30, 9h, 8h30 -> trung bình 9h = 540
        self.assertEqual(tuan["ngu_tb_phut"], 540)

    def test_tuan_khong_ngu(self):
        self.assertIsNone(bao_cao.tuan(self.cn, NGAY, self.kq)["ngu_tb_phut"])


if __name__ == "__main__":
    unittest.main()
