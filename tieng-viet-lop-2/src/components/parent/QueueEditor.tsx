import { useEffect, useRef, useState, type FormEvent } from 'react';
import {
  ArrowDown,
  ArrowUp,
  CheckCircle2,
  ClipboardList,
  KeyRound,
  Plus,
  Trash2,
  X,
} from 'lucide-react';
import {
  luuHang,
  PHUT_MAC_DINH,
  TEN_LOAI,
  type Bai,
  type Loai,
  type TomTat,
} from '../../api/banHoc';
import { WRITING_TOPICS } from '../../data/writingTopics';
import { TopicGrid } from '../student/TopicGrid';

const KHOA_PIN = 'ban_hoc_pin';

interface Dong {
  key: string;
  id?: string;
  loai: Loai;
  ten: string;
  phut: string;
  chu_de: string | null;
}

interface QueueEditorProps {
  tomTat: TomTat | null;
  onDaLuu: () => void;
}

function docPin(): string | null {
  try {
    return window.sessionStorage.getItem(KHOA_PIN);
  } catch {
    return null;
  }
}

function ghiPin(pin: string | null) {
  try {
    if (pin) window.sessionStorage.setItem(KHOA_PIN, pin);
    else window.sessionStorage.removeItem(KHOA_PIN);
  } catch {
    /* bỏ qua */
  }
}

function tenChuDe(chuDe: string | null): string | null {
  return WRITING_TOPICS.find((t) => t.id === chuDe)?.title ?? null;
}

function tenMacDinhVietDoan(chuDe: string): string {
  return `${TEN_LOAI.viet_doan}: ${tenChuDe(chuDe) ?? chuDe}`;
}

/** Lỗi của một dòng theo luật của Pi, hoặc null nếu hợp lệ. */
function loiDong(d: Dong): string | null {
  const ten = d.ten.trim();
  if (ten.length < 1 || ten.length > 120) return 'Tên bài cần 1–120 ký tự.';
  const phut = Number(d.phut);
  if (!/^\d+$/.test(d.phut.trim()) || phut < 1 || phut > 120)
    return 'Số phút là số nguyên từ 1 đến 120.';
  if (d.loai === 'viet_doan' && !d.chu_de) return 'Bài viết đoạn văn cần chọn chủ đề.';
  return null;
}

