import { useEffect, useState } from 'react';

interface CountdownRingProps {
  /** Thời gian dành cho bài, tính bằng giây. */
  tongGiay: number;
  /** Số giây con đã ngồi làm bài (theo Pi). */
  daNgoi: number;
  /** Pi đang đếm (con đang ngồi ở bàn). */
  dangDem: boolean;
  /** Đường kính vòng, px. */
  kichThuoc?: number;
}

// Pi cộng 10 giây mỗi 10 giây; tự đếm tại chỗ tối đa chừng này giây giữa hai lần Pi báo.
const TU_DEM_TOI_DA = 15;

function dinhDang(giay: number): string {
  const m = Math.floor(giay / 60);
  const s = giay % 60;
  return `${m}:${s.toString().padStart(2, '0')}`;
}

/**
 * Vòng đếm ngược cho bài đang làm.
 * Khi `dangDem`, tự trừ mỗi giây và đồng bộ lại mỗi lần `daNgoi` đổi.
 * Quá giờ: vòng đổi sang màu nhạt và số đếm lên dạng `+m:ss`.
 */
export function CountdownRing({
  tongGiay,
  daNgoi,
  dangDem,
  kichThuoc = 240,
}: CountdownRingProps) {
  const [tuDem, setTuDem] = useState(0);
  const mocMoi = `${daNgoi}|${dangDem}`;
  const [moc, setMoc] = useState(mocMoi);

  // Pi báo số mới (hoặc bắt đầu/dừng đếm): lấy lại mốc, bỏ phần tự đếm.
  if (moc !== mocMoi) {
    setMoc(mocMoi);
    setTuDem(0);
  }

  useEffect(() => {
    if (!dangDem) return;
    const timer = window.setInterval(() => {
      setTuDem((n) => Math.min(n + 1, TU_DEM_TOI_DA));
    }, 1000);
    return () => window.clearInterval(timer);
  }, [dangDem]);

  const ngoi = daNgoi + (dangDem ? tuDem : 0);
  const conLai = Math.max(tongGiay - ngoi, 0);
  const quaGio = tongGiay > 0 && ngoi > tongGiay;
  const tiLe = tongGiay > 0 ? conLai / tongGiay : 0;

  const net = 14;
  const r = (kichThuoc - net) / 2;
  const chuVi = 2 * Math.PI * r;

  return (
    <div
      className={`relative inline-flex items-center justify-center transition-opacity duration-700 ${
        dangDem ? '' : 'opacity-50'
      }`}
      style={{ width: kichThuoc, height: kichThuoc }}
      role="timer"
      aria-label={quaGio ? `Thêm ${dinhDang(ngoi - tongGiay)}` : `Còn ${dinhDang(conLai)}`}
    >
      <svg
        width={kichThuoc}
        height={kichThuoc}
        viewBox={`0 0 ${kichThuoc} ${kichThuoc}`}
        className="-rotate-90"
        aria-hidden="true"
      >
        <circle
          cx={kichThuoc / 2}
          cy={kichThuoc / 2}
          r={r}
          fill="none"
          strokeWidth={net}
          className="stroke-stone-200"
        />
        <circle
          cx={kichThuoc / 2}
          cy={kichThuoc / 2}
          r={r}
          fill="none"
          strokeWidth={net}
          strokeLinecap="round"
          strokeDasharray={chuVi}
          strokeDashoffset={quaGio ? 0 : chuVi * (1 - tiLe)}
          className={`transition-[stroke-dashoffset,stroke] duration-1000 ease-linear ${
            quaGio ? 'stroke-amber-200' : 'stroke-sky-500'
          }`}
        />
      </svg>
      <span
        className={`absolute font-extrabold tabular-nums ${
          quaGio ? 'text-stone-500' : 'text-slate-800'
        }`}
        style={{ fontSize: kichThuoc * 0.22 }}
      >
        {quaGio ? `+${dinhDang(ngoi - tongGiay)}` : dinhDang(conLai)}
      </span>
    </div>
  );
}

export default CountdownRing;
