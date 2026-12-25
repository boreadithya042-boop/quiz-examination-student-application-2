from django.db import models


class College(models.Model):
    code = models.CharField(max_length=24, unique=True)
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=160)
    description = models.CharField(max_length=300, blank=True)
    icon = models.CharField(max_length=16, default="🏛️")
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "code"]

    def __str__(self):
        return f"{self.code} — {self.location}"


class Branch(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=160)
    short_desc = models.CharField(max_length=240, blank=True)
    icon = models.CharField(max_length=16, default="💻")
    accent_color = models.CharField(max_length=20, default="#2563EB")
    colleges = models.ManyToManyField(College, related_name="branches", blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "code"]
        verbose_name_plural = "Branches"

    def __str__(self):
        return f"{self.code} ({self.name})"


class Semester(models.Model):
    COLOR_CHOICES = [
        ("green", "Green"),
        ("blue", "Blue"),
        ("orange", "Orange"),
        ("pink", "Pink"),
    ]
    number = models.PositiveSmallIntegerField(unique=True)
    year_label = models.CharField(max_length=24)  # e.g. 1ST YEAR
    label = models.CharField(max_length=32)       # e.g. Semester 1
    r22_tag = models.CharField(max_length=16, blank=True)  # e.g. I-I, III-I
    color_key = models.CharField(max_length=16, choices=COLOR_CHOICES, default="green")

    class Meta:
        ordering = ["number"]

    def __str__(self):
        return f"{self.label} ({self.r22_tag})"


class Subject(models.Model):
    TYPE_CHOICES = [
        ("Core", "Professional Core"),
        ("PE", "Professional Elective"),
        ("OE", "Open Elective"),
        ("BS", "Basic Science"),
        ("ES", "Engineering Science"),
        ("HS", "Humanities & Social Sciences"),
        ("MC", "Mandatory Course"),
    ]
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="subjects")
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name="subjects")
    code = models.CharField(max_length=32)
    r22_ref_code = models.CharField(max_length=32, blank=True)
    name = models.CharField(max_length=160)
    credits = models.DecimalField(max_digits=3, decimal_places=1, default=3.0)
    subject_type = models.CharField(max_length=8, choices=TYPE_CHOICES, default="Core")
    icon = models.CharField(max_length=16, default="📘")
    accent_color = models.CharField(max_length=20, default="#3B82F6")
    description = models.TextField(blank=True)
    textbooks = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["semester__number", "order", "code"]
        unique_together = ("branch", "semester", "code")

    def __str__(self):
        return f"{self.branch.code} Sem {self.semester.number} — {self.name} ({self.code})"


class SyllabusUnit(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="units")
    unit_number = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=200)
    topics = models.TextField()
    key_concepts = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ["unit_number"]
        unique_together = ("subject", "unit_number")

    def __str__(self):
        return f"{self.subject.code} Unit {self.unit_number}: {self.title}"


class Quiz(models.Model):
    QUIZ_TYPES = [
        ("quiz", "Active Quiz"),
        ("exam", "Subject Examination"),
    ]
    DIFFICULTIES = [
        ("Easy", "Easy"),
        ("Medium", "Medium"),
        ("Hard", "Hard"),
    ]
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="quizzes")
    title = models.CharField(max_length=180)
    quiz_type = models.CharField(max_length=12, choices=QUIZ_TYPES, default="quiz")
    unit_number = models.PositiveSmallIntegerField(null=True, blank=True)
    description = models.TextField(blank=True)
    duration_minutes = models.PositiveSmallIntegerField(default=15)
    difficulty = models.CharField(max_length=12, choices=DIFFICULTIES, default="Medium")
    passing_percentage = models.PositiveSmallIntegerField(default=40)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["quiz_type", "unit_number", "id"]
        verbose_name_plural = "Quizzes"

    def __str__(self):
        return f"{self.subject.code} — {self.title} ({self.quiz_type})"

    @property
    def total_marks(self):
        mcq_sum = sum(q.marks for q in self.questions.all())
        desc_sum = sum(d.marks for d in self.descriptive_questions.all())
        return mcq_sum + desc_sum


class Question(models.Model):
    OPTIONS = [("A", "A"), ("B", "B"), ("C", "C"), ("D", "D")]
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="mcq_questions")
    unit_number = models.PositiveSmallIntegerField(default=1)
    question_text = models.TextField()
    option_a = models.CharField(max_length=400)
    option_b = models.CharField(max_length=400)
    option_c = models.CharField(max_length=400)
    option_d = models.CharField(max_length=400)
    correct_option = models.CharField(max_length=1, choices=OPTIONS)
    explanation = models.TextField()
    marks = models.PositiveSmallIntegerField(default=1)
    difficulty = models.CharField(max_length=12, default="Medium")
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"[{self.subject.code} U{self.unit_number}] {self.question_text[:60]}"


