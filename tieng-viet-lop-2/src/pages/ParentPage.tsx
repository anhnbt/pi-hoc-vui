import { useEffect, useRef, useState } from 'react';
import { BookOpenCheck, HandHeart, WifiOff } from 'lucide-react';
import { PARENT_SCENARIOS } from '../data/parentPlaybook';
import type { ParentScenario } from '../types';
import { useHashRoute } from '../hooks/useHashRoute';
import { useTomTat } from '../hooks/useTomTat';
import { QueueEditor } from '../components/parent/QueueEditor';
import { SituationSelector } from '../components/parent/SituationSelector';
import { ActionScriptCard } from '../components/parent/ActionScriptCard';

function laTinhHuong(id: string | null): id is ParentScenario['id'] {
  return PARENT_SCENARIOS.some((s) => s.id === id);
}

export function ParentPage() {
  const { tinhHuong } = useHashRoute();
  const { tomTat, matKetNoi, lamMoi } = useTomTat();
  const [selectedScenarioId, setSelectedScenarioId] = useState<ParentScenario['id'] | null>(
    laTinhHuong(tinhHuong) ? tinhHuong : null
  );
  const vungTinhHuong = useRef<HTMLDivElement>(null);

  // Mở từ bàn bố (#/bo-me?tinh-huong=…): chọn sẵn tình huống và cuộn tới.
  useEffect(() => {
    if (!laTinhHuong(tinhHuong)) return;
    setSelectedScenarioId(tinhHuong);
    const t = window.setTimeout(() => {
      vungTinhHuong.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 50);
    return () => window.clearTimeout(t);
  }, [tinhHuong]);

  const selectedScenario = PARENT_SCENARIOS.find((s) => s.id === selectedScenarioId) ?? null;

  return (
    <div className="min-h-screen bg-[#FAF8F4] text-slate-800">
      <header className="sticky top-0 z-30 border-b border-stone-200 bg-white/95 backdrop-blur-sm">
        <div className="mx-auto flex max-w-4xl items-center gap-2.5 px-4 py-3">
          <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-sky-600 text-white shadow-sm">
            <BookOpenCheck className="h-5 w-5" />
          </span>
          <div>
            <h1 className="text-base font-bold leading-tight text-slate-900 sm:text-lg">
              Góc Bố Mẹ · Bàn học
            </h1>
            <p className="text-xs text-slate-500">Tiếng Việt lớp 2 • Bố mẹ đồng hành cùng con</p>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-4xl space-y-8 px-4 py-5 sm:py-7">
        {matKetNoi && (
          <p className="flex items-center gap-2 rounded-xl bg-amber-50 px-3 py-2 text-sm font-semibold text-amber-900 ring-1 ring-amber-200">
            <WifiOff className="h-4 w-4 shrink-0" />
            Chưa nối được với máy ở nhà. Trang sẽ tự thử lại.
          </p>
        )}

        <QueueEditor tomTat={tomTat} onDaLuu={lamMoi} />

        <div ref={vungTinhHuong} className="scroll-mt-20 space-y-6">
          <SituationSelector
            scenarios={PARENT_SCENARIOS}
            selectedId={selectedScenarioId}
            onSelect={setSelectedScenarioId}
          />

          {selectedScenario ? (
            <ActionScriptCard scenario={selectedScenario} />
          ) : (
            <div className="flex flex-col items-center justify-center rounded-2xl border-2 border-dashed border-stone-300 bg-white/70 px-6 py-10 text-center">
              <span className="mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-sky-100 text-sky-700">
                <HandHeart className="h-6 w-6" />
              </span>
              <p className="text-base font-bold text-slate-800 sm:text-lg">
                Bố chạm chọn 1 tình huống phía trên để xem ngay câu nói hạ nhiệt
              </p>
              <p className="mt-1 text-sm text-slate-500">
                Thiết kế gọn để bố mở đọc trong chưa tới 3 giây khi con đang căng thẳng.
              </p>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default ParentPage;
