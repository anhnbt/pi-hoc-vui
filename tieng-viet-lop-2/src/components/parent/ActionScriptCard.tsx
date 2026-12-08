import { useEffect, useState } from 'react';
import {
  MessageCircleHeart,
  ShieldAlert,
  Sparkles,
  CheckCircle2,
  ArrowRight,
} from 'lucide-react';
import type { ParentScenario } from '../../types';

interface ActionScriptCardProps {
  scenario: ParentScenario;
  onGoToWorkshop?: () => void;
}

export function ActionScriptCard({
  scenario,
  onGoToWorkshop,
}: ActionScriptCardProps) {
  const [selectedChoice, setSelectedChoice] = useState<'A' | 'B' | 'C' | null>(null);

  useEffect(() => {
    setSelectedChoice(null);
  }, [scenario.id]);

  const activeChoice = scenario.diagnosticOptions.choices.find(
    (c) => c.key === selectedChoice
  );

  return (
    <div className="space-y-4">
      {/* Thẻ 1: Hạ nhiệt & Đồng minh */}
      <article className="rounded-2xl border-2 border-sky-200 bg-sky-50/90 p-5 shadow-sm">
        <div className="mb-3 flex items-center gap-2 text-sky-900">
          <MessageCircleHeart className="h-5 w-5 shrink-0 text-sky-600" />
          <h3 className="text-sm font-extrabold uppercase tracking-wide sm:text-base">
            Thẻ 1 · Hạ nhiệt & Đồng minh (Đọc nguyên văn)
          </h3>
        </div>

        <div className="space-y-3">
          <div className="rounded-xl bg-white/90 p-4 ring-1 ring-sky-100">
            <span className="mb-1 inline-block rounded-md bg-sky-100 px-2 py-0.5 text-xs font-bold text-sky-800">
              Bước 1 · Đồng cảm
            </span>
            <p className="text-lg font-semibold leading-relaxed text-slate-900">
              “{scenario.validationScript}”
            </p>
          </div>

          <div className="rounded-xl bg-white/90 p-4 ring-1 ring-sky-100">
            <span className="mb-1 inline-block rounded-md bg-teal-100 px-2 py-0.5 text-xs font-bold text-teal-800">
              Bước 2 · Tách vấn đề thành đối thủ chung
            </span>
            <p className="text-lg font-semibold leading-relaxed text-slate-900">
              “{scenario.externalizationScript}”
            </p>
          </div>
        </div>
      </article>

      {/* Thẻ 2: Khoanh vùng điểm nghẽn (Trắc nghiệm A/B/C) */}
      <article className="rounded-2xl border-2 border-stone-200 bg-white p-5 shadow-sm">
        <div className="mb-2 flex items-center gap-2 text-slate-900">
          <Sparkles className="h-5 w-5 shrink-0 text-emerald-600" />
          <h3 className="text-sm font-extrabold uppercase tracking-wide sm:text-base">
            Thẻ 2 · Khoanh vùng điểm nghẽn (Chọn ý con trả lời)
          </h3>
        </div>

        <p className="mb-3 text-base font-bold text-slate-800">
          {scenario.diagnosticOptions.question}
        </p>

        <div className="space-y-2.5">
          {scenario.diagnosticOptions.choices.map((choice) => {
            const isActive = selectedChoice === choice.key;
            return (
              <button
                key={choice.key}
                type="button"
                onClick={() => setSelectedChoice(choice.key)}
                aria-pressed={isActive}
                className={`flex min-h-[52px] w-full items-start gap-3 rounded-xl border-2 p-3.5 text-left transition-all ${
                  isActive
                    ? 'border-emerald-600 bg-emerald-50 text-emerald-950'
                    : 'border-stone-200 bg-stone-50/70 text-slate-800 hover:border-emerald-300 hover:bg-emerald-50/40'
                }`}
              >
                <span
                  className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-lg text-sm font-extrabold ${
                    isActive
                      ? 'bg-emerald-600 text-white'
                      : 'bg-white text-slate-700 ring-1 ring-stone-300'
                  }`}
                >
                  {choice.key}
                </span>
                <span className="pt-0.5 text-sm font-semibold leading-snug sm:text-base">
                  {choice.text}
                </span>
              </button>
            );
          })}
        </div>

        {activeChoice && (
          <div className="mt-4 rounded-xl border border-emerald-300 bg-emerald-50 p-4">
            <div className="mb-1.5 flex items-center gap-2 text-sm font-extrabold text-emerald-900">
              <CheckCircle2 className="h-5 w-5 shrink-0 text-emerald-600" />
              <span>Hành động nhỏ ngay lúc này (Phương án {activeChoice.key}):</span>
            </div>
            <p className="text-base font-medium leading-relaxed text-emerald-950">
              {activeChoice.microAction}
            </p>
            {onGoToWorkshop && (
              <button
                type="button"
                onClick={onGoToWorkshop}
                className="mt-3 inline-flex min-h-[44px] items-center gap-2 rounded-xl bg-emerald-600 px-4 py-2 text-sm font-bold text-white shadow-sm transition hover:bg-emerald-700"
              >
                <span>Mở Xưởng Của Con cùng bé</span>
                <ArrowRight className="h-4 w-4" />
              </button>
            )}
          </div>
        )}
      </article>

      {/* Thẻ 3: Cảnh báo câu cấm kỵ */}
      <article className="rounded-2xl border-2 border-amber-300 bg-amber-50 p-4 shadow-sm sm:p-5">
        <div className="mb-2 flex items-center gap-2 text-amber-900">
          <ShieldAlert className="h-5 w-5 shrink-0 text-amber-600" />
          <h3 className="text-sm font-extrabold uppercase tracking-wide">
            Thẻ 3 · Câu nên tránh nói lúc con đang căng thẳng
          </h3>
        </div>
        <ul className="space-y-1.5 pl-1 text-sm font-medium text-amber-950 sm:text-base">
          {scenario.dontSay.map((sentence) => (
            <li key={sentence} className="flex items-start gap-2">
              <span className="mt-1 text-amber-600" aria-hidden="true">
                ✕
              </span>
              <span>“{sentence}”</span>
            </li>
          ))}
        </ul>
      </article>
    </div>
  );
}
