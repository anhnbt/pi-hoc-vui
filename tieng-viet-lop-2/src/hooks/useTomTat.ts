import { useCallback, useEffect, useRef, useState } from 'react';
import { layTomTat, type TomTat } from '../api/banHoc';

const CHU_KY_MS = 5000;

export function useTomTat(): {
  tomTat: TomTat | null;
  matKetNoi: boolean;
  lamMoi: () => void;
} {
  const [tomTat, setTomTat] = useState<TomTat | null>(null);
  const [matKetNoi, setMatKetNoi] = useState(false);
  const conSong = useRef(true);

  const lamMoi = useCallback(() => {
    layTomTat()
      .then((t) => {
        if (!conSong.current) return;
        setTomTat(t);
        setMatKetNoi(false);
      })
      .catch(() => {
        if (conSong.current) setMatKetNoi(true);
      });
  }, []);

  useEffect(() => {
    conSong.current = true;
    lamMoi();
    const timer = window.setInterval(lamMoi, CHU_KY_MS);
    return () => {
      conSong.current = false;
      window.clearInterval(timer);
    };
  }, [lamMoi]);

  return { tomTat, matKetNoi, lamMoi };
}
