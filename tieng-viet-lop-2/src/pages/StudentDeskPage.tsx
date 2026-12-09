import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react';
import { Star } from 'lucide-react';
import { batDau, luuXuong, xong, type Bai, type TomTat } from '../api/banHoc';
import { useTomTat } from '../hooks/useTomTat';
import { CountdownRing } from '../components/desk/CountdownRing';
import { SentenceBuilder } from '../components/student/SentenceBuilder';
import { WRITING_TOPICS } from '../data/writingTopics';
import type { WritingTopic } from '../types';

const NHAP_CHO_MS = 800;

/** Hàng sao: `sao` sao vàng, còn lại (tới `tong`) là sao rỗng. `moi` = vị trí sao vừa được. */
function HangSao({
  sao,
  tong,
  moi,
  to = false,
}: {
  sao: number;
  tong: number;
  moi: number | null;
  to?: boolean;
}) {
  const soO = Math.max(sao, tong);
  const kichCo = to ? 'h-12 w-12' : 'h-8 w-8';
  return (
    <div
      className="flex flex-wrap items-center justify-center gap-2"
      aria-label={`${sao} ngôi sao`}
    >
      {Array.from({ length: soO }, (_, i) => (
        <span
          key={i}
          className={`relative inline-flex ${i === moi ? 'sao-lap-lanh' : ''}`}
        >
          <Star
            aria-hidden="true"
            className={
              i < sao
                ? `${kichCo} fill-amber-400 text-amber-400`
                : `${kichCo} text-stone-300`
            }
            strokeWidth={1.75}
          />
        </span>
      ))}
    </div>
  );
}

function ManChu({ children }: { children: ReactNode }) {
  return (
    <div className="flex flex-1 flex-col items-center justify-center gap-8 text-center">
      {children}
    </div>
  );
}

export function StudentDeskPage() {
  const { tomTat, matKetNoi, lamMoi } = useTomTat();
  const [dangGui, setDangGui] = useState(false);

  // Sao vừa được: lấp lánh một lần.
  const [saoMoi, setSaoMoi] = useState<number | null>(null);
  const saoTruoc = useRef<number | null>(null);
  const sao = tomTat?.sao ?? null;
  useEffect(() => {
    if (sao === null) return;
    const truoc = saoTruoc.current;
    saoTruoc.current = sao;
    if (truoc === null || sao <= truoc) return;
    setSaoMoi(sao - 1);
    const t = window.setTimeout(() => setSaoMoi(null), 1500);
    return () => window.clearTimeout(t);
  }, [sao]);

  const goi = useCallback(
    async (viec: () => Promise<TomTat>) => {
      setDangGui(true);
      try {
        lamMoi(await viec());
      } catch {
        // 409 (bấm hai lần / đã sang bài khác) hay mất mạng: chỉ hỏi lại, không báo con.
        lamMoi();
      } finally {
        setDangGui(false);
      }
    },
    [lamMoi]
  );

  return (
    <main className="relative flex min-h-dvh flex-col bg-[#FAF8F4] px-6 py-8 text-slate-800">
      {matKetNoi && (
        <span
          aria-hidden="true"
          className="pointer-events-none fixed right-3 top-3 h-2.5 w-2.5 rounded-full bg-stone-400"
        />
      )}
      {tomTat && (
        <NoiDung
          tomTat={tomTat}
          dangGui={dangGui}
          saoMoi={saoMoi}
          onBatDau={() => {
            // Trên HTTP thường Chrome không cài PWA nên manifest "fullscreen" có thể không có tác dụng:
            // xin toàn màn hình ngay lúc con chạm (cần cử chỉ người dùng). Lỗi thì thôi.
            if (!document.fullscreenElement) {
              document.documentElement.requestFullscreen?.()?.catch(() => {});
            }
            goi(batDau);
          }}
          onXong={(id) => goi(() => xong(id))}
          onLamMoi={lamMoi}
          setDangGui={setDangGui}
        />
      )}
    </main>
  );
}

