import type { VocabularyChip, WordCategory } from '../types';

const EXTRA_KNOWN_WORDS: Array<{ word: string; category: WordCategory }> = [
  { word: 'cặp sách', category: 'noun' },
  { word: 'người bạn', category: 'noun' },
  { word: 'đồ dùng học tập', category: 'noun' },
  { word: 'vở ô li', category: 'noun' },
  { word: 'góc học tập', category: 'noun' },
  { word: 'gia đình', category: 'noun' },
  { word: 'trường học', category: 'noun' },
  { word: 'lớp học', category: 'noun' },
  { word: 'cô giáo', category: 'noun' },
  { word: 'thầy giáo', category: 'noun' },
  { word: 'học sinh', category: 'noun' },
  { word: 'bạn thân', category: 'noun' },
  { word: 'bố mẹ', category: 'noun' },
  { word: 'ông bà', category: 'noun' },
  { word: 'mái tóc', category: 'noun' },
  { word: 'đôi mắt', category: 'noun' },
  { word: 'nụ cười', category: 'noun' },
  { word: 'giọng nói', category: 'noun' },
  { word: 'học bài', category: 'verb' },
  { word: 'làm bài', category: 'verb' },
  { word: 'giúp đỡ', category: 'verb' },
  { word: 'chăm sóc', category: 'verb' },
  { word: 'yêu thương', category: 'verb' },
  { word: 'kính trọng', category: 'verb' },
  { word: 'giữ gìn', category: 'verb' },
  { word: 'cố gắng', category: 'verb' },
  { word: 'vui vẻ', category: 'adjective' },
  { word: 'thân thiết', category: 'adjective' },
  { word: 'chăm chỉ', category: 'adjective' },
  { word: 'hiền hậu', category: 'adjective' },
  { word: 'gọn gàng', category: 'adjective' },
  { word: 'sạch sẽ', category: 'adjective' },
];

const LETTER_REGEX = /\p{L}/u;

function isWordBoundary(text: string, start: number, end: number): boolean {
  const prevChar = start > 0 ? text[start - 1] : '';
  const nextChar = end < text.length ? text[end] : '';
  return !LETTER_REGEX.test(prevChar) && !LETTER_REGEX.test(nextChar);
}

export function capitalizeFirst(text: string): string {
  const trimmed = text.trim();
  if (!trimmed) return '';
  const [first, ...rest] = Array.from(trimmed);
  return first.toLocaleUpperCase('vi-VN') + rest.join('');
}

export function formatSentence(raw: string): string {
  const normalized = raw.replace(/\s+/g, ' ').trim();
  if (!normalized) return '';
  const capitalized = capitalizeFirst(normalized);
  if (/[.!?…]$/.test(capitalized)) {
    return capitalized;
  }
  return `${capitalized}.`;
}

export function joinParagraph(sentences: string[]): string {
  return sentences
    .map(formatSentence)
    .filter((s) => s.length > 0)
    .join(' ');
}

export function insertWordIntoDraft(draft: string, word: string): string {
  const trimmedWord = word.trim();
  if (!trimmedWord) return draft;

  const placeholderIndex = draft.indexOf('...');
  if (placeholderIndex !== -1) {
    const before = draft.slice(0, placeholderIndex);
    const after = draft.slice(placeholderIndex + 3);
    const shouldCapitalize = before.trim().length === 0 || /[.!?]\s*$/.test(before);
    const inserted = shouldCapitalize ? capitalizeFirst(trimmedWord) : trimmedWord;
    return `${before}${inserted}${after}`;
  }

  if (!draft.trim()) {
    return capitalizeFirst(trimmedWord);
  }

  const needsSpace = !/\s$/.test(draft);
  return `${draft}${needsSpace ? ' ' : ''}${trimmedWord}`;
}

export interface ParagraphSegment {
  text: string;
  category?: WordCategory;
}

export function segmentParagraphByWords(
  text: string,
  vocab: VocabularyChip[]
): ParagraphSegment[] {
  if (!text) return [];

  const dictionary = new Map<string, WordCategory>();
  for (const item of EXTRA_KNOWN_WORDS) {
    dictionary.set(item.word.toLocaleLowerCase('vi-VN'), item.category);
  }
  for (const chip of vocab) {
    dictionary.set(chip.word.trim().toLocaleLowerCase('vi-VN'), chip.category);
  }

  const sortedTerms = Array.from(dictionary.entries())
    .filter(([term]) => term.length > 0)
    .sort((a, b) => b[0].length - a[0].length);

  const lowerText = text.toLocaleLowerCase('vi-VN');
  const segments: ParagraphSegment[] = [];
  let cursor = 0;
  let plainBuffer = '';

  const flushPlain = () => {
    if (plainBuffer) {
      segments.push({ text: plainBuffer });
      plainBuffer = '';
    }
  };

  while (cursor < text.length) {
    let matched: { length: number; category: WordCategory } | null = null;

    for (const [term, category] of sortedTerms) {
      if (
        lowerText.startsWith(term, cursor) &&
        isWordBoundary(text, cursor, cursor + term.length)
      ) {
        matched = { length: term.length, category };
        break;
      }
    }

    if (matched) {
      flushPlain();
      segments.push({
        text: text.slice(cursor, cursor + matched.length),
        category: matched.category,
      });
      cursor += matched.length;
    } else {
      plainBuffer += text[cursor];
      cursor += 1;
    }
  }

  flushPlain();
  return segments;
}
