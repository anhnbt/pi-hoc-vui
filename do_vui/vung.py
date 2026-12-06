"""Vùng bàn của bố và của con trong khung hình: tệp JSON nhỏ, toạ độ tỉ lệ 0-1. Chỉ dùng thư viện chuẩn."""
import json, os

TEP = os.path.expanduser("~/hoc/vung.json")
_KHOA = ("bo", "con")


def _so(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _hop_le(du_lieu):
    if not isinstance(du_lieu, dict) or any(k not in du_lieu for k in _KHOA):
        return False
    for k in _KHOA:
        v = du_lieu[k]
        if not (isinstance(v, (list, tuple)) and len(v) == 4 and all(_so(x) and 0 <= x <= 1 for x in v)):
            return False
        if v[2] <= 0 or v[3] <= 0:
            return False
    return True


def doc(duong=TEP):
    try:
        with open(duong, encoding="utf-8") as f:
            du_lieu = json.load(f)
    except (OSError, ValueError):
        return None
    if not _hop_le(du_lieu):
        return None
    return {k: list(du_lieu[k]) for k in _KHOA}


def ghi(du_lieu, duong=TEP):
    if not _hop_le(du_lieu):
        raise ValueError("vùng sai dạng: %r" % (du_lieu,))
    thu_muc = os.path.dirname(duong)
    if thu_muc:
        os.makedirs(thu_muc, exist_ok=True)
    tam = duong + ".tmp"
    with open(tam, "w", encoding="utf-8") as f:
        json.dump({k: list(du_lieu[k]) for k in _KHOA}, f)
    os.replace(tam, duong)


def _trong(diem, v):
    x, y = diem
    return v[0] <= x <= v[0] + v[2] and v[1] <= y <= v[1] + v[3]


def _kep(x):
    return min(max(x, 0.0), 1.0)


def chia(hop, vung):
    kq = {"bo": 0, "con": 0, "tong": len(hop)}
    if vung is None:
        return kq
    for cx, cy, w, h in hop:
        diem = (_kep(cx), _kep(cy + h / 2))  # hộp chạm mép khung có thể lọt ra ngoài [0, 1]
        if _trong(diem, vung["con"]):
            kq["con"] += 1
        elif _trong(diem, vung["bo"]):
            kq["bo"] += 1
    return kq
