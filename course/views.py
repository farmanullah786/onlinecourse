from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from .models import Course, Lesson, Question, Choice, Submission

def course_list(request):
    courses = Course.objects.all()
    return render(request, 'course/course_list.html', {'courses': courses})

def course_details(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    lessons = Lesson.objects.filter(course=course)
    return render(request, 'course/course_details_bootstrap.html', {
        'course': course,
        'lessons': lessons
    })

@login_required
def submit(request, question_id):
    question = get_object_or_404(Question, id=question_id)
    if request.method == 'POST':
        choice_id = request.POST.get('choice')
        choice = get_object_or_404(Choice, id=choice_id)
        is_correct = choice.is_correct
        Submission.objects.create(
            user=request.user,
            question=question,
            choice=choice,
            is_correct=is_correct
        )
        return redirect('course:show_exam_result', question_id=question_id)
    return render(request, 'course/submit.html', {'question': question})

@login_required
def show_exam_result(request, question_id):
    question = get_object_or_404(Question, id=question_id)
    submissions = Submission.objects.filter(user=request.user, question=question)
    total = submissions.count()
    correct = submissions.filter(is_correct=True).count()
    score = (correct / total * 100) if total > 0 else 0
    passed = score >= 70

    return render(request, 'course/result.html', {
        'question': question,
        'submissions': submissions,
        'total': total,
        'correct': correct,
        'score': score,
        'passed': passed
    })
