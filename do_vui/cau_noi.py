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
