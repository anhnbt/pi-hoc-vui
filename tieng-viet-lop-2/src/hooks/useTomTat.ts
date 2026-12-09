import { useCallback, useEffect, useRef, useState } from 'react';
import { layTomTat, type TomTat } from '../api/banHoc';

const CHU_KY_MS = 5000;

/**
 * Đọc tóm tắt Bàn học, hỏi lại mỗi 5 giây.
 *
 * `lamMoi()` hỏi lại ngay; `lamMoi(t)` đặt thẳng tóm tắt vừa nhận được
 * (ví dụ từ `batDau`/`xong`) mà không cần hỏi lại.
 * Mỗi lần gọi lấy một số thứ tự. Câu trả lời chỉ được dùng nếu số của nó lớn hơn
 * số của câu trả lời đã dùng gần nhất, để dữ liệu cũ không đè lên dữ liệu mới
 * (`lamMoi(t)` cũng lấy số mới, nên lần hỏi bắt đầu trước nó bị bỏ).
 * Lỗi chỉ báo mất kết nối nếu chưa có câu trả lời nào mới hơn được dùng.
 */
export function useTomTat(): {
  tomTat: TomTat | null;
  matKetNoi: boolean;
  lamMoi: (moi?: TomTat) => void;
} {
  const [tomTat, setTomTat] = useState<TomTat | null>(null);
  const [matKetNoi, setMatKetNoi] = useState(false);
  const conSong = useRef(true);
  const soThuTu = useRef(0);
  const daDung = useRef(0);

  const lamMoi = useCallback((moi?: TomTat) => {
    const lan = ++soThuTu.current;
    if (moi) {
      daDung.current = lan;
      setTomTat(moi);
      setMatKetNoi(false);
      return;
    }
    layTomTat()
      .then((t) => {
        if (!conSong.current || lan <= daDung.current) return;
        daDung.current = lan;
        setTomTat(t);
        setMatKetNoi(false);
      })
      .catch(() => {
        if (!conSong.current || lan <= daDung.current) return;
        setMatKetNoi(true);
      });
  }, []);

  useEffect(() => {
    conSong.current = true;
    lamMoi();
    const timer = window.setInterval(() => lamMoi(), CHU_KY_MS);
    return () => {
      conSong.current = false;
      window.clearInterval(timer);
    };
  }, [lamMoi]);

  return { tomTat, matKetNoi, lamMoi };
}
