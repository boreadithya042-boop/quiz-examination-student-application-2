from collections import defaultdict

from django.conf import settings
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .gemini_service import (
    compute_r22_grade,
    generate_attempt_ai_summary,
    generate_chat_reply,
    generate_dashboard_advice,
    is_gemini_configured,
)
from .models import (
    AttemptAnswer,
    Branch,
    ChatMessage,
    College,
    DescriptiveQuestion,
    Question,
    Quiz,
    QuizAttempt,
    Semester,
    StudentProfile,
    Subject,
)
from .serializers import (
    BranchSerializer,
    ChatMessageSerializer,
    CollegeSerializer,
    DescriptiveQuestionPublicSerializer,
    QuestionBankItemSerializer,
    QuestionPublicSerializer,
    QuizAttemptDetailSerializer,
    QuizAttemptListSerializer,
    QuizSummarySerializer,
    SemesterSerializer,
    StudentProfileSerializer,
    SubjectListSerializer,
    SyllabusUnitSerializer,
)


def _get_or_create_student(
    student_key: str,
    name: str = "",
    roll_no: str = "",
    college_code: str = "GNITC",
    branch_code: str = "CSE",
    semester_number: int = 5,
) -> StudentProfile:
    key = (student_key or "guest-student").strip()[:96] or "guest-student"
    profile, created = StudentProfile.objects.get_or_create(
        student_key=key,
        defaults={
            "name": (name or "Guest Student").strip()[:120] or "Guest Student",
            "roll_no": (roll_no or "").strip()[:40],
            "college_code": college_code or "GNITC",
            "branch_code": branch_code or "CSE",
            "semester_number": semester_number or 5,
        },
    )
    dirty = False
    if not created:
        if name and name.strip() and profile.name != name.strip()[:120]:
            profile.name = name.strip()[:120]
            dirty = True
        if roll_no is not None and roll_no.strip() and profile.roll_no != roll_no.strip()[:40]:
            profile.roll_no = roll_no.strip()[:40]
            dirty = True
        if college_code and profile.college_code != college_code:
            profile.college_code = college_code
            dirty = True
        if branch_code and profile.branch_code != branch_code:
            profile.branch_code = branch_code
            dirty = True
        if semester_number and profile.semester_number != int(semester_number):
            profile.semester_number = int(semester_number)
            dirty = True
        if dirty:
            profile.save()
    return profile


@api_view(["GET"])
def health_check(request):
    return Response(
        {
            "status": "ok",
            "brand_title": settings.PORTAL_BRAND_TITLE,
            "brand_subtitle": settings.PORTAL_BRAND_SUBTITLE,
            "quotation": settings.PORTAL_QUOTATION,
            "regulation": settings.PORTAL_REGULATION,
            "gemini_configured": is_gemini_configured(),
            "gemini_model": settings.GEMINI_MODEL,
            "counts": {
                "colleges": College.objects.count(),
                "branches": Branch.objects.count(),
                "semesters": Semester.objects.count(),
                "subjects": Subject.objects.count(),
                "quizzes": Quiz.objects.count(),
                "questions": Question.objects.count(),
                "descriptive_questions": DescriptiveQuestion.objects.count(),
                "attempts": QuizAttempt.objects.count(),
            },
        }
    )


@api_view(["GET"])
def list_colleges(request):
    qs = College.objects.filter(is_active=True).annotate(
        branch_count=Count("branches", distinct=True)
    )
    return Response(CollegeSerializer(qs, many=True).data)


@api_view(["GET"])
def list_branches(request, college_code):
    college = get_object_or_404(College, code__iexact=college_code)
    qs = college.branches.annotate(
        subject_count=Count("subjects", distinct=True)
    ).order_by("order", "code")
    if not qs.exists():
        qs = Branch.objects.annotate(
            subject_count=Count("subjects", distinct=True)
        ).order_by("order", "code")
    return Response(
        {
            "college": CollegeSerializer(college).data,
            "branches": BranchSerializer(qs, many=True).data,
        }
    )


