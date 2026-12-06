import datetime, os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import cau_noi
import mat_nha
import thiet_lap

GIAY_10 = datetime.timedelta(seconds=10)


def chay(bo_nhac, tu, den, n_bo, n_con, n_tong, co_vung):
    """Đưa mẫu 10 giây một lần từ `tu` tới hết `den`; trả [(thời điểm, các câu)] của các lần có câu."""
    mau = {"bo": [], "con": [], "tong": []}
    ra = []
    t = tu
    while t <= den:
        for ten, n in (("bo", n_bo), ("con", n_con), ("tong", n_tong)):
            mat_nha.them_mau(mau[ten], t, n)
        cau = bo_nhac.buoc(t, mau["bo"], mau["con"], mau["tong"], co_vung)
        if cau:
            ra.append((t, cau))
        t += GIAY_10
    return ra


class TestTachJpeg(unittest.TestCase):
    def test_tach_jpeg_qua_nhieu_manh(self):
        a = b"\xff\xd8" + b"anh-mot" + b"\xff\xd9"
        b = b"\xff\xd8" + b"anh-hai" + b"\xff\xd9"
        luong = b"rac" + a + b
        tach = mat_nha.TachJpeg()
        ra = tach.them(luong[:8]) + tach.them(luong[8:15]) + tach.them(luong[15:])
        self.assertEqual(ra, [a, b])

    def test_cat_giua_dau_danh_dau(self):
        a = b"\xff\xd8" + b"x" + b"\xff\xd9"
        tach = mat_nha.TachJpeg()
        ra = tach.them(b"rac\xff") + tach.them(b"\xd8x\xff") + tach.them(b"\xd9")
        self.assertEqual(ra, [a])

    def test_rac_khong_lam_dem_phinh(self):
        tach = mat_nha.TachJpeg()
        for _ in range(100):
            self.assertEqual(tach.them(b"r" * 1000), [])
        self.assertLess(len(tach._dem), 10)

    def test_thieu_cuoi_anh_khong_lam_dem_phinh(self):
        tach = mat_nha.TachJpeg(toi_da=5000)
        for _ in range(100):
            self.assertEqual(tach.them(b"\xff\xd8" + b"r" * 1000), [])
            self.assertLessEqual(len(tach._dem), 5000)
        tot = b"\xff\xd8" + b"tot" + b"\xff\xd9"
        self.assertEqual(tach.them(tot + tot), [tot, tot])

    def test_qua_tran_bo_toi_dau_anh_sau(self):
        tach = mat_nha.TachJpeg(toi_da=50)
        tot = b"\xff\xd8" + b"tot" + b"\xff\xd9"
        self.assertEqual(tach.them(b"\xff\xd8" + b"r" * 100 + tot), [tot])


class TestCanhGac(unittest.TestCase):
    def test_khoi_dong_lai_khi_lau_khong_co_khung(self):
        self.assertFalse(mat_nha.can_khoi_dong_lai(100.0, 129.0))
        self.assertTrue(mat_nha.can_khoi_dong_lai(100.0, 130.0))
        self.assertTrue(mat_nha.can_khoi_dong_lai(100.0, 200.0, toi_da=60))
        self.assertFalse(mat_nha.can_khoi_dong_lai(100.0, 159.0, toi_da=60))


class TestResetUsb(unittest.TestCase):
    """Webcam rớt khỏi USB (lỗi -71, /dev/video0 mất) thì chạy lại ffmpeg không đủ: phải khởi động lại bộ chia USB."""

    def test_chua_du_60_giay_thi_chua_reset(self):
        self.assertFalse(mat_nha.nen_reset_usb(100.0, None, 159.0))
        self.assertTrue(mat_nha.nen_reset_usb(100.0, None, 160.0))

    def test_reset_xong_doi_30_phut_moi_reset_lai(self):
        self.assertFalse(mat_nha.nen_reset_usb(100.0, 200.0, 200.0 + 30 * 60 - 1))
        self.assertTrue(mat_nha.nen_reset_usb(100.0, 200.0, 200.0 + 30 * 60))

    def test_lenh_chi_dong_vao_bo_chia_usb(self):
        lenh = " ".join(mat_nha.LENH_RESET_USB)
        self.assertIn("sudo -n", lenh)
        self.assertIn("/sys/bus/usb/devices/1-1/authorized", lenh)


