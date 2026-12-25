import React from 'react';

export default function CollegeSelect({ colleges, health, onSelect }) {
  return (
    <div>
      <section className="hero-section">
        <div className="hero-badge">
          <span aria-hidden="true">✨</span> No Login Required
        </div>
        <h1 className="hero-title">Your Exam Survival Kit</h1>
        <p className="hero-subtitle">
          Active quizzes, subject-wise examinations, AI-summarized answers &amp; JNTU R22
          performance analytics — all in one place.
        </p>
        <p className="hero-cue">👇 Select your college to get started</p>

        {health?.counts && (
          <div className="hero-stats-strip">
            <span className="hero-stat-chip">
              {health.counts.subjects} R22 Subjects
            </span>
            <span className="hero-stat-chip">
              {health.counts.quizzes} Quizzes &amp; Exams
            </span>
            <span className="hero-stat-chip">
              {health.counts.questions + health.counts.descriptive_questions} Curated Questions
            </span>
            <span className="hero-stat-chip">
              {health.gemini_configured ? '✨ Live Gemini AI Ready' : '🧠 Smart AI Summaries'}
            </span>
          </div>
        )}
      </section>

      <section className="section-block">
        <div className="section-header-row">
          <h2 className="eyebrow">Select Your College</h2>
          <span className="section-tag">Telangana · JNTU Hyderabad R22</span>
        </div>

        <div className="cards-grid-4">
          {colleges.map((college) => (
            <button
              key={college.id}
              type="button"
              className="select-card select-card--stacked"
              onClick={() => onSelect(college)}
            >
              <span className="card-emoji" aria-hidden="true">
                {college.icon || '🏛️'}
              </span>
              <span className="card-title">{college.code}</span>
              <span className="card-meta">{college.location}</span>
              {college.description && (
                <span className="card-sub-caption">{college.description}</span>
              )}
              <span className="card-chevron" aria-hidden="true">
                ›
              </span>
            </button>
          ))}
        </div>
      </section>
    </div>
  );
}
