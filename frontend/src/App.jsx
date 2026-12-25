import React, { useCallback, useEffect, useState } from 'react';
import { api, getOrCreateChatSession, getOrCreateStudentKey } from './api';
import AiChatbot from './components/AiChatbot';
import BranchSelect from './components/BranchSelect';
import CollegeSelect from './components/CollegeSelect';
import Dashboard from './components/Dashboard';
import Footer from './components/Footer';
import Header from './components/Header';
import ProfileModal from './components/ProfileModal';
import QuizRunner from './components/QuizRunner';
import ResultSummary from './components/ResultSummary';
import SemesterSelect from './components/SemesterSelect';
import SubjectSelect from './components/SubjectSelect';
import SubjectWorkspace from './components/SubjectWorkspace';

export default function App() {
  const [studentKey] = useState(() => getOrCreateStudentKey());
  const [chatSessionId] = useState(() => getOrCreateChatSession());

  const [view, setView] = useState('colleges'); // colleges | branches | semesters | subjects | subject | quiz | result | dashboard
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const [health, setHealth] = useState(null);
  const [colleges, setColleges] = useState([]);
  const [branches, setBranches] = useState([]);
  const [years, setYears] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [subjectData, setSubjectData] = useState(null);
  const [quizPayload, setQuizPayload] = useState(null);
  const [attemptResult, setAttemptResult] = useState(null);

  const [selectedCollege, setSelectedCollege] = useState(null);
  const [selectedBranch, setSelectedBranch] = useState(null);
  const [selectedSemester, setSelectedSemester] = useState(null);
  const [selectedSubject, setSelectedSubject] = useState(null);

  const [studentProfile, setStudentProfile] = useState({ name: 'Guest Student', roll_no: '' });
  const [profileOpen, setProfileOpen] = useState(false);
  const [chatOpen, setChatOpen] = useState(false);
  const [queuedPrompt, setQueuedPrompt] = useState('');

  // Initial load: health + colleges + optional student profile
  useEffect(() => {
    let active = true;
    Promise.all([api.getColleges(), api.getHealth().catch(() => null), api.getProfile(studentKey).catch(() => null)])
      .then(([colData, healthData, profData]) => {
        if (!active) return;
        setColleges(colData);
        if (healthData) setHealth(healthData);
        if (profData) setStudentProfile(profData);
      })
      .catch((err) => active && setError(`Could not load portal data: ${err.message}`))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [studentKey]);

  const handleSelectCollege = useCallback(async (college) => {
    setError('');
    setLoading(true);
    setSelectedCollege(college);
    setSelectedBranch(null);
    setSelectedSemester(null);
    setSelectedSubject(null);
    try {
      const res = await api.getBranches(college.code);
      setBranches(res.branches || []);
      setView('branches');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const handleSelectBranch = useCallback(
    async (branch) => {
      if (!selectedCollege) return;
      setError('');
      setLoading(true);
      setSelectedBranch(branch);
      setSelectedSemester(null);
      setSelectedSubject(null);
      try {
        const res = await api.getSemesters(selectedCollege.code, branch.code);
        setYears(res.years || []);
        setView('semesters');
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    },
    [selectedCollege]
  );

  const handleSelectSemester = useCallback(
    async (sem) => {
      if (!selectedCollege || !selectedBranch) return;
      setError('');
      setLoading(true);
      setSelectedSemester(sem);
      setSelectedSubject(null);
      try {
        const res = await api.getSubjects(selectedCollege.code, selectedBranch.code, sem.number);
        setSubjects(res.subjects || []);
        setView('subjects');
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    },
    [selectedCollege, selectedBranch]
  );

  const loadSubjectWorkspace = useCallback(
    async (subj) => {
      setError('');
      setLoading(true);
      setSelectedSubject(subj);
      try {
        const res = await api.getSubjectDetail(subj.id, studentKey);
        setSubjectData(res);
        setView('subject');
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    },
    [studentKey]
  );

  const handleStartQuiz = useCallback(async (quizId) => {
    setError('');
    setLoading(true);
    try {
      const res = await api.getQuiz(quizId);
      setQuizPayload(res);
      setView('quiz');
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const handleSubmitQuiz = useCallback(
    async ({ mcq_answers, descriptive_answers, time_taken_seconds }) => {
      if (!quizPayload?.quiz?.id) return;
      setSubmitting(true);
      setError('');
      try {
        const result = await api.submitQuiz(quizPayload.quiz.id, {
          student_key: studentKey,
          student_name: studentProfile?.name || 'Guest Student',
          roll_no: studentProfile?.roll_no || '',
          college_code: selectedCollege?.code || 'GNITC',
          branch_code: selectedBranch?.code || quizPayload.subject?.branch_code || 'CSE',
          semester_number: selectedSemester?.number || quizPayload.subject?.semester_number || 5,
          time_taken_seconds,
          mcq_answers,
          descriptive_answers,
        });
        setAttemptResult(result);
        setView('result');
        window.scrollTo({ top: 0, behavior: 'smooth' });
      } catch (err) {
        setError(`Failed to submit quiz: ${err.message}`);
      } finally {
        setSubmitting(false);
      }
    },
    [quizPayload, selectedBranch, selectedCollege, selectedSemester, studentKey, studentProfile]
  );

  const handleOpenAttempt = useCallback(async (attemptId) => {
    setError('');
    setLoading(true);
    try {
      const res = await api.getAttempt(attemptId);
      setAttemptResult(res);
      setView('result');
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const handleNavigate = (target) => {
    setError('');
    if (target === 'colleges') {
      setSelectedCollege(null);
      setSelectedBranch(null);
      setSelectedSemester(null);
      setSelectedSubject(null);
      setView('colleges');
    } else if (target === 'branches' && selectedCollege) {
      setView('branches');
    } else if (target === 'semesters' && selectedBranch) {
      setView('semesters');
    } else if (target === 'subjects' && selectedSemester) {
      setView('subjects');
    } else if (target === 'subject' && selectedSubject) {
      loadSubjectWorkspace(selectedSubject);
    } else if (target === 'dashboard') {
      setView('dashboard');
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleSaveProfile = async (fields) => {
    const saved = await api.saveProfile({
      student_key: studentKey,
      name: fields.name,
      roll_no: fields.roll_no,
      college_code: selectedCollege?.code || 'GNITC',
      branch_code: selectedBranch?.code || 'CSE',
      semester_number: selectedSemester?.number || 5,
    });
    setStudentProfile(saved);
  };

  const handleAskAi = (promptText) => {
    setQueuedPrompt(promptText);
    setChatOpen(true);
  };

  const aiContext = {
    college_code: selectedCollege?.code || 'GNITC',
    branch_code: selectedBranch?.code || subjectData?.subject?.branch_code || 'CSE',
    semester_number: selectedSemester?.number || subjectData?.subject?.semester_number || 5,
    subject_id: selectedSubject?.id || subjectData?.subject?.id || null,
    subject_name: selectedSubject?.name || subjectData?.subject?.name || '',
  };

  return (
    <div className="app-shell">
      <Header
        view={view}
        selectedCollege={selectedCollege}
        selectedBranch={selectedBranch}
        selectedSemester={selectedSemester}
        selectedSubject={selectedSubject}
        studentProfile={studentProfile}
        onNavigate={handleNavigate}
        onToggleChat={() => setChatOpen((v) => !v)}
        onOpenProfile={() => setProfileOpen(true)}
      />

      <main className={`app-main ${view === 'dashboard' ? 'app-main--wide' : ''}`}>
        {error && <div className="error-banner">{error}</div>}

        {loading ? (
          <div className="loader-wrap">
            <div className="spinner" />
            <div>Loading JNTU R22 portal...</div>
          </div>
        ) : (
          <>
            {view === 'colleges' && (
              <CollegeSelect
                colleges={colleges}
                health={health}
                onSelect={handleSelectCollege}
              />
            )}

            {view === 'branches' && (
              <BranchSelect
                college={selectedCollege}
                branches={branches}
                onSelect={handleSelectBranch}
              />
            )}

            {view === 'semesters' && (
              <SemesterSelect
                college={selectedCollege}
                branch={selectedBranch}
                years={years}
                onSelect={handleSelectSemester}
              />
            )}

            {view === 'subjects' && (
              <SubjectSelect
                branch={selectedBranch}
                semester={selectedSemester}
                subjects={subjects}
                onSelect={loadSubjectWorkspace}
              />
            )}

            {view === 'subject' && subjectData && (
              <SubjectWorkspace
                data={subjectData}
                onStartQuiz={handleStartQuiz}
                onOpenAttempt={handleOpenAttempt}
                onAskAi={handleAskAi}
              />
            )}

            {view === 'quiz' && quizPayload && (
              <QuizRunner
                quizPayload={quizPayload}
                submitting={submitting}
                onSubmit={handleSubmitQuiz}
                onCancel={() =>
                  selectedSubject ? loadSubjectWorkspace(selectedSubject) : setView('colleges')
                }
              />
            )}

            {view === 'result' && attemptResult && (
              <ResultSummary
                attempt={attemptResult}
                onOpenDashboard={() => setView('dashboard')}
                onRetake={() => handleStartQuiz(attemptResult.quiz)}
                onBackToSubject={() =>
                  loadSubjectWorkspace(
                    selectedSubject || {
                      id: attemptResult.subject,
                      name: attemptResult.subject_name,
                    }
                  )
                }
                onAskAi={handleAskAi}
              />
            )}

            {view === 'dashboard' && (
              <Dashboard
                studentKey={studentKey}
                studentProfile={studentProfile}
                onOpenAttempt={handleOpenAttempt}
                onExploreSubjects={() => {
                  if (selectedSubject) loadSubjectWorkspace(selectedSubject);
                  else if (selectedSemester) setView('subjects');
                  else if (selectedBranch) setView('semesters');
                  else if (selectedCollege) setView('branches');
                  else setView('colleges');
                }}
              />
            )}
          </>
        )}
      </main>

      <Footer />

      <AiChatbot
        open={chatOpen}
        onToggle={() => setChatOpen((v) => !v)}
        sessionId={chatSessionId}
        studentKey={studentKey}
        context={aiContext}
        queuedPrompt={queuedPrompt}
        onClearQueuedPrompt={() => setQueuedPrompt('')}
      />

      {profileOpen && (
        <ProfileModal
          profile={studentProfile}
          onSave={handleSaveProfile}
          onClose={() => setProfileOpen(false)}
        />
      )}
    </div>
  );
}
