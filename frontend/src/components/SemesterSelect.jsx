import React from 'react';
import { SemesterBookIcon } from './Icons';

export default function SemesterSelect({ college, branch, years, onSelect }) {
  return (
    <section className="section-block">
      <div className="section-header-row">
        <span className="section-tag">
          {college?.code} · {branch?.code} · JNTU R22 (8 Semesters)
        </span>
      </div>

      {years.map((year) => (
        <div key={year.year_label} className="year-group">
          <h2 className="eyebrow">{year.year_label}</h2>
          <div className="cards-grid-2">
            {year.semesters.map((sem) => {
              const hasContent = sem.subject_count > 0;
              return (
                <button
                  key={sem.id}
                  type="button"
                  disabled={!hasContent}
                  className={`select-card ${hasContent ? '' : 'select-card--muted'}`}
                  onClick={() => hasContent && onSelect(sem)}
                >
                  <div className="sem-card-body">
                    <SemesterBookIcon colorKey={sem.color_key} size={26} />
                    <div>
                      <div className="card-title card-title--sem">{sem.label}</div>
                      <div className="card-meta">
                        {hasContent
                          ? `${sem.subject_count} subject${sem.subject_count > 1 ? 's' : ''} · ${sem.quiz_count} quizzes & exams`
                          : 'No content yet'}
                      </div>
                    </div>
                  </div>
                  {hasContent && (
                    <span className="card-chevron" aria-hidden="true">
                      ›
                    </span>
                  )}
                </button>
              );
            })}
          </div>
        </div>
      ))}
    </section>
  );
}
