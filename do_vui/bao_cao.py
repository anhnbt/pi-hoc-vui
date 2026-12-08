"""Báo cáo ngày, tuần cho bố mẹ, tính thuần từ nhật ký Mắt Nhà. Chỉ dùng thư viện chuẩn.

Ngày báo cáo là [ngay 06:30, ngay+1 06:30) để đêm ngủ nằm trọn trong một ngày.
Lựa chọn đơn giản (đã chốt):
- khong_biet chỉ là khoảng trống > 3 phút GIỮA hai mẫu đếm liên tiếp trong cửa sổ; không tính từ đầu
  cửa sổ tới mẫu đầu hay từ mẫu cuối tới hết cửa sổ (ngày chưa có mẫu nào thì không có đoạn nào).
- "ngu" không có sự kiện day thì kết thúc ở 6:30 hôm sau (hết cửa sổ).
- Số phút trong tong làm tròn thành số nguyên; "choi" là tổng `giay` đã lưu chứ không phải bề rộng đoạn.
"""
import datetime, json, os

import luat
import so_nhat_ky

GIO_DAY = datetime.time(6, 30)
KHOANG_DUT = datetime.timedelta(minutes=3)   # mẫu cách nhau quá thế thì là "không biết"
GOP_PHUT = datetime.timedelta(minutes=3)     # hai phút có người cách nhau <= thế thì gộp
GOP_NHIP = datetime.timedelta(seconds=90)    # hai nhịp chơi cách nhau < thế thì gộp
TEN_TRO = {"do_vui": "Đố vui", "be": "Bé tập nói"}
MOT_PHUT = datetime.timedelta(minutes=1)


def _cua_so(ngay):
    tu = datetime.datetime.combine(ngay, GIO_DAY)
    return tu, tu + datetime.timedelta(days=1)


def _hm(t):
    return t.strftime("%H:%M")


def _phut_co_nguoi(mau):
    """mau: [(t, số người)] -> các phút (đầu phút) mà quá nửa số mẫu của phút đó > 0."""
    dem = {}
    for t, n in mau:
        p = t.replace(second=0, microsecond=0)
        co, tong = dem.get(p, (0, 0))
        dem[p] = (co + (1 if (n or 0) > 0 else 0), tong + 1)
    return sorted(p for p, (co, tong) in dem.items() if 2 * co > tong)


def _doan_hien_dien(mau):
    """-> [(đầu, cuối)]: gộp các phút có người cách nhau <= 3 phút; cuối = phút cuối + 1 phút."""
    ket, dau, cuoi = [], None, None
    for p in _phut_co_nguoi(mau):
        if dau is not None and p - cuoi <= GOP_PHUT:
            cuoi = p
            continue
        if dau is not None:
            ket.append((dau, cuoi + MOT_PHUT))
        dau = cuoi = p
    if dau is not None:
        ket.append((dau, cuoi + MOT_PHUT))
    return ket


def _tach_gia_su(tu, den):
    """Cắt [tu, den) theo ranh giới giờ gia sư -> [(đầu, cuối, trong_gio_gia_su)]."""
    ket, p = [], tu
    while p < den:
        co = luat.trong_gio_gia_su(p)
        q = p
        while q < den and luat.trong_gio_gia_su(q) == co:
            q += MOT_PHUT
        ket.append((p, min(q, den), co))
        p = q
    return ket


def _doan_choi(nhip):
    """-> [(đầu, cuối, tên trò, tổng giây)] gộp theo trò, nhịp cách nhau < 90 giây."""
    theo_tro = {}
    for t, tro, giay in nhip:
        theo_tro.setdefault(tro, []).append((t, giay or 0))
    ket = []
    for tro, ds in theo_tro.items():
        dau, truoc, giay_tong = None, None, 0
        for t, giay in ds:
            if dau is not None and t - truoc >= GOP_NHIP:
                ket.append((dau, truoc, TEN_TRO.get(tro, tro), giay_tong))
                dau, giay_tong = None, 0
            if dau is None:
                dau = t
            truoc = t
            giay_tong += giay
        if dau is not None:
            ket.append((dau, truoc, TEN_TRO.get(tro, tro), giay_tong))
    return ket