@api_view(["GET"])
def list_semesters(request, college_code, branch_code):
    college = get_object_or_404(College, code__iexact=college_code)
    branch = get_object_or_404(Branch, code__iexact=branch_code)
    semesters = Semester.objects.annotate(
        subject_count=Count(
            "subjects",
            filter=Q(subjects__branch=branch, subjects__is_active=True),
            distinct=True,
        ),
        quiz_count=Count(
            "subjects__quizzes",
            filter=Q(
                subjects__branch=branch,
                subjects__is_active=True,
                subjects__quizzes__is_active=True,
            ),
            distinct=True,
        ),
    ).order_by("number")

    data = SemesterSerializer(semesters, many=True).data
    # Group by year_label preserving order 1ST YEAR..4TH YEAR
    grouped = []
    seen = {}
    for item in data:
        yl = item["year_label"]
        if yl not in seen:
            entry = {"year_label": yl, "semesters": []}
            seen[yl] = entry
            grouped.append(entry)
        seen[yl]["semesters"].append(item)

    return Response(
        {
            "college": CollegeSerializer(college).data,
            "branch": BranchSerializer(branch).data,
            "years": grouped,
            "semesters": data,
        }
    )


@api_view(["GET"])
def list_subjects(request, college_code, branch_code, semester_number):
    college = get_object_or_404(College, code__iexact=college_code)
    branch = get_object_or_404(Branch, code__iexact=branch_code)
    semester = get_object_or_404(Semester, number=semester_number)

    subjects = (
        Subject.objects.filter(branch=branch, semester=semester, is_active=True)
        .annotate(
            question_count=Count("mcq_questions", distinct=True)
            + Count("descriptive_questions", distinct=True)
            + Count("question_bank", distinct=True),
            quiz_count=Count(
                "quizzes",
                filter=Q(quizzes__quiz_type="quiz", quizzes__is_active=True),
                distinct=True,
            ),
            exam_count=Count(
                "quizzes",
                filter=Q(quizzes__quiz_type="exam", quizzes__is_active=True),
                distinct=True,
            ),
            unit_count=Count("units", distinct=True),
        )
        .order_by("order", "code")
    )

    return Response(
        {
            "college": CollegeSerializer(college).data,
            "branch": BranchSerializer(branch).data,
            "semester": SemesterSerializer(semester).data,
            "subjects": SubjectListSerializer(subjects, many=True).data,
        }
    )


@api_view(["GET"])
def subject_detail(request, subject_id):
    subject = get_object_or_404(
        Subject.objects.select_related("branch", "semester"), id=subject_id
    )
    student_key = request.GET.get("student_key", "").strip()

    best_by_quiz = {}
    attempts_by_quiz = {}
    unit_mastery = defaultdict(lambda: {"scored": 0.0, "max": 0.0})

    if student_key:
        student_attempts = QuizAttempt.objects.filter(
            student__student_key=student_key, subject=subject
        ).prefetch_related("answers")
        for att in student_attempts:
            qid = att.quiz_id
            attempts_by_quiz[qid] = attempts_by_quiz.get(qid, 0) + 1
            if qid not in best_by_quiz or att.percentage > best_by_quiz[qid]["percentage"]:
                best_by_quiz[qid] = {
                    "attempt_id": att.id,
                    "percentage": att.percentage,
                    "grade": att.grade,
                    "passed": att.passed,
                }
            for ans in att.answers.all():
                unit_mastery[ans.unit_number]["scored"] += ans.marks_awarded
                unit_mastery[ans.unit_number]["max"] += ans.max_marks

    units_data = SyllabusUnitSerializer(subject.units.all(), many=True).data
    for u in units_data:
        st = unit_mastery.get(u["unit_number"])
        u["mastery_percentage"] = (
            round((st["scored"] / st["max"]) * 100.0, 1) if st and st["max"] > 0 else None
        )

    quizzes_qs = subject.quizzes.filter(is_active=True).prefetch_related(
        "questions", "descriptive_questions"
    )
    active_quizzes = []
    subject_exams = []
    for qz in quizzes_qs:
        serialized = QuizSummarySerializer(qz).data
        serialized["attempt_count"] = attempts_by_quiz.get(qz.id, 0)
        serialized["best_attempt"] = best_by_quiz.get(qz.id)
        if qz.quiz_type == "exam":
            subject_exams.append(serialized)
        else:
            active_quizzes.append(serialized)

    qb_items = QuestionBankItemSerializer(subject.question_bank.all(), many=True).data

    return Response(
        {
            "subject": {
                "id": subject.id,
                "code": subject.code,
                "r22_ref_code": subject.r22_ref_code,
                "name": subject.name,
                "branch_code": subject.branch.code,
                "branch_name": subject.branch.name,
                "semester_number": subject.semester.number,
                "semester_label": subject.semester.label,
                "r22_tag": subject.semester.r22_tag,
                "credits": float(subject.credits),
                "subject_type": subject.subject_type,
                "icon": subject.icon,
                "accent_color": subject.accent_color,
                "description": subject.description,
                "textbooks": subject.textbooks or [],
            },
            "units": units_data,
            "active_quizzes": active_quizzes,
            "subject_exams": subject_exams,
            "question_bank": qb_items,
        }
    )


