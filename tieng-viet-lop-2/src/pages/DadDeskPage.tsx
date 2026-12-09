import { useTomTat } from '../hooks/useTomTat';
import { TEN_LOAI } from '../api/banHoc';

export function DadDeskPage() {
  const { tomTat, matKetNoi } = useTomTat();

  let dong = matKetNoi ? 'Chưa kết nối được Pi' : 'Đang tải…';
  let quaGio = false;
  let dangHoc = false;
  if (tomTat) {
    const b = tomTat.dang_lam;
    if (tomTat.gia_su) {
      dong = 'Giờ học với cô';
    } else if (tomTat.tong === 0) {
      dong = 'Hôm nay chưa có bài';
    } else if (tomTat.het_bai) {
      dong = `Con đã xong ${tomTat.sao} bài hôm nay`;
    } else if (!tomTat.buoi || !b) {
      dong = 'Con chưa bắt đầu học';
    } else {
      dong = `Con: Bài ${tomTat.thu_tu}/${tomTat.tong} · ${TEN_LOAI[b.loai]} · ${Math.round(b.giay_ngoi / 60)}' (dự kiến ${b.phut}')`;
      quaGio = b.giay_ngoi > 1.5 * b.phut * 60;
      dangHoc = true;
    }
  }
  const coMat = tomTat?.con_co_mat ?? null;
  const cham =
    coMat === true
      ? { nhan: 'Con đang ở bàn', mau: 'bg-emerald-500' }
      : coMat === false
        ? { nhan: 'Con không ở bàn', mau: 'bg-stone-500' }
        : { nhan: 'Chưa rõ', mau: 'bg-stone-200' };

  return (
    <main className="flex min-h-dvh flex-col items-center justify-center gap-5 bg-[#FAF8F4] px-6 text-center text-slate-800">
      {matKetNoi && (
        <span
          aria-hidden="true"
          className="pointer-events-none fixed right-3 top-3 h-2.5 w-2.5 rounded-full bg-stone-400"
        />
      )}
      <p
        className={`flex items-center gap-3 text-2xl ${quaGio ? 'font-extrabold' : 'font-medium'}`}
      >
        {dangHoc && (
          <span
            role="img"
            aria-label={cham.nhan}
            title={cham.nhan}
            className={`h-3.5 w-3.5 shrink-0 rounded-full ${cham.mau}`}
          />
        )}
        {dong}
      </p>
      {quaGio && (
        <a
          href="#/bo-me?tinh-huong=distracted"
          className="rounded-full bg-sky-500 px-6 py-3 text-lg font-semibold text-white"
        >
          Mở câu gợi ý
        </a>
      )}
    </main>
  );
}

export default DadDeskPage;
