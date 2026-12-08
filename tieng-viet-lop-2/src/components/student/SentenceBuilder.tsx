import { useState } from 'react';
import {
  ArrowLeft,
  ArrowRight,
  RotateCcw,
  Sparkles,
  Wand2,
  CheckCircle2,
} from 'lucide-react';
import {
  SENTENCE_PATTERN_LABELS,
  type WritingTopic,
} from '../../types';
import { insertWordIntoDraft } from '../../utils/paragraph';
import { WordBankChips } from './WordBankChips';

interface SentenceBuilderProps {
  topic: WritingTopic;
  initialSentences: string[];
  onSaveDraft: (sentences: string[]) => void;
  onComplete: (sentences: string[]) => void;
  onBackToTopics?: () => void;
  /** Màn hình con ở bàn học: ẩn nút quay về danh sách chủ đề và thanh tên chủ đề (đã có tên bài ở trên). */
  hideBackToTopics?: boolean;
  /** Đang gửi đoạn văn: khoá nút hoàn thành để không bấm hai lần. */
  completing?: boolean;
}

export function SentenceBuilder({
  topic,
  initialSentences,
  onSaveDraft,
  onComplete,
  onBackToTopics,
  hideBackToTopics = false,
  completing = false,
}: SentenceBuilderProps) {
  const [sentences, setSentences] = useState<string[]>(() =>
    topic.steps.map((_, idx) => initialSentences[idx] ?? '')
  );
  const [currentIndex, setCurrentIndex] = useState<number>(() => {
    const firstEmpty = topic.steps.findIndex(
      (_, idx) => !(initialSentences[idx] ?? '').trim()
    );
    return firstEmpty === -1 ? 0 : firstEmpty;
  });
  const [validationError, setValidationError] = useState<string | null>(null);

  const step = topic.steps[currentIndex];
  const currentDraft = sentences[currentIndex] ?? '';
  const isLastStep = currentIndex === topic.steps.length - 1;

  const updateCurrentSentence = (nextValue: string) => {
    setValidationError(null);
    const updated = sentences.map((s, idx) =>
      idx === currentIndex ? nextValue : s
    );
    setSentences(updated);
    onSaveDraft(updated);
  };

  const handleUseTemplate = () => {
    updateCurrentSentence(step.starterTemplate);
  };

  const handlePickWord = (word: string) => {
    const base =
      currentDraft.trim().length === 0 ? step.starterTemplate : currentDraft;
    const updatedText = insertWordIntoDraft(base, word);
    updateCurrentSentence(updatedText);
  };

  const handleClearCurrent = () => {
    updateCurrentSentence('');
  };

  const handleNext = () => {
    const cleaned = currentDraft.trim();
    if (!cleaned) {
      setValidationError(
        'Bé hãy bấm "Dùng khung câu mẫu" hoặc chọn ít nhất 1 thẻ từ bên dưới trước nhé!'
      );
      return;
    }
    if (cleaned.includes('...')) {
      setValidationError(
        'Còn chỗ trống "..." trong câu kìa, bé chọn thêm thẻ từ hoặc gõ thay vào chỗ "..." nhé!'
      );
      return;
    }

    if (isLastStep) {
      onComplete(sentences);
    } else {
      setCurrentIndex((prev) => prev + 1);
      setValidationError(null);
    }
  };

  const handlePrev = () => {
    setValidationError(null);
    if (currentIndex > 0) {
      setCurrentIndex((prev) => prev - 1);
    }
  };

  return (
    <section className="space-y-4">
      {/* Thanh đầu: Quay lại + Tên chủ đề (ở bàn học thì tên bài đã hiện phía trên) */}
      {!hideBackToTopics && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-stone-200 bg-white p-4 shadow-2xs">
          <button
            type="button"
            onClick={onBackToTopics}
            className="inline-flex min-h-[44px] items-center gap-2 rounded-xl border border-stone-200 bg-stone-50 px-3.5 py-2 text-sm font-bold text-slate-700 transition hover:bg-stone-100"
          >
            <ArrowLeft className="h-4 w-4" />
            <span>Danh sách chủ đề</span>
          </button>

          <div className="text-right">
            <p className="text-xs font-bold uppercase tracking-wide text-slate-400">
              Chủ đề đang viết
            </p>
            <h2 className="text-sm font-extrabold text-slate-900 sm:text-base">
              {topic.title}
            </h2>
          </div>
        </div>
      )}

      {/* Thanh tiến độ từng câu */}
      <div
        aria-label="Tiến độ các câu văn"
        className="grid grid-cols-4 gap-2"
      >
        {topic.steps.map((s, idx) => {
          const isCurrent = idx === currentIndex;
          const hasText = (sentences[idx] ?? '').trim().length > 0 && !sentences[idx].includes('...');

          return (
            <button
              key={s.stepNumber}
              type="button"
              onClick={() => {
                setValidationError(null);
                setCurrentIndex(idx);
              }}
              className={`flex min-h-[44px] items-center justify-center gap-1.5 rounded-xl border-2 px-2 py-2 text-xs font-extrabold transition sm:text-sm ${
                isCurrent
                  ? 'border-emerald-600 bg-emerald-600 text-white shadow-sm'
                  : hasText
                    ? 'border-emerald-300 bg-emerald-50 text-emerald-800 hover:bg-emerald-100'
                    : 'border-stone-200 bg-white text-slate-500 hover:border-stone-300'
              }`}
            >
              {hasText && !isCurrent && (
                <CheckCircle2 className="h-3.5 w-3.5 shrink-0 text-emerald-600" />
              )}
              <span>Câu {s.stepNumber}</span>
            </button>
          );
        })}
      </div>

      {/* Thẻ câu hỏi hiện tại (chỉ 1 câu tại một thời điểm) */}
      <div className="space-y-4 rounded-2xl border-2 border-stone-200 bg-white p-5 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-sky-100 px-3 py-1 text-xs font-extrabold text-sky-800 sm:text-sm">
            <Sparkles className="h-4 w-4" />
            {SENTENCE_PATTERN_LABELS[step.sentencePattern]}
          </span>
          <span className="text-xs font-bold text-slate-400">
            Bước {step.stepNumber} / {topic.steps.length}
          </span>
        </div>

        <h3 className="text-lg font-extrabold leading-snug text-slate-900 sm:text-xl">
          {step.promptQuestion}
        </h3>

        {/* Khung câu mẫu */}
        <div className="flex flex-col gap-2.5 rounded-xl border border-dashed border-sky-300 bg-sky-50/70 p-3.5 sm:flex-row sm:items-center sm:justify-between">
          <div className="space-y-0.5">
            <span className="text-xs font-extrabold uppercase tracking-wide text-sky-700">
              Khung câu gợi ý:
            </span>
            <p className="text-sm font-semibold text-slate-800 sm:text-base">
              “{step.starterTemplate}”
            </p>
          </div>
          <button
            type="button"
            onClick={handleUseTemplate}
            className="inline-flex min-h-[44px] shrink-0 items-center justify-center gap-2 rounded-xl bg-sky-600 px-3.5 py-2 text-xs font-bold text-white shadow-2xs transition hover:bg-sky-700 sm:text-sm"
          >
            <Wand2 className="h-4 w-4" />
            <span>Dùng khung câu mẫu</span>
          </button>
        </div>

        {/* Ô lắp ghép câu */}
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <label
              htmlFor="sentence-input"
              className="text-sm font-bold text-slate-700"
            >
              Câu văn của con (bấm thẻ từ màu bên dưới hoặc gõ thêm):
            </label>
            {currentDraft && (
              <button
                type="button"
                onClick={handleClearCurrent}
                className="inline-flex items-center gap-1 rounded-lg px-2 py-1 text-xs font-bold text-slate-500 hover:bg-stone-100 hover:text-slate-800"
              >
                <RotateCcw className="h-3.5 w-3.5" />
                <span>Làm lại câu này</span>
              </button>
            )}
          </div>

          <textarea
            id="sentence-input"
            rows={3}
            value={currentDraft}
            onChange={(e) => updateCurrentSentence(e.target.value)}
            placeholder="Bấm 'Dùng khung câu mẫu' hoặc chạm vào các thẻ từ màu bên dưới để ghép câu..."
            className="w-full rounded-2xl border-2 border-stone-300 bg-[#FFFEF9] p-4 text-lg font-semibold leading-relaxed text-slate-900 placeholder:text-base placeholder:font-normal placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-200"
          />

          {validationError && (
            <p
              role="alert"
              className="rounded-xl border border-amber-300 bg-amber-50 px-3.5 py-2.5 text-sm font-bold text-amber-900"
            >
              {validationError}
            </p>
          )}
        </div>

        {/* Ngân hàng thẻ từ phân màu */}
        <WordBankChips words={step.suggestedWords} onPickWord={handlePickWord} />

        {/* Điều hướng bước */}
        <div className="flex flex-col-reverse gap-3 border-t border-stone-100 pt-4 sm:flex-row sm:items-center sm:justify-between">
          <button
            type="button"
            onClick={handlePrev}
            disabled={currentIndex === 0}
            className="inline-flex min-h-[48px] items-center justify-center gap-2 rounded-xl border-2 border-stone-200 bg-white px-4 py-2.5 text-sm font-bold text-slate-700 transition hover:bg-stone-50 disabled:cursor-not-allowed disabled:opacity-40 sm:text-base"
          >
            <ArrowLeft className="h-4 w-4" />
            <span>Câu trước</span>
          </button>

          <button
            type="button"
            onClick={handleNext}
            disabled={isLastStep && completing}
            className="inline-flex min-h-[52px] items-center justify-center gap-2 rounded-xl bg-emerald-600 px-6 py-3 text-base font-extrabold text-white shadow-sm transition hover:bg-emerald-700 active:scale-[0.99] disabled:cursor-not-allowed disabled:opacity-60"
          >
            <span>
              {isLastStep
                ? 'Hoàn thành đoạn văn 🎉'
                : 'Xong câu này → Tiếp tục'}
            </span>
            {!isLastStep && <ArrowRight className="h-5 w-5" />}
          </button>
        </div>
      </div>
    </section>
  );
}