@api_view(["GET"])
def quiz_detail(request, quiz_id):
    quiz = get_object_or_404(
        Quiz.objects.select_related("subject", "subject__branch", "subject__semester"),
        id=quiz_id,
        is_active=True,
    )
    return Response(
        {
            "quiz": QuizSummarySerializer(quiz).data,
            "subject": {
                "id": quiz.subject.id,
                "code": quiz.subject.code,
                "r22_ref_code": quiz.subject.r22_ref_code,
                "name": quiz.subject.name,
                "branch_code": quiz.subject.branch.code,
                "semester_number": quiz.subject.semester.number,
                "semester_label": quiz.subject.semester.label,
            },
            "questions": QuestionPublicSerializer(quiz.questions.all(), many=True).data,
            "descriptive_questions": DescriptiveQuestionPublicSerializer(
                quiz.descriptive_questions.all(), many=True
            ).data,
        }
    )


@api_view(["POST"])
def submit_quiz(request, quiz_id):
    quiz = get_object_or_404(
        Quiz.objects.select_related("subject", "subject__branch", "subject__semester"),
        id=quiz_id,
        is_active=True,
    )
    payload = request.data or {}
    student_key = str(payload.get("student_key") or "guest-student")
    student_name = str(payload.get("student_name") or "")
    roll_no = str(payload.get("roll_no") or "")
    college_code = str(payload.get("college_code") or "GNITC")
    branch_code = str(payload.get("branch_code") or quiz.subject.branch.code)
    semester_number = int(payload.get("semester_number") or quiz.subject.semester.number)
    time_taken_seconds = max(0, int(payload.get("time_taken_seconds") or 0))
    mcq_answers_in = payload.get("mcq_answers") or {}
    desc_answers_in = payload.get("descriptive_answers") or {}

    student = _get_or_create_student(
        student_key=student_key,
        name=student_name,
        roll_no=roll_no,
        college_code=college_code,
        branch_code=branch_code,
        semester_number=semester_number,
    )

    unit_titles = {u.unit_number: u.title for u in quiz.subject.units.all()}

    mcq_review_items = []
    questions = list(quiz.questions.all())
    for q in questions:
        raw_sel = mcq_answers_in.get(str(q.id))
        if raw_sel is None:
            raw_sel = mcq_answers_in.get(q.id, "")
        selected = str(raw_sel or "").strip().upper()
        if selected not in ("A", "B", "C", "D"):
            selected = ""
        is_correct = selected == q.correct_option
        mcq_review_items.append(
            {
                "id": q.id,
                "obj": q,
                "unit_number": q.unit_number,
                "question_text": q.question_text,
                "selected_option": selected,
                "correct_option": q.correct_option,
                "is_correct": is_correct,
                "marks_awarded": float(q.marks) if is_correct else 0.0,
                "max_marks": float(q.marks),
                "explanation": q.explanation,
            }
        )

    desc_review_items = []
    desc_questions = list(quiz.descriptive_questions.all())
    for dq in desc_questions:
        raw_written = desc_answers_in.get(str(dq.id))
        if raw_written is None:
            raw_written = desc_answers_in.get(dq.id, "")
        desc_review_items.append(
            {
                "id": dq.id,
                "obj": dq,
                "unit_number": dq.unit_number,
                "question_text": dq.question_text,
                "written_answer": str(raw_written or "").strip(),
                "model_answer": dq.model_answer,
                "key_points": dq.key_points or [],
                "max_marks": dq.marks,
            }
        )

    # Generate AI Summary (Gemini API with graceful local fallback)
    eval_result = generate_attempt_ai_summary(
        subject_name=quiz.subject.name,
        subject_code=quiz.subject.code,
        quiz_title=quiz.title,
        attempt_type=quiz.quiz_type,
        unit_titles=unit_titles,
        mcq_review_items=mcq_review_items,
        descriptive_review_items=desc_review_items,
        time_taken_seconds=time_taken_seconds,
    )

    attempt = QuizAttempt.objects.create(
        student=student,
        quiz=quiz,
        subject=quiz.subject,
        college_code=college_code,
        branch_code=branch_code,
        semester_number=semester_number,
        attempt_type=quiz.quiz_type,
        mcq_score=eval_result["mcq_score"],
        mcq_max=eval_result["mcq_max"],
        descriptive_score=eval_result["descriptive_score"],
        descriptive_max=eval_result["descriptive_max"],
        total_score=eval_result["total_score"],
        max_score=eval_result["max_score"],
        percentage=eval_result["percentage"],
        grade=eval_result["grade"],
        grade_points=eval_result["grade_points"],
        passed=eval_result["passed"],
        time_taken_seconds=time_taken_seconds,
        ai_summary=eval_result["ai_summary"],
        ai_provider=eval_result["provider"],
    )

    answer_objects = []
    for item in mcq_review_items:
        answer_objects.append(
            AttemptAnswer(
                attempt=attempt,
                question=item["obj"],
                question_kind="mcq",
                unit_number=item["unit_number"],
                question_text_snapshot=item["question_text"],
                selected_option=item["selected_option"],
                correct_option_snapshot=item["correct_option"],
                is_correct=item["is_correct"],
                marks_awarded=item["marks_awarded"],
                max_marks=item["max_marks"],
                ai_feedback=eval_result["mcq_feedback_map"].get(item["id"], item["explanation"]),
            )
        )

    for item in desc_review_items:
        df = eval_result["descriptive_feedback_map"][item["id"]]
        combined_feedback = df["feedback"]
        if df.get("summary_answer"):
            combined_feedback = (
                f"{df['feedback']}\n\nAI Summarized Ideal Answer:\n{df['summary_answer']}"
            )
        answer_objects.append(
            AttemptAnswer(
                attempt=attempt,
                descriptive_question=item["obj"],
                question_kind="descriptive",
                unit_number=item["unit_number"],
                question_text_snapshot=item["question_text"],
                written_answer=item["written_answer"],
                is_correct=df["marks_awarded"] >= (item["max_marks"] * 0.6),
                marks_awarded=df["marks_awarded"],
                max_marks=float(item["max_marks"]),
                ai_feedback=combined_feedback,
            )
        )

    AttemptAnswer.objects.bulk_create(answer_objects)

    return Response(QuizAttemptDetailSerializer(attempt).data, status=status.HTTP_201_CREATED)


