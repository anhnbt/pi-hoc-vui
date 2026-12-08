import type { ProgressMap } from '../types';

export type Loai = 'toan' | 'chinh_ta' | 'tap_doc' | 'viet_doan' | 'khac';

export const PHUT_MAC_DINH: Record<Loai, number> = {
  toan: 20,
  chinh_ta: 15,
  tap_doc: 15,
  viet_doan: 20,
  khac: 15,
};

export const TEN_LOAI: Record<Loai, string> = {
  toan: 'Toán',
  chinh_ta: 'Chính tả',
  tap_doc: 'Tập đọc',
  viet_doan: 'Viết đoạn văn',
  khac: 'Khác',
};

export interface Bai {
  id: string;
  loai: Loai;
  ten: string;
  phut: number;
  chu_de: string | null;
  giay_ngoi: number;
  xong_luc: string | null;
}

export interface TomTat {
  hang: Bai[];
  dang_lam: Bai | null;
  thu_tu: number;
  tong: number;
  sao: number;
  buoi: { bat_dau: string; vang_tu: string | null } | null;
  con_co_mat: boolean | null;
  gia_su: boolean;
  dang_dem: boolean;
  het_bai: boolean;
  xuong: Record<string, { sentences: string[]; completed: boolean }>;
}

const GOC = '/api/ban-hoc';

async function goi(url: string, init?: RequestInit): Promise<Response> {
  const res = await fetch(url, init);
  if (!res.ok) {
    const noiDung = (await res.text().catch(() => '')).trim();
    throw new Error(noiDung || `Lỗi ${res.status}`);
  }
  return res;
}

export async function layTomTat(): Promise<TomTat> {
  return (await goi(GOC)).json();
}

export async function batDau(): Promise<TomTat> {
  return (await goi(`${GOC}/bat-dau`, { method: 'POST' })).json();
}

export async function xong(id: string): Promise<TomTat> {
  return (
    await goi(`${GOC}/xong?id=${encodeURIComponent(id)}`, { method: 'POST' })
  ).json();
}

export async function luuHang(hang: Partial<Bai>[], pin: string): Promise<TomTat> {
  const res = await fetch(`${GOC}/hang`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json', 'X-Ma-Pin': pin },
    body: JSON.stringify({ hang }),
  });
  if (res.status === 403) throw new Error('sai-pin');
  if (!res.ok) {
    const noiDung = (await res.text().catch(() => '')).trim();
    throw new Error(noiDung || `Lỗi ${res.status}`);
  }
  return res.json();
}

export async function luuXuong(
  id: string,
  sentences: string[],
  completed: boolean
): Promise<void> {
  await goi(`${GOC}/xuong/${encodeURIComponent(id)}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ sentences, completed }),
  });
}

export async function guiXuongCu(map: ProgressMap): Promise<void> {
  await goi(`${GOC}/xuong-cu`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(map),
  });
}
