"""Luật nhắc thuần của Mắt Nhà: khi nào đứng dậy, uống nước, đi ngủ; đoán giờ con đi ngủ.

Không đụng camera, loa hay đĩa; chỉ nhận số liệu và giờ, trả về True/False. Chỉ dùng thư viện chuẩn
(may_chu.py nạp tệp này trên Pi).
"""
import datetime

from lich import VIEC_TOI

NGAY_GIA_SU = {2, 3, 6}                    # thứ Tư, thứ Năm, Chủ nhật (weekday())
GIA_SU_TU, GIA_SU_DEN = (18, 30), (20, 0)  # giờ học với cô
IM_GIA_SU_TU = (18, 25)                    # uống nước im từ 5 phút trước giờ học tới hết giờ học
BAT_DAU, HET = (14, 0), (21, 30)
NGOI_LAU = datetime.timedelta(minutes=30)
DUNG_DAY = datetime.timedelta(minutes=5)   # phòng trống chừng này thì đếm lại từ đầu
KHONG_NHAC = [((19, 10), (19, 25))]        # quanh giờ nhắc nghỉ khi học với cô (nhac_nghi.py)
KHONG_NHAC += [((v[0], v[1]), (v[0], v[1] + 5)) for v in VIEC_TOI]  # 5 phút sau câu nhắc tắm, dọn đồ chơi

CO_NGUOI_TRE = datetime.timedelta(minutes=3)    # mẫu mới nhất cũ hơn thế thì không biết
CO_NGUOI_CUA_SO = datetime.timedelta(seconds=60)
NGU_TOI_DA = 2
NGU_CACH_NHAU = datetime.timedelta(minutes=10)
NGU_TRONG_TU = (20, 28)                         # đoán giờ ngủ từ lúc này
NGU_TRONG_LIEN = datetime.timedelta(minutes=15)
NGU_HO_TOI_DA = datetime.timedelta(minutes=3)   # hai mẫu liên tiếp cách nhau quá thế thì chuỗi đứt


def _hm(bay_gio):
    return (bay_gio.hour, bay_gio.minute)


def trong_gio_gia_su(bay_gio):
    return bay_gio.weekday() in NGAY_GIA_SU and GIA_SU_TU <= _hm(bay_gio) < GIA_SU_DEN


def dang_tranh(bay_gio):
    """Lúc không nên nhắc uống nước, đứng dậy: quanh giờ nhắc nghỉ/việc tối, và cả giờ học với cô."""
    hm = _hm(bay_gio)
    if bay_gio.weekday() in NGAY_GIA_SU and IM_GIA_SU_TU <= hm < GIA_SU_DEN:
        return True
    return any(tu <= hm < den for tu, den in KHONG_NHAC)


def co_nguoi(mau, bay_gio):
    """mau: [(thời điểm, số người)] của một vùng. None nếu mẫu mới nhất đã cũ hơn 3 phút."""
    mau = [m for m in mau if m[0] <= bay_gio]
    if not mau:
        return None
    moi_nhat = max(m[0] for m in mau)
    if bay_gio - moi_nhat > CO_NGUOI_TRE:
        return None
    gan = [m for m in mau if bay_gio - m[0] <= CO_NGUOI_CUA_SO] or [max(mau, key=lambda m: m[0])]
    return 2 * sum(1 for _, n in gan if n > 0) > len(gan)


class NhacDungDay:
    """Bố ngồi liền `dung_day_sau` phút thì nhắc đứng dậy; hoãn nếu con đang ngồi ở bàn của con,
    hoặc đang lúc im lặng (dang_tranh: giờ học với cô, quanh các câu nhắc khác)."""

    def __init__(self, cai):
        self.ngoi_lau = datetime.timedelta(minutes=cai["dung_day_sau"])
        self.roi_ghe = datetime.timedelta(minutes=cai["roi_ghe"])
        self.ngoi_tu = self.vang_tu = None
        self.cho = False

    def _dat_lai(self):
        self.ngoi_tu = self.vang_tu = None
        self.cho = False

    def buoc(self, bay_gio, bo, con):
        if bo is None:
            self._dat_lai()
            return False
        if not bo:
            if self.vang_tu is None:
                self.vang_tu = bay_gio
            if bay_gio - self.vang_tu >= self.roi_ghe:
                self._dat_lai()
            return False
        self.vang_tu = None
        if self.ngoi_tu is None:
            self.ngoi_tu = bay_gio
        if not self.cho and bay_gio - self.ngoi_tu >= self.ngoi_lau:
            self.cho = True
        if self.cho and con is False and not dang_tranh(bay_gio):  # giờ học với cô, giờ nhắc khác: giữ lại
            self.cho = False
            self.ngoi_tu = bay_gio
            return True
        return False


class NhacUongNuoc:
    """Có người trong phòng liền 30 phút thì nhắc uống nước (14:00–21:30), trừ lúc đang tránh."""

    def __init__(self, ngoi_lau=NGOI_LAU, dung_day=DUNG_DAY):
        self.ngoi_lau, self.dung_day = ngoi_lau, dung_day
        self.ngoi_tu = self.vang_tu = None

    def buoc(self, bay_gio, co):
        if co is None:
            self.ngoi_tu = self.vang_tu = None
            return False
        if co:
            self.vang_tu = None
            if self.ngoi_tu is None:
                self.ngoi_tu = bay_gio
        else:
            if self.vang_tu is None:
                self.vang_tu = bay_gio
            if bay_gio - self.vang_tu >= self.dung_day:
                self.ngoi_tu = None
            return False
        if (bay_gio - self.ngoi_tu >= self.ngoi_lau and BAT_DAU <= _hm(bay_gio) < HET
                and not dang_tranh(bay_gio)):
            self.ngoi_tu = bay_gio  # nhắc xong thì đếm lại
            return True
        return False


class NhacNgu:
    """Từ giờ ngủ tới 23:59, con còn ở bàn thì nhắc; mỗi đêm tối đa 2 lần, cách nhau ít nhất 10 phút."""

    def __init__(self, cai):
        gio, phut = cai["gio_ngu"].split(":")
        self.gio_ngu = (int(gio), int(phut))
        self.dem_ngay = None
        self.da_nhac = 0
        self.lan_cuoi = None

    def buoc(self, bay_gio, con):
        if _hm(bay_gio) < self.gio_ngu:
            return False
        if self.dem_ngay != bay_gio.date():
            self.dem_ngay, self.da_nhac, self.lan_cuoi = bay_gio.date(), 0, None
        if con is not True or self.da_nhac >= NGU_TOI_DA:
            return False
        if self.lan_cuoi is not None and bay_gio - self.lan_cuoi < NGU_CACH_NHAU:
            return False
        self.da_nhac += 1
        self.lan_cuoi = bay_gio
        return True


def doan_gio_ngu(mau_con, ngay):
    """Lần đầu từ 20:28 của `ngay` bàn con trống liền 15 phút (mẫu cách nhau <= 3 phút); trả về lúc bắt đầu."""
    tu = datetime.datetime.combine(ngay, datetime.time(*NGU_TRONG_TU))
    mau = sorted(m for m in mau_con if m[0] >= tu)
    for i, (t0, n0) in enumerate(mau):
        if n0 != 0:
            continue
        truoc = t0
        for t, n in mau[i + 1:]:
            if n != 0 or t - truoc > NGU_HO_TOI_DA:
                break
            if t - t0 >= NGU_TRONG_LIEN:
                return t0
            truoc = t
    return None
