# HOD : Dr. Geeta Tripathi — JNTU R22 Online Quiz & Examination Portal

> “with love GNITC ❤️ CSE Student”

A warm, minimal, Vercel-ready online quiz, subject-wise examination, AI answer-summarizer, and student performance analytics portal built for **Telangana JNTU Hyderabad (R22 Regulation)** engineering students.

---

## Key Features

- **College Selection (`No Login Required`)**: **GNITC**, **GNIT**, **GNU**, and **JNTUH** University College of Engineering.
- **Engineering Branches**: **CSE**, **ECE**, **CSM (AI & ML)**, **CSD (Data Science)**, **IT**, **EEE**, **MECH**, and **CIVIL**.
- **8 Semesters (4 Years × 2 Semesters)**: Exact Year 1–4 grouping with colored book icons.
- **Telangana JNTU R22 Curriculum & Syllabus**:
  - **CSE Semester 5**: Computer Networks (`22PC0CS14`), Design & Analysis of Algorithms (`22PC0CS13`), Data Analytics (`22PE0CS03`), DevOps (`22PC0CS15`), DBMS (`22PC0CS17`), and Operating Systems (`22PC0CS16`) with full deep multi-quiz banks, model exams, and 5-unit syllabi.
  - Complete **R22 syllabus coverage** across CSE (all 8 semesters), ECE (all 8 semesters), plus CSM, CSD, IT, EEE, MECH, and CIVIL (**112 subjects**, **230 quizzes & exams**, **1,498 MCQs**, **226 descriptive questions**).
- **Active Quizzes & Subject-wise Examinations**:
  - Timed MCQ quizzes (keyboard shortcuts `A–D`, arrow navigation, flag for review, question palette).
  - Full R22 Model Examinations combining **Part A (Objective MCQs)** and **Part B (Descriptive long answers)**.
- **AI Answer Summarizer (Google Gemini API)**:
  - Generates an executive summary, JNTUH R22 grade (`O / A+ / A / B+ / B / C / F`), unit-wise mastery breakdown, weak topics, last-minute study plan, descriptive rubric marks, and concise question-by-question summarized answers upon submission.
  - Automatically falls back to a structured **Smart Local Summarizer** whenever `GEMINI_API_KEY` is not yet configured.
- **Context-Aware Gemini AI Tutor Chatbot**: Floating drawer grounded in the selected college, branch, semester, subject, and 5-unit R22 syllabus.
- **Student Performance Analytics Dashboard**: KPI cards, estimated R22 SGPA (10-point scale), score trend area chart, subject-wise mastery bar chart, unit-wise accuracy breakdown, Quiz vs Exam comparison, grade distribution, AI Study Strategy Coach, and one-click attempt review (`My Attempts` & `All / Demo Analytics`).

---

## Tech Stack

- **Frontend**: HTML5, CSS3 (warm ivory & honey-amber design tokens), **React.js 18** + **Vite 6**, **Recharts**
- **Backend**: **Python 3** + **Django 5** + **Django REST Framework (DRF)**
- **Database**: **SQLite** (local dev) / **PostgreSQL** via `DATABASE_URL` (recommended for production on Vercel using Neon or Supabase)
- **AI Engine**: **Google Gemini API** (`gemini-2.0-flash` by default via lightweight REST calls)
- **Deployment**: **Vercel** (`vercel.json` combining Vite SPA build + Python serverless `api/index.py`)

---

## Local Development Setup

### 1. Environment Variables
Copy `.env.example` to `.env` and add your Gemini API key (optional for testing — local smart summaries work out of the box):
```bash
cp .env.example .env
# Edit .env and set GEMINI_API_KEY=your_key_from_aistudio.google.com
```

### 2. Quick Start (Windows PowerShell)
```powershell
.\start_dev.ps1
```
Or run manually in two terminals:

**Terminal 1 — Django DRF Backend (`http://127.0.0.1:8000`)**
```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe backend\manage.py migrate
.venv\Scripts\python.exe backend\manage.py seed_portal
.venv\Scripts\python.exe backend\manage.py runserver 127.0.0.1:8000
```

**Terminal 2 — React Vite Frontend (`http://localhost:5173`)**
```powershell
cd frontend
npm install
npm run dev
```

---

## REST API Endpoints (Django DRF)

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/api/health/` | Status, branding, counts, Gemini status |
| `GET` | `/api/colleges/` | Colleges list (GNITC, GNIT, GNU, JNTUH) |
| `GET` | `/api/colleges/:code/branches/` | Engineering branches for a college |
| `GET` | `/api/colleges/:code/branches/:branch/semesters/` | 8 semesters grouped by year |
| `GET` | `/api/colleges/:code/branches/:branch/semesters/:sem/subjects/` | R22 subjects & counts |
| `GET` | `/api/subjects/:id/` | 5-unit syllabus, quizzes, exams, question bank |
| `GET` | `/api/quizzes/:id/` | Fetch quiz/exam questions (answers hidden) |
| `POST` | `/api/quizzes/:id/submit/` | Grade submission & generate Gemini AI summary |
| `GET` | `/api/attempts/:id/` | Retrieve saved attempt & AI summary |
| `GET/POST` | `/api/students/profile/` | Optional no-login student name / roll number |
| `GET` | `/api/dashboard/` | Performance analytics & recent attempts |
| `POST` | `/api/dashboard/ai-advice/` | Personalized Gemini AI study strategy |
| `POST` | `/api/chat/` | Context-aware Gemini AI Tutor chatbot |
| `GET` | `/api/chat/history/` | Session chat history |

---

## Deploying to Vercel

1. Push this repository to **GitHub** (make sure `.env` is ignored; `backend/db.sqlite3` is committed only if you want instant read-only demo seeding without Postgres — **PostgreSQL is strongly recommended** for persistent student attempts).
2. Import the project in **Vercel** (`Add New Project`). Vercel automatically detects `vercel.json`:
   - **Frontend**: runs `npm run build` -> outputs `frontend/dist`.
   - **Backend**: bundles `api/index.py` + `backend/**` as a Python Serverless Function handling `/api/*` and `/admin/*`.
3. Add Environment Variables in **Vercel → Project Settings → Environment Variables**:
   - `GEMINI_API_KEY`: Your key from Google AI Studio
   - `GEMINI_MODEL`: `gemini-2.0-flash`
   - `DJANGO_SECRET_KEY`: Random 50+ char secret
   - `DJANGO_DEBUG`: `false`
   - `DATABASE_URL` *(recommended for persistent writes)*: PostgreSQL connection string from **Neon** or **Supabase** (after deploying, run `migrate` & `seed_portal` once against that Postgres DB).
     - *Note*: Without `DATABASE_URL`, the app copies `backend/db.sqlite3` to `/tmp/` on serverless cold start so demo browsing & temporary quiz submissions still work without crashing.
4. Click **Deploy**!

---

“with love GNITC ❤️ CSE Student” · **HOD : Dr. Geeta Tripathi**
