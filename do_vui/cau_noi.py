"""Các câu Mắt Nhà và máy chủ nói ra loa Pi. Giọng đọc nằm sẵn trong web/am_thanh. Chỉ dùng thư viện chuẩn."""
import os

import tao_cau_hoi

DUNG_DAY = "Bố ơi, ngồi lâu rồi, đứng dậy đi lại vài phút nhé!"
UONG_NUOC = "Tùng Lâm ơi, ngồi lâu rồi, uống một ngụm nước đi nào!"
NHAC_NGU = "Tùng Lâm ơi, đến giờ đi ngủ rồi con!"
SAP_HET = "Tùng Lâm ơi, còn năm phút chơi nữa thôi nhé!"
HET_GIO = "Hôm nay mình chơi đủ rồi, mai chơi tiếp nhé!"


def tep(cau):
    """Đường dẫn tệp wav của câu (có thể chưa tạo)."""
    return os.path.join(tao_cau_hoi.AM_THANH, tao_cau_hoi.ten_file(cau))


TAT_CA = (DUNG_DAY, UONG_NUOC, NHAC_NGU, SAP_HET, HET_GIO)


def tao_neu_thieu():
    """Câu nào chưa có giọng đọc thì tạo bằng VieNeu (chỉ chạy được trong vieneu-venv; lần đầu mất vài phút).

    Trả về danh sách các câu đã tạo.
    """
    thieu = [c for c in TAT_CA if not os.path.exists(tep(c))]
    if thieu:
        from vieneu import Vieneu  # chỉ có trong vieneu-venv; import ở đây để may_chu.py vẫn nạp được tệp này
        tts = Vieneu()
        os.makedirs(tao_cau_hoi.AM_THANH, exist_ok=True)
        for cau in thieu:
            tts.save(tts.infer(cau), tep(cau))
    return thieu
