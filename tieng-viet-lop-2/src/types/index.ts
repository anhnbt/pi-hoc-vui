export type WordCategory = 'noun' | 'verb' | 'adjective'; // Sự vật | Hoạt động | Đặc điểm

export interface VocabularyChip {
  id: string;
  word: string;
  category: WordCategory;
}

export interface ParentScenario {
  id: 'avoidance' | 'perfectionism' | 'overwhelmed' | 'distracted';
  label: string;
  icon: string;
  validationScript: string;
  externalizationScript: string;
  diagnosticOptions: {
    question: string;
    choices: { key: 'A' | 'B' | 'C'; text: string; microAction: string }[];
  };
  dontSay: string[];
}

export interface SentenceStep {
  stepNumber: number;
  promptQuestion: string;
  sentencePattern: 'ai-la-gi' | 'ai-lam-gi' | 'ai-the-nao';
  starterTemplate: string;
  suggestedWords: VocabularyChip[];
}

export interface WritingTopic {
  id: string;
  title: string;
  description: string;
  steps: SentenceStep[];
}

export type AppTab = 'parent' | 'student';

export interface TopicProgress {
  sentences: string[];
  completed: boolean;
  completedAt?: string;
}

export type ProgressMap = Record<string, TopicProgress>;

export interface WordCategoryMeta {
  label: string;
  questionHint: string;
  dotClass: string;
  chipClass: string;
  badgeClass: string;
  highlightClass: string;
}

export const WORD_CATEGORY_META: Record<WordCategory, WordCategoryMeta> = {
  noun: {
    label: 'Sự vật',
    questionHint: 'Cái gì? Con gì? Ai?',
    dotClass: 'bg-blue-500',
    chipClass:
      'bg-blue-50 text-blue-800 border-blue-200 hover:bg-blue-100 hover:border-blue-300 active:bg-blue-200',
    badgeClass: 'bg-blue-100 text-blue-800 border-blue-200',
    highlightClass: 'bg-blue-100 text-blue-900 border-b-2 border-blue-400 rounded px-1',
  },
  verb: {
    label: 'Hoạt động',
    questionHint: 'Làm gì?',
    dotClass: 'bg-emerald-500',
    chipClass:
      'bg-emerald-50 text-emerald-800 border-emerald-200 hover:bg-emerald-100 hover:border-emerald-300 active:bg-emerald-200',
    badgeClass: 'bg-emerald-100 text-emerald-800 border-emerald-200',
    highlightClass: 'bg-emerald-100 text-emerald-900 border-b-2 border-emerald-400 rounded px-1',
  },
  adjective: {
    label: 'Đặc điểm',
    questionHint: 'Thế nào?',
    dotClass: 'bg-orange-500',
    chipClass:
      'bg-orange-50 text-orange-800 border-orange-200 hover:bg-orange-100 hover:border-orange-300 active:bg-orange-200',
    badgeClass: 'bg-orange-100 text-orange-800 border-orange-200',
    highlightClass: 'bg-orange-100 text-orange-900 border-b-2 border-orange-400 rounded px-1',
  },
};

export const SENTENCE_PATTERN_LABELS: Record<SentenceStep['sentencePattern'], string> = {
  'ai-la-gi': 'Mẫu câu: Ai (Cái gì) là gì?',
  'ai-lam-gi': 'Mẫu câu: Ai (Con gì) làm gì?',
  'ai-the-nao': 'Mẫu câu: Ai (Cái gì) thế nào?',
};
