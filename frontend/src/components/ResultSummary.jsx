import React, { useMemo, useState } from 'react';
import { ChartIcon, SparkleIcon } from './Icons';

export default function ResultSummary({
  attempt,
  onOpenDashboard,
  onRetake,
  onBackToSubject,
  onAskAi,
}) {
  const [filter, setFilter] = useState('all');

  const answers = attempt?.answers || [];
  const summary = attempt?.ai_summary || {};
  const unitBreakdown = summary.unit_breakdown || [];

  const filteredAnswers = useMemo(() => {
    if (filter === 'wrong') return answers.filter((a) => !a.is_correct);
    if (filter === 'correct') return answers.filter((a) => a.is_correct);
    if (filter === 'descriptive') return answers.filter((a) => a.question_kind === 'descriptive');
    return answers;
  }, [answers, filter]);

  const pct = Number(attempt?.percentage || 0);
  const ringColor =
    pct >= 75 ? '#16a34a' : pct >= 40 ? '#b86e18' : '#dc2626';
  const radius = 52;
  const circ = 2 * Math.PI * radius;
  const dashOffset = circ - (Math.min(100, Math.max(0, pct)) / 100) * circ;

  const mins = Math.floor((attempt?.time_taken_seconds || 0) / 60);
  const secs = (attempt?.time_taken_seconds || 0) % 60;

  return (
    <div>
      {/* Score Header */}
      <div className="result-hero">
        <div className="score-ring">
          <svg width="126" height="126" viewBox="0 0 126 126">
            <circle
              cx="63"
              cy="63"
              r={radius}
              fill="none"
              stroke="#efe9dc"
              strokeWidth="11"
            />
            <circle
              cx="63"
              cy="63"
              r={radius}
              fill="none"
              stroke={ringColor}
              strokeWidth="11"
              strokeLinecap="round"
              strokeDasharray={circ}
              strokeDashoffset={dashOffset}
              transform="rotate(-90 63 63)"
            />
          </svg>
          <div className="score-ring-label">
            <span className="score-ring-pct" style={{ color: ringColor }}>
              {pct}%
            </span>
            <span className="score-ring-sub">Grade {attempt.grade}</span>
          </div>
        </div>

        <div className="result-hero-info">
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 8 }}>
            <span className={`badge ${attempt.passed ? 'badge-green' : 'badge-red'}`}>
              {attempt.passed ? '✓ Passed (JNTU R22)' : 'Needs Retake (<40%)'}
            </span>
            <span className="badge badge-amber">
              Grade {attempt.grade} · {attempt.grade_points} GP
            </span>
            <span className="badge badge-blue">
              {attempt.ai_provider === 'gemini' ? '✨ Live Gemini AI' : '🧠 Smart AI Summary'}
            </span>
          </div>
          <h1>{attempt.quiz_title}</h1>
          <div style={{ color: 'var(--text-secondary)', fontSize: 13.5 }}>
            {attempt.subject_name} ({attempt.subject_code}) · {attempt.college_code} ·{' '}
            {attempt.branch_code} Sem {attempt.semester_number}
          </div>

          <div className="result-metrics">
            <span>
              Total Score: <strong>{attempt.total_score} / {attempt.max_score}</strong>
            </span>
            {attempt.mcq_max > 0 && (
              <span>
                Part A MCQ: <strong>{attempt.mcq_score} / {attempt.mcq_max}</strong>
              </span>
            )}
            {attempt.descriptive_max > 0 && (
              <span>
                Part B Descriptive:{' '}
                <strong>{attempt.descriptive_score} / {attempt.descriptive_max}</strong>
              </span>
            )}
            <span>
              Time: <strong>{mins}m {secs}s</strong>
            </span>
          </div>

          <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
            <button type="button" className="btn btn-primary btn-sm" onClick={onOpenDashboard}>
              <ChartIcon size={14} /> View Performance Dashboard
            </button>
            <button type="button" className="btn btn-amber btn-sm" onClick={onRetake}>
              Retake Assessment
            </button>
            <button
              type="button"
              className="btn btn-outline btn-sm"
              onClick={() =>
                onAskAi(
                  `I just scored ${pct}% (${attempt.grade}) on ${attempt.quiz_title}. Help me quickly revise these weak topics: ${(summary.weak_topics || []).join('; ')}`
                )
              }
            >
              <SparkleIcon size={13} /> Coach Me on Weak Topics
            </button>
            <button type="button" className="btn btn-ghost btn-sm" onClick={onBackToSubject}>
              ‹ Back to Subject
            </button>
          </div>
        </div>
      </div>

      {/* AI Summary Panel */}
      <section className="ai-summary-panel">
        <div className="ai-summary-header">
          <h2>✨ AI-Generated Performance &amp; Answer Summary</h2>
          <span className="badge badge-amber">
            {summary.provider_label || 'Gemini AI Summarizer'}
          </span>
        </div>

        <p className="ai-exec-text">{summary.executive_summary}</p>

        <div className="ai-three-col">
          <div className="ai-subbox">
            <h4>Strengths</h4>
            <ul>
              {(summary.strengths || []).map((s, i) => (
                <li key={i}>{s}</li>
              ))}
            </ul>
          </div>
          <div className="ai-subbox">
            <h4>Weak Topics to Revise</h4>
            <ul>
              {(summary.weak_topics || []).map((w, i) => (
                <li key={i}>{w}</li>
              ))}
            </ul>
          </div>
          <div className="ai-subbox">
            <h4>Last-Minute Action Plan</h4>
            <ul>
              {(summary.study_plan || []).map((p, i) => (
                <li key={i}>{p}</li>
              ))}
            </ul>
          </div>
        </div>

        {summary.key_takeaways?.length > 0 && (
          <div style={{ marginTop: 14 }}>
            <div
              className="eyebrow"
              style={{ color: 'var(--accent-amber-dark)', marginBottom: 8 }}
            >
              High-Yield Exam Takeaways
            </div>
            <div className="chip-row">
              {summary.key_takeaways.map((kt, idx) => (
                <span key={idx} className="badge badge-neutral" style={{ whiteSpace: 'normal', padding: '6px 11px' }}>
                  {kt}
                </span>
              ))}
            </div>
          </div>
        )}
      </section>

      {/* Unit-wise Breakdown */}
      {unitBreakdown.length > 0 && (
        <section className="chart-card" style={{ marginBottom: 22 }}>
          <h3>Unit-wise Syllabus Mastery (JNTU R22)</h3>
          <p className="chart-sub">Accuracy mapped directly to Units I–V</p>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            {unitBreakdown.map((u) => (
              <div key={u.unit_number}>
                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    fontSize: 13,
                    fontWeight: 700,
                    marginBottom: 5,
                  }}
                >
                  <span>
                    Unit {u.unit_number}: {u.unit_title}
                  </span>
                  <span>
                    {u.scored}/{u.max} ({u.percentage}%) · {u.status}
                  </span>
                </div>
                <div className="progress-track">
                  <div
                    className="progress-fill"
                    style={{
                      width: `${Math.min(100, u.percentage)}%`,
                      background:
                        u.percentage >= 75
                          ? 'var(--status-green)'
                          : u.percentage >= 50
                          ? 'var(--accent-amber)'
                          : 'var(--status-red)',
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Question-by-Question AI Summarized Review */}
      <section>
        <div className="section-header-row">
          <h2 className="eyebrow">Question-by-Question AI Summarized Answers</h2>
          <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
            {[
              ['all', `All (${answers.length})`],
              ['wrong', `Needs Work (${answers.filter((a) => !a.is_correct).length})`],
              ['correct', `Correct (${answers.filter((a) => a.is_correct).length})`],
              ...(answers.some((a) => a.question_kind === 'descriptive')
                ? [
                    [
                      'descriptive',
                      `Part B (${answers.filter((a) => a.question_kind === 'descriptive').length})`,
                    ],
                  ]
                : []),
            ].map(([key, label]) => (
              <button
                key={key}
                type="button"
                className={`btn btn-sm ${filter === key ? 'btn-amber' : 'btn-outline'}`}
                onClick={() => setFilter(key)}
              >
                {label}
              </button>
            ))}
          </div>
        </div>

        {filteredAnswers.map((ans, idx) => (
          <div
            key={ans.id}
            className={`review-card ${ans.is_correct ? 'review-card--correct' : 'review-card--wrong'}`}
          >
            <div className="assessment-top">
              <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                <span className="badge badge-neutral">Q{idx + 1}</span>
                <span className="badge badge-amber">Unit {ans.unit_number}</span>
                <span className="badge badge-blue">
                  {ans.question_kind === 'mcq' ? 'MCQ' : 'Descriptive'}
                </span>
              </div>
              <span className={`badge ${ans.is_correct ? 'badge-green' : 'badge-red'}`}>
                {ans.marks_awarded} / {ans.max_marks} marks
              </span>
            </div>

            <h3 style={{ fontFamily: 'var(--font-display)', fontSize: 16, margin: '10px 0' }}>
              {ans.question_text_snapshot}
            </h3>

            {ans.question_kind === 'mcq' ? (
              <div style={{ fontSize: 13.5, color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                <div>
                  Your answer:{' '}
                  <strong>
                    {ans.selected_option
                      ? `${ans.selected_option} — ${ans.options?.[ans.selected_option] || ''}`
                      : 'Not answered'}
                  </strong>
                </div>
                <div>
                  Correct answer:{' '}
                  <strong style={{ color: '#166534' }}>
                    {ans.correct_option_snapshot} — {ans.correct_text}
                  </strong>
                </div>
              </div>
            ) : (
              <div style={{ fontSize: 13.5, color: 'var(--text-secondary)' }}>
                <strong>Your submitted answer:</strong>
                <div
                  style={{
                    background: 'var(--bg-surface-soft)',
                    border: '1px solid var(--border-subtle)',
                    borderRadius: 10,
                    padding: '10px 12px',
                    marginTop: 6,
                    whiteSpace: 'pre-wrap',
                  }}
                >
                  {ans.written_answer || '(No answer submitted)'}
                </div>
              </div>
            )}

            <div className="review-ai-box">
              <strong style={{ color: 'var(--accent-amber-dark)' }}>
                ✨ AI Summarized Answer:{' '}
              </strong>
              {ans.ai_feedback}
            </div>
          </div>
        ))}
      </section>
    </div>
  );
}
