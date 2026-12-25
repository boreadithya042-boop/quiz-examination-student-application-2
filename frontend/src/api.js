const API_BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!res.ok) {
    let errText = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      errText = data.detail || data.error || errText;
    } catch {
      // ignore json parse errors
    }
    throw new Error(errText);
  }
  return res.json();
}

export const api = {
  getHealth: () => request('/api/health/'),
  getColleges: () => request('/api/colleges/'),
  getBranches: (collegeCode) => request(`/api/colleges/${encodeURIComponent(collegeCode)}/branches/`),
  getSemesters: (collegeCode, branchCode) =>
    request(
      `/api/colleges/${encodeURIComponent(collegeCode)}/branches/${encodeURIComponent(branchCode)}/semesters/`
    ),
  getSubjects: (collegeCode, branchCode, semNum) =>
    request(
      `/api/colleges/${encodeURIComponent(collegeCode)}/branches/${encodeURIComponent(branchCode)}/semesters/${semNum}/subjects/`
    ),
  getSubjectDetail: (subjectId, studentKey) =>
    request(
      `/api/subjects/${subjectId}/${studentKey ? `?student_key=${encodeURIComponent(studentKey)}` : ''}`
    ),
  getQuiz: (quizId) => request(`/api/quizzes/${quizId}/`),
  submitQuiz: (quizId, payload) =>
    request(`/api/quizzes/${quizId}/submit/`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  getAttempt: (attemptId) => request(`/api/attempts/${attemptId}/`),
  getProfile: (studentKey) =>
    request(`/api/students/profile/?student_key=${encodeURIComponent(studentKey)}`),
  saveProfile: (payload) =>
    request('/api/students/profile/', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  getDashboard: (params = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== '') qs.set(k, String(v));
    });
    const q = qs.toString();
    return request(`/api/dashboard/${q ? `?${q}` : ''}`);
  },
  getDashboardAdvice: (metrics) =>
    request('/api/dashboard/ai-advice/', {
      method: 'POST',
      body: JSON.stringify(metrics),
    }),
  sendChat: (payload) =>
    request('/api/chat/', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  getChatHistory: (sessionId) =>
    request(`/api/chat/history/?session_id=${encodeURIComponent(sessionId)}`),
};

export function getOrCreateStudentKey() {
  let key = localStorage.getItem('gnitc_student_key');
  if (!key) {
    key = `stu-${Math.random().toString(36).slice(2, 10)}`;
    localStorage.setItem('gnitc_student_key', key);
  }
  return key;
}

export function getOrCreateChatSession() {
  let sid = localStorage.getItem('gnitc_chat_session');
  if (!sid) {
    sid = `chat-${Math.random().toString(36).slice(2, 10)}`;
    localStorage.setItem('gnitc_chat_session', sid);
  }
  return sid;
}
