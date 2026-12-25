"""
Google Gemini API service for:
1. Post-quiz / post-exam AI answer summarization & descriptive answer grading.
2. Context-aware AI Study Tutor chatbot.
3. Dashboard personalized study strategy generator.

Uses lightweight REST calls via `requests` (zero bloated SDK) so it stays
fast and tiny on Vercel Python serverless deployments. When GEMINI_API_KEY is
not configured (or if an API call fails), seamlessly falls back to a rich,
structured local smart summarizer grounded in JNTUH R22 syllabus concepts.
"""
import json
import re
from typing import Any, Dict, List, Optional, Tuple

import requests
from django.conf import settings


GEMINI_ENDPOINT_TEMPLATE = (
    "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
)


def compute_r22_grade(percentage: float) -> Tuple[str, int, str]:
    """Official JNTUH R22 10-point absolute grading scale."""
    if percentage >= 90:
        return "O", 10, "Outstanding"
    if percentage >= 80:
        return "A+", 9, "Excellent"
    if percentage >= 70:
        return "A", 8, "Very Good"
    if percentage >= 60:
        return "B+", 7, "Good"
    if percentage >= 50:
        return "B", 6, "Above Average"
    if percentage >= 40:
        return "C", 5, "Pass"
    return "F", 0, "Fail"


def is_gemini_configured() -> bool:
    return bool(getattr(settings, "GEMINI_API_KEY", "").strip())


