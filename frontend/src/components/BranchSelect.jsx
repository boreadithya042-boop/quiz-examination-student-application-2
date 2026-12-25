import React from 'react';

export default function BranchSelect({ college, branches, onSelect }) {
  return (
    <section className="section-block">
      <div className="section-header-row">
        <h2 className="eyebrow">Select Department</h2>
        <span className="section-tag">
          {college?.code} · {branches.length} Engineering Branches
        </span>
      </div>

      <div className="cards-grid-4">
        {branches.map((branch) => (
          <button
            key={branch.id}
            type="button"
            className="select-card select-card--stacked"
            onClick={() => onSelect(branch)}
          >
            <div
              className="card-icon-box"
              style={{
                background: `${branch.accent_color || '#2563EB'}18`,
                color: branch.accent_color || '#2563EB',
              }}
              aria-hidden="true"
            >
              {branch.icon || '💻'}
            </div>
            <span className="card-title">{branch.code}</span>
            <span className="card-meta">{branch.name}</span>
            {branch.subject_count > 0 && (
              <span className="card-sub-caption">
                {branch.subject_count} R22 subjects
              </span>
            )}
            <span className="card-chevron" aria-hidden="true">
              ›
            </span>
          </button>
        ))}
      </div>
    </section>
  );
}
