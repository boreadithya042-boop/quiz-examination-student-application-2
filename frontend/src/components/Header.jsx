import React from 'react';
import { BrandBooksLogo, ChartIcon, SparkleIcon, UserIcon } from './Icons';

export default function Header({
  view,
  selectedCollege,
  selectedBranch,
  selectedSemester,
  selectedSubject,
  studentProfile,
  onNavigate,
  onToggleChat,
  onOpenProfile,
}) {
  const crumbs = [];
  if (selectedCollege) {
    crumbs.push({
      label: selectedCollege.code,
      active: view === 'branches',
      onClick: () => onNavigate('branches'),
    });
  }
  if (selectedBranch && (view === 'semesters' || view === 'subjects' || view === 'subject' || view === 'quiz' || view === 'result')) {
    crumbs.push({
      label: selectedBranch.code,
      active: view === 'semesters',
      onClick: () => onNavigate('semesters'),
    });
  }
  if (selectedSemester && (view === 'subjects' || view === 'subject' || view === 'quiz' || view === 'result')) {
    crumbs.push({
      label: selectedSemester.label,
      active: view === 'subjects',
      onClick: () => onNavigate('subjects'),
    });
  }
  if (selectedSubject && (view === 'subject' || view === 'quiz' || view === 'result')) {
    crumbs.push({
      label: selectedSubject.name,
      active: view === 'subject' || view === 'quiz' || view === 'result',
      onClick: () => onNavigate('subject'),
    });
  }
  if (view === 'dashboard') {
    crumbs.length = 0;
    crumbs.push({ label: 'Performance Dashboard', active: true, onClick: () => {} });
  }

  return (
    <header className="site-header">
      <div className="header-inner">
        <div className="header-left">
          <button
            type="button"
            className="brand-btn"
            onClick={() => onNavigate('colleges')}
            title="Go to Home"
          >
            <BrandBooksLogo size={32} />
            <div className="brand-text">
              <span className="brand-title">HOD : Dr. Geeta Tripathi</span>
              <span className="brand-subtitle">GNITC STUDENT HUB</span>
            </div>
          </button>

          {crumbs.length > 0 && (
            <nav className="breadcrumbs" aria-label="Breadcrumb">
              {crumbs.map((c, idx) => (
                <React.Fragment key={`${c.label}-${idx}`}>
                  {idx > 0 && <span className="crumb-sep">›</span>}
                  {c.active ? (
                    <span className="crumb-pill">{c.label}</span>
                  ) : (
                    <button type="button" className="crumb-link" onClick={c.onClick}>
                      {c.label}
                    </button>
                  )}
                </React.Fragment>
              ))}
            </nav>
          )}
        </div>

        <div className="header-actions">
          <button
            type="button"
            className={`nav-pill-btn ${view === 'dashboard' ? 'nav-pill-btn--active' : ''}`}
            onClick={() => onNavigate('dashboard')}
          >
            <ChartIcon />
            <span className="nav-pill-text">Dashboard</span>
          </button>

          <button
            type="button"
            className="nav-pill-btn nav-pill-btn--ai"
            onClick={onToggleChat}
          >
            <SparkleIcon />
            <span className="nav-pill-text">AI Tutor</span>
          </button>

          <button
            type="button"
            className="nav-pill-btn"
            onClick={onOpenProfile}
            title="Optional student name / roll number"
          >
            <UserIcon />
            <span className="nav-pill-text">
              {studentProfile?.roll_no || studentProfile?.name || 'Guest'}
            </span>
          </button>
        </div>
      </div>
    </header>
  );
}
