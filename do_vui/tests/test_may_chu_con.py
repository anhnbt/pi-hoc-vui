import http.client, http.server, json, os, socket, subprocess, sys, tempfile, threading, types, unittest
from datetime import datetime
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
try:
    import serial  # noqa: F401  (có trên Pi)
except ImportError:
    sys.modules["serial"] = types.ModuleType("serial")  # Windows không có pyserial

import cau_noi
import gio_choi
import loa
import may_chu
import so_nhat_ky
import thiet_lap
import vung

T2_15H = datetime(2026, 11, 2, 15, 0)  # thứ Hai, giới hạn 30 phút


def cong_trong():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class CoThuMucTam(unittest.TestCase):
    """Mọi tệp máy chủ đụng tới đều nằm trong thư mục tạm."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = self.tmp.name
        for v in [
            mock.patch.object(thiet_lap, "TEP", os.path.join(t, "thiet_lap.json")),
            mock.patch.object(so_nhat_ky, "DB", os.path.join(t, "mat_nha.db")),
            mock.patch.object(gio_choi, "TEP", os.path.join(t, "gio_choi.json")),
            mock.patch.object(vung, "TEP", os.path.join(t, "vung.json")),
            mock.patch.object(loa, "KHOA", os.path.join(t, "loa.lock")),
            mock.patch.object(may_chu, "KET_QUA", os.path.join(t, "ket_qua.jsonl")),
            mock.patch.object(may_chu, "NHAT_KY", os.path.join(t, "log.txt")),
            mock.patch.object(may_chu, "NGHI_HOC", os.path.join(t, "nghi_hoc.txt")),
            mock.patch.object(may_chu, "GIA_SU", os.path.join(t, "gia_su.json")),
            mock.patch.object(may_chu, "MAT_NHA", "http://127.0.0.1:%d" % cong_trong()),
            mock.patch.object(may_chu, "_dong_ho", None),
        ]:
            v.start()
        self.phat = mock.patch.object(loa, "phat").start()

    def tearDown(self):
        mock.patch.stopall()
        self.tmp.cleanup()

    def su_kien(self, loai=None):
        cn = so_nhat_ky.mo(so_nhat_ky.DB)
        try:
            return [(l, c) for _, l, c in so_nhat_ky.doc_su_kien(
                cn, datetime(2000, 1, 1), datetime(2100, 1, 1), loai)]
        finally:
            cn.close()

    def nhat_ky(self):
        try:
            with open(may_chu.NHAT_KY, encoding="utf-8") as f:
                return f.read()
        except OSError:
            return ""


class TestMayChuCon(CoThuMucTam):
    def setUp(self):
        super().setUp()
        self.may = http.server.ThreadingHTTPServer(("127.0.0.1", 0), may_chu.XuLy)
        self.luong = threading.Thread(target=self.may.serve_forever, daemon=True)
        self.luong.start()

    def tearDown(self):
        self.may.shutdown()
        self.may.server_close()
        super().tearDown()

    def goi(self, phuong_thuc, duong, than=None, pin=None):
        cn = http.client.HTTPConnection("127.0.0.1", self.may.server_address[1], timeout=10)
        tieu_de = {}
        if pin is not None:
            tieu_de["X-Ma-Pin"] = pin
        if than is not None and not isinstance(than, bytes):
            than = json.dumps(than).encode()
            tieu_de["Content-Type"] = "application/json"
        cn.request(phuong_thuc, duong, body=than, headers=tieu_de)
        tl = cn.getresponse()
        noi_dung = tl.read()
        cn.close()
        return tl.status, tl.getheader("Content-Type") or "", noi_dung

    def json(self, *a, **k):
        ma, _, noi_dung = self.goi(*a, **k)
        self.assertEqual(ma, 200, noi_dung)
        return json.loads(noi_dung)

    # --- Chuyển tiếp Mắt Nhà ---
    def test_chuyen_tiep_khi_mat_nha_tat(self):
        for duong in ("/mat/hien-tai", "/mat/anh.jpg", "/camera.mjpg"):
            ma, kieu, noi_dung = self.goi("GET", duong)
            self.assertEqual(ma, 503, duong)
            self.assertIn("text/plain", kieu)
            self.assertEqual(noi_dung.decode("utf-8"), "Camera chưa sẵn sàng")

    def test_chuyen_tiep_khi_mat_nha_chay(self):
        da_hoi = []

        class GiaMatNha(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                da_hoi.append(self.path)
                if self.path == "/hien-tai":
                    du_lieu, kieu = b'{"tong": 2}', "application/json"
                elif self.path == "/anh.jpg":
                    du_lieu, kieu = b"\xff\xd8anh", "image/jpeg"
                else:
                    du_lieu, kieu = b"--khung\r\nA" * 50, "multipart/x-mixed-replace; boundary=khung"
                self.send_response(200)
                self.send_header("Content-Type", kieu)
                self.end_headers()
                self.wfile.write(du_lieu)

            def log_message(self, *a):
                pass

        gia = http.server.ThreadingHTTPServer(("127.0.0.1", 0), GiaMatNha)
        threading.Thread(target=gia.serve_forever, daemon=True).start()
        try:
            with mock.patch.object(may_chu, "MAT_NHA", "http://127.0.0.1:%d" % gia.server_address[1]):
                ma, kieu, noi_dung = self.goi("GET", "/mat/hien-tai")
                self.assertEqual((ma, noi_dung), (200, b'{"tong": 2}'))
                self.assertIn("application/json", kieu)
                ma, kieu, noi_dung = self.goi("GET", "/mat/anh.jpg")
                self.assertEqual((ma, kieu, noi_dung), (200, "image/jpeg", b"\xff\xd8anh"))
                ma, kieu, noi_dung = self.goi("GET", "/camera.mjpg?t=123")
                self.assertEqual(ma, 200)
                self.assertTrue(kieu.startswith("multipart/x-mixed-replace"))
                self.assertEqual(noi_dung, b"--khung\r\nA" * 50)
        finally:
            gia.shutdown()
            gia.server_close()
        self.assertEqual(da_hoi, ["/hien-tai", "/anh.jpg", "/camera.mjpg"])

    # --- Lời nhắn ---
    def tep_loi_nhan(self, chu):
        tep = os.path.join(self.tmp.name, may_chu.ten_file(chu))
        open(tep, "wb").close()
        return tep

    def test_noi_phat_qua_loa(self):
        with mock.patch.object(may_chu, "AM_THANH", self.tmp.name):
            tep = self.tep_loi_nhan("Chào con")
            ma, _, noi_dung = self.goi("POST", "/noi?loa=pi", "Chào con".encode())
        self.assertEqual((ma, noi_dung.decode()), (200, "Đã đọc"))
        self.phat.assert_called_once_with(tep, timeout=60)
        self.assertIn("Lời nhắn (pi): Chào con", self.nhat_ky())

    def test_noi_khi_loa_hong_bao_loi_ro(self):
        for loi in (subprocess.TimeoutExpired("aplay", 60), OSError("không có aplay")):
            self.phat.side_effect = loi
            with mock.patch.object(may_chu, "AM_THANH", self.tmp.name):
                self.tep_loi_nhan("Chào con")
                ma, _, noi_dung = self.goi("POST", "/noi?loa=pi", "Chào con".encode())
            self.assertEqual(ma, 500)
            self.assertIn("Loa không phát được", noi_dung.decode())
        self.assertIn("Lỗi phát loa", self.nhat_ky())

    # --- PIN ---
    def test_api_bo_me_can_pin(self):
        ma, _, _ = self.goi("POST", "/con/mo-khoa")
        self.assertEqual(ma, 403)
        self.assertEqual(self.goi("POST", "/con/dat-pin?pin=1234")[0], 200)
        self.assertEqual(self.goi("POST", "/con/mo-khoa", pin="9999")[0], 403)
        self.assertEqual(self.goi("POST", "/con/mo-khoa")[0], 403)
        self.assertEqual(self.goi("POST", "/con/mo-khoa", pin="1234")[0], 200)
        self.assertEqual(self.goi("POST", "/con/dat-pin?pin=5678")[0], 403)
        self.assertTrue(thiet_lap.dung_pin(thiet_lap.doc(thiet_lap.TEP), "1234"))
        self.assertEqual(self.su_kien("mo_khoa"), [("mo_khoa", "bo_me")])

    def test_dat_pin_sai_dang(self):
        self.assertEqual(self.goi("POST", "/con/dat-pin?pin=12a4")[0], 400)
        self.assertEqual(self.goi("POST", "/con/dat-pin")[0], 400)
        self.assertIsNone(thiet_lap.doc(thiet_lap.TEP)["pin"])

    def test_moi_api_bo_me_deu_can_pin(self):
        thiet_lap.dat_pin("1234", thiet_lap.TEP)
        for phuong_thuc, duong in [("POST", "/con/them"), ("POST", "/con/mo-khoa"), ("POST", "/con/ngu"),
                                   ("POST", "/con/day"), ("GET", "/cai-dat"), ("POST", "/cai-dat"),
                                   ("POST", "/vung"), ("GET", "/bao-cao")]:
            self.assertEqual(self.goi(phuong_thuc, duong, pin="0000")[0], 403, duong)
        self.assertEqual(self.su_kien(), [])

    def test_khi_chua_co_pin_api_bo_me_bi_chan(self):
        self.assertEqual(self.goi("POST", "/con/ngu", pin="")[0], 403)

    # --- Giờ chơi ---
    def test_nhip_choi_tra_trang_thai(self):
        kq = self.json("POST", "/choi?tro=do_vui")
        self.assertEqual(set(kq), {"khoa", "con_phut", "sap_het"})
        self.json("POST", "/choi?tro=be")
        cn = so_nhat_ky.mo(so_nhat_ky.DB)
        try:
            nhip = so_nhat_ky.doc_nhip_choi(cn, datetime(2000, 1, 1), datetime(2100, 1, 1))
        finally:
            cn.close()
        self.assertEqual([tro for _, tro, _ in nhip], ["do_vui", "be"])
        self.assertTrue(all(0 <= giay <= 30 for _, _, giay in nhip))
        self.assertTrue(os.path.exists(gio_choi.TEP))

    def test_nhip_choi_tro_la_bi_tu_choi(self):
        self.assertEqual(self.goi("POST", "/choi?tro=game")[0], 400)
        self.assertEqual(self.goi("POST", "/choi")[0], 400)

    def test_con_trang_thai(self):
        kq = self.json("GET", "/con/trang-thai")
        self.assertEqual(set(kq), {"khoa", "con_phut", "da_choi_phut", "gioi_han_phut", "co_pin"})
        self.assertFalse(kq["co_pin"])
        self.assertEqual(kq["da_choi_phut"], 0)
        self.assertIn(kq["gioi_han_phut"], (30, 60))
        thiet_lap.dat_pin("1234", thiet_lap.TEP)
        self.assertTrue(self.json("GET", "/con/trang-thai")["co_pin"])

    def test_them_ngu_day_ghi_su_kien(self):
        thiet_lap.dat_pin("1234", thiet_lap.TEP)
        truoc = self.json("GET", "/con/trang-thai")["gioi_han_phut"]
        kq = self.json("POST", "/con/them", pin="1234")
        self.assertEqual(kq["gioi_han_phut"], truoc + 15)
        self.json("POST", "/con/ngu", pin="1234")
        self.json("POST", "/con/day", pin="1234")
        self.assertEqual(self.su_kien(), [("them", "bo_me 15"), ("ngu", "bo_me"), ("day", "bo_me")])

    # --- Cài đặt, vùng, báo cáo ---
    def test_cai_dat_khong_lo_pin(self):
        thiet_lap.dat_pin("1234", thiet_lap.TEP)
        kq = self.json("GET", "/cai-dat", pin="1234")
        self.assertNotIn("pin", kq)
        self.assertEqual(kq["choi_ngay_thuong"], 30)
        kq = self.json("POST", "/cai-dat", {"choi_ngay_thuong": 45}, pin="1234")
        self.assertNotIn("pin", kq)
        self.assertEqual(kq["choi_ngay_thuong"], 45)
        self.assertEqual(thiet_lap.doc(thiet_lap.TEP)["choi_ngay_thuong"], 45)
        self.assertEqual(self.goi("POST", "/cai-dat", {"pin": None}, pin="1234")[0], 400)
        self.assertEqual(self.goi("POST", "/cai-dat", {"choi_ngay_thuong": "x"}, pin="1234")[0], 400)
        self.assertEqual(self.goi("POST", "/cai-dat", b"khong phai json", pin="1234")[0], 400)
        self.assertEqual(self.goi("POST", "/cai-dat", [1, 2], pin="1234")[0], 400)
        self.assertTrue(thiet_lap.dung_pin(thiet_lap.doc(thiet_lap.TEP), "1234"))

    def test_vung(self):
        thiet_lap.dat_pin("1234", thiet_lap.TEP)
        v = {"bo": [0, 0, 0.5, 1], "con": [0.5, 0, 0.5, 1]}
        self.json("POST", "/vung", v, pin="1234")
        self.assertEqual(vung.doc(vung.TEP), v)
        self.assertEqual(self.goi("POST", "/vung", {"bo": [0, 0, 2, 1]}, pin="1234")[0], 400)

    def test_get_vung_can_pin(self):
        thiet_lap.dat_pin("1234", thiet_lap.TEP)
        self.assertEqual(self.goi("GET", "/vung")[0], 403)
        self.assertEqual(self.goi("GET", "/vung", pin="0000")[0], 403)

    def test_get_vung_tra_vung_da_luu(self):
        thiet_lap.dat_pin("1234", thiet_lap.TEP)
        self.assertEqual(self.json("GET", "/vung", pin="1234"), {"bo": None, "con": None})
        v = {"bo": [0, 0, 0.5, 1], "con": [0.5, 0, 0.5, 1]}
        vung.ghi(v, vung.TEP)
        self.assertEqual(self.json("GET", "/vung", pin="1234"), v)

    def test_bao_cao(self):
        thiet_lap.dat_pin("1234", thiet_lap.TEP)
        kq = self.json("GET", "/bao-cao?ngay=2026-11-02&kieu=ngay", pin="1234")
        self.assertEqual(kq["ngay"], "2026-11-02")
        self.assertIn("tong", kq)
        kq = self.json("GET", "/bao-cao?ngay=2026-11-08&kieu=tuan", pin="1234")
        self.assertEqual((kq["tu"], kq["den"]), ("2026-11-02", "2026-11-08"))
        self.assertIn("ngay", self.json("GET", "/bao-cao", pin="1234"))
        self.assertEqual(self.goi("GET", "/bao-cao?ngay=hom-qua", pin="1234")[0], 400)
        self.assertEqual(self.goi("GET", "/bao-cao?kieu=thang", pin="1234")[0], 400)

    def test_trang_html(self):
        for duong, tep in (("/con", "/bo_me.html"), ("/bao-cao-trang", "/bao_cao.html"),
                           ("/chia-vung", "/chia_vung.html")):
            with mock.patch.object(http.server.SimpleHTTPRequestHandler, "do_GET",
                                   lambda xu_ly: xu_ly.tra_loi_chu(200, xu_ly.path)):
                ma, _, noi_dung = self.goi("GET", duong)
            self.assertEqual((ma, noi_dung.decode()), (200, tep))


class TestCanhKhoa(CoThuMucTam):
    def setUp(self):
        super().setUp()
        self.phim = []
        mock.patch.object(may_chu, "gui_phim", self.phim.append).start()
        mock.patch.object(cau_noi, "tep", lambda cau: os.path.join(self.tmp.name, cau_noi_ten(cau))).start()
        for cau in (cau_noi.HET_GIO, cau_noi.SAP_HET):
            open(os.path.join(self.tmp.name, cau_noi_ten(cau)), "wb").close()
        self.cai = thiet_lap.doc(thiet_lap.TEP)

    def dat_giay(self, giay):
        with may_chu.khoa_dong_ho:
            dh = may_chu.dong_ho()
            gio_choi.trang_thai_khoa(T2_15H, dh, self.cai)
            dh.giay = giay

    def test_het_gio_doi_man_ghi_su_kien_va_noi_mot_lan(self):
        nho = {}
        may_chu.canh_khoa_mot_lan(T2_15H, nho)
        self.assertEqual(self.phim, [])
        self.dat_giay(30 * 60)
        may_chu.canh_khoa_mot_lan(T2_15H, nho)
        may_chu.canh_khoa_mot_lan(T2_15H, nho)
        self.assertEqual(self.phim, ["man_cho"])
        self.assertEqual(self.su_kien("khoa"), [("khoa", "het_gio")])
        self.assertEqual(self.phat.call_args_list,
                         [mock.call(os.path.join(self.tmp.name, cau_noi_ten(cau_noi.HET_GIO)))])
        self.assertIn("het_gio", self.nhat_ky())

    def test_di_ngu_khong_noi_het_gio(self):
        may_chu.canh_khoa_mot_lan(datetime(2026, 11, 2, 21, 0), {})
        self.assertEqual(self.phim, ["man_cho"])
        self.assertEqual(self.su_kien("khoa"), [("khoa", "di_ngu")])
        self.phat.assert_not_called()

    def test_sap_het_noi_mot_lan_trong_ngay(self):
        nho = {}
        self.dat_giay(26 * 60)
        may_chu.canh_khoa_mot_lan(T2_15H, nho)
        may_chu.canh_khoa_mot_lan(T2_15H, nho)
        self.assertEqual(self.phat.call_count, 1)
        self.assertEqual(self.phat.call_args[0][0], os.path.join(self.tmp.name, cau_noi_ten(cau_noi.SAP_HET)))
        self.assertEqual([l for l, _ in self.su_kien()], ["sap_het"])
        self.assertEqual(self.phim, [])

    def test_thieu_giong_doc_thi_ghi_log_va_bo_qua(self):
        os.remove(os.path.join(self.tmp.name, cau_noi_ten(cau_noi.HET_GIO)))
        self.dat_giay(30 * 60)
        may_chu.canh_khoa_mot_lan(T2_15H, {})
        self.phat.assert_not_called()
        self.assertIn("Thiếu giọng đọc: " + cau_noi.HET_GIO, self.nhat_ky())

    def test_trang_thai_man_cho_nhan_khoa(self):
        self.dat_giay(30 * 60)
        with mock.patch.object(may_chu.lich, "trang_thai", return_value={}) as tt:
            may_chu.trang_thai_bay_gio(T2_15H)
        self.assertEqual(tt.call_args.kwargs["khoa"], "het_gio")

    def test_xem_gio_khac_khong_dat_lai_dong_ho(self):
        self.dat_giay(10 * 60)
        may_chu.trang_thai_bay_gio(datetime(2026, 11, 20, 15, 0))  # /man-cho/trang-thai?gio=...
        with may_chu.khoa_dong_ho:
            self.assertEqual(may_chu.dong_ho().giay, 10 * 60)


def cau_noi_ten(cau):
    return may_chu.ten_file(cau)


class TestBaoKhoc(CoThuMucTam):
    def test_loa_hong_khong_lam_vo_luong(self):
        self.phat.side_effect = subprocess.TimeoutExpired("aplay", 30)

        class LuongNgay:  # chạy luôn trong luồng test để bắt được lỗi
            def __init__(self, target, args=(), daemon=None):
                self.viec, self.args = target, args

            def start(self):
                self.viec(*self.args)

        with mock.patch.object(may_chu, "gui_phim"), mock.patch.object(may_chu.threading, "Thread", LuongNgay):
            may_chu.bao_khoc(-20)
        self.phat.assert_called_once()
        self.assertIn("Lỗi phát loa", self.nhat_ky())
        self.assertIn("Báo em bé khóc", self.nhat_ky())


class TestCauNoi(unittest.TestCase):
    def test_tep_nam_trong_am_thanh(self):
        import tao_cau_hoi
        self.assertEqual(cau_noi.tep(cau_noi.HET_GIO),
                         os.path.join(tao_cau_hoi.AM_THANH, tao_cau_hoi.ten_file(cau_noi.HET_GIO)))
        self.assertEqual(cau_noi.SAP_HET, "Tùng Lâm ơi, còn năm phút chơi nữa thôi nhé!")


class TestNhapMayChu(unittest.TestCase):
    def test_khong_bat_piper_luc_nhap(self):
        self.assertIsNone(may_chu.doc_nhanh)
        self.assertFalse(hasattr(may_chu, "WEBCAM"))
        self.assertFalse(hasattr(may_chu.XuLy, "phat_camera"))


if __name__ == "__main__":
    unittest.main()
