import React, { useMemo, useState } from 'react';
import { SparkleIcon } from './Icons';

export default function SubjectWorkspace({
  data,
  onStartQuiz,
  onOpenAttempt,
  onAskAi,
}) {
  const [tab, setTab] = useState('quizzes');
  const [qbUnit, setQbUnit] = useState('ALL');
  const [qbSearch, setQbSearch] = useState('');
  const [expandedQb, setExpandedQb] = useState({});

  const { subject, units = [], active_quizzes = [], subject_exams = [], question_bank = [] } =
    data || {};

  const filteredQb = useMemo(() => {
    return question_bank.filter((item) => {
      if (qbUnit !== 'ALL' && String(item.unit_number) !== String(qbUnit)) return false;
      if (qbSearch.trim()) {
        const q = qbSearch.toLowerCase();
        return (
          item.question_text.toLowerCase().includes(q) ||
          item.short_summary_answer.toLowerCase().includes(q)
        );
      }
      return true;
    });
  }, [question_bank, qbUnit, qbSearch]);

  const toggleQb = (id) => {
    setExpandedQb((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  if (!subject) return null;

  return (
    <div>
      <div className="subject-hero-card">
        <div className="subject-hero-left">
          <div
            className="subject-hero-icon"
            style={{
              background: `${subject.accent_color || '#2563EB'}1C`,
              color: subject.accent_color || '#2563EB',
            }}
            aria-hidden="true"
          >
            {subject.icon || '📘'}
          </div>
          <div>
            <h1 className="subject-hero-title">{subject.name}</h1>
            <div className="subject-hero-badges">
              <span className="badge badge-amber">{subject.code}</span>
              {subject.r22_ref_code && subject.r22_ref_code !== subject.code && (
                <span className="badge badge-neutral">
                  JNTUH R22: {subject.r22_ref_code}
                </span>
              )}
              <span className="badge badge-blue">{subject.subject_type}</span>
              <span className="badge badge-neutral">{subject.credits} Credits</span>
              <span className="badge badge-green">
                {subject.semester_label} ({subject.r22_tag})
              </span>
            </div>
            <p className="subject-hero-desc">{subject.description}</p>
          </div>
        </div>

        <div className="subject-hero-actions">
          {subject_exams[0] && (
            <button
              type="button"
              className="btn btn-amber"
              onClick={() => onStartQuiz(subject_exams[0].id)}
            >
              Start Model Exam ›
            </button>
          )}
          <button
            type="button"
            className="btn btn-outline"
            onClick={() =>
              onAskAi(
                `Give me a concise last-minute revision summary of ${subject.name} (${subject.code}) covering all 5 JNTU R22 units.`
              )
            }
          >
            <SparkleIcon size={14} /> Ask Gemini AI
          </button>
        </div>
      </div>

      <div className="tabs-bar" role="tablist">
        <button
          type="button"
          role="tab"
          className={`tab-btn ${tab === 'quizzes' ? 'tab-btn--active' : ''}`}
          onClick={() => setTab('quizzes')}
        >
          ⚡ Active Quizzes <span className="tab-count">{active_quizzes.length}</span>
        </button>
        <button
          type="button"
          role="tab"
          className={`tab-btn ${tab === 'exams' ? 'tab-btn--active' : ''}`}
          onClick={() => setTab('exams')}
        >
          📝 Subject Examination <span className="tab-count">{subject_exams.length}</span>
        </button>
        <button
          type="button"
          role="tab"
          className={`tab-btn ${tab === 'syllabus' ? 'tab-btn--active' : ''}`}
          onClick={() => setTab('syllabus')}
        >
          📚 JNTU R22 Syllabus <span className="tab-count">{units.length}</span>
        </button>
        <button
          type="button"
          role="tab"
          className={`tab-btn ${tab === 'qb' ? 'tab-btn--active' : ''}`}
          onClick={() => setTab('qb')}
        >
          💡 Question Bank <span className="tab-count">{question_bank.length}</span>
        </button>
      </div>

      {tab === 'quizzes' && (
        <div className="assessment-grid">
          {active_quizzes.map((qz) => (
            <div key={qz.id} className="assessment-card">
              <div>
                <div className="assessment-top">
                  <span className="badge badge-green">● Active Quiz</span>
                  <span
                    className={`badge ${
                      qz.difficulty === 'Easy'
                        ? 'badge-blue'
                        : qz.difficulty === 'Hard'
                        ? 'badge-red'
                        : 'badge-amber'
                    }`}
                  >
                    {qz.difficulty}
                  </span>
                </div>
                <h3 className="assessment-title">{qz.title}</h3>
                <p className="assessment-desc">{qz.description}</p>
              </div>

              <div>
                <div className="assessment-specs" style={{ marginBottom: 14 }}>
                  <span>❓ {qz.mcq_count} MCQs</span>
                  <span>⏱ {qz.duration_minutes} mins</span>
                  <span>🎯 {qz.total_marks} marks</span>
                  <span>✨ AI Summary</span>
                </div>
                <div className="assessment-footer">
                  <div>
                    {qz.best_attempt ? (
                      <button
                        type="button"
                        className="btn btn-ghost btn-sm"
                        onClick={() => onOpenAttempt(qz.best_attempt.attempt_id)}
                      >
                        Best: {qz.best_attempt.percentage}% ({qz.best_attempt.grade}) · View
                      </button>
                    ) : (
                      <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>
                        Not attempted yet
                      </span>
                    )}
                  </div>
                  <button
                    type="button"
                    className="btn btn-primary btn-sm"
                    onClick={() => onStartQuiz(qz.id)}
                  >
                    {qz.best_attempt ? 'Retake Quiz ›' : 'Start Quiz ›'}
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {tab === 'exams' && (
        <div className="assessment-grid">
          {subject_exams.map((ex) => (
            <div key={ex.id} className="assessment-card assessment-card--exam">
              <div>
                <div className="assessment-top">
                  <span className="badge badge-amber">🎓 R22 Subject Exam</span>
                  <span className="badge badge-orange">AI Evaluated Part B</span>
                </div>
                <h3 className="assessment-title">{ex.title}</h3>
                <p className="assessment-desc">{ex.description}</p>
              </div>

              <div>
                <div className="assessment-specs" style={{ marginBottom: 14 }}>
                  <span>Part A: {ex.mcq_count} MCQs</span>
                  <span>Part B: {ex.descriptive_count} Long Qs</span>
                  <span>⏱ {ex.duration_minutes} mins</span>
                  <span>🏆 {ex.total_marks} marks</span>
                </div>
                <div className="assessment-footer">
                  <div>
                    {ex.best_attempt ? (
                      <button
                        type="button"
                        className="btn btn-ghost btn-sm"
                        onClick={() => onOpenAttempt(ex.best_attempt.attempt_id)}
                      >
                        Best: {ex.best_attempt.percentage}% ({ex.best_attempt.grade}) · Review
                      </button>
                    ) : (
                      <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>
                        Gemini AI summarizes all answers on submit
                      </span>
                    )}
                  </div>
                  <button
                    type="button"
                    className="btn btn-amber btn-sm"
                    onClick={() => onStartQuiz(ex.id)}
                  >
                    Begin Exam ›
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {tab === 'syllabus' && (
        <div>
          <div className="syllabus-list">
            {units.map((u) => (
              <div key={u.id} className="unit-card">
                <div className="unit-header">
                  <div className="unit-title-row">
                    <span className="unit-num-badge">UNIT {u.unit_number}</span>
                    <h3 className="unit-title">{u.title}</h3>
                  </div>
                  <button
                    type="button"
                    className="btn btn-outline btn-sm"
                    onClick={() =>
                      onAskAi(
                        `Summarize Unit ${u.unit_number}: ${u.title} of ${subject.name} (${subject.code}) with key exam points for 10 marks.`
                      )
                    }
                  >
                    <SparkleIcon size={13} /> Explain Unit
                  </button>
                </div>
                <p className="unit-topics">{u.topics}</p>
                {u.key_concepts?.length > 0 && (
                  <div className="chip-row">
                    {u.key_concepts.map((kc) => (
                      <span key={kc} className="concept-chip">
                        {kc}
                      </span>
                    ))}
                  </div>
                )}
                {u.mastery_percentage !== null && u.mastery_percentage !== undefined && (
                  <div className="mastery-bar-wrap">
                    <span>Your mastery</span>
                    <div className="progress-track">
                      <div
                        className="progress-fill"
                        style={{
                          width: `${Math.min(100, u.mastery_percentage)}%`,
                          background:
                            u.mastery_percentage >= 75
                              ? 'var(--status-green)'
                              : u.mastery_percentage >= 50
                              ? 'var(--accent-amber)'
                              : 'var(--status-red)',
                        }}
                      />
                    </div>
                    <span>{u.mastery_percentage}%</span>
                  </div>
                )}
              </div>
            ))}
          </div>

          {subject.textbooks?.length > 0 && (
            <div className="textbooks-card">
              <h4>Prescribed JNTU R22 Textbooks &amp; References</h4>
              <ul>
                {subject.textbooks.map((tb) => (
                  <li key={tb}>{tb}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {tab === 'qb' && (
        <div>
          <div className="filter-bar">
            <input
              type="text"
              className="search-input"
              placeholder="Search important questions or concepts..."
              value={qbSearch}
              onChange={(e) => setQbSearch(e.target.value)}
            />
            <button
              type="button"
              className={`btn btn-sm ${qbUnit === 'ALL' ? 'btn-amber' : 'btn-outline'}`}
              onClick={() => setQbUnit('ALL')}
            >
              All Units
            </button>
            {[1, 2, 3, 4, 5].map((num) => (
              <button
                key={num}
                type="button"
                className={`btn btn-sm ${String(qbUnit) === String(num) ? 'btn-amber' : 'btn-outline'}`}
                onClick={() => setQbUnit(String(num))}
              >
                U{num}
              </button>
            ))}
          </div>

          {filteredQb.length === 0 ? (
            <div className="empty-card">
              <h3>No matching questions found</h3>
              <p>Try clearing your search or selecting another unit.</p>
            </div>
          ) : (
            filteredQb.map((item) => {
              const isOpen = !!expandedQb[item.id];
              return (
                <div key={item.id} className="qb-card">
                  <div className="assessment-top">
                    <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                      <span className="badge badge-amber">Unit {item.unit_number}</span>
                      <span className="badge badge-neutral">{item.marks_weight}</span>
                      <span className="badge badge-blue">{item.frequency_tag}</span>
                    </div>
                    <div style={{ display: 'flex', gap: 6 }}>
                      <button
                        type="button"
                        className="btn btn-outline btn-sm"
                        onClick={() =>
                          onAskAi(
                            `Write a complete ${item.marks_weight} JNTU R22 answer with headings and example for: ${item.question_text}`
                          )
                        }
                      >
                        ✨ Ask AI
                      </button>
                      <button
                        type="button"
                        className="btn btn-primary btn-sm"
                        onClick={() => toggleQb(item.id)}
                      >
                        {isOpen ? 'Hide Answer' : 'Smart Answer'}
                      </button>
                    </div>
                  </div>
                  <p className="qb-question">{item.question_text}</p>
                  {isOpen && (
                    <div className="qb-answer">
                      <strong style={{ color: 'var(--accent-amber-dark)' }}>
                        Quick Exam Summary:
                      </strong>{' '}
                      {item.short_summary_answer}
                    </div>
                  )}
                </div>
              );
            })
          )}
        </div>
      )}
    </div>
  );
}