class TestTrangThaiWebcam(unittest.TestCase):
    def test_hien_tai_bao_webcam(self):
        import http.server, threading, http.client, json

        for tuoi, mong in ((1.0, True), (mat_nha.KHUNG_CU + 1, False)):
            class GiaCamera:
                def lay(self, tuoi=tuoi):
                    return b"\xff\xd8\xff\xd9", tuoi

            may = http.server.ThreadingHTTPServer(("127.0.0.1", 0),
                                                  mat_nha.tao_xu_ly(GiaCamera(), mat_nha.TrangThai()))
            threading.Thread(target=may.serve_forever, daemon=True).start()
            cn = http.client.HTTPConnection("127.0.0.1", may.server_address[1], timeout=5)
            cn.request("GET", "/hien-tai")
            du_lieu = json.loads(cn.getresponse().read())
            cn.close()
            may.shutdown()
            may.server_close()
            self.assertIs(du_lieu["webcam"], mong, tuoi)


class TestMau(unittest.TestCase):
    def test_chi_giu_5_phut(self):
        mau = []
        t0 = datetime.datetime(2026, 11, 30, 15, 0)
        for i in range(60):
            mat_nha.them_mau(mau, t0 + i * GIAY_10, 1)
        self.assertEqual(mau[-1][0], t0 + 59 * GIAY_10)
        self.assertTrue(all(mau[-1][0] - t <= datetime.timedelta(minutes=5) for t, _ in mau))
        self.assertEqual(len(mau), 31)


class TestBoNhac(unittest.TestCase):
    def test_bo_nhac_khong_vung_chi_uong_nuoc(self):
        bo_nhac = mat_nha.Bo_nhac(thiet_lap.MAC_DINH)
        thu_hai = datetime.datetime(2026, 11, 30)  # weekday() 0, không có gia sư
        ra = chay(bo_nhac, thu_hai.replace(hour=14, minute=30), thu_hai.replace(hour=15),
                  n_bo=0, n_con=0, n_tong=1, co_vung=False)
        self.assertEqual(ra, [(thu_hai.replace(hour=15), [cau_noi.UONG_NUOC])])

    def test_bo_nhac_khong_vung_bo_ngoi_lau_khong_nhac_dung_day(self):
        bo_nhac = mat_nha.Bo_nhac(thiet_lap.MAC_DINH)
        thu_hai = datetime.datetime(2026, 11, 30)
        ra = chay(bo_nhac, thu_hai.replace(hour=9), thu_hai.replace(hour=10, minute=30),
                  n_bo=1, n_con=0, n_tong=1, co_vung=False)
        self.assertEqual(ra, [])

    def test_bo_nhac_ngu(self):
        bo_nhac = mat_nha.Bo_nhac(thiet_lap.MAC_DINH)
        thu_hai = datetime.datetime(2026, 11, 30)
        ra = chay(bo_nhac, thu_hai.replace(hour=20, minute=59), thu_hai.replace(hour=21),
                  n_bo=0, n_con=1, n_tong=1, co_vung=True)
        self.assertEqual(ra, [(thu_hai.replace(hour=21), [cau_noi.NHAC_NGU])])

    def test_bo_nhac_dung_day(self):
        bo_nhac = mat_nha.Bo_nhac(thiet_lap.MAC_DINH)
        thu_hai = datetime.datetime(2026, 11, 30)
        ra = chay(bo_nhac, thu_hai.replace(hour=9), thu_hai.replace(hour=9, minute=50),
                  n_bo=1, n_con=0, n_tong=1, co_vung=True)
        self.assertEqual(ra, [(thu_hai.replace(hour=9, minute=50), [cau_noi.DUNG_DAY])])

    def test_doi_thiet_lap_khong_mat_trang_thai(self):
        bo_nhac = mat_nha.Bo_nhac(thiet_lap.MAC_DINH)
        thu_hai = datetime.datetime(2026, 11, 30)
        mau = {"bo": [], "con": [], "tong": []}
        t = thu_hai.replace(hour=9)
        ra = []
        while t <= thu_hai.replace(hour=9, minute=30):
            for ten in mau:
                mat_nha.them_mau(mau[ten], t, 1 if ten != "con" else 0)
            if t == thu_hai.replace(hour=9, minute=20):
                bo_nhac.dat_cai(dict(thiet_lap.MAC_DINH, dung_day_sau=25))
            ra += [(t, c) for c in bo_nhac.buoc(t, mau["bo"], mau["con"], mau["tong"], True)]
            t += GIAY_10
        self.assertEqual(ra, [(thu_hai.replace(hour=9, minute=25), cau_noi.DUNG_DAY)])


