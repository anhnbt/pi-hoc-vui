import { useEffect, useMemo, useState } from 'react';
import {
  Award,
  Volume2,
  Square,
  Palette,
  Pencil,
  BookOpen,
  Check,
} from 'lucide-react';
import { WORD_CATEGORY_META, type WritingTopic } from '../../types';
import {
  joinParagraph,
  segmentParagraphByWords,
} from '../../utils/paragraph';

interface FinalParagraphViewProps {
  topic: WritingTopic;
  sentences: string[];
  onEditSentences: () => void;
  onBackToTopics: () => void;
}

export function FinalParagraphView({
  topic,
  sentences,
  onEditSentences,
  onBackToTopics,
}: FinalParagraphViewProps) {
  const [highlightEnabled, setHighlightEnabled] = useState(true);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [speechNotice, setSpeechNotice] = useState<string | null>(null);

  const paragraph = useMemo(() => joinParagraph(sentences), [sentences]);

  const topicVocab = useMemo(
    () => topic.steps.flatMap((step) => step.suggestedWords),
    [topic]
  );

  const segments = useMemo(
    () => segmentParagraphByWords(paragraph, topicVocab),
    [paragraph, topicVocab]
  );

  const speechSupported =
    typeof window !== 'undefined' && 'speechSynthesis' in window;

  useEffect(() => {
    return () => {
      if (speechSupported) {
        window.speechSynthesis.cancel();
      }
    };
  }, [speechSupported]);

  const handleToggleSpeech = () => {
    if (!speechSupported) {
      setSpeechNotice(
        'Trình duyệt hiện tại chưa hỗ trợ đọc giọng nói. Bố có thể đọc mẫu cùng con nhé!'
      );
      return;
    }

    if (isSpeaking) {
      window.speechSynthesis.cancel();
      setIsSpeaking(false);
      return;
    }

    setSpeechNotice(null);
    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(paragraph);
    utterance.lang = 'vi-VN';
    utterance.rate = 0.9;

    const voices = window.speechSynthesis.getVoices();
    const viVoice = voices.find((v) =>
      v.lang.toLowerCase().startsWith('vi')
    );
    if (viVoice) {
      utterance.voice = viVoice;
    } else if (voices.length > 0) {
      setSpeechNotice(
        'Thiết bị chưa cài giọng đọc tiếng Việt chuẩn, âm thanh có thể đọc hơi lạ. Bé bật "Tô màu từ loại" để dễ dò chữ chép vào vở nhé!'
      );
    }

    utterance.onend = () => setIsSpeaking(false);
    utterance.onerror = () => setIsSpeaking(false);

    setIsSpeaking(true);
    window.speechSynthesis.speak(utterance);
  };

  return (
    <section className="space-y-4">
      {/* Banner chúc mừng & Huy hiệu */}
      <div className="flex flex-col gap-3 rounded-2xl border-2 border-amber-300 bg-gradient-to-r from-amber-50 to-emerald-50 p-5 shadow-sm sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-start gap-3">
          <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-amber-400 text-white shadow-sm">
            <Award className="h-7 w-7" />
          </span>
          <div>
            <div className="inline-flex items-center gap-1 rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-extrabold text-emerald-800">
              <Check className="h-3.5 w-3.5" />
              Hoàn thành nhiệm vụ!
            </div>
            <h2 className="mt-1 text-lg font-extrabold text-slate-900 sm:text-xl">
              Tuyệt vời! Con đã ghép xong đoạn văn “{topic.title}”
            </h2>
            <p className="text-sm font-medium text-slate-600">
              Bây giờ con mở vở ô li, lùi đầu dòng 1 ô và chép lại thật nắn nót nhé!
            </p>
          </div>
        </div>
      </div>

      {/* Thanh công cụ đọc to & tô màu từ loại */}
      <div className="flex flex-wrap items-center gap-2.5">
        <button
          type="button"
          onClick={handleToggleSpeech}
          className={`inline-flex min-h-[48px] items-center gap-2 rounded-xl px-4 py-2.5 text-sm font-extrabold shadow-xs transition sm:text-base ${
            isSpeaking
              ? 'bg-rose-600 text-white hover:bg-rose-700'
              : 'bg-sky-600 text-white hover:bg-sky-700'
          }`}
        >
          {isSpeaking ? (
            <>
              <Square className="h-4 w-4 fill-current" />
              <span>Dừng đọc</span>
            </>
          ) : (
            <>
              <Volume2 className="h-5 w-5" />
              <span>Đọc to đoạn văn</span>
            </>
          )}
        </button>

        <button
          type="button"
          onClick={() => setHighlightEnabled((prev) => !prev)}
          aria-pressed={highlightEnabled}
          className={`inline-flex min-h-[48px] items-center gap-2 rounded-xl border-2 px-4 py-2.5 text-sm font-extrabold transition sm:text-base ${
            highlightEnabled
              ? 'border-emerald-600 bg-emerald-50 text-emerald-900'
              : 'border-stone-200 bg-white text-slate-700 hover:bg-stone-50'
          }`}
        >
          <Palette className="h-5 w-5" />
          <span>
            {highlightEnabled ? 'Đang tô màu từ loại' : 'Tô màu từ loại'}
          </span>
        </button>
      </div>

      {speechNotice && (
        <p className="rounded-xl border border-amber-200 bg-amber-50 px-3.5 py-2.5 text-xs font-semibold text-amber-900 sm:text-sm">
          {speechNotice}
        </p>
      )}

      {/* Khung đoạn văn hoàn chỉnh mô phỏng giấy vở */}
      <div className="notebook-paper rounded-2xl border-2 border-sky-200 p-6 shadow-sm sm:p-8">
        <p className="mb-2 text-xs font-bold uppercase tracking-wider text-sky-700">
          Bài viết của con (thụt đầu dòng khi chép vào vở):
        </p>
        <p className="indent-8 text-xl font-semibold text-slate-900 sm:text-2xl sm:leading-[44px]">
          {highlightEnabled
            ? segments.map((seg, idx) =>
                seg.category ? (
                  <span
                    key={idx}
                    className={WORD_CATEGORY_META[seg.category].highlightClass}
                  >
                    {seg.text}
                  </span>
                ) : (
                  <span key={idx}>{seg.text}</span>
                )
              )
            : paragraph}
        </p>
      </div>

      {/* Điều hướng dưới cùng */}
      <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
        <button
          type="button"
          onClick={onEditSentences}
          className="inline-flex min-h-[48px] items-center gap-2 rounded-xl border-2 border-stone-200 bg-white px-4 py-2.5 text-sm font-bold text-slate-700 transition hover:bg-stone-50 sm:text-base"
        >
          <Pencil className="h-4 w-4" />
          <span>Sửa lại câu</span>
        </button>

        <button
          type="button"
          onClick={onBackToTopics}
          className="inline-flex min-h-[48px] items-center gap-2 rounded-xl bg-emerald-600 px-5 py-2.5 text-sm font-extrabold text-white shadow-sm transition hover:bg-emerald-700 sm:text-base"
        >
          <BookOpen className="h-4 w-4" />
          <span>Chọn chủ đề khác</span>
        </button>
      </div>
    </section>
  );
}