class DescriptiveQuestion(models.Model):
    quiz = models.ForeignKey(
        Quiz, on_delete=models.CASCADE, related_name="descriptive_questions"
    )
    subject = models.ForeignKey(
        Subject, on_delete=models.CASCADE, related_name="descriptive_questions"
    )
    unit_number = models.PositiveSmallIntegerField(default=1)
    question_text = models.TextField()
    model_answer = models.TextField()
    key_points = models.JSONField(default=list, blank=True)
    marks = models.PositiveSmallIntegerField(default=5)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"[{self.subject.code} U{self.unit_number} {self.marks}M] {self.question_text[:55]}"


class QuestionBankItem(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="question_bank")
    unit_number = models.PositiveSmallIntegerField(default=1)
    question_text = models.TextField()
    short_summary_answer = models.TextField()
    marks_weight = models.CharField(max_length=20, default="10 Marks")
    frequency_tag = models.CharField(max_length=24, default="Important")
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["unit_number", "order", "id"]

    def __str__(self):
        return f"[{self.subject.code} QB U{self.unit_number}] {self.question_text[:55]}"


class StudentProfile(models.Model):
    student_key = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=120, default="Guest Student")
    roll_no = models.CharField(max_length=40, blank=True)
    college_code = models.CharField(max_length=24, default="GNITC")
    branch_code = models.CharField(max_length=20, default="CSE")
    semester_number = models.PositiveSmallIntegerField(default=5)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.roll_no or self.student_key})"


class QuizAttempt(models.Model):
    student = models.ForeignKey(
        StudentProfile, on_delete=models.CASCADE, related_name="attempts"
    )
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="attempts")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="attempts")
    college_code = models.CharField(max_length=24, default="GNITC")
    branch_code = models.CharField(max_length=20, default="CSE")
    semester_number = models.PositiveSmallIntegerField(default=5)
    attempt_type = models.CharField(max_length=12, default="quiz")
    mcq_score = models.FloatField(default=0.0)
    mcq_max = models.FloatField(default=0.0)
    descriptive_score = models.FloatField(default=0.0)
    descriptive_max = models.FloatField(default=0.0)
    total_score = models.FloatField(default=0.0)
    max_score = models.FloatField(default=0.0)
    percentage = models.FloatField(default=0.0)
    grade = models.CharField(max_length=4, default="F")
    grade_points = models.PositiveSmallIntegerField(default=0)
    passed = models.BooleanField(default=False)
    time_taken_seconds = models.PositiveIntegerField(default=0)
    ai_summary = models.JSONField(default=dict, blank=True)
    ai_provider = models.CharField(max_length=32, default="local_smart")
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.student.name} | {self.quiz.title} | {self.percentage:.1f}% ({self.grade})"


class AttemptAnswer(models.Model):
    attempt = models.ForeignKey(
        QuizAttempt, on_delete=models.CASCADE, related_name="answers"
    )
    question = models.ForeignKey(Question, on_delete=models.SET_NULL, null=True, blank=True)
    descriptive_question = models.ForeignKey(
        DescriptiveQuestion, on_delete=models.SET_NULL, null=True, blank=True
    )
    question_kind = models.CharField(max_length=16, default="mcq")
    unit_number = models.PositiveSmallIntegerField(default=1)
    question_text_snapshot = models.TextField(blank=True)
    selected_option = models.CharField(max_length=4, blank=True)
    correct_option_snapshot = models.CharField(max_length=4, blank=True)
    written_answer = models.TextField(blank=True)
    is_correct = models.BooleanField(default=False)
    marks_awarded = models.FloatField(default=0.0)
    max_marks = models.FloatField(default=1.0)
    ai_feedback = models.TextField(blank=True)

    class Meta:
        ordering = ["id"]


class ChatMessage(models.Model):
    session_id = models.CharField(max_length=120, db_index=True)
    student = models.ForeignKey(
        StudentProfile, on_delete=models.SET_NULL, null=True, blank=True
    )
    role = models.CharField(max_length=16)  # 'user' or 'assistant'
    content = models.TextField()
    context_summary = models.CharField(max_length=250, blank=True)
    ai_provider = models.CharField(max_length=32, default="local_smart")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
