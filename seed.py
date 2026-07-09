import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'onlinecourse.settings')
django.setup()

from course.models import Course, Lesson, Question, Choice

# Create course
c = Course.objects.create(
    name="Introduction to Cloud Development with Django",
    description="Learn the fundamentals of web application development using the powerful Python-based Django framework. This course covers models, views, templates, forms, and admin customization, ending with a comprehensive quiz."
)

# Create lesson
l1 = Lesson.objects.create(
    title="Getting Started with Django Models",
    course=c
)

# Create quiz questions
q1 = Question.objects.create(
    question_text="Which of the following is used to define database tables in Django?",
    lesson=l1
)
Choice.objects.create(question=q1, choice_text="Django Views", is_correct=False)
Choice.objects.create(question=q1, choice_text="Django Models", is_correct=True)
Choice.objects.create(question=q1, choice_text="Django Templates", is_correct=False)
Choice.objects.create(question=q1, choice_text="Django Urls", is_correct=False)

q2 = Question.objects.create(
    question_text="What is the default database engine configured when you start a new Django project?",
    lesson=l1
)
Choice.objects.create(question=q2, choice_text="PostgreSQL", is_correct=False)
Choice.objects.create(question=q2, choice_text="MySQL", is_correct=False)
Choice.objects.create(question=q2, choice_text="SQLite", is_correct=True)
Choice.objects.create(question=q2, choice_text="MongoDB", is_correct=False)

print("Mock data seeded successfully!")