def _doan_ngu(cn, tu, den, mau_con, ngay):
    """-> (đầu, cuối, ghi_chú) hoặc None."""
    su_kien = so_nhat_ky.doc_su_kien(cn, tu, den)
    ngu = [t for t, l, _ in su_kien if l == "ngu"]
    day = [t for t, l, _ in su_kien if l == "day"]
    if ngu:
        dau, ghi_chu = ngu[0], ""
        day_dau = [t for t in day if t > dau]
        truoc = [t for t in ngu if not day_dau or t < day_dau[0]]
        dau = truoc[-1]
    else:
        dau, ghi_chu = luat.doan_gio_ngu(mau_con, ngay), "đoán"
        if dau is None:
            return None
    day_sau = [t for t in day if t > dau]
    return dau, (day_sau[0] if day_sau else den), ghi_chu


def _doc_ket_qua(duong, ngay):
    dung = tong = 0
    try:
        with open(duong, encoding="utf-8") as f:
            for dong in f:
                try:
                    d = json.loads(dong)
                except ValueError:
                    continue
                if isinstance(d, dict) and d.get("ngay") == ngay:
                    tong += 1
                    dung += 1 if d.get("dung") else 0
    except OSError:
        pass
    return dung, tong


def _phut(a, b):
    return (b - a).total_seconds() / 60


def _bao_cao_ngay(cn, ngay, ket_qua_jsonl):
    tu, den = _cua_so(ngay)
    dem = so_nhat_ky.doc_dem(cn, tu, den)
    doan = []  # (đầu, loai, cuối, ghi_chú, số phút)
    tong = {k: 0 for k in ("hoc", "hoc_co", "choi", "ngu", "bo_ngoi", "khong_biet")}

    def them(a, loai, b, ghi_chu="", phut=None):
        phut = _phut(a, b) if phut is None else phut
        doan.append((a, loai, b, ghi_chu, phut))
        khoa = "hoc" if loai == "hoc_co" else loai
        tong[khoa] += phut
        if loai == "hoc_co":
            tong["hoc_co"] += phut  # hoc đã gồm hoc_co, hoc_co hiện thêm riêng

    mau_con = [(t, con) for t, bo, con, _ in dem]
    for a, b in _doan_hien_dien(mau_con):
        for x, y, gs in _tach_gia_su(a, b):
            them(x, "hoc_co" if gs else "hoc", y)
    for a, b in _doan_hien_dien([(t, bo) for t, bo, con, _ in dem]):
        them(a, "bo_ngoi", b)
    for a, b, ten, giay in _doan_choi(so_nhat_ky.doc_nhip_choi(cn, tu, den)):
        them(a, "choi", b, ten, giay / 60.0)
    ngu = _doan_ngu(cn, tu, den, mau_con, ngay)
    if ngu:
        them(ngu[0], "ngu", ngu[1], ngu[2])
    for (t0, *_), (t1, *_) in zip(dem, dem[1:]):
        if t1 - t0 > KHOANG_DUT:
            them(t0, "khong_biet", t1)

    doan.sort(key=lambda d: (d[0], d[2]))
    tong = {k: int(round(v)) for k, v in tong.items()}
    dung, so_cau = _doc_ket_qua(ket_qua_jsonl, ngay.isoformat())
    tong["do_vui_dung"], tong["do_vui_tong"] = dung, so_cau
    tong["ban_hoc_bai"] = len(so_nhat_ky.doc_su_kien(cn, tu, den, "ban_hoc_xong"))
    return {
        "ngay": ngay.isoformat(),
        "doan": [{"loai": l, "tu": _hm(a), "den": _hm(b), "ghi_chu": g} for a, l, b, g, _ in doan],
        "tong": tong,
        "su_kien": [{"gio": _hm(t), "loai": l, "chi_tiet": c}
                    for t, l, c in so_nhat_ky.doc_su_kien(cn, tu, den)],
    }


ngay = _bao_cao_ngay


def tuan(cn, ngay_cuoi, ket_qua_jsonl):
    """7 ngày kết thúc ở ngay_cuoi: tong từng ngày, tổng cộng và giờ ngủ trung bình (phút)."""
    ds, ngu_phut = [], []
    for lui in range(6, -1, -1):
        d = ngay_cuoi - datetime.timedelta(days=lui)
        bc = _bao_cao_ngay(cn, d, ket_qua_jsonl)
        ds.append(dict(bc["tong"], ngay=bc["ngay"]))
        if any(x["loai"] == "ngu" for x in bc["doan"]):
            ngu_phut.append(bc["tong"]["ngu"])
    cong = {k: sum(d[k] for d in ds) for k in ds[0] if k != "ngay"}
    return {
        "tu": ds[0]["ngay"], "den": ds[-1]["ngay"],
        "ngay": ds, "tong": cong,
        "ngu_tb_phut": int(round(sum(ngu_phut) / len(ngu_phut))) if ngu_phut else None,
    }