export function QueueEditor({ tomTat, onDaLuu }: QueueEditorProps) {
  const [dong, setDong] = useState<Dong[]>([]);
  const [daSua, setDaSua] = useState(false);
  // Chọn chủ đề: 'moi' = thêm bài mới, còn lại là key của dòng cần đổi chủ đề.
  const [chonChuDeCho, setChonChuDeCho] = useState<string | null>(null);
  const [hoiPin, setHoiPin] = useState(false);
  const [pinNhap, setPinNhap] = useState('');
  const [dangLuu, setDangLuu] = useState(false);
  const [loi, setLoi] = useState<string | null>(null);
  const [daLuu, setDaLuu] = useState(false);
  const [keyCanFocus, setKeyCanFocus] = useState<string | null>(null);
  const demKey = useRef(0);
  const daSuaRef = useRef(false);
  daSuaRef.current = daSua;
  const oNhap = useRef<Record<string, HTMLInputElement | null>>({});
  const khungChuDe = useRef<HTMLDivElement | null>(null);

  const keyMoi = () => `moi-${++demKey.current}`;

  const tuMayChu = (t: TomTat): Dong[] =>
    t.hang
      .filter((b) => !b.xong_luc)
      .map((b) => ({
        key: b.id,
        id: b.id,
        loai: b.loai,
        ten: b.ten,
        phut: String(b.phut),
        chu_de: b.chu_de,
      }));

  // Chưa sửa gì thì theo Pi; đang sửa thì chỉ bỏ những bài con vừa làm xong.
  // Chỉ chạy khi có số liệu mới từ Pi (không chạy lại khi vừa lưu xong, để khỏi
  // ghi đè bằng số liệu cũ trước lúc lưu).
  useEffect(() => {
    if (!tomTat) return;
    if (!daSuaRef.current) {
      setDong(tuMayChu(tomTat));
      return;
    }
    // `hang` chỉ có bài chưa xong: dòng mang mã không còn trong đó là bài con vừa làm xong.
    const idConLai = new Set(tomTat.hang.map((b) => b.id));
    setDong((cu) => {
      const con = cu.filter((d) => !d.id || idConLai.has(d.id));
      return con.length === cu.length ? cu : con;
    });
  }, [tomTat]);

  useEffect(() => {
    if (!daLuu) return;
    const t = window.setTimeout(() => setDaLuu(false), 3000);
    return () => window.clearTimeout(t);
  }, [daLuu]);

  useEffect(() => {
    if (chonChuDeCho) khungChuDe.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }, [chonChuDeCho]);

  useEffect(() => {
    if (keyCanFocus && oNhap.current[keyCanFocus]) {
      oNhap.current[keyCanFocus]?.focus();
      setKeyCanFocus(null);
    }
  }, [keyCanFocus, dong]);

  const sua = (fn: (cu: Dong[]) => Dong[]) => {
    setDong(fn);
    setDaSua(true);
    setDaLuu(false);
    setLoi(null);
  };

  const them = (loai: Loai, ten: string, chu_de: string | null = null) => {
    const key = keyMoi();
    sua((cu) => [...cu, { key, loai, ten, phut: String(PHUT_MAC_DINH[loai]), chu_de }]);
    if (loai === 'khac') setKeyCanFocus(key);
  };

  const suaDong = (key: string, doi: Partial<Dong>) =>
    sua((cu) => cu.map((d) => (d.key === key ? { ...d, ...doi } : d)));

  const doiCho = (i: number, j: number) =>
    sua((cu) => {
      if (j < 0 || j >= cu.length) return cu;
      const moi = [...cu];
      [moi[i], moi[j]] = [moi[j], moi[i]];
      return moi;
    });

  const xoa = (key: string) => sua((cu) => cu.filter((d) => d.key !== key));

  const chonChuDe = (topicId: string) => {
    if (chonChuDeCho === 'moi') {
      them('viet_doan', tenMacDinhVietDoan(topicId), topicId);
    } else if (chonChuDeCho) {
      const d = dong.find((x) => x.key === chonChuDeCho);
      if (d) {
        const tenCu = d.chu_de ? tenMacDinhVietDoan(d.chu_de) : null;
        suaDong(d.key, {
          chu_de: topicId,
          // Tên vẫn là tên mặc định thì đổi theo chủ đề mới; bố mẹ đã tự đặt tên thì giữ.
          ...(d.ten.trim() === tenCu || d.ten.trim() === ''
            ? { ten: tenMacDinhVietDoan(topicId) }
            : {}),
        });
      }
    }
    setChonChuDeCho(null);
  };

  const huySua = () => {
    if (tomTat) setDong(tuMayChu(tomTat));
    setDaSua(false);
    setLoi(null);
    setChonChuDeCho(null);
  };

  const coLoi = dong.some((d) => loiDong(d) !== null);

  const luu = async (pin: string) => {
    setDangLuu(true);
    setLoi(null);
    const hang: Partial<Bai>[] = dong.map((d) => ({
      ...(d.id ? { id: d.id } : {}),
      loai: d.loai,
      ten: d.ten.trim(),
      phut: Number(d.phut),
      chu_de: d.chu_de,
    }));
    try {
      const t = await luuHang(hang, pin);
      setDong(tuMayChu(t));
      setDaSua(false);
      setDaLuu(true);
      setHoiPin(false);
      onDaLuu();
    } catch (e) {
      const thongBao = e instanceof Error ? e.message : String(e);
      if (thongBao === 'sai-pin') {
        ghiPin(null);
        setPinNhap('');
        setHoiPin(true);
        setLoi('Mã PIN chưa đúng. Bố mẹ nhập lại nhé.');
      } else {
        setLoi(thongBao || 'Lưu chưa được, thử lại nhé.');
      }
    } finally {
      setDangLuu(false);
    }
  };

  const bamLuu = () => {
    if (coLoi || dangLuu) return;
    const pin = docPin();
    if (pin) void luu(pin);
    else {
      setPinNhap('');
      setHoiPin(true);
    }
  };

  const guiPin = (e: FormEvent) => {
    e.preventDefault();
    if (!/^\d{4}$/.test(pinNhap)) return;
    ghiPin(pinNhap);
    void luu(pinNhap);
  };

  const idDangLam = tomTat?.dang_lam?.id ?? null;
  const nutThem =
    'inline-flex min-h-[44px] items-center gap-1 rounded-xl border-2 border-sky-200 bg-white px-3 py-2 text-sm font-bold text-sky-800 transition hover:border-sky-400 hover:bg-sky-50 disabled:opacity-50';
  const nutNho =
    'flex h-11 w-11 shrink-0 items-center justify-center rounded-xl text-slate-500 ring-1 ring-stone-200 transition hover:bg-stone-100 hover:text-slate-800 disabled:opacity-30 disabled:hover:bg-transparent';

  return (
    <section
      aria-labelledby="queue-heading"
      className="space-y-4 rounded-2xl border-2 border-sky-200 bg-white p-4 shadow-sm sm:p-5"
    >
      <div className="flex items-center gap-2">
        <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-sky-100 text-sky-700">
          <ClipboardList className="h-5 w-5" />
        </span>
        <div>
          <h2 id="queue-heading" className="text-base font-extrabold text-slate-900 sm:text-lg">
            Bài cho buổi học tới
          </h2>
          <p className="text-xs text-slate-500 sm:text-sm">
            Bài chưa xong tự ở lại cho buổi sau. Bài con đã làm xong không hiện ở đây.
          </p>
        </div>
      </div>

      {!tomTat ? (
        <p className="rounded-xl bg-stone-50 px-4 py-6 text-center text-sm text-slate-500">
          Đang tải hàng bài từ máy ở nhà…
        </p>
      ) : (
        <>
          {dong.length === 0 ? (
            <p className="rounded-xl border-2 border-dashed border-stone-200 px-4 py-6 text-center text-sm text-slate-500">
              Chưa có bài nào. Bố mẹ bấm các nút bên dưới để thêm bài.
            </p>
          ) : (
            <ol className="space-y-2.5">
              {dong.map((d, i) => {
                const loiCuaDong = loiDong(d);
                const chuDe = d.loai === 'viet_doan' ? tenChuDe(d.chu_de) ?? d.chu_de : null;
                return (
                  <li
                    key={d.key}
                    className={`rounded-xl border-2 p-3 ${
                      loiCuaDong ? 'border-rose-200 bg-rose-50/50' : 'border-stone-200 bg-stone-50/60'
                    }`}
                  >
                    <div className="mb-2 flex flex-wrap items-center gap-2 text-xs font-bold">
                      <span className="flex h-6 w-6 items-center justify-center rounded-lg bg-white text-slate-700 ring-1 ring-stone-300">
                        {i + 1}
                      </span>
                      <span className="rounded-md bg-sky-100 px-2 py-0.5 text-sky-800">
                        {TEN_LOAI[d.loai]}
                      </span>
                      {d.id && d.id === idDangLam && (
                        <span className="rounded-md bg-emerald-100 px-2 py-0.5 text-emerald-800">
                          Con đang làm
                        </span>
                      )}
                      {!d.id && (
                        <span className="rounded-md bg-amber-100 px-2 py-0.5 text-amber-800">
                          Mới
                        </span>
                      )}
                    </div>

                    <div className="flex flex-wrap items-center gap-2">
                      <label className="min-w-0 flex-1 basis-48">
                        <span className="sr-only">Tên bài {i + 1}</span>
                        <input
                          ref={(el) => {
                            oNhap.current[d.key] = el;
                          }}
                          type="text"
                          value={d.ten}
                          maxLength={120}
                          placeholder="Ví dụ: Toán trang 34, bài 1–3"
                          onChange={(e) => suaDong(d.key, { ten: e.target.value })}
                          className="min-h-[44px] w-full rounded-xl border border-stone-300 bg-white px-3 py-2 text-base text-slate-900 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        />
                      </label>
                      <label className="flex items-center gap-1.5 text-sm font-semibold text-slate-600">
                        <input
                          type="number"
                          inputMode="numeric"
                          min={1}
                          max={120}
                          step={1}
                          aria-label={`Số phút bài ${i + 1}`}
                          value={d.phut}
                          onChange={(e) => suaDong(d.key, { phut: e.target.value })}
                          className="min-h-[44px] w-20 rounded-xl border border-stone-300 bg-white px-2 py-2 text-center text-base text-slate-900 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        />
                        phút
                      </label>
                      <div className="flex items-center gap-1.5">
                        <button
                          type="button"
                          onClick={() => doiCho(i, i - 1)}
                          disabled={i === 0}
                          aria-label="Đưa bài lên trên"
                          className={nutNho}
                        >
                          <ArrowUp className="h-5 w-5" />
                        </button>
                        <button
                          type="button"
                          onClick={() => doiCho(i, i + 1)}
                          disabled={i === dong.length - 1}
                          aria-label="Đưa bài xuống dưới"
                          className={nutNho}
                        >
                          <ArrowDown className="h-5 w-5" />
                        </button>
                        <button
                          type="button"
                          onClick={() => xoa(d.key)}
                          aria-label="Xoá bài"
                          className={`${nutNho} hover:bg-rose-50 hover:text-rose-700`}
                        >
                          <Trash2 className="h-5 w-5" />
                        </button>
                      </div>
                    </div>

                    {d.loai === 'viet_doan' && (
                      <div className="mt-2 flex flex-wrap items-center gap-2 text-sm text-slate-600">
                        <span>
                          Chủ đề: <strong className="text-slate-800">{chuDe ?? 'chưa chọn'}</strong>
                        </span>
                        <button
                          type="button"
                          onClick={() => setChonChuDeCho(d.key)}
                          className="min-h-[44px] rounded-lg px-2 font-bold text-sky-700 underline-offset-2 hover:underline"
                        >
                          Đổi chủ đề
                        </button>
                      </div>
                    )}

                    {loiCuaDong && (
                      <p className="mt-2 text-sm font-semibold text-rose-700">{loiCuaDong}</p>
                    )}
                  </li>
                );
              })}
            </ol>
          )}

          <div className="flex flex-wrap gap-2">
            {(['toan', 'chinh_ta', 'tap_doc'] as const).map((loai) => (
              <button
                key={loai}
                type="button"
                onClick={() => them(loai, TEN_LOAI[loai])}
                className={nutThem}
              >
                <Plus className="h-4 w-4" />
                {TEN_LOAI[loai]}
              </button>
            ))}
            <button type="button" onClick={() => setChonChuDeCho('moi')} className={nutThem}>
              <Plus className="h-4 w-4" />
              {TEN_LOAI.viet_doan}
            </button>
            <button type="button" onClick={() => them('khac', '')} className={nutThem}>
              <Plus className="h-4 w-4" />
              Tự gõ
            </button>
          </div>

          {chonChuDeCho && (
            <div
              ref={khungChuDe}
              className="scroll-mt-4 rounded-2xl border-2 border-emerald-200 bg-emerald-50/30 p-3"
            >
              <div className="mb-2 flex justify-end">
                <button
                  type="button"
                  onClick={() => setChonChuDeCho(null)}
                  className="inline-flex min-h-[44px] items-center gap-1 rounded-xl px-3 text-sm font-bold text-slate-600 hover:bg-white"
                >
                  <X className="h-4 w-4" />
                  Đóng
                </button>
              </div>
              <TopicGrid
                topics={WRITING_TOPICS}
                progressMap={{}}
                onSelectTopic={(id) => chonChuDe(id)}
                cheDoChon
              />
            </div>
          )}

          {hoiPin && (
            <form
              onSubmit={guiPin}
              className="flex flex-wrap items-end gap-2 rounded-xl border-2 border-amber-200 bg-amber-50 p-3"
            >
              <label className="flex flex-col gap-1 text-sm font-bold text-amber-900">
                <span className="inline-flex items-center gap-1.5">
                  <KeyRound className="h-4 w-4" />
                  Mã PIN bố mẹ (4 số)
                </span>
                <input
                  type="password"
                  inputMode="numeric"
                  autoComplete="off"
                  autoFocus
                  maxLength={4}
                  value={pinNhap}
                  onChange={(e) => setPinNhap(e.target.value.replace(/\D/g, '').slice(0, 4))}
                  className="min-h-[44px] w-32 rounded-xl border border-amber-300 bg-white px-3 py-2 text-center text-lg tracking-[0.4em] text-slate-900 focus:outline-none focus:ring-2 focus:ring-amber-300"
                />
              </label>
              <button
                type="submit"
                disabled={pinNhap.length !== 4 || dangLuu}
                className="min-h-[44px] rounded-xl bg-amber-600 px-4 py-2 text-sm font-bold text-white transition hover:bg-amber-700 disabled:opacity-50"
              >
                Lưu với PIN này
              </button>
              <button
                type="button"
                onClick={() => setHoiPin(false)}
                className="min-h-[44px] rounded-xl px-3 py-2 text-sm font-bold text-amber-900 hover:bg-white/70"
              >
                Thôi
              </button>
            </form>
          )}

          {loi && (
            <p role="alert" className="rounded-xl bg-rose-50 px-3 py-2 text-sm font-semibold text-rose-800 ring-1 ring-rose-200">
              {loi}
            </p>
          )}

          <div className="flex flex-wrap items-center gap-3 border-t border-stone-100 pt-3">
            <button
              type="button"
              onClick={bamLuu}
              disabled={!daSua || coLoi || dangLuu}
              className="min-h-[48px] rounded-xl bg-sky-600 px-6 py-2 text-base font-bold text-white shadow-sm transition hover:bg-sky-700 disabled:bg-stone-300 disabled:text-stone-700 disabled:shadow-none"
            >
              {dangLuu ? 'Đang lưu…' : 'Lưu'}
            </button>
            {daSua && !dangLuu && (
              <>
                <span className="text-sm font-semibold text-amber-700">Có thay đổi chưa lưu</span>
                <button
                  type="button"
                  onClick={huySua}
                  className="min-h-[44px] rounded-xl px-3 text-sm font-bold text-slate-600 hover:bg-stone-100"
                >
                  Huỷ thay đổi
                </button>
              </>
            )}
            {daLuu && (
              <span role="status" className="inline-flex items-center gap-1.5 text-sm font-bold text-emerald-700">
                <CheckCircle2 className="h-5 w-5" />
                Đã lưu
              </span>
            )}
          </div>
        </>
      )}
    </section>
  );
}

export default QueueEditor;
