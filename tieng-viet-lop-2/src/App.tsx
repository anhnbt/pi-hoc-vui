import { useState } from 'react';
import { PARENT_SCENARIOS } from './data/parentPlaybook';
import { WRITING_TOPICS } from './data/writingTopics';
import type { AppTab, ParentScenario, ProgressMap } from './types';
import { loadProgressMap, updateTopicProgress } from './utils/storage';
import { HeaderTabs } from './components/layout/HeaderTabs';
import { SituationSelector } from './components/parent/SituationSelector';
import { ActionScriptCard } from './components/parent/ActionScriptCard';
import { LegendBar } from './components/student/LegendBar';
import { TopicGrid } from './components/student/TopicGrid';
import { SentenceBuilder } from './components/student/SentenceBuilder';
import { FinalParagraphView } from './components/student/FinalParagraphView';
import { HandHeart } from 'lucide-react';

type StudentViewMode = 'grid' | 'builder' | 'final';

export function App() {
  const [activeTab, setActiveTab] = useState<AppTab>('parent');
  const [selectedScenarioId, setSelectedScenarioId] =
    useState<ParentScenario['id'] | null>(null);

  const [progressMap, setProgressMap] = useState<ProgressMap>(() =>
    loadProgressMap()
  );
  const [selectedTopicId, setSelectedTopicId] = useState<string | null>(null);
  const [studentViewMode, setStudentViewMode] =
    useState<StudentViewMode>('grid');

  const selectedScenario =
    PARENT_SCENARIOS.find((s) => s.id === selectedScenarioId) ?? null;

  const selectedTopic =
    WRITING_TOPICS.find((t) => t.id === selectedTopicId) ?? null;

  const completedCount = WRITING_TOPICS.filter(
    (t) => progressMap[t.id]?.completed
  ).length;

  const handleSelectTopic = (topicId: string, openFinalIfDone: boolean) => {
    setSelectedTopicId(topicId);
    setStudentViewMode(openFinalIfDone ? 'final' : 'builder');
  };

  const handleSaveDraft = (topicId: string, sentences: string[]) => {
    const existing = progressMap[topicId];
    setProgressMap((prev) =>
      updateTopicProgress(prev, topicId, {
        sentences,
        completed: existing?.completed ?? false,
        completedAt: existing?.completedAt,
      })
    );
  };

  const handleCompleteTopic = (topicId: string, sentences: string[]) => {
    setProgressMap((prev) =>
      updateTopicProgress(prev, topicId, {
        sentences,
        completed: true,
        completedAt: new Date().toISOString(),
      })
    );
    setStudentViewMode('final');
  };

  const handleBackToTopics = () => {
    setStudentViewMode('grid');
    setSelectedTopicId(null);
  };

  return (
    <div className="min-h-screen bg-[#FAF8F4] text-slate-800">
      <HeaderTabs
        activeTab={activeTab}
        onTabChange={setActiveTab}
        completedCount={completedCount}
        totalTopics={WRITING_TOPICS.length}
      />

      <main className="mx-auto max-w-4xl px-4 py-5 sm:py-7">
        {activeTab === 'parent' ? (
          <div className="space-y-6">
            <SituationSelector
              scenarios={PARENT_SCENARIOS}
              selectedId={selectedScenarioId}
              onSelect={setSelectedScenarioId}
            />

            {selectedScenario ? (
              <ActionScriptCard
                scenario={selectedScenario}
                onGoToWorkshop={() => {
                  setActiveTab('student');
                  setStudentViewMode('grid');
                }}
              />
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
        ) : (
          <div className="space-y-4">
            <LegendBar />

            {studentViewMode === 'grid' || !selectedTopic ? (
              <TopicGrid
                topics={WRITING_TOPICS}
                progressMap={progressMap}
                onSelectTopic={handleSelectTopic}
              />
            ) : studentViewMode === 'builder' ? (
              <SentenceBuilder
                key={selectedTopic.id}
                topic={selectedTopic}
                initialSentences={progressMap[selectedTopic.id]?.sentences ?? []}
                onSaveDraft={(sentences) =>
                  handleSaveDraft(selectedTopic.id, sentences)
                }
                onComplete={(sentences) =>
                  handleCompleteTopic(selectedTopic.id, sentences)
                }
                onBackToTopics={handleBackToTopics}
              />
            ) : (
              <FinalParagraphView
                topic={selectedTopic}
                sentences={progressMap[selectedTopic.id]?.sentences ?? []}
                onEditSentences={() => setStudentViewMode('builder')}
                onBackToTopics={handleBackToTopics}
              />
            )}
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
