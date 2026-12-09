"""Bàn học: hàng bài tập, buổi học và Xưởng viết đoạn. Một tệp JSON, ghi nguyên tử."""
import json, os, secrets
from datetime import datetime, timedelta

import gio_choi

TEP = os.path.expanduser("~/hoc/ban_hoc.json")
PHUT_MAC_DINH = {"toan": 10, "chinh_ta": 10, "tap_doc": 5, "viet_doan": 15, "khac": 10}
VANG_TOI_DA = timedelta(minutes=30)
GIU_XONG = timedelta(days=7)
NHIP = 10  # giây
DINH_DANG = "%Y-%m-%dT%H:%M:%S"


def _mac_dinh():
    return {"hang": [], "buoi": None, "xuong": {}, "xuong_cu": None}


def doc(duong=TEP):
    kq = _mac_dinh()
    try:
        with open(duong, encoding="utf-8") as f:
            du_lieu = json.load(f)
    except (OSError, ValueError):
        return kq
    if not isinstance(du_lieu, dict):
        return kq
    if isinstance(du_lieu.get("hang"), list):
        kq["hang"] = [b for b in du_lieu["hang"]
                      if isinstance(b, dict) and isinstance(b.get("id"), str)]
    if isinstance(du_lieu.get("buoi"), dict):
        kq["buoi"] = du_lieu["buoi"]
    if isinstance(du_lieu.get("xuong"), dict):
        kq["xuong"] = du_lieu["xuong"]
    if isinstance(du_lieu.get("xuong_cu"), dict):
        kq["xuong_cu"] = du_lieu["xuong_cu"]
    return kq


def ghi(du_lieu, duong=TEP):
    thu_muc = os.path.dirname(duong)
    if thu_muc:
        os.makedirs(thu_muc, exist_ok=True)
    tam = duong + ".tmp"
    with open(tam, "w", encoding="utf-8") as f:
        json.dump(du_lieu, f, ensure_ascii=False, indent=2)
    os.replace(tam, duong)


def _gio(bay_gio):
    return bay_gio.strftime(DINH_DANG)


def _doc_gio(chuoi):
    try:
        return datetime.strptime(chuoi, DINH_DANG)
    except (TypeError, ValueError):
        return None