@api_view(["GET"])
def attempt_detail(request, attempt_id):
    attempt = get_object_or_404(
        QuizAttempt.objects.select_related("student", "quiz", "subject").prefetch_related(
            "answers", "answers__question", "answers__descriptive_question"
        ),
        id=attempt_id,
    )
    return Response(QuizAttemptDetailSerializer(attempt).data)


@api_view(["GET", "POST"])
def student_profile(request):
    if request.method == "GET":
        student_key = request.GET.get("student_key", "guest-student").strip()
        profile = _get_or_create_student(student_key)
        return Response(StudentProfileSerializer(profile).data)

    data = request.data or {}
    student_key = str(data.get("student_key") or "guest-student").strip()
    profile = _get_or_create_student(
        student_key=student_key,
        name=str(data.get("name") or "Guest Student"),
        roll_no=str(data.get("roll_no") or ""),
        college_code=str(data.get("college_code") or "GNITC"),
        branch_code=str(data.get("branch_code") or "CSE"),
        semester_number=int(data.get("semester_number") or 5),
    )
    # Explicitly allow clearing roll_no if sent empty
    if "roll_no" in data:
        profile.roll_no = str(data.get("roll_no") or "").strip()[:40]
        profile.save(update_fields=["roll_no", "updated_at"])
    return Response(StudentProfileSerializer(profile).data)


