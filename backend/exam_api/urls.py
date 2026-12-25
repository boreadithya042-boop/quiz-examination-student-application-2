from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.health_check, name="health"),
    path("colleges/", views.list_colleges, name="colleges"),
    path(
        "colleges/<str:college_code>/branches/",
        views.list_branches,
        name="branches",
    ),
    path(
        "colleges/<str:college_code>/branches/<str:branch_code>/semesters/",
        views.list_semesters,
        name="semesters",
    ),
    path(
        "colleges/<str:college_code>/branches/<str:branch_code>/semesters/<int:semester_number>/subjects/",
        views.list_subjects,
        name="subjects",
    ),
    path("subjects/<int:subject_id>/", views.subject_detail, name="subject-detail"),
    path("quizzes/<int:quiz_id>/", views.quiz_detail, name="quiz-detail"),
    path("quizzes/<int:quiz_id>/submit/", views.submit_quiz, name="quiz-submit"),
    path("attempts/<int:attempt_id>/", views.attempt_detail, name="attempt-detail"),
    path("students/profile/", views.student_profile, name="student-profile"),
    path("dashboard/", views.student_dashboard, name="dashboard"),
    path("dashboard/ai-advice/", views.dashboard_ai_advice, name="dashboard-ai-advice"),
    path("chat/", views.chat_with_ai, name="chat"),
    path("chat/history/", views.chat_history, name="chat-history"),
]
