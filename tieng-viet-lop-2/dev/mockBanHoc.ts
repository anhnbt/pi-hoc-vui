// Chỉ dùng khi chạy `MOCK_BAN_HOC=1 npm run dev` để xem các trạng thái màn hình con
// mà không cần Pi. Không nằm trong bản build: chỉ vite.config.ts (lúc `serve`) nạp file này.
// Chọn trạng thái bằng `?mock=<ten>` trên địa chỉ trang, ví dụ
// http://localhost:5173/ban-hoc/?mock=dang_lam#/con
import type { Plugin } from 'vite';

type Bai = {
  id: string;
  loai: string;
  ten: string;
  phut: number;
  chu_de: string | null;
  giay_ngoi: number;
  xong_luc: string | null;
};

const hang: Bai[] = [
  { id: 'b1', loai: 'toan', ten: 'Toán: trang 42, bài 1 và 2', phut: 10, chu_de: null, giay_ngoi: 190, xong_luc: null },
  { id: 'b2', loai: 'chinh_ta', ten: 'Chính tả: Cây xoài của ông em', phut: 10, chu_de: null, giay_ngoi: 0, xong_luc: null },
  { id: 'b3', loai: 'viet_doan', ten: 'Viết đoạn văn về đồ dùng học tập', phut: 15, chu_de: 'do-dung-hoc-tap', giay_ngoi: 0, xong_luc: null },
  { id: 'b4', loai: 'tap_doc', ten: 'Tập đọc: Bàn tay dịu dàng', phut: 5, chu_de: null, giay_ngoi: 0, xong_luc: null },
];

function coBan() {
  return {
    hang,
    dang_lam: null as Bai | null,
    thu_tu: 0,
    tong: hang.length,
    sao: 0,
    buoi: null as { bat_dau: string; vang_tu: string | null } | null,
    con_co_mat: null as boolean | null,
    gia_su: false,
    dang_dem: false,
    het_bai: false,
    xuong: {} as Record<string, { sentences: string[]; completed: boolean }>,
  };
}

const buoi = { bat_dau: '2026-12-08T19:00:00', vang_tu: null };

function trangThai(ten: string) {
  const t = coBan();
  switch (ten) {
    case 'gia_su':
      return { ...t, gia_su: true };
    case 'het_bai':
      return { ...t, hang: [], het_bai: true, sao: 4, buoi };
    case 'trong':
      return { ...t, hang: [], tong: 0 };
    case 'chua_bat_dau':
      return t;
    case 'dang_lam':
    case 'mat_ket_noi':
      return { ...t, buoi, dang_lam: hang[0], thu_tu: 2, sao: 1, con_co_mat: true, dang_dem: true };
    case 'roi_ban':
      return { ...t, buoi, dang_lam: hang[0], thu_tu: 2, sao: 1, con_co_mat: false, dang_dem: false };
    case 'qua_gio':
      return { ...t, buoi, dang_lam: { ...hang[0], giay_ngoi: 600 + 75 }, thu_tu: 2, sao: 1, con_co_mat: true, dang_dem: true };
    case 'qua_gio_nhieu': // > 1,5 lần dự kiến: dòng #/bo đậm + nút gợi ý
      return { ...t, buoi, dang_lam: { ...hang[0], giay_ngoi: 960 }, thu_tu: 2, sao: 1, con_co_mat: true, dang_dem: true };
    case 'viet_doan':
      return {
        ...t,
        buoi,
        dang_lam: { ...hang[2], giay_ngoi: 320 },
        thu_tu: 3,
        sao: 2,
        con_co_mat: true,
        dang_dem: true,
        xuong: { b3: { sentences: ['Trong cặp sách của em, chiếc bút mực là người bạn thân thiết nhất.'], completed: false } },
      };
    default:
      return t;
  }
}

export function mockBanHoc(): Plugin {
  let soLan = 0;
  let saoThem = 0;
  let tenTruoc = '';
  return {
    name: 'mock-ban-hoc',
    apply: 'serve',
    configureServer(server) {
      // Kiểu tối giản: dự án không có @types/node.
      type Req = { url?: string; headers: Record<string, string | undefined> };
      type Res = { statusCode: number; setHeader(k: string, v: string): void; end(s: string): void };
      server.middlewares.use((rawReq, rawRes, next) => {
        const req = rawReq as unknown as Req;
        const res = rawRes as unknown as Res;
        if (!req.url?.startsWith('/api/ban-hoc')) return next();
        const ten = /[?&]mock=([a-z_]+)/.exec(req.headers.referer ?? '')?.[1] ?? 'chua_bat_dau';
        // mat_ket_noi: hai lần đầu (StrictMode gọi hai lần) trả dữ liệu, các lần sau lỗi (giữ màn hình cũ + chấm xám).
        soLan = ten === 'mat_ket_noi' ? soLan + 1 : 0;
        if (soLan > 2) {
          res.statusCode = 503;
          res.end('mock: mất kết nối');
          return;
        }
        // POST /xong: thêm một sao để xem hiệu ứng lấp lánh.
        if (ten !== tenTruoc) saoThem = 0;
        tenTruoc = ten;
        if (req.url.startsWith('/api/ban-hoc/xong')) saoThem += 1;
        const t = trangThai(ten);
        res.setHeader('Content-Type', 'application/json');
        res.end(JSON.stringify({ ...t, sao: Math.min(t.sao + saoThem, t.tong) }));
      });
    },
  };
}
