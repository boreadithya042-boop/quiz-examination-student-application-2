from django.core.management.base import BaseCommand

from exam_api.seed_data import seed_all


class Command(BaseCommand):
    help = "Seed colleges, branches, 8 semesters, JNTU R22 subjects, syllabi, active quizzes, exams, and demo analytics."

    def handle(self, *args, **options):
        summary = seed_all()
        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded JNTU R22 Portal successfully: {summary}"
            )
        )