def _call_gemini(
    prompt: str,
    system_instruction: str = "",
    temperature: float = 0.4,
    max_tokens: int = 2048,
    response_json: bool = False,
) -> Optional[str]:
    api_key = getattr(settings, "GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    model = getattr(settings, "GEMINI_MODEL", "gemini-2.0-flash").strip() or "gemini-2.0-flash"
    url = f"{GEMINI_ENDPOINT_TEMPLATE.format(model=model)}?key={api_key}"

    payload: Dict[str, Any] = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_tokens,
        },
    }
    if system_instruction:
        payload["systemInstruction"] = {"parts": [{"text": system_instruction}]}
    if response_json:
        payload["generationConfig"]["responseMimeType"] = "application/json"

    try:
        resp = requests.post(url, json=payload, timeout=22)
        if resp.status_code != 200:
            return None
        data = resp.json()
        candidates = data.get("candidates") or []
        if not candidates:
            return None
        parts = candidates[0].get("content", {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
        return text.strip() or None
    except Exception:
        return None


def _extract_json_block(text: str) -> Optional[Dict[str, Any]]:
    if not text:
        return None
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except Exception:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except Exception:
                return None
    return None


def _score_descriptive_locally(
    written_answer: str, key_points: List[str], max_marks: int
) -> Tuple[float, str, List[str], List[str]]:
    answer_clean = (written_answer or "").strip()
    if not answer_clean:
        return 0.0, "No answer was submitted for this descriptive question.", [], key_points or []

    low = answer_clean.lower()
    matched = []
    missing = []
    for kp in key_points or []:
        tokens = [t for t in re.findall(r"[a-z0-9]+", kp.lower()) if len(t) > 2]
        if not tokens:
            continue
        hits = sum(1 for t in tokens if t in low)
        if hits >= max(1, len(tokens) * 0.5):
            matched.append(kp)
        else:
            missing.append(kp)

    word_count = len(answer_clean.split())
    if key_points:
        concept_ratio = len(matched) / max(1, len(key_points))
        depth_bonus = min(0.2, word_count / 180.0)
        ratio = min(1.0, concept_ratio * 0.85 + depth_bonus)
        if ratio < 0.25 and word_count >= 12:
            ratio = 0.25
    else:
        ratio = min(1.0, word_count / 80.0)

    marks = round(ratio * max_marks * 2) / 2.0  # nearest 0.5
    if matched and not missing:
        feedback = (
            f"Strong answer covering all {len(matched)} core JNTU R22 rubric concepts. "
            "Add a neat block diagram or numbered example to guarantee full marks."
        )
    elif matched:
        feedback = (
            f"Good attempt! Covered: {', '.join(matched[:4])}. "
            f"To boost your score, also explain: {', '.join(missing[:3])}."
        )
    else:
        feedback = (
            "Answer is too brief or misses key terminology. Revise the highlighted key points "
            "and structure your response with definition, diagram, and example."
        )
    return marks, feedback, matched, missing


def generate_attempt_ai_summary(
    *,
    subject_name: str,
    subject_code: str,
    quiz_title: str,
    attempt_type: str,
    unit_titles: Dict[int, str],
    mcq_review_items: List[Dict[str, Any]],
    descriptive_review_items: List[Dict[str, Any]],
    time_taken_seconds: int,
) -> Dict[str, Any]:
    """
    Evaluates descriptive answers (if any) and generates a rich AI answer summary
    covering executive feedback, unit-wise diagnostics, weak topics, study plan,
    and concise per-question summarized explanations.
    """
    # Step 1: Compute baseline local descriptive grading & unit stats
    local_desc_results = {}
    for item in descriptive_review_items:
        m, fb, matched, missing = _score_descriptive_locally(
            item["written_answer"], item["key_points"], item["max_marks"]
        )
        local_desc_results[item["id"]] = {
            "marks_awarded": m,
            "feedback": fb,
            "matched_points": matched,
            "missing_points": missing,
        }

    # Build unit stats from MCQs + baseline descriptive
    unit_stats: Dict[int, Dict[str, Any]] = {}
    for item in mcq_review_items:
        u = item["unit_number"]
        st = unit_stats.setdefault(
            u,
            {
                "unit_number": u,
                "unit_title": unit_titles.get(u, f"Unit {u}"),
                "scored": 0.0,
                "max": 0.0,
                "correct_count": 0,
                "total_count": 0,
            },
        )
        st["scored"] += item["marks_awarded"]
        st["max"] += item["max_marks"]
        st["total_count"] += 1
        if item["is_correct"]:
            st["correct_count"] += 1

    for item in descriptive_review_items:
        u = item["unit_number"]
        st = unit_stats.setdefault(
            u,
            {
                "unit_number": u,
                "unit_title": unit_titles.get(u, f"Unit {u}"),
                "scored": 0.0,
                "max": 0.0,
                "correct_count": 0,
                "total_count": 0,
            },
        )
        desc_score = local_desc_results[item["id"]]["marks_awarded"]
        st["scored"] += desc_score
        st["max"] += item["max_marks"]
        st["total_count"] += 1
        if desc_score >= item["max_marks"] * 0.6:
            st["correct_count"] += 1

    # Step 2: Try live Gemini API for true AI summarization & rubric grading
    provider = "local_smart"
    ai_payload: Optional[Dict[str, Any]] = None

    if is_gemini_configured():
        prompt_data = {
            "regulation": "JNTUH R22",
            "subject": f"{subject_name} ({subject_code})",
            "assessment": f"{quiz_title} [{attempt_type}]",
            "time_taken_seconds": time_taken_seconds,
            "mcq_items": [
                {
                    "id": i["id"],
                    "unit": i["unit_number"],
                    "question": i["question_text"],
                    "selected": i["selected_option"] or "Unanswered",
                    "correct": i["correct_option"],
                    "is_correct": i["is_correct"],
                    "reference_explanation": i["explanation"],
                }
                for i in mcq_review_items
            ],
            "descriptive_items": [
                {
                    "id": i["id"],
                    "unit": i["unit_number"],
                    "question": i["question_text"],
                    "max_marks": i["max_marks"],
                    "key_points": i["key_points"],
                    "student_answer": i["written_answer"] or "(blank)",
                    "model_answer": i["model_answer"],
                }
                for i in descriptive_review_items
            ],
        }

        system_prompt = (
            "You are an expert JNTU Hyderabad R22 engineering professor and AI exam evaluator "
            "mentoring GNITC students. Return STRICT JSON only (no markdown fences) matching "
            "the requested schema. Be concise, encouraging, exam-focused, and accurate."
        )
        user_prompt = (
            "Analyze this student's quiz/exam submission and produce concise AI-summarized answers.\n"
            "Return JSON with EXACT keys:\n"
            "{\n"
            '  "executive_summary": "2-3 sentences summarizing overall readiness and performance",\n'
            '  "strengths": ["up to 3 short bullet strings"],\n'
            '  "weak_topics": ["up to 4 specific syllabus topics to revise"],\n'
            '  "study_plan": ["3-4 actionable JNTU R22 last-minute prep steps"],\n'
            '  "key_takeaways": ["3-5 crisp revision bullets / formulas from this test"],\n'
            '  "mcq_summaries": {"<question_id>": "1-2 sentence crisp exam takeaway explaining why the correct option wins"},\n'
            '  "descriptive_evaluations": {"<desc_id>": {"marks_awarded": number_between_0_and_max, "feedback": "2 sentence constructive rubric feedback", "summary_answer": "concise bullet-style ideal exam answer"}}\n'
            "}\n\n"
            f"SUBMISSION_DATA:\n{json.dumps(prompt_data, ensure_ascii=False)}"
        )
        raw = _call_gemini(
            user_prompt,
            system_instruction=system_prompt,
            temperature=0.35,
            max_tokens=2400,
            response_json=True,
        )
        parsed = _extract_json_block(raw) if raw else None
        if isinstance(parsed, dict) and parsed.get("executive_summary"):
            ai_payload = parsed
            provider = "gemini"

    # Step 3: Merge descriptive grades (Gemini when valid, else local smart grader)
    desc_feedback_map: Dict[int, Dict[str, Any]] = {}
    ai_desc_evals = (ai_payload or {}).get("descriptive_evaluations") or {}
    for item in descriptive_review_items:
        did = item["id"]
        local_res = local_desc_results[did]
        gem_entry = ai_desc_evals.get(str(did)) or ai_desc_evals.get(did)
        if isinstance(gem_entry, dict) and "marks_awarded" in gem_entry:
            try:
                marks_val = float(gem_entry["marks_awarded"])
                marks_val = max(0.0, min(float(item["max_marks"]), round(marks_val * 2) / 2.0))
            except Exception:
                marks_val = local_res["marks_awarded"]
            desc_feedback_map[did] = {
                "marks_awarded": marks_val,
                "feedback": str(gem_entry.get("feedback") or local_res["feedback"]).strip(),
                "summary_answer": str(
                    gem_entry.get("summary_answer") or item["model_answer"]
                ).strip(),
                "matched_points": local_res["matched_points"],
                "missing_points": local_res["missing_points"],
            }
        else:
            desc_feedback_map[did] = {
                "marks_awarded": local_res["marks_awarded"],
                "feedback": local_res["feedback"],
                "summary_answer": item["model_answer"],
                "matched_points": local_res["matched_points"],
                "missing_points": local_res["missing_points"],
            }

    # Recompute exact unit breakdown with final descriptive marks
    final_unit_stats: Dict[int, Dict[str, Any]] = {}
    for item in mcq_review_items:
        u = item["unit_number"]
        st = final_unit_stats.setdefault(
            u,
            {
                "unit_number": u,
                "unit_title": unit_titles.get(u, f"Unit {u}"),
                "scored": 0.0,
                "max": 0.0,
                "correct_count": 0,
                "total_count": 0,
            },
        )
        st["scored"] += item["marks_awarded"]
        st["max"] += item["max_marks"]
        st["total_count"] += 1
        if item["is_correct"]:
            st["correct_count"] += 1

    for item in descriptive_review_items:
        u = item["unit_number"]
        st = final_unit_stats.setdefault(
            u,
            {
                "unit_number": u,
                "unit_title": unit_titles.get(u, f"Unit {u}"),
                "scored": 0.0,
                "max": 0.0,
                "correct_count": 0,
                "total_count": 0,
            },
        )
        dm = desc_feedback_map[item["id"]]["marks_awarded"]
        st["scored"] += dm
        st["max"] += item["max_marks"]
        st["total_count"] += 1
        if dm >= item["max_marks"] * 0.6:
            st["correct_count"] += 1

    unit_breakdown = []
    for u in sorted(final_unit_stats.keys()):
        st = final_unit_stats[u]
        pct = round((st["scored"] / st["max"] * 100.0) if st["max"] > 0 else 0.0, 1)
        status = "Strong" if pct >= 75 else ("Developing" if pct >= 50 else "Needs Focus")
        unit_breakdown.append({**st, "percentage": pct, "status": status})

    # Compute final score metrics
    mcq_score = sum(i["marks_awarded"] for i in mcq_review_items)
    mcq_max = sum(i["max_marks"] for i in mcq_review_items)
    desc_score = sum(desc_feedback_map[i["id"]]["marks_awarded"] for i in descriptive_review_items)
    desc_max = sum(i["max_marks"] for i in descriptive_review_items)
    total_score = round(mcq_score + desc_score, 2)
    max_score = round(mcq_max + desc_max, 2)
    percentage = round((total_score / max_score * 100.0) if max_score > 0 else 0.0, 1)
    grade, grade_points, grade_label = compute_r22_grade(percentage)

    # MCQ per-question AI summary strings
    mcq_feedback_map: Dict[int, str] = {}
    ai_mcq_summaries = (ai_payload or {}).get("mcq_summaries") or {}
    for item in mcq_review_items:
        qid = item["id"]
        gem_text = ai_mcq_summaries.get(str(qid)) or ai_mcq_summaries.get(qid)
        if gem_text and str(gem_text).strip():
            mcq_feedback_map[qid] = str(gem_text).strip()
        else:
            prefix = "Correct! " if item["is_correct"] else (
                f"Missed (Correct: {item['correct_option']}). "
                if not item["selected_option"]
                else f"You chose {item['selected_option']}; correct is {item['correct_option']}. "
            )
            mcq_feedback_map[qid] = f"{prefix}{item['explanation']}"

    # Finalize executive summary (Gemini or smart local template)
    strong_units = [u for u in unit_breakdown if u["percentage"] >= 75]
    weak_units = [u for u in unit_breakdown if u["percentage"] < 60]
    missed_mcqs = [i for i in mcq_review_items if not i["is_correct"]]

    if ai_payload:
        summary_block = {
            "provider": provider,
            "provider_label": f"Powered by Gemini AI ({getattr(settings, 'GEMINI_MODEL', 'gemini-2.0-flash')})",
            "executive_summary": str(ai_payload.get("executive_summary", "")).strip(),
            "strengths": [str(s) for s in (ai_payload.get("strengths") or [])][:4],
            "weak_topics": [str(w) for w in (ai_payload.get("weak_topics") or [])][:5],
            "study_plan": [str(p) for p in (ai_payload.get("study_plan") or [])][:5],
            "key_takeaways": [str(k) for k in (ai_payload.get("key_takeaways") or [])][:6],
            "unit_breakdown": unit_breakdown,
        }
    else:
        if percentage >= 85:
            tone = (
                f"Outstanding command of {subject_name}! With {percentage}% ({grade} grade), "
                f"you are well-prepared for the JNTU R22 semester exam."
            )
        elif percentage >= 65:
            tone = (
                f"Solid foundation in {subject_name} with {percentage}% ({grade} grade). "
                f"Targeted revision of the missed concepts below will push you into the A+/O zone."
            )
        elif percentage >= 40:
            tone = (
                f"You passed {subject_name} at {percentage}% ({grade} grade), leaving clear room "
                f"to strengthen core definitions, algorithms, and unit-wise numericals before the exam."
            )
        else:
            tone = (
                f"You scored {percentage}% ({grade} grade) in {subject_name}. Focus first on "
                f"high-weightage JNTU R22 questions from your weakest units and retake the quiz."
            )

        strengths = [
            f"Unit {u['unit_number']} ({u['unit_title']}): {u['percentage']}% accuracy"
            for u in strong_units[:3]
        ] or [f"Completed the {quiz_title} within {max(1, round(time_taken_seconds / 60))} min"]

        weak_topics = [
            f"Unit {u['unit_number']}: {u['unit_title']} ({u['percentage']}%)"
            for u in weak_units[:4]
        ]
        if not weak_topics and missed_mcqs:
            weak_topics = [
                f"Review: {m['question_text'][:75]}..." for m in missed_mcqs[:3]
            ]

        study_plan = []
        if weak_units:
            u0 = weak_units[0]
            study_plan.append(
                f"Prioritize Unit {u0['unit_number']} ({u0['unit_title']}) using the Question Bank smart summaries."
            )
        if missed_mcqs:
            study_plan.append(
                f"Re-read the {len(missed_mcqs)} missed question takeaway(s) below and re-attempt them in Quiz Mode."
            )
        if descriptive_review_items:
            study_plan.append(
                "For Part B 5/10-mark questions, write structured headings: Definition -> Diagram/Algorithm -> Example -> Advantages."
            )
        study_plan.append(
            "Ask the Gemini AI Tutor drawer for quick 2-mark definitions or numerical walkthroughs."
        )

        key_takeaways = [
            f"U{i['unit_number']}: {i['explanation'][:130]}{'...' if len(i['explanation']) > 130 else ''}"
            for i in (missed_mcqs[:3] or mcq_review_items[:3])
        ]
        if not key_takeaways and descriptive_review_items:
            key_takeaways = [
                f"U{d['unit_number']}: Focus on {', '.join((d['key_points'] or [])[:4])}"
                for d in descriptive_review_items[:3]
            ]

        summary_block = {
            "provider": "local_smart",
            "provider_label": "Smart Local Summary (Set GEMINI_API_KEY in .env / Vercel for live Gemini AI)",
            "executive_summary": tone,
            "strengths": strengths,
            "weak_topics": weak_topics or ["No major weak topics detected — keep practicing!"],
            "study_plan": study_plan[:4],
            "key_takeaways": key_takeaways[:5],
            "unit_breakdown": unit_breakdown,
        }

    return {
        "provider": provider,
        "mcq_score": round(mcq_score, 2),
        "mcq_max": round(mcq_max, 2),
        "descriptive_score": round(desc_score, 2),
        "descriptive_max": round(desc_max, 2),
        "total_score": total_score,
        "max_score": max_score,
        "percentage": percentage,
        "grade": grade,
        "grade_points": grade_points,
        "grade_label": grade_label,
        "passed": percentage >= 40.0,
        "ai_summary": summary_block,
        "mcq_feedback_map": mcq_feedback_map,
        "descriptive_feedback_map": desc_feedback_map,
    }


def generate_chat_reply(
    *,
    message: str,
    context: Dict[str, Any],
    history: List[Dict[str, str]],
) -> Tuple[str, str]:
    """
    Context-aware AI Tutor chatbot powered by Gemini API.
    Returns (reply_text, provider_name).
    """
    college = context.get("college_code") or "GNITC"
    branch = context.get("branch_code") or "CSE"
    semester = context.get("semester_number") or 5
    subject_name = context.get("subject_name") or ""
    subject_code = context.get("subject_code") or ""
    syllabus_brief = context.get("syllabus_brief") or ""

    if is_gemini_configured():
        history_text = "\n".join(
            f"{m['role'].upper()}: {m['content']}" for m in history[-8:]
        )
        system_instruction = (
            "You are a warm, crisp, exam-focused AI Tutor built for Telangana JNTU R22 "
            "engineering students (portal branded 'HOD : Dr. Geeta Tripathi', GNITC Student Hub). "
            "Give clear, structured answers with headings, bullet points, formulas, or short "
            "code snippets suited for 2-mark, 5-mark, and 10-mark JNTUH R22 exams. "
            "Keep answers concise and easy to revise last-minute."
        )
        prompt = (
            f"Student Context: College={college}, Branch={branch}, Semester={semester}"
            + (f", Subject={subject_name} ({subject_code})" if subject_name else "")
            + (f"\nSyllabus Reference:\n{syllabus_brief[:1600]}" if syllabus_brief else "")
            + (f"\n\nRecent Conversation:\n{history_text}" if history_text else "")
            + f"\n\nSTUDENT QUESTION: {message}"
        )
        reply = _call_gemini(
            prompt,
            system_instruction=system_instruction,
            temperature=0.5,
            max_tokens=1200,
        )
        if reply:
            return reply, "gemini"

    # Intelligent local fallback tutor grounded in JNTUH R22 subject context
    msg_low = message.lower()
    if any(k in msg_low for k in ["plan", "prepare", "last minute", "strategy", "schedule", "pass"]):
        header = f"### Last-Minute JNTU R22 Prep Plan ({subject_name or f'{branch} Sem {semester}'})\n"
        return (
            header
            + "- **Hour 1 — High-Yield Core**: Master Units I & II definitions, diagrams, and 2-mark questions from the Question Bank tab.\n"
            + "- **Hour 2 — Scoring Derivations / Algorithms**: Practice step-by-step templates (complexity, state diagrams, or SQL/protocols) for Unit III & IV.\n"
            + "- **Hour 3 — Active Recall**: Take a timed **Active Quiz**, then submit a **Subject Examination** to review AI-summarized answers.\n"
            + "- **Exam Writing Tip**: Start every 10-mark answer with a crisp 2-line definition, draw a labeled diagram, and close with 3 bulleted advantages/applications.\n\n"
            + "_Note: Add `GEMINI_API_KEY` in `.env` or Vercel Environment Variables to enable live Gemini AI responses._",
            "local_smart",
        )

    if any(k in msg_low for k in ["grade", "sgpa", "cgpa", "r22", "pass marks", "percentage"]):
        return (
            "### JNTU Hyderabad R22 Grading & SGPA Quick Reference\n"
            "- **O (10 GP)**: ≥ 90% · **A+ (9 GP)**: 80–89% · **A (8 GP)**: 70–79%\n"
            "- **B+ (7 GP)**: 60–69% · **B (6 GP)**: 50–59% · **C (5 GP)**: 40–49% (Pass)\n"
            "- **F (0 GP)**: < 40% (Fail)\n"
            "- **SGPA** = Σ(Credits × Grade Point) / Σ(Credits)\n"
            "- **Percentage** = (Final CGPA − 0.5) × 10\n\n"
            "_Note: Set `GEMINI_API_KEY` for live interactive Gemini explanations._",
            "local_smart",
        )

    if syllabus_brief:
        return (
            f"### {subject_name} ({subject_code}) — Smart Study Guidance\n"
            f"Here is your syllabus snapshot for quick revision on **\"{message[:80]}\"**:\n\n"
            f"{syllabus_brief[:900]}\n\n"
            "- **Tip**: Open the **Question Bank** tab for pre-summarized 5/10-mark answers or take a **Unit Quiz** to diagnose weak areas.\n"
            "- _Live Gemini AI is ready as soon as `GEMINI_API_KEY` is added in `.env` / Vercel settings._",
            "local_smart",
        )

    return (
        f"### AI Study Tutor — {college} · {branch} Sem {semester}\n"
        f"I received your question: *\"{message[:120]}\"*.\n\n"
        "- Select any **subject** first so I can anchor my answers directly to its **JNTU R22 5-unit syllabus**.\n"
        "- You can also try asking for a **\"last minute prep plan\"**, **\"R22 grading / SGPA rules\"**, or open a subject's **Active Quizzes & Question Bank**.\n"
        "- _Tip: Configure `GEMINI_API_KEY` in `.env` (or Vercel Environment Variables) to unlock live Google Gemini AI tutoring!_",
        "local_smart",
    )


def generate_dashboard_advice(metrics: Dict[str, Any]) -> Tuple[str, str]:
    """Generates personalized study advice from student's dashboard performance metrics."""
    if is_gemini_configured():
        prompt = (
            "Based on this JNTU R22 student's exam portal analytics JSON, write a crisp, "
            "motivating 4-bullet personalized study strategy mentioning specific weak/strong "
            "subjects or units and concrete next actions.\n\n"
            f"ANALYTICS: {json.dumps(metrics, ensure_ascii=False)}"
        )
        reply = _call_gemini(
            prompt,
            system_instruction="You are a supportive academic mentor for GNITC JNTU R22 engineering students.",
            temperature=0.45,
            max_tokens=700,
        )
        if reply:
            return reply, "gemini"

    attempts = metrics.get("total_attempts", 0)
    avg = metrics.get("average_percentage", 0)
    best = metrics.get("best_subject_name") or "your active subjects"
    weak_subj = metrics.get("weakest_subject_name")
    weak_unit = metrics.get("weakest_unit_label")

    if attempts == 0:
        return (
            "### Start Building Your Analytics Baseline\n"
            "- Pick your branch and **Semester 5** (or any semester) to take your first **Active Quiz**.\n"
            "- Attempt at least **1 Subject-wise Examination** per subject to unlock descriptive AI grading.\n"
            "- Aim for **70%+ (Grade A)** across all 5 units before finals!\n"
            "- _Add `GEMINI_API_KEY` in Vercel/local env for live Gemini coaching._",
            "local_smart",
        )

    bullets = [
        f"### Personalized Study Strategy (Avg: {avg}% across {attempts} attempt{'s' if attempts != 1 else ''})",
        f"- **Keep Momentum**: Your strongest subject so far is **{best}** — use quick 5-minute revision quizzes to keep it sharp.",
    ]
    if weak_subj and weak_subj != best:
        bullets.append(
            f"- **Priority Subject**: Dedicate your next session to **{weak_subj}** — review its Question Bank smart summaries before re-attempting the exam."
        )
    if weak_unit:
        bullets.append(
            f"- **Weakest Syllabus Area**: Focus on **{weak_unit}** to unlock the biggest jump in overall percentage and SGPA."
        )
    bullets.append(
        "- **Exam Technique**: Combine MCQ accuracy with structured Part B answers (definition + diagram + example + key formula) to hit **A+ / O (80–100%)**."
    )
    return "\n".join(bullets), "local_smart"
