"""Đếm giờ chơi TV mỗi ngày và quyết định khoá (hết giờ / giờ đi ngủ).

Chỉ dùng thư viện chuẩn (may_chu.py nhập mô-đun này). Ngày chơi bắt đầu lúc gio_day (6:30):
trước đó vẫn tính là hôm qua.
"""
import json, math, os
from datetime import date, datetime, timedelta

TEP = "~/hoc/gio_choi.json"
NHIP_TOI_DA = 30  # giây cộng tối đa cho một nhịp


def _phut(chuoi):
    g, p = chuoi.split(":")
    return int(g) * 60 + int(p)


def ngay_choi(bay_gio, gio_day="06:30"):
    if bay_gio.hour * 60 + bay_gio.minute < _phut(gio_day):
        return bay_gio.date() - timedelta(days=1)
    return bay_gio.date()


class DongHo:
    def __init__(self, duong=TEP):
        self.duong = os.path.expanduser(duong)
        self.ngay = None
        self._dat_lai(None)
        try:
            with open(self.duong, encoding="utf-8") as f:
                d = json.load(f)
            self.ngay = date.fromisoformat(d["ngay"])
            self.giay = float(d["giay"])
            self.them_phut = int(d["them_phut"])
            self.mo_khoa = bool(d["mo_khoa"])
            nc = d.get("nhip_cuoi")
            self.nhip_cuoi = datetime.fromisoformat(nc) if nc else None
        except (OSError, ValueError, KeyError, TypeError):
            self.ngay = None
            self._dat_lai(None)

    def _dat_lai(self, ngay):
        self.ngay = ngay
        self.giay = 0
        self.them_phut = 0
        self.mo_khoa = False
        self.nhip_cuoi = None

    def _dong_bo(self, bay_gio, cai):
        """Sang ngày chơi mới thì đặt lại; trả True nếu có đổi."""
        ngay = ngay_choi(bay_gio, cai["gio_day"])
        if ngay != self.ngay:
            self._dat_lai(ngay)
            return True
        return False

    def _ghi(self):
        du_lieu = {"ngay": self.ngay.isoformat(), "giay": self.giay, "them_phut": self.them_phut,
                   "mo_khoa": self.mo_khoa,
                   "nhip_cuoi": self.nhip_cuoi.isoformat() if self.nhip_cuoi else None}
        os.makedirs(os.path.dirname(self.duong) or ".", exist_ok=True)
        tam = self.duong + ".tmp"
        with open(tam, "w", encoding="utf-8") as f:
            json.dump(du_lieu, f)
        os.replace(tam, self.duong)

    def nhip(self, bay_gio, cai):
        self._dong_bo(bay_gio, cai)
        cong = 0
        if self.nhip_cuoi is not None:
            cong = max(0, min((bay_gio - self.nhip_cuoi).total_seconds(), NHIP_TOI_DA))
        self.giay += cong
        self.nhip_cuoi = bay_gio
        self._ghi()
        return cong

    def them(self, phut, bay_gio, cai):
        self._dong_bo(bay_gio, cai)
        self.them_phut += phut
        self._ghi()

    def mo_khoa_hom_nay(self, bay_gio, cai):
        self._dong_bo(bay_gio, cai)
        self.mo_khoa = True
        self._ghi()


def _gioi_han(bay_gio, cai):
    cuoi_tuan = ngay_choi(bay_gio, cai["gio_day"]).weekday() in (5, 6)
    return cai["choi_cuoi_tuan"] if cuoi_tuan else cai["choi_ngay_thuong"]


def _con_phut(dong_ho, bay_gio, cai):
    con_giay = (_gioi_han(bay_gio, cai) + dong_ho.them_phut) * 60 - dong_ho.giay
    return max(0, math.ceil(con_giay / 60))


def _di_ngu(bay_gio, cai):
    p = bay_gio.hour * 60 + bay_gio.minute
    ngu, day = _phut(cai["gio_ngu"]), _phut(cai["gio_day"])
    if ngu <= day:
        return ngu <= p < day
    return p >= ngu or p < day


def trang_thai_khoa(bay_gio, dong_ho, cai):
    if dong_ho._dong_bo(bay_gio, cai):
        dong_ho._ghi()
    con = _con_phut(dong_ho, bay_gio, cai)
    if dong_ho.mo_khoa:
        return {"khoa": None, "con_phut": con, "sap_het": False}
    if _di_ngu(bay_gio, cai):
        khoa = "di_ngu"
    elif dong_ho.giay >= (_gioi_han(bay_gio, cai) + dong_ho.them_phut) * 60:
        khoa = "het_gio"
    else:
        khoa = None
    return {"khoa": khoa, "con_phut": con, "sap_het": khoa is None and 1 <= con <= 5}
