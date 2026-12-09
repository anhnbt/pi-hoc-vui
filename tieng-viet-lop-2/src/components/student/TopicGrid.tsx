import {
  BookOpen,
  CheckCircle2,
  ChevronRight,
  Award,
  Clock,
} from 'lucide-react';
import type { ProgressMap, WritingTopic } from '../../types';

interface TopicGridProps {
  topics: WritingTopic[];
  progressMap: ProgressMap;
  onSelectTopic: (topicId: string, openFinalIfDone: boolean) => void;
  /** Bố mẹ chọn chủ đề cho bài Viết đoạn văn: đổi lời, ẩn tiến độ. */
  cheDoChon?: boolean;
}

export function TopicGrid({
  topics,
  progressMap,
  onSelectTopic,
  cheDoChon = false,
}: TopicGridProps) {
  const completedCount = topics.filter((t) => progressMap[t.id]?.completed).length;

  return (
    <section aria-labelledby="topic-grid-heading" className="space-y-4">
      <div className="flex flex-col gap-2 rounded-2xl border border-emerald-200 bg-emerald-50/70 p-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 id="topic-grid-heading" className="text-lg font-extrabold text-slate-900">
            {cheDoChon ? 'Chọn chủ đề cho bài Viết đoạn văn' : '5 Chủ Đề Viết Đoạn Văn HK1'}
          </h2>
          <p className="text-sm text-slate-600">
            {cheDoChon
              ? 'Mỗi chủ đề là 4 câu ngắn có gợi ý. Con sẽ ghép câu ngay trên máy ở bàn học.'
              : 'Bé chọn 1 chủ đề, lắp ghép từng câu ngắn theo gợi ý rồi chép vào vở nhé!'}
          </p>
        </div>

        {!cheDoChon && (
          <div className="inline-flex items-center gap-2 self-start rounded-xl bg-white px-3.5 py-2 text-sm font-bold text-amber-800 shadow-xs ring-1 ring-amber-200">
            <Award className="h-5 w-5 text-amber-500" />
            <span>
              Đã hoàn thành: {completedCount}/{topics.length}
            </span>
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        {topics.map((topic, index) => {
          const progress = progressMap[topic.id];
          const isCompleted = Boolean(progress?.completed);
          const filledCount =
            progress?.sentences.filter((s) => s.trim().length > 0).length ?? 0;

          return (
            <button
              key={topic.id}
              type="button"
              onClick={() => onSelectTopic(topic.id, isCompleted)}
              className={`group flex flex-col justify-between rounded-2xl border-2 p-5 text-left transition-all ${
                isCompleted
                  ? 'border-emerald-300 bg-emerald-50/40 hover:border-emerald-400 hover:bg-emerald-50/80'
                  : 'border-stone-200 bg-white hover:border-sky-400 hover:shadow-sm'
              }`}
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between gap-2">
                  <span className="inline-flex items-center gap-1.5 rounded-lg bg-stone-100 px-2.5 py-1 text-xs font-extrabold text-slate-700">
                    <BookOpen className="h-3.5 w-3.5 text-sky-600" />
                    Chủ đề {index + 1}
                  </span>

                  {isCompleted ? (
                    <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 px-2.5 py-1 text-xs font-bold text-emerald-800">
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      Đã xong ⭐
                    </span>
                  ) : filledCount > 0 ? (
                    <span className="inline-flex items-center gap-1 rounded-full bg-sky-100 px-2.5 py-1 text-xs font-bold text-sky-800">
                      <Clock className="h-3.5 w-3.5" />
                      Đang làm {filledCount}/{topic.steps.length} câu
                    </span>
                  ) : (
                    <span className="rounded-full bg-stone-100 px-2.5 py-1 text-xs font-semibold text-slate-500">
                      4 câu ngắn
                    </span>
                  )}
                </div>

                <h3 className="text-base font-extrabold text-slate-900 sm:text-lg">
                  {topic.title}
                </h3>
                <p className="text-sm leading-relaxed text-slate-600">
                  {topic.description}
                </p>
              </div>

              <div className="mt-4 flex items-center justify-between border-t border-stone-100 pt-3 text-sm font-bold text-sky-700 group-hover:text-sky-800">
                <span>
                  {cheDoChon
                    ? 'Chọn chủ đề này'
                    : isCompleted
                      ? 'Xem lại & chép vào vở'
                      : filledCount > 0
                        ? 'Làm tiếp'
                        : 'Bắt đầu ghép câu'}
                </span>
                <ChevronRight className="h-5 w-5 transition-transform group-hover:translate-x-0.5" />
              </div>
            </button>
          );
        })}
      </div>
    </section>
  );
}
