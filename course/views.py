from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.urls import reverse
from .models import Course, Lesson, Question, Choice, Submission, Enrollment

def course_list(request):
    courses = Course.objects.all()
    user = request.user
    for course in courses:
        course.is_enrolled = False
        if user.is_authenticated:
            course.is_enrolled = Enrollment.objects.filter(user=user, course=course).exists()
    return render(request, 'course/course_list.html', {'courses': courses})

def course_details(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    lessons = Lesson.objects.filter(course=course)
    user = request.user
    is_enrolled = False
    if user.is_authenticated:
        is_enrolled = Enrollment.objects.filter(user=user, course=course).exists()
    
    return render(request, 'course/course_details_bootstrap.html', {
        'course': course,
        'lessons': lessons,
        'is_enrolled': is_enrolled
    })

@login_required
def enroll(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    user = request.user
    is_enrolled = Enrollment.objects.filter(user=user, course=course).exists()
    if not is_enrolled:
        Enrollment.objects.create(user=user, course=course, mode='honor')
    return redirect('course:course_details', course_id=course.id)

@login_required
def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    user = request.user
    # Ensure enrollment exists
    enrollment, created = Enrollment.objects.get_or_create(user=user, course=course, defaults={'mode': 'honor'})
    submission = Submission.objects.create(enrollment=enrollment)
    
    selected_choices = []
    # Collect all choices submitted from the exam form
    for key in request.POST:
        if key.startswith('choice_'):
            try:
                choice_id = int(request.POST[key])
                choice = Choice.objects.get(id=choice_id)
                selected_choices.append(choice)
            except (ValueError, Choice.DoesNotExist):
                pass
                
    submission.choices.set(selected_choices)
    return redirect('course:show_exam_result', course_id=course.id, submission_id=submission.id)

@login_required
def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)
    
    selected_choices = submission.choices.all()
    selected_ids = [choice.id for choice in selected_choices]
    
    total_score = 0
    possible_score = 0
    
    questions = Question.objects.filter(lesson__course=course)
    
    for question in questions:
        possible_score += question.grade
        # Filter selected choices for this specific question
        q_selected_ids = [c.id for c in selected_choices if c.question == question]
        if question.is_get_score(q_selected_ids):
            total_score += question.grade
            
    score = (total_score / possible_score * 100) if possible_score > 0 else 0
    passed = score >= 80  # Passing threshold is 80%
    
    lessons = Lesson.objects.filter(course=course)
    
    context = {
        'course': course,
        'lessons': lessons,
        'submission': submission,
        'total_score': total_score,
        'possible_score': possible_score,
        'score': score,
        'passed': passed,
    }
    return render(request, 'course/exam_result_bootstrap.html', context)