class TestGioiHanLog(unittest.TestCase):
    def test_cung_loi_chi_ghi_moi_gio_mot_lan(self):
        g = mat_nha.GioiHanLog()
        t0 = datetime.datetime(2026, 12, 4, 10, 0)
        self.assertTrue(g.loi("hỏng A", t0))
        self.assertFalse(g.loi("hỏng A", t0 + GIAY_10))
        self.assertFalse(g.loi("hỏng A", t0 + datetime.timedelta(minutes=59)))
        self.assertTrue(g.loi("hỏng A", t0 + datetime.timedelta(hours=1)))
        self.assertFalse(g.loi("hỏng A", t0 + datetime.timedelta(hours=1, seconds=10)))

    def test_loi_khac_thi_ghi_ngay(self):
        g = mat_nha.GioiHanLog()
        t0 = datetime.datetime(2026, 12, 4, 10, 0)
        self.assertTrue(g.loi("hỏng A", t0))
        self.assertTrue(g.loi("hỏng B", t0 + GIAY_10))
        self.assertTrue(g.loi("hỏng A", t0 + 2 * GIAY_10))

    def test_hoi_phuc_ghi_mot_lan(self):
        g = mat_nha.GioiHanLog()
        t0 = datetime.datetime(2026, 12, 4, 10, 0)
        self.assertFalse(g.on())
        g.loi("hỏng A", t0)
        g.loi("hỏng A", t0 + GIAY_10)
        self.assertTrue(g.on())
        self.assertFalse(g.on())
        self.assertTrue(g.loi("hỏng A", t0 + 2 * GIAY_10))  # hỏng lại sau khi đã chạy lại thì ghi ngay


class TestPhucVu(unittest.TestCase):
    """/anh.jpg, /camera.mjpg: khung quá cũ (camera chết) thì trả 503, không đưa ảnh cũ."""

    def mo_may(self, tuoi):
        import http.server, threading

        class GiaCamera:
            def lay(self):
                return b"\xff\xd8anh\xff\xd9", tuoi

        may = http.server.ThreadingHTTPServer(("127.0.0.1", 0), mat_nha.tao_xu_ly(GiaCamera(), mat_nha.TrangThai()))
        threading.Thread(target=may.serve_forever, daemon=True).start()
        self.addCleanup(may.server_close)
        self.addCleanup(may.shutdown)
        return may.server_address[1]

    def goi(self, cong, duong):
        import http.client
        cn = http.client.HTTPConnection("127.0.0.1", cong, timeout=5)
        cn.request("GET", duong)
        tl = cn.getresponse()
        kq = tl.status, tl.read()
        cn.close()
        return kq

    def test_khung_cu_tra_503(self):
        cong = self.mo_may(mat_nha.KHUNG_CU + 1)
        for duong in ("/anh.jpg", "/camera.mjpg"):
            ma, noi_dung = self.goi(cong, duong)
            self.assertEqual(ma, 503, duong)
            self.assertIn("Camera", noi_dung.decode("utf-8"))

    def test_khung_moi_tra_anh(self):
        cong = self.mo_may(1.0)
        self.assertEqual(self.goi(cong, "/anh.jpg"), (200, b"\xff\xd8anh\xff\xd9"))


class TestNhatKy(unittest.TestCase):
    def test_ghi_log_vao_tep(self):
        import tempfile
        with tempfile.TemporaryDirectory() as thu_muc:
            duong = os.path.join(thu_muc, "log.txt")
            mat_nha.ghi_log("thử một dòng", duong)
            with open(duong, encoding="utf-8") as f:
                dong = f.read()
        self.assertRegex(dong, r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d thử một dòng\n$")


if __name__ == "__main__":
    unittest.main()
