from django.contrib import admin

from .models import (
    AttemptAnswer,
    Branch,
    ChatMessage,
    College,
    DescriptiveQuestion,
    Question,
    QuestionBankItem,
    Quiz,
    QuizAttempt,
    Semester,
    StudentProfile,
    Subject,
    SyllabusUnit,
)


@admin.register(College)
class CollegeAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "location", "is_active", "order")
    ordering = ("order",)


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "order")
    filter_horizontal = ("colleges",)


@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ("number", "year_label", "label", "r22_tag", "color_key")


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "branch", "semester", "credits", "subject_type")
    list_filter = ("branch", "semester", "subject_type")
    search_fields = ("code", "name", "r22_ref_code")


admin.site.register(SyllabusUnit)
admin.site.register(Quiz)
admin.site.register(Question)
admin.site.register(DescriptiveQuestion)
admin.site.register(QuestionBankItem)
admin.site.register(StudentProfile)
admin.site.register(QuizAttempt)
admin.site.register(AttemptAnswer)
admin.site.register(ChatMessage)
