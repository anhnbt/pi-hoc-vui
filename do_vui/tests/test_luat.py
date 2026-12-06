import datetime, os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from luat import NhacDungDay, NhacNgu, NhacUongNuoc, co_nguoi, doan_gio_ngu, dang_tranh, trong_gio_gia_su

CAI = {"gio_ngu": "21:00", "dung_day_sau": 50, "roi_ghe": 3}
NGAY = datetime.datetime(2026, 11, 2)            # thứ Hai: không có gia sư
NGAY_CO_GIA_SU = datetime.datetime(2026, 12, 2)  # thứ Tư


def luc(gio, phut, ngay=NGAY):
    return ngay.replace(hour=gio, minute=phut)


def chay(nhac, tu, so_phut, *args):
    """Gọi nhac.buoc mỗi phút trong so_phut phút; trả về các giờ đã nhắc."""
    da_nhac = []
    for i in range(so_phut + 1):
        bay_gio = tu + datetime.timedelta(minutes=i)
        if nhac.buoc(bay_gio, *args):
            da_nhac.append((bay_gio.hour, bay_gio.minute))
    return da_nhac


class TestCoNguoi(unittest.TestCase):
    def test_co_nguoi_da_so(self):
        bg = luc(10, 0)
        mau = [(bg - datetime.timedelta(seconds=s), n) for s, n in [(50, 1), (40, 0), (30, 2), (20, 1), (10, 0), (0, 1)]]
        self.assertIs(co_nguoi(mau, bg), True)

    def test_co_nguoi_thieu_du_lieu(self):
        bg = luc(10, 0)
        self.assertIsNone(co_nguoi([(bg - datetime.timedelta(minutes=4), 1)], bg))
        self.assertIsNone(co_nguoi([], bg))

    def test_khong_co_mau_60_giay_thi_lay_mau_moi_nhat(self):
        bg = luc(10, 0)
        self.assertIs(co_nguoi([(bg - datetime.timedelta(minutes=2), 0)], bg), False)
        self.assertIs(co_nguoi([(bg - datetime.timedelta(minutes=2), 1)], bg), True)

    def test_bo_qua_mau_sau_bay_gio(self):
        bg = luc(10, 0)
        self.assertIsNone(co_nguoi([(bg + datetime.timedelta(seconds=10), 1)], bg))


class TestNhacDungDay(unittest.TestCase):
    def test_dung_day_sau_50_phut(self):
        self.assertEqual(chay(NhacDungDay(CAI), luc(9, 0), 100, True, False), [(9, 50), (10, 40)])

    def test_vang_2_phut_khong_dat_lai_vang_3_phut_thi_dat_lai(self):
        n = NhacDungDay(CAI)
        chay(n, luc(9, 0), 20, True, False)
        chay(n, luc(9, 21), 2, False, False)   # vắng 2 phút
        self.assertEqual(chay(n, luc(9, 24), 30, True, False), [(9, 50)])
        n = NhacDungDay(CAI)
        chay(n, luc(9, 0), 20, True, False)
        chay(n, luc(9, 21), 3, False, False)   # vắng 3 phút
        self.assertEqual(chay(n, luc(9, 25), 60, True, False), [(10, 15)])

    def test_cho_ban_con_trong(self):
        n = NhacDungDay(CAI)
        chay(n, luc(9, 0), 49, True, False)
        self.assertEqual(chay(n, luc(9, 50), 14, True, True), [])
        self.assertEqual(chay(n, luc(10, 5), 0, True, False), [(10, 5)])
        # nhắc xong chuỗi ngồi bắt đầu lại từ lúc nhắc
        self.assertEqual(chay(n, luc(10, 6), 60, True, False), [(10, 55)])

    def test_cho_khi_con_none(self):
        n = NhacDungDay(CAI)
        chay(n, luc(9, 0), 49, True, False)
        self.assertEqual(chay(n, luc(9, 50), 9, True, None), [])
        self.assertEqual(chay(n, luc(10, 0), 0, True, False), [(10, 0)])

    def test_bo_vang_thi_bo_nhac_dang_cho(self):
        n = NhacDungDay(CAI)
        chay(n, luc(9, 0), 49, True, False)
        chay(n, luc(9, 50), 4, True, True)       # đang hoãn
        chay(n, luc(9, 55), 3, False, True)      # bố rời ghế 3 phút
        self.assertEqual(chay(n, luc(9, 59), 5, True, False), [])

    def test_dung_day_im_trong_gio_gia_su(self):
        # Thứ Tư, bố ngồi từ 18:00, bàn con trống: đủ 50 phút lúc 18:50 nhưng đang giờ học với cô
        n = NhacDungDay(CAI)
        da_nhac = chay(n, luc(18, 0, NGAY_CO_GIA_SU), 150, True, False)
        # im trong 18:25–20:00, và 5 phút sau câu nhắc dọn đồ chơi 20:00; nhắc lúc đầu tiên được phép
        self.assertEqual(da_nhac[0], (20, 5))

    def test_dung_day_cho_qua_gio_tranh_roi_ma_bo_da_roi_ghe_thi_khong_nhac(self):
        n = NhacDungDay(CAI)
        chay(n, luc(18, 0, NGAY_CO_GIA_SU), 110, True, False)   # tới 19:50, đang chờ
        chay(n, luc(19, 51, NGAY_CO_GIA_SU), 4, False, False)   # bố rời ghế 4 phút: đếm lại
        self.assertEqual(chay(n, luc(19, 56, NGAY_CO_GIA_SU), 20, True, False), [])

    def test_chua_chia_vung_khong_nhac_dung_day(self):
        self.assertEqual(chay(NhacDungDay(CAI), luc(9, 0), 120, None, None), [])


