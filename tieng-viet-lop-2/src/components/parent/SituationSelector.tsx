import { Hand, Eraser, CloudRain, Shapes, HelpCircle, type LucideIcon } from 'lucide-react';
import type { ParentScenario } from '../../types';

const SCENARIO_ICONS: Record<string, LucideIcon> = {
  Hand,
  Eraser,
  CloudRain,
  Shapes,
};

interface SituationSelectorProps {
  scenarios: ParentScenario[];
  selectedId: ParentScenario['id'] | null;
  onSelect: (id: ParentScenario['id']) => void;
}

export function SituationSelector({
  scenarios,
  selectedId,
  onSelect,
}: SituationSelectorProps) {
  return (
    <section aria-labelledby="situation-heading" className="space-y-3">
      <div className="flex items-baseline justify-between gap-2">
        <h2 id="situation-heading" className="text-base font-bold text-slate-900 sm:text-lg">
          1. Con đang có biểu hiện nào? (Chạm để xem ngay)
        </h2>
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        {scenarios.map((scenario, index) => {
          const IconComponent = SCENARIO_ICONS[scenario.icon] ?? HelpCircle;
          const isSelected = scenario.id === selectedId;

          return (
            <button
              key={scenario.id}
              type="button"
              onClick={() => onSelect(scenario.id)}
              aria-pressed={isSelected}
              className={`flex min-h-[68px] items-center gap-3 rounded-2xl border-2 p-4 text-left transition-all ${
                isSelected
                  ? 'border-sky-600 bg-sky-50 text-sky-950 shadow-sm ring-2 ring-sky-200'
                  : 'border-stone-200 bg-white text-slate-800 hover:border-sky-300 hover:bg-sky-50/40'
              }`}
            >
              <span
                className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-xl ${
                  isSelected ? 'bg-sky-600 text-white' : 'bg-stone-100 text-slate-600'
                }`}
              >
                <IconComponent className="h-5 w-5" />
              </span>
              <div className="min-w-0">
                <div className="text-xs font-bold uppercase tracking-wide text-slate-400">
                  Tình huống {index + 1}
                </div>
                <div className="text-sm font-bold leading-snug sm:text-[15px]">
                  {scenario.label}
                </div>
              </div>
            </button>
          );
        })}
      </div>
    </section>
  );
}