function NoiDung({
  tomTat,
  dangGui,
  saoMoi,
  onBatDau,
  onXong,
  onLamMoi,
  setDangGui,
}: {
  tomTat: TomTat;
  dangGui: boolean;
  saoMoi: number | null;
  onBatDau: () => void;
  onXong: (id: string) => void;
  onLamMoi: (moi?: TomTat) => void;
  setDangGui: (v: boolean) => void;
}) {
  if (tomTat.gia_su) {
    return (
      <ManChu>
        <p className="text-3xl font-extrabold text-slate-700">Giờ học với cô</p>
      </ManChu>
    );
  }

  if (tomTat.het_bai) {
    return (
      <ManChu>
        <p className="text-4xl font-extrabold text-slate-800">Con xong hết rồi!</p>
        <HangSao sao={tomTat.sao} tong={0} moi={saoMoi} to />
      </ManChu>
    );
  }

  if (tomTat.tong === 0) {
    return (
      <ManChu>
        <p className="max-w-xs text-2xl font-bold leading-relaxed text-slate-600">
          Hôm nay chưa có bài, con hỏi bố mẹ nhé
        </p>
      </ManChu>
    );
  }

  const bai = tomTat.dang_lam;
  if (!tomTat.buoi || !bai) {
    // Có buổi mà chưa thấy bài đang làm (lúc Pi vừa đổi hàng): vẫn hiện số bài, không có nút.
    return (
      <ManChu>
        <p className="text-3xl font-extrabold text-slate-800">
          Hôm nay có {tomTat.hang.length} bài
        </p>
        {!tomTat.buoi && (
          <button
            type="button"
            onClick={onBatDau}
            disabled={dangGui}
            className="min-h-20 w-full max-w-sm rounded-3xl bg-sky-600 px-8 text-3xl font-extrabold text-white shadow-sm transition active:scale-[0.98] disabled:opacity-60"
          >
            Bắt đầu học
          </button>
        )}
      </ManChu>
    );
  }

  const chuDe =
    bai.loai === 'viet_doan' && bai.chu_de
      ? WRITING_TOPICS.find((t) => t.id === bai.chu_de)
      : undefined;

  const vong = (kichThuoc?: number) => (
    <CountdownRing
      key={bai.id}
      tongGiay={bai.phut * 60}
      daNgoi={bai.giay_ngoi}
      dangDem={tomTat.dang_dem}
      kichThuoc={kichThuoc}
    />
  );

  if (chuDe) {
    return (
      <div className="mx-auto flex w-full max-w-2xl flex-col gap-5">
        <div className="flex items-center justify-between gap-4">
          <div className="min-w-0">
            <p className="text-2xl font-bold text-stone-500">
              Bài {tomTat.thu_tu} / {tomTat.tong}
            </p>
            <h1 className="text-2xl font-extrabold leading-snug text-slate-800">
              {bai.ten}
            </h1>
          </div>
          <div className="shrink-0">{vong(104)}</div>
        </div>
        <XuongVietDoan
          key={bai.id}
          bai={bai}
          chuDe={chuDe}
          nhap={tomTat.xuong[bai.id]?.sentences ?? []}
          dangGui={dangGui}
          onXong={onXong}
          onLamMoi={onLamMoi}
          setDangGui={setDangGui}
        />
        <HangSao sao={tomTat.sao} tong={tomTat.tong} moi={saoMoi} />
      </div>
    );
  }

  return (
    <div className="mx-auto flex w-full max-w-md flex-1 flex-col items-center justify-between gap-8 text-center">
      <div className="space-y-2">
        <p className="text-2xl font-bold text-stone-500">
          Bài {tomTat.thu_tu} / {tomTat.tong}
        </p>
        <h1 className="text-3xl font-extrabold leading-snug text-slate-800">
          {bai.ten}
        </h1>
      </div>

      {vong()}

      <div className="flex w-full flex-col items-center gap-8">
        <button
          type="button"
          onClick={() => onXong(bai.id)}
          disabled={dangGui}
          className="min-h-20 w-full rounded-3xl bg-emerald-600 px-8 text-3xl font-extrabold text-white shadow-sm transition active:scale-[0.98] disabled:opacity-60"
        >
          ✓ Con làm xong
        </button>
        <HangSao sao={tomTat.sao} tong={tomTat.tong} moi={saoMoi} />
      </div>
    </div>
  );
}

function XuongVietDoan({
  bai,
  chuDe,
  nhap,
  dangGui,
  onXong,
  onLamMoi,
  setDangGui,
}: {
  bai: Bai;
  chuDe: WritingTopic;
  nhap: string[];
  dangGui: boolean;
  onXong: (id: string) => void;
  onLamMoi: (moi?: TomTat) => void;
  setDangGui: (v: boolean) => void;
}) {
  // Khởi tạo một lần từ nháp trên Pi; sau đó SentenceBuilder tự giữ.
  const [nhapDau] = useState(nhap);
  const henGio = useRef<number | null>(null);
  const choLuu = useRef<string[] | null>(null);
  const dangXong = useRef(false);
  const id = bai.id;

  const huyHen = () => {
    if (henGio.current !== null) {
      window.clearTimeout(henGio.current);
      henGio.current = null;
    }
    choLuu.current = null;
  };

  const guiNhap = useCallback(() => {
    const cau = choLuu.current;
    choLuu.current = null;
    henGio.current = null;
    if (!cau) return;
    luuXuong(id, cau, false).catch(() => {
      /* mất mạng: lần gõ sau sẽ lưu lại */
    });
  }, [id]);

  // Rời màn hình khi còn nháp chưa gửi: gửi luôn.
  useEffect(
    () => () => {
      if (henGio.current !== null) window.clearTimeout(henGio.current);
      guiNhap();
    },
    [guiNhap]
  );

  const luuNhap = (cau: string[]) => {
    if (henGio.current !== null) window.clearTimeout(henGio.current);
    choLuu.current = cau;
    henGio.current = window.setTimeout(guiNhap, NHAP_CHO_MS);
  };

  const hoanThanh = async (cau: string[]) => {
    if (dangXong.current) return;
    dangXong.current = true;
    huyHen();
    setDangGui(true);
    try {
      await luuXuong(id, cau, true);
    } catch {
      // Chưa lưu được đoạn văn: không sang bài, để con bấm lại.
      dangXong.current = false;
      setDangGui(false);
      onLamMoi();
      return;
    }
    dangXong.current = false;
    onXong(id);
  };

  return (
    <SentenceBuilder
      topic={chuDe}
      initialSentences={nhapDau}
      onSaveDraft={luuNhap}
      onComplete={hoanThanh}
      hideBackToTopics
      completing={dangGui}
    />
  );
}

export default StudentDeskPage;
