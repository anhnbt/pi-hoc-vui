import { WORD_CATEGORY_META, type VocabularyChip, type WordCategory } from '../../types';

interface WordBankChipsProps {
  words: VocabularyChip[];
  onPickWord: (word: string) => void;
}

const CATEGORY_ORDER: WordCategory[] = ['noun', 'verb', 'adjective'];

export function WordBankChips({ words, onPickWord }: WordBankChipsProps) {
  return (
    <div className="space-y-3 rounded-2xl border border-stone-200 bg-stone-50/70 p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <p className="text-sm font-extrabold text-slate-800">
          Thẻ từ gợi ý — Bé chạm để lắp vào câu:
        </p>
      </div>

      <div className="space-y-2.5">
        {CATEGORY_ORDER.map((category) => {
          const groupWords = words.filter((w) => w.category === category);
          if (groupWords.length === 0) return null;
          const meta = WORD_CATEGORY_META[category];

          return (
            <div key={category} className="flex flex-wrap items-center gap-2">
              <span className="inline-flex min-w-[92px] items-center gap-1.5 text-xs font-bold text-slate-600">
                <span className={`h-2.5 w-2.5 rounded-full ${meta.dotClass}`} />
                {meta.label}:
              </span>
              {groupWords.map((chip) => (
                <button
                  key={chip.id}
                  type="button"
                  onClick={() => onPickWord(chip.word)}
                  className={`inline-flex min-h-[44px] items-center gap-2 rounded-xl border-2 px-3.5 py-2 text-sm font-bold shadow-2xs transition-transform active:scale-95 sm:text-base ${meta.chipClass}`}
                >
                  <span className={`h-2 w-2 rounded-full ${meta.dotClass}`} />
                  <span>{chip.word}</span>
                </button>
              ))}
            </div>
          );
        })}
      </div>
    </div>
  );
}
