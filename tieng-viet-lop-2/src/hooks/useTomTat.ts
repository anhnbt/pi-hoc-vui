import { useCallback, useEffect, useRef, useState } from 'react';
import { layTomTat, type TomTat } from '../api/banHoc';

const CHU_KY_MS = 5000;

/**
 * Đọc tóm tắt Bàn học, hỏi lại mỗi 5 giây.
 *
 * `lamMoi()` hỏi lại ngay; `lamMoi(t)` đặt thẳng tóm tắt vừa nhận được
 * (ví dụ từ `batDau`/`xong`) mà không cần hỏi lại.
 * Mỗi lần gọi lấy một số thứ tự; câu trả lời của lần gọi cũ hơn lần gọi
 * mới nhất bị bỏ, để dữ liệu cũ không đè lên dữ liệu mới.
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

  const lamMoi = useCallback((moi?: TomTat) => {
    const lan = ++soThuTu.current;
    if (moi) {
      setTomTat(moi);
      setMatKetNoi(false);
      return;
    }
    layTomTat()
      .then((t) => {
        if (!conSong.current || lan !== soThuTu.current) return;
        setTomTat(t);
        setMatKetNoi(false);
      })
      .catch(() => {
        if (!conSong.current || lan !== soThuTu.current) return;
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
