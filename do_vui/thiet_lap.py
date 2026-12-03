"""Thiết lập của Mắt Nhà: tệp JSON nhỏ, luôn trả đủ khoá, ghi nguyên tử."""
import hashlib, hmac, json, os, re, secrets

TEP = os.path.expanduser("~/hoc/thiet_lap.json")

MAC_DINH = {
    "choi_ngay_thuong": 30,
    "choi_cuoi_tuan": 60,
    "gio_ngu": "21:00",
    "gio_day": "06:30",
    "dung_day_sau": 50,
    "roi_ghe": 3,
    "chu_ky": 10,
    "pin": None,
}

_SO_NGUYEN = ("choi_ngay_thuong", "choi_cuoi_tuan", "dung_day_sau", "roi_ghe", "chu_ky")
_GIO = ("gio_ngu", "gio_day")


def _hop_le(khoa, gia_tri):
    if khoa in _SO_NGUYEN:
        return isinstance(gia_tri, int) and not isinstance(gia_tri, bool) and 0 <= gia_tri <= 1440
    if khoa in _GIO:
        return (isinstance(gia_tri, str)
                and re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", gia_tri) is not None)
    if khoa == "pin":
        return gia_tri is None or isinstance(gia_tri, str)
    return False


def doc(duong=TEP):
    kq = dict(MAC_DINH)
    try:
        with open(duong, encoding="utf-8") as f:
            du_lieu = json.load(f)
    except (OSError, ValueError):
        return kq
    if isinstance(du_lieu, dict):
        for khoa in MAC_DINH:
            if khoa in du_lieu and _hop_le(khoa, du_lieu[khoa]):
                kq[khoa] = du_lieu[khoa]
    return kq


def _ghi_tep(cai, duong):
    thu_muc = os.path.dirname(duong)
    if thu_muc:
        os.makedirs(thu_muc, exist_ok=True)
    tam = duong + ".tmp"
    with open(tam, "w", encoding="utf-8") as f:
        json.dump(cai, f, ensure_ascii=False, indent=2)
    os.replace(tam, duong)


def ghi(thay_doi, duong=TEP):
    for khoa, gia_tri in thay_doi.items():
        if khoa == "pin" or khoa not in MAC_DINH:
            raise ValueError("khoá không được đổi: %r" % (khoa,))
        if not _hop_le(khoa, gia_tri):
            raise ValueError("giá trị sai cho %s: %r" % (khoa, gia_tri))
    cai = doc(duong)
    cai.update(thay_doi)
    _ghi_tep(cai, duong)
    return cai


def _bam(pin, muoi):
    return hashlib.sha256((muoi + pin).encode("utf-8")).hexdigest()


def dat_pin(pin, duong=TEP):
    if not (isinstance(pin, str) and re.fullmatch(r"\d{4}", pin)):
        raise ValueError("PIN phải đúng 4 chữ số")
    muoi = secrets.token_hex(8)
    cai = doc(duong)
    cai["pin"] = "%s:%s" % (muoi, _bam(pin, muoi))
    _ghi_tep(cai, duong)


def dung_pin(cai, pin):
    luu = cai.get("pin")
    if not luu or ":" not in luu or not isinstance(pin, str):
        return False
    muoi, bam = luu.split(":", 1)
    return hmac.compare_digest(_bam(pin, muoi), bam)