def _la_so(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _kiem_tra_bai(b):
    if not isinstance(b, dict):
        raise ValueError("bài phải là dict")
    if b.get("loai") not in PHUT_MAC_DINH:
        raise ValueError("loại bài sai: %r" % (b.get("loai"),))
    ten = b.get("ten")
    if not isinstance(ten, str) or not 1 <= len(ten.strip()) <= 120:
        raise ValueError("tên bài phải dài 1-120 ký tự")
    phut = b.get("phut")
    if not _la_so(phut) or not 1 <= phut <= 120:
        raise ValueError("số phút phải từ 1 đến 120")
    chu_de = b.get("chu_de")
    if chu_de is not None and not isinstance(chu_de, str):
        raise ValueError("chủ đề phải là chuỗi")
    chu_de = chu_de.strip() if chu_de else None
    if b["loai"] == "viet_doan" and not chu_de:
        raise ValueError("viết đoạn cần chủ đề")
    return ten.strip(), phut, chu_de or None


def luu_hang(du_lieu, moi):
    if not isinstance(moi, list):
        raise ValueError("hàng bài phải là danh sách")
    kiem = [_kiem_tra_bai(b) for b in moi]  # kiểm hết trước khi đổi gì
    for b in moi:
        if b.get("id") is not None and not isinstance(b.get("id"), str):
            raise ValueError("mã bài phải là chuỗi")
    xong = [b for b in du_lieu["hang"] if b.get("xong_luc")]
    cu = {b["id"]: b for b in du_lieu["hang"] if not b.get("xong_luc")}
    ids_xong = {b["id"] for b in xong}  # cố định, tính trước khi ghép
    da_co = set(ids_xong)
    hang = []
    for b, (ten, phut, chu_de) in zip(moi, kiem):
        ma = b.get("id")
        if ma in ids_xong:
            continue  # con vừa làm xong bài này trong lúc bố mẹ đang sửa hàng: không hồi sinh
        if ma in cu and ma not in da_co:
            giay_ngoi = cu[ma].get("giay_ngoi", 0)
        else:
            ma = secrets.token_hex(3)
            while ma in da_co or ma in cu:
                ma = secrets.token_hex(3)
            giay_ngoi = 0
        da_co.add(ma)
        hang.append({"id": ma, "loai": b["loai"], "ten": ten, "phut": phut,
                     "chu_de": chu_de, "giay_ngoi": giay_ngoi, "xong_luc": None})
    du_lieu["hang"] = xong + hang
    if bai_dang_lam(du_lieu) is None:
        du_lieu["buoi"] = None


def bai_dang_lam(du_lieu):
    for b in du_lieu["hang"]:
        if not b.get("xong_luc"):
            return b
    return None


def bat_dau(du_lieu, bay_gio):
    if du_lieu["buoi"] is not None or bai_dang_lam(du_lieu) is None:
        return False
    du_lieu["buoi"] = {"bat_dau": _gio(bay_gio), "vang_tu": None}
    return True


def danh_dau_xong(du_lieu, ma, bay_gio):
    b = bai_dang_lam(du_lieu)
    if b is None or b["id"] != ma:
        return None
    b["xong_luc"] = _gio(bay_gio)
    if bai_dang_lam(du_lieu) is None:
        du_lieu["buoi"] = None
    return b


def buoc(du_lieu, bay_gio, con_co_mat, gia_su, giay=NHIP):
    """Một nhịp đồng hồ. Trả về danh sách sự kiện cần ghi nhật ký."""
    buoi = du_lieu["buoi"]
    if buoi is None:
        return []
    b = bai_dang_lam(du_lieu)
    if b is None:
        du_lieu["buoi"] = None
        return ["ket_thuc"]
    if con_co_mat is False:
        if buoi.get("vang_tu") is None:
            buoi["vang_tu"] = _gio(bay_gio)
        tu = _doc_gio(buoi["vang_tu"])
        if tu is None:  # tệp hỏng: tính vắng lại từ bây giờ
            buoi["vang_tu"] = _gio(bay_gio)
        elif bay_gio - tu > VANG_TOI_DA:
            du_lieu["buoi"] = None
            return ["ket_thuc"]
    elif con_co_mat is True:
        buoi["vang_tu"] = None
        if not gia_su:
            b["giay_ngoi"] = b.get("giay_ngoi", 0) + giay
    return []


def don_cu(du_lieu, bay_gio):
    gioi_han = bay_gio - GIU_XONG
    giu = []
    for b in du_lieu["hang"]:
        luc = _doc_gio(b.get("xong_luc")) if b.get("xong_luc") else None
        if luc is not None and luc < gioi_han:
            du_lieu["xuong"].pop(b.get("id"), None)
        else:
            giu.append(b)
    du_lieu["hang"] = giu
    con = {b.get("id") for b in giu}
    for ma in [m for m in du_lieu["xuong"] if m not in con]:
        del du_lieu["xuong"][ma]


def luu_xuong(du_lieu, ma, cau, xong):
    if not isinstance(ma, str) or not ma:
        raise ValueError("thiếu mã bài")
    if not isinstance(cau, list) or len(cau) > 8:
        raise ValueError("tối đa 8 câu")
    if any(not isinstance(c, str) or len(c) > 200 for c in cau):
        raise ValueError("mỗi câu tối đa 200 ký tự")
    if not isinstance(xong, bool):
        raise ValueError("xong phải là true/false")
    du_lieu["xuong"][ma] = {"sentences": list(cau), "completed": xong}


def tom_tat(du_lieu, bay_gio, gio_day, con_co_mat, gia_su):
    hom_nay = gio_choi.ngay_choi(bay_gio, gio_day)
    chua = [b for b in du_lieu["hang"] if not b.get("xong_luc")]
    sao = 0
    for b in du_lieu["hang"]:
        luc = _doc_gio(b.get("xong_luc")) if b.get("xong_luc") else None
        if luc is not None and gio_choi.ngay_choi(luc, gio_day) == hom_nay:
            sao += 1
    dang_lam = chua[0] if chua else None
    return {
        "hang": chua,
        "dang_lam": dang_lam,
        "thu_tu": sao + 1,
        "tong": sao + len(chua),
        "sao": sao,
        "buoi": du_lieu["buoi"],
        "con_co_mat": con_co_mat,
        "gia_su": gia_su,
        "dang_dem": bool(du_lieu["buoi"] and dang_lam and con_co_mat is True and not gia_su),
        "het_bai": sao > 0 and not chua,
        "xuong": du_lieu["xuong"],
    }
