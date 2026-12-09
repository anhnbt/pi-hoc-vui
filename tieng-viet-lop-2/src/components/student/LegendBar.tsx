import { WORD_CATEGORY_META, type WordCategory } from '../../types';

const CATEGORIES: WordCategory[] = ['noun', 'verb', 'adjective'];

export function LegendBar() {
  return (
    <div
      aria-label="Chú giải màu sắc từ loại"
      className="sticky top-[65px] z-20 rounded-2xl border border-stone-200 bg-white/95 px-3 py-2.5 shadow-sm backdrop-blur-sm sm:top-[69px] sm:px-4"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="text-xs font-extrabold uppercase tracking-wide text-slate-500">
          Quy luật màu từ loại:
        </span>
        <div className="flex flex-wrap items-center gap-2 sm:gap-3">
          {CATEGORIES.map((category) => {
            const meta = WORD_CATEGORY_META[category];
            return (
              <div
                key={category}
                className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-bold sm:text-sm ${meta.badgeClass}`}
              >
                <span className={`h-2.5 w-2.5 rounded-full ${meta.dotClass}`} />
                <span>{meta.label}</span>
                <span className="hidden font-medium opacity-80 sm:inline">
                  ({meta.questionHint})
                </span>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
