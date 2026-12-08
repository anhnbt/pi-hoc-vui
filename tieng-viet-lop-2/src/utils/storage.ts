import type { ProgressMap } from '../types';

/** Khoá localStorage của tiến độ Xưởng cũ (trước khi tiến độ lên Pi). */
export const STORAGE_KEY = 'tv2_workshop_progress_v1';

/** Đọc tiến độ cũ trong localStorage, xoá khoá đó rồi trả về. Trống → null. */
export function layVaXoaTienDoCu(): ProgressMap | null {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    window.localStorage.removeItem(STORAGE_KEY);
    const parsed: unknown = JSON.parse(raw);
    if (typeof parsed !== 'object' || parsed === null) return null;
    return Object.keys(parsed).length === 0 ? null : (parsed as ProgressMap);
  } catch {
    return null;
  }
}
