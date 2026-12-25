import React from 'react';

export default function SubjectSelect({ branch, semester, subjects, onSelect }) {
  return (
    <section className="section-block">
      <div className="section-header-row">
        <h2 className="eyebrow">Select Subject</h2>
        <span className="section-tag">
          JNTU R22 · {branch?.code} · {semester?.label} ({semester?.r22_tag})
        </span>
      </div>

      <div className="cards-grid-4">
        {subjects.map((subj) => (
          <button
            key={subj.id}
            type="button"
            className="select-card select-card--stacked"
            onClick={() => onSelect(subj)}
          >
            <div
              className="card-icon-box"
              style={{
                background: `${subj.accent_color || '#2563EB'}1A`,
                color: subj.accent_color || '#2563EB',
              }}
              aria-hidden="true"
            >
              {subj.icon || '📘'}
            </div>
            <span className="card-title">{subj.name}</span>
            <span className="card-meta">
              {subj.code} · {subj.question_count} questions
            </span>
            <span className="card-sub-caption">
              {subj.quiz_count} quiz{subj.quiz_count !== 1 ? 'zes' : ''} · {subj.exam_count} exam
              {subj.exam_count !== 1 ? 's' : ''}
            </span>
            <span className="card-chevron" aria-hidden="true">
              ›
            </span>
          </button>
        ))}
      </div>
    </section>
  );
}
