import React, { useEffect, useState } from 'react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api } from '../api';
import { SparkleIcon } from './Icons';
import SafeMarkdown from './SafeMarkdown';

export default function Dashboard({
  studentKey,
  studentProfile,
  onOpenAttempt,
  onExploreSubjects,
}) {
  const [scope, setScope] = useState('ALL'); // 'ME' or 'ALL' (includes seeded GNITC sample benchmark)
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [advice, setAdvice] = useState(null);
  const [adviceLoading, setAdviceLoading] = useState(false);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError('');
    const params = scope === 'ME' ? { student_key: studentKey } : { student_key: 'ALL' };
    api
      .getDashboard(params)
      .then((res) => {
        if (!active) return;
        setData(res);
      })
      .catch((err) => active && setError(err.message))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [scope, studentKey]);

  const handleGenerateAdvice = async () => {
    if (!data?.kpis) return;
    setAdviceLoading(true);
    try {
      const weakestUnit = [...(data.unit_performance || [])].sort(
        (a, b) => a.accuracy - b.accuracy
      )[0];
      const res = await api.getDashboardAdvice({
        total_attempts: data.kpis.total_attempts,
        average_percentage: data.kpis.average_percentage,
        estimated_sgpa: data.kpis.estimated_sgpa,
        best_subject_name: data.kpis.best_subject?.subject_name,
        weakest_subject_name: data.kpis.weakest_subject?.subject_name,
        weakest_unit_label: weakestUnit
          ? `${weakestUnit.unit} (${weakestUnit.accuracy}%)`
          : null,
        subjects: data.subject_performance,
      });
      setAdvice(res);
    } catch {
      setAdvice({
        advice: 'Could not generate AI study advice right now. Please try again.',
        provider_label: 'Offline',
      });
    } finally {
      setAdviceLoading(false);
    }
  };

  const kpis = data?.kpis || {};
  const trend = data?.trend || [];
  const subjPerf = data?.subject_performance || [];
  const unitPerf = data?.unit_performance || [];
  const typeBreakdown = data?.type_breakdown || [];
  const recent = data?.recent_attempts || [];

  return (
    <div>
      <div className="dash-header">
        <div>
          <h1>Performance Analytics Dashboard</h1>
          <p>
            JNTU R22 grading, subject mastery, weak-unit detection &amp; AI-summarized history for{' '}
            <strong>
              {scope === 'ME'
                ? studentProfile?.name || 'My Profile'
                : 'All Students & GNITC Sample'}
            </strong>
          </p>
        </div>

        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          <button
            type="button"
            className={`btn btn-sm ${scope === 'ME' ? 'btn-amber' : 'btn-outline'}`}
            onClick={() => setScope('ME')}
          >
            My Attempts
          </button>
          <button
            type="button"
            className={`btn btn-sm ${scope === 'ALL' ? 'btn-amber' : 'btn-outline'}`}
            onClick={() => setScope('ALL')}
          >
            All / Demo Analytics
          </button>
          <button
            type="button"
            className="btn btn-primary btn-sm"
            onClick={onExploreSubjects}
          >
            Take a Quiz ›
          </button>
        </div>
      </div>

      {error && <div className="error-banner">{error}</div>}

      {loading ? (
        <div className="loader-wrap">
          <div className="spinner" />
          Loading analytics...
        </div>
      ) : kpis.total_attempts === 0 ? (
        <div className="empty-card">
          <div style={{ fontSize: 38 }}>📊</div>
          <h3>No attempts recorded yet under your profile</h3>
          <p>
            Take an active quiz or subject-wise exam to unlock personalized AI summaries, R22
            SGPA projections, and weak-unit charts — or view the sample GNITC analytics!
          </p>
          <div style={{ display: 'flex', justifyContent: 'center', gap: 10, flexWrap: 'wrap' }}>
            <button type="button" className="btn btn-amber" onClick={onExploreSubjects}>
              Browse Subjects &amp; Quizzes
            </button>
            <button
              type="button"
              className="btn btn-outline"
              onClick={() => setScope('ALL')}
            >
              View Demo Analytics
            </button>
          </div>
        </div>
      ) : (
        <>
          {/* KPI Strip */}
          <div className="kpi-grid">
            <div className="kpi-card">
              <div className="kpi-label">Attempts</div>
              <div className="kpi-value">{kpis.total_attempts}</div>
              <div className="kpi-sub">{kpis.total_time_minutes} min total</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Average Score</div>
              <div className="kpi-value">{kpis.average_percentage}%</div>
              <div className="kpi-sub">Overall Grade: {kpis.estimated_grade}</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Est. R22 SGPA</div>
              <div className="kpi-value" style={{ color: 'var(--accent-amber)' }}>
                {kpis.estimated_sgpa}
              </div>
              <div className="kpi-sub">Out of 10.0 scale</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Pass Rate</div>
              <div className="kpi-value" style={{ color: '#16a34a' }}>
                {kpis.pass_rate}%
              </div>
              <div className="kpi-sub">Min 40% (Grade C)</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Best Subject</div>
              <div className="kpi-value" style={{ fontSize: 18 }}>
                {kpis.best_subject?.best_score ?? 0}%
              </div>
              <div className="kpi-sub" title={kpis.best_subject?.subject_name}>
                {kpis.best_subject?.subject_name || '—'}
              </div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Questions</div>
              <div className="kpi-value">{kpis.total_questions_practiced}</div>
              <div className="kpi-sub">Reviewed by AI</div>
            </div>
          </div>

          {/* AI Study Advisor Banner */}
          <div className="ai-summary-panel" style={{ padding: '20px 24px' }}>
            <div className="ai-summary-header" style={{ marginBottom: advice ? 12 : 0 }}>
              <div>
                <h2 style={{ fontSize: 16.5 }}>✨ Gemini AI Study Strategy Coach</h2>
                <span style={{ fontSize: 12.5, color: 'var(--text-secondary)' }}>
                  Get personalized revision priorities calculated from your dashboard scores.
                </span>
              </div>
              <button
                type="button"
                className="btn btn-amber btn-sm"
                disabled={adviceLoading}
                onClick={handleGenerateAdvice}
              >
                <SparkleIcon size={13} />{' '}
                {adviceLoading ? 'Analyzing...' : advice ? 'Refresh Advice' : 'Generate AI Advice'}
              </button>
            </div>
            {advice && (
              <div
                style={{
                  background: 'rgba(255,255,255,0.88)',
                  border: '1px solid var(--border-amber)',
                  borderRadius: 12,
                  padding: '14px 16px',
                  fontSize: 13.5,
                }}
              >
                <SafeMarkdown text={advice.advice} />
                <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 8 }}>
                  {advice.provider_label}
                </div>
              </div>
            )}
          </div>

          {/* Charts */}
          <div className="charts-grid">
            <div className="chart-card">
              <h3>Score Trend Over Time</h3>
              <p className="chart-sub">Chronological percentage across recent quizzes &amp; exams</p>
              <div style={{ width: '100%', height: 250 }}>
                <ResponsiveContainer>
                  <AreaChart data={trend} margin={{ top: 8, right: 12, left: -18, bottom: 0 }}>
                    <defs>
                      <linearGradient id="scoreGrad" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#d9912b" stopOpacity={0.35} />
                        <stop offset="95%" stopColor="#d9912b" stopOpacity={0.02} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#efe9dc" />
                    <XAxis dataKey="label" tick={{ fontSize: 11, fill: '#7f7567' }} />
                    <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#7f7567' }} />
                    <Tooltip />
                    <Area
                      type="monotone"
                      dataKey="percentage"
                      name="Score %"
                      stroke="#b86e18"
                      strokeWidth={2.5}
                      fill="url(#scoreGrad)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="chart-card">
              <h3>Subject-wise Average Score</h3>
              <p className="chart-sub">Compare mastery across JNTU R22 subjects</p>
              <div style={{ width: '100%', height: 250 }}>
                <ResponsiveContainer>
                  <BarChart
                    data={subjPerf.map((s) => ({
                      ...s,
                      shortName:
                        s.subject_name.length > 16
                          ? `${s.subject_name.slice(0, 15)}…`
                          : s.subject_name,
                    }))}
                    margin={{ top: 8, right: 12, left: -18, bottom: 18 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#efe9dc" />
                    <XAxis
                      dataKey="shortName"
                      tick={{ fontSize: 10.5, fill: '#7f7567' }}
                      interval={0}
                      angle={-15}
                      textAnchor="end"
                    />
                    <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#7f7567' }} />
                    <Tooltip />
                    <Bar dataKey="average_score" name="Avg %" radius={[6, 6, 0, 0]}>
                      {subjPerf.map((s, idx) => (
                        <Cell
                          key={s.subject_id || idx}
                          fill={
                            s.average_score >= 75
                              ? '#16a34a'
                              : s.average_score >= 55
                              ? '#d9912b'
                              : '#dc2626'
                          }
                        />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="chart-card">
              <h3>Unit-wise Accuracy (Units I–V)</h3>
              <p className="chart-sub">Spot which syllabus unit needs revision first</p>
              <div style={{ width: '100%', height: 230 }}>
                <ResponsiveContainer>
                  <BarChart
                    data={unitPerf}
                    layout="vertical"
                    margin={{ top: 4, right: 20, left: 10, bottom: 0 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#efe9dc" />
                    <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 11, fill: '#7f7567' }} />
                    <YAxis dataKey="unit" type="category" width={54} tick={{ fontSize: 12, fill: '#574f44' }} />
                    <Tooltip />
                    <Bar dataKey="accuracy" name="Accuracy %" fill="#2563eb" radius={[0, 6, 6, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="chart-card">
              <h3>Active Quizzes vs Subject Exams</h3>
              <p className="chart-sub">Average performance by assessment type</p>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 16, marginTop: 12 }}>
                {typeBreakdown.map((t) => (
                  <div
                    key={t.name}
                    style={{
                      padding: '14px 16px',
                      borderRadius: 12,
                      background: 'var(--bg-surface-soft)',
                      border: '1px solid var(--border-subtle)',
                    }}
                  >
                    <div
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        fontWeight: 700,
                        fontSize: 14,
                        marginBottom: 8,
                      }}
                    >
                      <span>{t.name}</span>
                      <span>
                        {t.avg_score}% ({t.attempts} attempt{t.attempts !== 1 ? 's' : ''})
                      </span>
                    </div>
                    <div className="progress-track">
                      <div
                        className="progress-fill"
                        style={{
                          width: `${Math.min(100, t.avg_score)}%`,
                          background: t.name.includes('Exam') ? '#b86e18' : '#16a34a',
                        }}
                      />
                    </div>
                  </div>
                ))}

                {data?.grade_distribution?.length > 0 && (
                  <div style={{ marginTop: 4 }}>
                    <div className="eyebrow" style={{ marginBottom: 8 }}>
                      R22 Grade Distribution
                    </div>
                    <div className="chip-row">
                      {data.grade_distribution.map((g) => (
                        <span key={g.grade} className="badge badge-amber">
                          Grade {g.grade}: {g.count}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Recent Attempts Table */}
          <div className="table-card">
            <div className="section-header-row" style={{ marginBottom: 10 }}>
              <h3 style={{ margin: 0, fontFamily: 'var(--font-display)' }}>
                Recent Attempts &amp; AI Reports
              </h3>
              <span className="badge badge-neutral">Click View to inspect AI Summary</span>
            </div>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Student</th>
                  <th>Subject</th>
                  <th>Type</th>
                  <th>Score</th>
                  <th>Grade</th>
                  <th>Report</th>
                </tr>
              </thead>
              <tbody>
                {recent.map((att) => (
                  <tr key={att.id}>
                    <td>{new Date(att.submitted_at).toLocaleDateString('en-IN', { day: '2-digit', month: 'short' })}</td>
                    <td>{att.student_name}</td>
                    <td>
                      <strong>{att.subject_name}</strong>
                      <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>
                        {att.subject_code} · {att.branch_code} S{att.semester_number}
                      </div>
                    </td>
                    <td>
                      <span className={`badge ${att.attempt_type === 'exam' ? 'badge-amber' : 'badge-blue'}`}>
                        {att.attempt_type === 'exam' ? 'Exam' : 'Quiz'}
                      </span>
                    </td>
                    <td>
                      <strong>{att.percentage}%</strong>{' '}
                      <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>
                        ({att.total_score}/{att.max_score})
                      </span>
                    </td>
                    <td>
                      <span className="grade-chip">{att.grade}</span>
                    </td>
                    <td>
                      <button
                        type="button"
                        className="btn btn-outline btn-sm"
                        onClick={() => onOpenAttempt(att.id)}
                      >
                        AI Summary ›
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}