class TestNhacUongNuoc(unittest.TestCase):
    def test_ngoi_du_30_phut_thi_nhac_roi_dem_lai(self):
        self.assertEqual(chay(NhacUongNuoc(), luc(15, 0), 65, True), [(15, 30), (16, 0)])

    def test_chua_du_30_phut_thi_khong_nhac(self):
        self.assertEqual(chay(NhacUongNuoc(), luc(15, 0), 29, True), [])

    def test_vang_ngan_khong_dem_lai(self):
        dem = NhacUongNuoc()
        chay(dem, luc(15, 0), 20, True)
        chay(dem, luc(15, 21), 3, False)   # ra ngoài 4 phút
        self.assertEqual(chay(dem, luc(15, 25), 10, True), [(15, 30)])

    def test_vang_5_phut_thi_dem_lai(self):
        dem = NhacUongNuoc()
        chay(dem, luc(15, 0), 20, True)
        chay(dem, luc(15, 21), 5, False)   # phòng trống 15:21–15:26
        self.assertEqual(chay(dem, luc(15, 27), 31, True), [(15, 57)])

    def test_none_dat_lai_chuoi(self):
        dem = NhacUongNuoc()
        chay(dem, luc(15, 0), 20, True)
        chay(dem, luc(15, 21), 0, None)
        self.assertEqual(chay(dem, luc(15, 22), 40, True), [(15, 52)])

    def test_khong_nhac_trong_gio_nhac_nghi_gia_su(self):
        self.assertTrue(dang_tranh(luc(19, 15)))
        self.assertEqual(chay(NhacUongNuoc(), luc(18, 45), 45, True), [(19, 25)])

    def test_khong_nhac_ngay_sau_cau_nhac_tam(self):
        self.assertTrue(dang_tranh(luc(18, 3)))
        self.assertFalse(dang_tranh(luc(18, 5)))

    def test_chi_nhac_trong_14_den_21_30(self):
        # đủ 30 phút từ 13:30 nhưng chưa tới giờ: nhắc ngay lúc 14:00
        self.assertEqual(chay(NhacUongNuoc(), luc(13, 0), 60, True), [(14, 0)])
        self.assertEqual(chay(NhacUongNuoc(), luc(13, 0), 59, True), [])
        self.assertEqual(chay(NhacUongNuoc(), luc(21, 0), 60, True), [])

    def test_uong_nuoc_im_trong_gio_gia_su(self):
        dem = NhacUongNuoc()
        da_nhac = chay(dem, luc(18, 0, NGAY_CO_GIA_SU), 150, True)
        # không nhắc trong 18:25–20:00; nhắc ở thời điểm đầu tiên được phép
        # (sau 20:05, vì 5 phút sau câu nhắc dọn đồ chơi 20:00 vẫn im)
        self.assertEqual(da_nhac[0], (20, 5))
        self.assertTrue(dang_tranh(luc(19, 59, NGAY_CO_GIA_SU)))
        self.assertTrue(dang_tranh(luc(18, 25, NGAY_CO_GIA_SU)))
        self.assertFalse(dang_tranh(luc(18, 24, NGAY_CO_GIA_SU)))
        self.assertFalse(dang_tranh(luc(18, 25, NGAY)))


