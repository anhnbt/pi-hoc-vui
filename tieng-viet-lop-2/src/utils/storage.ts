import type { ProgressMap, TopicProgress } from '../types';

const STORAGE_KEY = 'tv2_workshop_progress_v1';

export function loadProgressMap(): ProgressMap {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return {};
    const parsed: unknown = JSON.parse(raw);
    if (typeof parsed !== 'object' || parsed === null) return {};
    return parsed as ProgressMap;
  } catch {
    return {};
  }
}

export function saveProgressMap(map: ProgressMap): void {
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(map));
  } catch {
    // Ignore storage quota or private browsing errors
  }
}

export function updateTopicProgress(
  current: ProgressMap,
  topicId: string,
  next: TopicProgress
): ProgressMap {
  const updated: ProgressMap = {
    ...current,
    [topicId]: next,
  };
  saveProgressMap(updated);
  return updated;
}
