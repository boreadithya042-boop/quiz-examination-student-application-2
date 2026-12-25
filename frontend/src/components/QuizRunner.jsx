import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';

function formatTimer(seconds) {
  const s = Math.max(0, seconds);
  const mins = Math.floor(s / 60);
  const rem = s % 60;
  return `${String(mins).padStart(2, '0')}:${String(rem).padStart(2, '0')}`;
}

export default function QuizRunner({
  quizPayload,
  submitting,
  onSubmit,
  onCancel,
}) {
  const { quiz, subject, questions = [], descriptive_questions = [] } = quizPayload;

  // Build unified items array (Part A MCQs first, then Part B Descriptive)
  const items = useMemo(() => {
    const mcqs = questions.map((q, i) => ({
      key: `mcq-${q.id}`,
      kind: 'mcq',
      indexLabel: `${i + 1}`,
      data: q,
    }));
    const descs = descriptive_questions.map((d, i) => ({
      key: `desc-${d.id}`,
      kind: 'descriptive',
      indexLabel: `B${i + 1}`,
      data: d,
    }));
    return [...mcqs, ...descs];
  }, [questions, descriptive_questions]);

  const [currentIdx, setCurrentIdx] = useState(0);
  const [mcqAnswers, setMcqAnswers] = useState({});
  const [descAnswers, setDescAnswers] = useState({});
  const [flagged, setFlagged] = useState({});
  const initialSeconds = (quiz?.duration_minutes || 15) * 60;
  const [secondsLeft, setSecondsLeft] = useState(initialSeconds);
  const submittedRef = useRef(false);

  const handleDoSubmit = useCallback(() => {
    if (submittedRef.current) return;
    submittedRef.current = true;
    const elapsed = Math.max(1, initialSeconds - secondsLeft);
    onSubmit({
      mcq_answers: mcqAnswers,
      descriptive_answers: descAnswers,
      time_taken_seconds: elapsed,
    });
  }, [descAnswers, initialSeconds, mcqAnswers, onSubmit, secondsLeft]);

  // Countdown timer
  useEffect(() => {
    const id = setInterval(() => {
      setSecondsLeft((prev) => {
        if (prev <= 1) {
          clearInterval(id);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => clearInterval(id);
  }, []);

  // Auto-submit when timer hits 0
  useEffect(() => {
    if (secondsLeft === 0 && !submittedRef.current) {
      handleDoSubmit();
    }
  }, [secondsLeft, handleDoSubmit]);

  const currentItem = items[currentIdx];

  const answeredCount =
    Object.values(mcqAnswers).filter(Boolean).length +
    Object.values(descAnswers).filter((v) => String(v || '').trim().length > 0).length;

  const toggleFlag = () => {
    if (!currentItem) return;
    setFlagged((prev) => ({ ...prev, [currentItem.key]: !prev[currentItem.key] }));
  };

  const selectMcq = (qid, opt) => {
    setMcqAnswers((prev) => ({ ...prev, [qid]: opt }));
  };

  // Keyboard shortcuts A/B/C/D for MCQs
  useEffect(() => {
    const onKey = (e) => {
      if (!currentItem || currentItem.kind !== 'mcq') return;
      if (['INPUT', 'TEXTAREA'].includes(e.target.tagName)) return;
      const k = e.key.toUpperCase();
      if (['A', 'B', 'C', 'D'].includes(k)) {
        selectMcq(currentItem.data.id, k);
      } else if (e.key === 'ArrowRight' && currentIdx < items.length - 1) {
        setCurrentIdx((i) => i + 1);
      } else if (e.key === 'ArrowLeft' && currentIdx > 0) {
        setCurrentIdx((i) => i - 1);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [currentItem, currentIdx, items.length]);

  if (!currentItem) return null;

  return (
    <div>
      <div className="runner-topbar">
        <div className="runner-title-group">
          <h2>{quiz.title}</h2>
          <span>
            {subject.name} ({subject.code}) · {answeredCount} of {items.length} answered
          </span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
          <div className={`timer-pill ${secondsLeft <= 120 ? 'timer-pill--urgent' : ''}`}>
            ⏱ {formatTimer(secondsLeft)}
          </div>
          <button
            type="button"
            className="btn btn-outline btn-sm"
            disabled={submitting}
            onClick={onCancel}
          >
            Exit
          </button>
          <button
            type="button"
            className="btn btn-amber btn-sm"
            disabled={submitting}
            onClick={handleDoSubmit}
          >
            {submitting ? 'Generating AI Summary...' : 'Submit & Summarize'}
          </button>
        </div>
      </div>

      <div className="runner-layout">
        <div className="question-stage">
          <div className="question-meta">
            <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
              <span
                className={`badge ${
                  currentItem.kind === 'mcq' ? 'badge-blue' : 'badge-amber'
                }`}
              >
                {currentItem.kind === 'mcq' ? 'Part A · MCQ' : 'Part B · Descriptive'}
              </span>
              <span className="badge badge-neutral">
                Unit {currentItem.data.unit_number}
              </span>
              <span className="badge badge-green">
                {currentItem.data.marks} mark{currentItem.data.marks > 1 ? 's' : ''}
              </span>
            </div>
            <button
              type="button"
              className={`btn btn-sm ${flagged[currentItem.key] ? 'btn-amber' : 'btn-ghost'}`}
              onClick={toggleFlag}
            >
              {flagged[currentItem.key] ? '🚩 Flagged' : 'Flag for Review'}
            </button>
          </div>

          <h3 className="question-text">
            {currentItem.indexLabel}. {currentItem.data.question_text}
          </h3>

          {currentItem.kind === 'mcq' ? (
            <div className="options-list">
              {['A', 'B', 'C', 'D'].map((opt) => {
                const text = currentItem.data[`option_${opt.toLowerCase()}`];
                const selected = mcqAnswers[currentItem.data.id] === opt;
                return (
                  <button
                    key={opt}
                    type="button"
                    className={`option-btn ${selected ? 'option-btn--selected' : ''}`}
                    onClick={() => selectMcq(currentItem.data.id, opt)}
                  >
                    <span className="option-key">{opt}</span>
                    <span>{text}</span>
                  </button>
                );
              })}
              <p style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 6 }}>
                Tip: Press keys <strong>A–D</strong> to answer quickly and arrows to navigate.
              </p>
            </div>
          ) : (
            <div>
              <textarea
                className="desc-textarea"
                placeholder="Write your structured JNTU R22 answer here (definition, steps/diagram points, formula, and example). Gemini AI will evaluate it and summarize the ideal model answer after submission..."
                value={descAnswers[currentItem.data.id] || ''}
                onChange={(e) =>
                  setDescAnswers((prev) => ({
                    ...prev,
                    [currentItem.data.id]: e.target.value,
                  }))
                }
              />
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  fontSize: 12,
                  color: 'var(--text-muted)',
                  marginTop: 6,
                }}
              >
                <span>
                  Word count:{' '}
                  {(descAnswers[currentItem.data.id] || '')
                    .trim()
                    .split(/\s+/)
                    .filter(Boolean).length}
                </span>
                <span>Evaluated against R22 key rubric concepts by AI</span>
              </div>
            </div>
          )}

          <div className="runner-nav-row">
            <button
              type="button"
              className="btn btn-outline"
              disabled={currentIdx === 0}
              onClick={() => setCurrentIdx((i) => Math.max(0, i - 1))}
            >
              ‹ Previous
            </button>

            {currentIdx < items.length - 1 ? (
              <button
                type="button"
                className="btn btn-primary"
                onClick={() => setCurrentIdx((i) => Math.min(items.length - 1, i + 1))}
              >
                Next Question ›
              </button>
            ) : (
              <button
                type="button"
                className="btn btn-amber"
                disabled={submitting}
                onClick={handleDoSubmit}
              >
                {submitting ? 'AI Summarizing...' : 'Submit & View AI Summary ›'}
              </button>
            )}
          </div>
        </div>

        <aside className="palette-card">
          <div className="eyebrow">Question Palette</div>
          <div className="palette-grid">
            {items.map((it, idx) => {
              const isAns =
                it.kind === 'mcq'
                  ? !!mcqAnswers[it.data.id]
                  : String(descAnswers[it.data.id] || '').trim().length > 0;
              const isFlag = !!flagged[it.key];
              const isCurr = idx === currentIdx;
              const cls = [
                'palette-btn',
                isAns ? 'palette-btn--answered' : '',
                isFlag ? 'palette-btn--flagged' : '',
                isCurr ? 'palette-btn--current' : '',
              ]
                .filter(Boolean)
                .join(' ');
              return (
                <button
                  key={it.key}
                  type="button"
                  className={cls}
                  onClick={() => setCurrentIdx(idx)}
                >
                  {it.indexLabel}
                </button>
              );
            })}
          </div>

          <div
            style={{
              display: 'flex',
              flexDirection: 'column',
              gap: 6,
              fontSize: 12,
              color: 'var(--text-secondary)',
              marginBottom: 16,
            }}
          >
            <div>🟢 Answered: {answeredCount}</div>
            <div>🟠 Flagged: {Object.values(flagged).filter(Boolean).length}</div>
            <div>⚪ Remaining: {items.length - answeredCount}</div>
          </div>

          <button
            type="button"
            className="btn btn-amber"
            style={{ width: '100%' }}
            disabled={submitting}
            onClick={handleDoSubmit}
          >
            {submitting ? 'Summarizing...' : 'Submit & AI Summary'}
          </button>
        </aside>
      </div>
    </div>
  );
}