@api_view(["GET"])
def student_dashboard(request):
    student_key = request.GET.get("student_key", "").strip()
    college_code = request.GET.get("college_code", "").strip()
    branch_code = request.GET.get("branch_code", "").strip()
    semester_number = request.GET.get("semester_number", "").strip()
    subject_id = request.GET.get("subject_id", "").strip()

    qs = QuizAttempt.objects.select_related("student", "quiz", "subject").prefetch_related(
        "answers"
    )
    if student_key and student_key != "ALL":
        qs = qs.filter(student__student_key=student_key)
    if college_code:
        qs = qs.filter(college_code__iexact=college_code)
    if branch_code:
        qs = qs.filter(branch_code__iexact=branch_code)
    if semester_number.isdigit():
        qs = qs.filter(semester_number=int(semester_number))
    if subject_id.isdigit():
        qs = qs.filter(subject_id=int(subject_id))

    attempts = list(qs.order_by("-submitted_at"))
    total_attempts = len(attempts)

    if total_attempts == 0:
        return Response(
            {
                "kpis": {
                    "total_attempts": 0,
                    "average_percentage": 0.0,
                    "pass_rate": 0.0,
                    "estimated_sgpa": 0.0,
                    "estimated_grade": "—",
                    "total_questions_practiced": 0,
                    "total_time_minutes": 0.0,
                    "best_subject": None,
                    "weakest_subject": None,
                },
                "trend": [],
                "subject_performance": [],
                "unit_performance": [],
                "type_breakdown": [
                    {"name": "Active Quizzes", "attempts": 0, "avg_score": 0},
                    {"name": "Subject Exams", "attempts": 0, "avg_score": 0},
                ],
                "grade_distribution": [],
                "recent_attempts": [],
            }
        )

    avg_pct = round(sum(a.percentage for a in attempts) / total_attempts, 1)
    passed_count = sum(1 for a in attempts if a.passed)
    pass_rate = round(passed_count / total_attempts * 100.0, 1)
    total_time_min = round(sum(a.time_taken_seconds for a in attempts) / 60.0, 1)
    est_grade, _, _ = compute_r22_grade(avg_pct)

    # Subject-wise aggregation
    subj_map = defaultdict(
        lambda: {
            "subject_id": None,
            "subject_name": "",
            "subject_code": "",
            "credits": 3.0,
            "scores": [],
            "best": 0.0,
            "attempts": 0,
            "passed": 0,
            "best_gp": 0,
        }
    )
    unit_map = defaultdict(lambda: {"unit_number": 0, "scored": 0.0, "max": 0.0, "questions": 0})
    type_map = {"quiz": [], "exam": []}
    grade_counts = defaultdict(int)
    total_questions_practiced = 0

    for a in attempts:
        s = subj_map[a.subject_id]
        s["subject_id"] = a.subject_id
        s["subject_name"] = a.subject.name
        s["subject_code"] = a.subject.code
        s["credits"] = float(a.subject.credits)
        s["scores"].append(a.percentage)
        s["attempts"] += 1
        if a.passed:
            s["passed"] += 1
        if a.percentage > s["best"]:
            s["best"] = a.percentage
            s["best_gp"] = a.grade_points

        type_map.setdefault(a.attempt_type, []).append(a.percentage)
        grade_counts[a.grade] += 1

        for ans in a.answers.all():
            total_questions_practiced += 1
            u = unit_map[ans.unit_number]
            u["unit_number"] = ans.unit_number
            u["scored"] += ans.marks_awarded
            u["max"] += ans.max_marks
            u["questions"] += 1

    subject_performance = []
    weighted_gp_sum = 0.0
    total_credits = 0.0
    for s in subj_map.values():
        avg_s = round(sum(s["scores"]) / len(s["scores"]), 1)
        g_label, g_pts, _ = compute_r22_grade(avg_s)
        weighted_gp_sum += s["credits"] * g_pts
        total_credits += s["credits"]
        subject_performance.append(
            {
                "subject_id": s["subject_id"],
                "subject_name": s["subject_name"],
                "subject_code": s["subject_code"],
                "average_score": avg_s,
                "best_score": round(s["best"], 1),
                "attempts": s["attempts"],
                "pass_rate": round(s["passed"] / s["attempts"] * 100.0, 1),
                "grade": g_label,
                "credits": s["credits"],
            }
        )
    subject_performance.sort(key=lambda x: x["average_score"], reverse=True)
    estimated_sgpa = round(weighted_gp_sum / total_credits, 2) if total_credits > 0 else 0.0

    best_subject = subject_performance[0] if subject_performance else None
    weakest_subject = subject_performance[-1] if subject_performance else None

    unit_performance = []
    for u_num in sorted(unit_map.keys()):
        u = unit_map[u_num]
        pct = round((u["scored"] / u["max"] * 100.0) if u["max"] > 0 else 0.0, 1)
        unit_performance.append(
            {
                "unit": f"Unit {u_num}",
                "unit_number": u_num,
                "accuracy": pct,
                "questions": u["questions"],
            }
        )

    # Trend in chronological order (last 15 attempts)
    chrono = list(reversed(attempts[:15]))
    trend = [
        {
            "id": a.id,
            "label": a.subject.code[-4:] + " " + a.submitted_at.strftime("%d %b"),
            "full_title": f"{a.subject.name} — {a.quiz.title}",
            "percentage": a.percentage,
            "grade": a.grade,
            "type": a.attempt_type,
        }
        for a in chrono
    ]

    type_breakdown = [
        {
            "name": "Active Quizzes",
            "attempts": len(type_map.get("quiz", [])),
            "avg_score": round(sum(type_map["quiz"]) / len(type_map["quiz"]), 1)
            if type_map.get("quiz")
            else 0.0,
        },
        {
            "name": "Subject Exams",
            "attempts": len(type_map.get("exam", [])),
            "avg_score": round(sum(type_map["exam"]) / len(type_map["exam"]), 1)
            if type_map.get("exam")
            else 0.0,
        },
    ]

    grade_order = ["O", "A+", "A", "B+", "B", "C", "F"]
    grade_distribution = [
        {"grade": g, "count": grade_counts[g]} for g in grade_order if grade_counts.get(g)
    ]

    return Response(
        {
            "kpis": {
                "total_attempts": total_attempts,
                "average_percentage": avg_pct,
                "pass_rate": pass_rate,
                "estimated_sgpa": estimated_sgpa,
                "estimated_grade": est_grade,
                "total_questions_practiced": total_questions_practiced,
                "total_time_minutes": total_time_min,
                "best_subject": best_subject,
                "weakest_subject": weakest_subject,
            },
            "trend": trend,
            "subject_performance": subject_performance,
            "unit_performance": unit_performance,
            "type_breakdown": type_breakdown,
            "grade_distribution": grade_distribution,
            "recent_attempts": QuizAttemptListSerializer(attempts[:20], many=True).data,
        }
    )


