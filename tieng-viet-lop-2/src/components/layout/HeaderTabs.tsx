import { HeartHandshake, PencilRuler, BookOpenCheck } from 'lucide-react';
import type { AppTab } from '../../types';

interface HeaderTabsProps {
  activeTab: AppTab;
  onTabChange: (tab: AppTab) => void;
  completedCount: number;
  totalTopics: number;
}

export function HeaderTabs({
  activeTab,
  onTabChange,
  completedCount,
  totalTopics,
}: HeaderTabsProps) {
  return (
    <header className="sticky top-0 z-30 border-b border-stone-200 bg-white/95 backdrop-blur-sm">
      <div className="mx-auto flex max-w-4xl flex-col gap-3 px-4 py-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2.5">
            <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-sky-600 text-white shadow-sm">
              <BookOpenCheck className="h-5 w-5" />
            </span>
            <div>
              <h1 className="text-base font-bold leading-tight text-slate-900 sm:text-lg">
                Tiếng Việt Lớp 2
              </h1>
              <p className="text-xs text-slate-500">
                Ôn tập HK1 • Bố đồng hành cùng con
              </p>
            </div>
          </div>

          <span className="inline-flex items-center rounded-full bg-amber-50 px-2.5 py-1 text-xs font-semibold text-amber-800 ring-1 ring-amber-200 sm:hidden">
            ⭐ {completedCount}/{totalTopics} bài
          </span>
        </div>

        <div className="flex items-center gap-2">
          <nav
            aria-label="Chuyển chế độ"
            className="grid w-full grid-cols-2 gap-2 rounded-2xl bg-stone-100 p-1 sm:w-auto"
          >
            <button
              type="button"
              onClick={() => onTabChange('parent')}
              className={`flex min-h-[44px] items-center justify-center gap-2 rounded-xl px-4 py-2 text-sm font-bold transition-all sm:text-base ${
                activeTab === 'parent'
                  ? 'bg-sky-600 text-white shadow-sm'
                  : 'text-slate-600 hover:bg-white/70 hover:text-slate-900'
              }`}
            >
              <HeartHandshake className="h-4 w-4 shrink-0 sm:h-5 sm:w-5" />
              <span>Góc Bố</span>
            </button>

            <button
              type="button"
              onClick={() => onTabChange('student')}
              className={`flex min-h-[44px] items-center justify-center gap-2 rounded-xl px-4 py-2 text-sm font-bold transition-all sm:text-base ${
                activeTab === 'student'
                  ? 'bg-emerald-600 text-white shadow-sm'
                  : 'text-slate-600 hover:bg-white/70 hover:text-slate-900'
              }`}
            >
              <PencilRuler className="h-4 w-4 shrink-0 sm:h-5 sm:w-5" />
              <span>Xưởng Của Con</span>
            </button>
          </nav>

          <span className="hidden items-center rounded-full bg-amber-50 px-3 py-1.5 text-xs font-semibold text-amber-800 ring-1 ring-amber-200 sm:inline-flex">
            ⭐ {completedCount}/{totalTopics}
          </span>
        </div>
      </div>
    </header>
  );
}
