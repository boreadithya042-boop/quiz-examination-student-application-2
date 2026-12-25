from rest_framework import serializers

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


class CollegeSerializer(serializers.ModelSerializer):
    branch_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = College
        fields = ["id", "code", "name", "location", "description", "icon", "is_active", "branch_count"]


class BranchSerializer(serializers.ModelSerializer):
    subject_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Branch
        fields = ["id", "code", "name", "short_desc", "icon", "accent_color", "subject_count"]


class SemesterSerializer(serializers.ModelSerializer):
    subject_count = serializers.IntegerField(read_only=True, default=0)
    quiz_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Semester
        fields = ["id", "number", "year_label", "label", "r22_tag", "color_key", "subject_count", "quiz_count"]


class SubjectListSerializer(serializers.ModelSerializer):
    branch_code = serializers.CharField(source="branch.code", read_only=True)
    semester_number = serializers.IntegerField(source="semester.number", read_only=True)
    question_count = serializers.IntegerField(read_only=True, default=0)
    quiz_count = serializers.IntegerField(read_only=True, default=0)
    exam_count = serializers.IntegerField(read_only=True, default=0)
    unit_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Subject
        fields = [
            "id",
            "code",
            "r22_ref_code",
            "name",
            "branch_code",
            "semester_number",
            "credits",
            "subject_type",
            "icon",
            "accent_color",
            "description",
            "question_count",
            "quiz_count",
            "exam_count",
            "unit_count",
        ]


class SyllabusUnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = SyllabusUnit
        fields = ["id", "unit_number", "title", "topics", "key_concepts"]


class QuestionBankItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionBankItem
        fields = [
            "id",
            "unit_number",
            "question_text",
            "short_summary_answer",
            "marks_weight",
            "frequency_tag",
        ]


class QuizSummarySerializer(serializers.ModelSerializer):
    mcq_count = serializers.SerializerMethodField()
    descriptive_count = serializers.SerializerMethodField()
    total_marks = serializers.SerializerMethodField()

    class Meta:
        model = Quiz
        fields = [
            "id",
            "title",
            "quiz_type",
            "unit_number",
            "description",
            "duration_minutes",
            "difficulty",
            "passing_percentage",
            "mcq_count",
            "descriptive_count",
            "total_marks",
        ]

    def get_mcq_count(self, obj):
        return obj.questions.count()

    def get_descriptive_count(self, obj):
        return obj.descriptive_questions.count()

    def get_total_marks(self, obj):
        return obj.total_marks


class QuestionPublicSerializer(serializers.ModelSerializer):
    """Public serializer — intentionally hides correct_option & explanation during active attempt."""

    class Meta:
        model = Question
        fields = [
            "id",
            "unit_number",
            "question_text",
            "option_a",
            "option_b",
            "option_c",
            "option_d",
            "marks",
            "difficulty",
        ]


class DescriptiveQuestionPublicSerializer(serializers.ModelSerializer):
    """Public serializer — hides model_answer & key_points during exam attempt."""

    class Meta:
        model = DescriptiveQuestion
        fields = ["id", "unit_number", "question_text", "marks"]


class AttemptAnswerSerializer(serializers.ModelSerializer):
    options = serializers.SerializerMethodField()
    correct_text = serializers.SerializerMethodField()
    model_answer = serializers.SerializerMethodField()
    key_points = serializers.SerializerMethodField()

    class Meta:
        model = AttemptAnswer
        fields = [
            "id",
            "question_kind",
            "unit_number",
            "question_text_snapshot",
            "selected_option",
            "correct_option_snapshot",
            "written_answer",
            "is_correct",
            "marks_awarded",
            "max_marks",
            "ai_feedback",
            "options",
            "correct_text",
            "model_answer",
            "key_points",
        ]

    def get_options(self, obj):
        if obj.question:
            return {
                "A": obj.question.option_a,
                "B": obj.question.option_b,
                "C": obj.question.option_c,
                "D": obj.question.option_d,
            }
        return None

    def get_correct_text(self, obj):
        if obj.question and obj.correct_option_snapshot:
            return getattr(obj.question, f"option_{obj.correct_option_snapshot.lower()}", "")
        return ""

    def get_model_answer(self, obj):
        if obj.descriptive_question:
            return obj.descriptive_question.model_answer
        return ""

    def get_key_points(self, obj):
        if obj.descriptive_question:
            return obj.descriptive_question.key_points or []
        return []


class QuizAttemptDetailSerializer(serializers.ModelSerializer):
    quiz_title = serializers.CharField(source="quiz.title", read_only=True)
    subject_name = serializers.CharField(source="subject.name", read_only=True)
    subject_code = serializers.CharField(source="subject.code", read_only=True)
    student_name = serializers.CharField(source="student.name", read_only=True)
    student_roll_no = serializers.CharField(source="student.roll_no", read_only=True)
    answers = AttemptAnswerSerializer(many=True, read_only=True)

    class Meta:
        model = QuizAttempt
        fields = [
            "id",
            "quiz",
            "quiz_title",
            "subject",
            "subject_name",
            "subject_code",
            "college_code",
            "branch_code",
            "semester_number",
            "attempt_type",
            "student_name",
            "student_roll_no",
            "mcq_score",
            "mcq_max",
            "descriptive_score",
            "descriptive_max",
            "total_score",
            "max_score",
            "percentage",
            "grade",
            "grade_points",
            "passed",
            "time_taken_seconds",
            "ai_summary",
            "ai_provider",
            "submitted_at",
            "answers",
        ]


class QuizAttemptListSerializer(serializers.ModelSerializer):
    quiz_title = serializers.CharField(source="quiz.title", read_only=True)
    subject_name = serializers.CharField(source="subject.name", read_only=True)
    subject_code = serializers.CharField(source="subject.code", read_only=True)
    student_name = serializers.CharField(source="student.name", read_only=True)

    class Meta:
        model = QuizAttempt
        fields = [
            "id",
            "quiz_title",
            "subject",
            "subject_name",
            "subject_code",
            "college_code",
            "branch_code",
            "semester_number",
            "attempt_type",
            "student_name",
            "total_score",
            "max_score",
            "percentage",
            "grade",
            "grade_points",
            "passed",
            "time_taken_seconds",
            "ai_provider",
            "submitted_at",
        ]


class StudentProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        fields = [
            "student_key",
            "name",
            "roll_no",
            "college_code",
            "branch_code",
            "semester_number",
            "updated_at",
        ]


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ["id", "session_id", "role", "content", "ai_provider", "created_at"]