@api_view(["POST"])
def dashboard_ai_advice(request):
    metrics = request.data or {}
    advice, provider = generate_dashboard_advice(metrics)
    return Response(
        {
            "advice": advice,
            "provider": provider,
            "provider_label": (
                f"Powered by Gemini AI ({settings.GEMINI_MODEL})"
                if provider == "gemini"
                else "Smart Local Mentor (Set GEMINI_API_KEY for live Gemini AI)"
            ),
        }
    )


@api_view(["POST"])
def chat_with_ai(request):
    data = request.data or {}
    message = str(data.get("message") or "").strip()
    if not message:
        return Response({"error": "Message cannot be empty."}, status=status.HTTP_400_BAD_REQUEST)

    session_id = str(data.get("session_id") or "default-session").strip()[:110]
    student_key = str(data.get("student_key") or "guest-student").strip()
    context = data.get("context") or {}

    # Enrich syllabus context if subject_id is provided
    subject_id = context.get("subject_id")
    if subject_id:
        try:
            subj = Subject.objects.prefetch_related("units").get(id=int(subject_id))
            context["subject_name"] = subj.name
            context["subject_code"] = subj.code
            context["branch_code"] = subj.branch.code
            context["semester_number"] = subj.semester.number
            context["syllabus_brief"] = "\n".join(
                f"Unit {u.unit_number} ({u.title}): {u.topics}" for u in subj.units.all()
            )
        except Exception:
            pass

    student = _get_or_create_student(student_key)
    recent_msgs = list(
        ChatMessage.objects.filter(session_id=session_id).order_by("-created_at")[:8]
    )
    history = [{"role": m.role, "content": m.content} for m in reversed(recent_msgs)]

    ChatMessage.objects.create(
        session_id=session_id,
        student=student,
        role="user",
        content=message,
        context_summary=str(context.get("subject_name") or context.get("branch_code") or "")[:240],
        ai_provider="user",
    )

    reply, provider = generate_chat_reply(message=message, context=context, history=history)

    assistant_msg = ChatMessage.objects.create(
        session_id=session_id,
        student=student,
        role="assistant",
        content=reply,
        context_summary=str(context.get("subject_name") or context.get("branch_code") or "")[:240],
        ai_provider=provider,
    )

    return Response(
        {
            "reply": ChatMessageSerializer(assistant_msg).data,
            "provider": provider,
            "gemini_configured": is_gemini_configured(),
        }
    )


@api_view(["GET"])
def chat_history(request):
    session_id = request.GET.get("session_id", "default-session").strip()
    msgs = ChatMessage.objects.filter(session_id=session_id).order_by("created_at")[:40]
    return Response(
        {
            "messages": ChatMessageSerializer(msgs, many=True).data,
            "gemini_configured": is_gemini_configured(),
            "gemini_model": settings.GEMINI_MODEL,
        }
    )
