import collections, http.client, http.server, json, os, sys, threading, unittest
from datetime import datetime
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_may_chu_con import CoThuMucTam, cong_trong  # noqa: E402
import ban_hoc  # noqa: E402
import may_chu  # noqa: E402
import thiet_lap  # noqa: E402

T3_15H = datetime(2026, 12, 8, 15, 0)  # thứ Ba, ngoài giờ gia sư
BAI = {"loai": "toan", "ten": "Toán", "phut": 10}


class MatNhaGia:
    def __init__(self, tra):
        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                nd = json.dumps(tra).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(nd)))
                self.end_headers()
                self.wfile.write(nd)

            def log_message(self, *a):
                pass
        self.may = http.server.HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.may.serve_forever, daemon=True).start()
        self.url = "http://127.0.0.1:%d" % self.may.server_address[1]

    def dong(self):
        self.may.shutdown()
        self.may.server_close()


class TestBanHoc(CoThuMucTam):
    def setUp(self):
        super().setUp()
        self.tep = os.path.join(self.tmp.name, "ban_hoc.json")
        mock.patch.object(may_chu, "BAN_HOC_TEP", self.tep).start()
        mock.patch.object(may_chu, "con_co_mat_gan_nhat", None).start()
        thiet_lap.dat_pin("1234", thiet_lap.TEP)
        self.may = http.server.ThreadingHTTPServer(("127.0.0.1", 0), may_chu.XuLy)
        threading.Thread(target=self.may.serve_forever, daemon=True).start()

    def tearDown(self):
        self.may.shutdown()
        self.may.server_close()
        super().tearDown()

    def goi(self, pt, duong, body=None, pin=None):
        c = http.client.HTTPConnection("127.0.0.1", self.may.server_address[1])
        h = {}
        if pin:
            h["X-Ma-Pin"] = pin
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            h["Content-Type"] = "application/json"
        c.request(pt, duong, data, h)
        r = c.getresponse()
        nd = r.read()
        c.close()
        return r.status, nd

    def json(self, pt, duong, body=None, pin=None):
        ma, nd = self.goi(pt, duong, body, pin)
        return ma, json.loads(nd)

    def dat_hang(self, hang=None):
        return self.json("PUT", "/api/ban-hoc/hang",
                         {"hang": hang or [dict(BAI), dict(BAI, ten="Tiếng Việt")]}, "1234")

    def test_get_trang_thai_trong(self):
        ma, kq = self.json("GET", "/api/ban-hoc")
        self.assertEqual(ma, 200)
        self.assertEqual(kq["tong"], 0)
        self.assertIsNone(kq["con_co_mat"])

    def test_put_hang_can_pin(self):
        self.assertEqual(self.goi("PUT", "/api/ban-hoc/hang", {"hang": [BAI]})[0], 403)
        ma, kq = self.dat_hang()
        self.assertEqual(ma, 200)
        self.assertEqual(kq["tong"], 2)

    def test_put_hang_sai_tra_400(self):
        ma, _ = self.goi("PUT", "/api/ban-hoc/hang", {"hang": [dict(BAI, phut=0)]}, "1234")
        self.assertEqual(ma, 400)

    def test_bat_dau_roi_xong(self):
        _, kq = self.dat_hang()
        id1 = kq["dang_lam"]["id"]
        _, kq = self.json("POST", "/api/ban-hoc/bat-dau")
        self.assertIsNotNone(kq["buoi"])
        self.assertEqual([l for l, _ in self.su_kien("ban_hoc_bat_dau")], ["ban_hoc_bat_dau"])
        _, kq = self.json("POST", "/api/ban-hoc/xong?id=" + id1)
        self.assertEqual(kq["thu_tu"], 2)
        self.assertEqual(self.goi("POST", "/api/ban-hoc/xong?id=" + id1)[0], 409)

    def test_xong_ghi_su_kien(self):
        _, kq = self.dat_hang()
        self.json("POST", "/api/ban-hoc/xong?id=" + kq["dang_lam"]["id"])
        self.assertEqual(self.su_kien("ban_hoc_xong"), [("ban_hoc_xong", "Toán|10|0")])

    def test_xuong_luu_theo_id(self):
        _, kq = self.dat_hang()
        ma_bai = kq["dang_lam"]["id"]
        ma, kq = self.json("PUT", "/api/ban-hoc/xuong/" + ma_bai, {"sentences": ["Một.", "Hai."], "completed": False})
        self.assertEqual((ma, kq), (200, {"ok": True}))
        _, kq = self.json("GET", "/api/ban-hoc")
        self.assertEqual(kq["xuong"][ma_bai]["sentences"], ["Một.", "Hai."])

    def test_xong_bai_cuoi_ghi_ket_thuc(self):
        _, kq = self.dat_hang([dict(BAI)])
        self.json("POST", "/api/ban-hoc/bat-dau")
        self.assertEqual(self.su_kien("ban_hoc_ket_thuc"), [])
        _, kq = self.json("POST", "/api/ban-hoc/xong?id=" + kq["dang_lam"]["id"])
        self.assertIsNone(kq["buoi"])
        self.assertEqual(self.su_kien("ban_hoc_ket_thuc"), [("ban_hoc_ket_thuc", "")])

    def test_xong_chua_het_bai_khong_ket_thuc(self):
        _, kq = self.dat_hang()
        self.json("POST", "/api/ban-hoc/bat-dau")
        self.json("POST", "/api/ban-hoc/xong?id=" + kq["dang_lam"]["id"])
        self.assertEqual(self.su_kien("ban_hoc_ket_thuc"), [])

    def test_put_hang_rong_ghi_ket_thuc(self):
        self.dat_hang()
        self.json("POST", "/api/ban-hoc/bat-dau")
        ma, kq = self.json("PUT", "/api/ban-hoc/hang", {"hang": []}, "1234")
        self.assertEqual(ma, 200)
        self.assertIsNone(kq["buoi"])
        self.assertEqual(self.su_kien("ban_hoc_ket_thuc"), [("ban_hoc_ket_thuc", "")])
        self.json("PUT", "/api/ban-hoc/hang", {"hang": []}, "1234")  # không có buổi: không ghi thêm
        self.assertEqual(len(self.su_kien("ban_hoc_ket_thuc")), 1)

    def test_put_hang_id_sai_kieu_tra_400(self):
        ma, _ = self.goi("PUT", "/api/ban-hoc/hang", {"hang": [dict(BAI, id=5)]}, "1234")
        self.assertEqual(ma, 400)

    def test_put_duong_la_404(self):
        self.assertEqual(self.goi("PUT", "/api/ban-hoc/khong-co", {}, "1234")[0], 404)
        self.assertEqual(self.goi("PUT", "/khong-co", {})[0], 404)

    def test_phuc_vu_duong_co_null(self):
        dist = os.path.join(self.tmp.name, "dist")
        os.makedirs(dist)
        with open(os.path.join(dist, "index.html"), "w") as f:
            f.write("INDEX")
        with mock.patch.object(may_chu, "BAN_HOC_DIST", dist):
            self.assertEqual(self.goi("GET", "/ban-hoc/%00"), (200, b"INDEX"))
            self.assertEqual(self.goi("GET", "/ban-hoc/a%00b.js"), (200, b"INDEX"))

    def test_xuong_cu_chi_nhan_mot_lan(self):
        self.json("POST", "/api/ban-hoc/xuong-cu", {"a": 1})
        self.json("POST", "/api/ban-hoc/xuong-cu", {"a": 2})
        self.assertEqual(ban_hoc.doc(self.tep)["xuong_cu"], {"a": 1})

    def test_phuc_vu_dist_va_fallback(self):
        dist = os.path.join(self.tmp.name, "dist")
        os.makedirs(os.path.join(dist, "assets"))
        with open(os.path.join(dist, "index.html"), "w") as f:
            f.write("<html>INDEX</html>")
        with open(os.path.join(dist, "assets", "a.js"), "w") as f:
            f.write("var a=1;")
        with mock.patch.object(may_chu, "BAN_HOC_DIST", dist):
            self.assertEqual(self.goi("GET", "/ban-hoc/"), (200, b"<html>INDEX</html>"))
            self.assertEqual(self.goi("GET", "/ban-hoc/x"), (200, b"<html>INDEX</html>"))
            self.assertEqual(self.goi("GET", "/ban-hoc/assets/a.js"), (200, b"var a=1;"))
            self.assertEqual(self.goi("GET", "/ban-hoc")[0], 301)

    def test_chan_thoat_thu_muc(self):
        dist = os.path.join(self.tmp.name, "dist")
        os.makedirs(dist)
        with open(os.path.join(dist, "index.html"), "w") as f:
            f.write("INDEX")
        with open(os.path.join(self.tmp.name, "bi_mat.txt"), "w") as f:
            f.write("BIMAT")
        with mock.patch.object(may_chu, "BAN_HOC_DIST", dist):
            for d in ("/ban-hoc/../bi_mat.txt", "/ban-hoc/%2e%2e/bi_mat.txt"):
                self.assertNotIn(b"BIMAT", self.goi("GET", d)[1])

    def test_nhip_cong_gio_va_doc_lai_tu_tep(self):
        mat = MatNhaGia({"t": T3_15H.strftime(ban_hoc.DINH_DANG), "con": 1})
        self.addCleanup(mat.dong)
        mock.patch.object(may_chu, "MAT_NHA", mat.url).start()
        self.dat_hang()
        self.json("POST", "/api/ban-hoc/bat-dau")
        mau = collections.deque(maxlen=12)
        for _ in range(3):
            may_chu.nhip_ban_hoc(T3_15H, mau)
        self.assertEqual(ban_hoc.doc(self.tep)["hang"][0]["giay_ngoi"], 30)
        self.assertIs(may_chu.con_co_mat_gan_nhat, True)

    def test_nhip_con_null_khong_la_mau(self):
        mat = MatNhaGia({"t": T3_15H.strftime(ban_hoc.DINH_DANG), "con": None})
        self.addCleanup(mat.dong)
        mock.patch.object(may_chu, "MAT_NHA", mat.url).start()
        mau = collections.deque(maxlen=12)
        may_chu.nhip_ban_hoc(T3_15H, mau)
        self.assertEqual(len(mau), 0)
        self.assertIsNone(may_chu.con_co_mat_gan_nhat)

    def test_nhip_vang_lau_ghi_ket_thuc(self):
        mat = MatNhaGia({"t": T3_15H.strftime(ban_hoc.DINH_DANG), "con": 0})
        self.addCleanup(mat.dong)
        mock.patch.object(may_chu, "MAT_NHA", mat.url).start()
        self.dat_hang()
        self.json("POST", "/api/ban-hoc/bat-dau")
        du = ban_hoc.doc(self.tep)
        du["buoi"]["vang_tu"] = "2026-12-08T14:00:00"  # vắng từ 1 tiếng trước
        ban_hoc.ghi(du, self.tep)
        may_chu.nhip_ban_hoc(T3_15H, collections.deque(maxlen=12))
        self.assertIs(may_chu.con_co_mat_gan_nhat, False)
        self.assertIsNone(ban_hoc.doc(self.tep)["buoi"])
        self.assertEqual(self.su_kien("ban_hoc_ket_thuc"), [("ban_hoc_ket_thuc", "")])

    def test_nhip_mat_nha_tat(self):
        self.dat_hang()
        self.json("POST", "/api/ban-hoc/bat-dau")
        mau = collections.deque(maxlen=12)
        may_chu.nhip_ban_hoc(T3_15H, mau)
        self.assertEqual(ban_hoc.doc(self.tep)["hang"][0]["giay_ngoi"], 0)
        self.assertIsNone(may_chu.con_co_mat_gan_nhat)


if __name__ == "__main__":
    unittest.main()