class TestNhacNgu(unittest.TestCase):
    def test_nhac_ngu_toi_da_2_lan(self):
        self.assertEqual(chay(NhacNgu(CAI), luc(21, 0), 60, True), [(21, 0), (21, 10)])

    def test_nhac_ngu_truoc_gio_ngu_khong_nhac(self):
        self.assertEqual(chay(NhacNgu(CAI), luc(20, 0), 59, True), [])

    def test_nhac_ngu_khong_nhac_sau_nua_dem(self):
        self.assertEqual(chay(NhacNgu(CAI), luc(0, 5, NGAY + datetime.timedelta(days=1)), 60, True), [])

    def test_nhac_ngu_dem_moi_dat_lai(self):
        n = NhacNgu(CAI)
        self.assertEqual(chay(n, luc(21, 0), 30, True), [(21, 0), (21, 10)])
        ngay2 = NGAY + datetime.timedelta(days=1)
        self.assertEqual(chay(n, luc(21, 0, ngay2), 30, True), [(21, 0), (21, 10)])

    def test_nhac_ngu_cho_con_o_ban(self):
        self.assertEqual(chay(NhacNgu(CAI), luc(21, 0), 30, False), [])
        self.assertEqual(chay(NhacNgu(CAI), luc(21, 0), 30, None), [])

    def test_nhac_ngu_cach_nhau_10_phut_khi_con_den_muon(self):
        n = NhacNgu(CAI)
        chay(n, luc(21, 0), 4, False)
        self.assertEqual(chay(n, luc(21, 5), 30, True), [(21, 5), (21, 15)])


def mau_phut(tu, den, n):
    out, t = [], tu
    while t <= den:
        out.append((t, n))
        t += datetime.timedelta(minutes=1)
    return out


class TestDoanGioNgu(unittest.TestCase):
    D = datetime.date(2026, 11, 2)

    def test_doan_gio_ngu(self):
        mau = mau_phut(luc(20, 30), luc(20, 40), 1) + mau_phut(luc(20, 41), luc(21, 30), 0)
        self.assertEqual(doan_gio_ngu(mau, self.D), luc(20, 41))

    def test_doan_gio_ngu_bo_qua_khoang_trong_du_lieu(self):
        mau = mau_phut(luc(20, 30), luc(20, 40), 1) + mau_phut(luc(20, 41), luc(20, 45), 0) \
            + mau_phut(luc(21, 1), luc(21, 30), 0)
        self.assertEqual(doan_gio_ngu(mau, self.D), luc(21, 1))

    def test_chua_du_15_phut(self):
        self.assertIsNone(doan_gio_ngu(mau_phut(luc(20, 41), luc(20, 54), 0), self.D))

    def test_bo_qua_mau_truoc_20_28(self):
        self.assertIsNone(doan_gio_ngu(mau_phut(luc(20, 0), luc(20, 40), 0), self.D))

    def test_qua_nua_dem(self):
        sang = luc(0, 0, NGAY + datetime.timedelta(days=1))
        mau = mau_phut(luc(23, 50), luc(23, 59), 0) + mau_phut(sang, sang.replace(minute=10), 0)
        self.assertEqual(doan_gio_ngu(mau, self.D), luc(23, 50))


class TestGioGiaSu(unittest.TestCase):
    def test_gio_gia_su(self):
        self.assertTrue(trong_gio_gia_su(datetime.datetime(2026, 12, 6, 19, 0)))    # CN
        self.assertFalse(trong_gio_gia_su(datetime.datetime(2026, 12, 5, 19, 0)))   # T7
        self.assertFalse(trong_gio_gia_su(datetime.datetime(2026, 12, 2, 20, 0)))   # T4
        self.assertTrue(trong_gio_gia_su(datetime.datetime(2026, 12, 2, 18, 30)))
        self.assertFalse(trong_gio_gia_su(datetime.datetime(2026, 12, 2, 18, 29)))


if __name__ == "__main__":
    unittest.main()
