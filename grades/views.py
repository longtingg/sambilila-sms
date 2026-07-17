from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from accounts.decorators import role_required
from .models import Grade, ReportCard
from .forms import GradeForm, GradeBulkForm
from students.models import Student
from django.db import models as db_models

@login_required
@role_required(['admin','teacher'])
def grade_list(request):
    grades = Grade.objects.all()
    if request.user.role == 'teacher':
        grades = grades.filter(teacher=request.user)
    return render(request, 'grades/grade_list.html', {'grades': grades})

@login_required
@role_required(['admin','teacher'])
def grade_create(request):
    if request.method == 'POST':
        form = GradeForm(request.POST)
        if form.is_valid():
            grade = form.save(commit=False)
            grade.teacher = request.user
            grade.save()
            messages.success(request, 'Grade recorded!')
            return redirect('grades:grade_list')
    else:
        form = GradeForm()
    return render(request, 'grades/grade_form.html', {'form': form})

@login_required
@role_required(['admin','teacher'])
def grade_bulk_create(request):
    if request.method == 'POST':
        form = GradeBulkForm(request.POST)
        if form.is_valid():
            class_obj = form.cleaned_data['class_obj']
            subject = form.cleaned_data['subject']
            term = form.cleaned_data['term']
            grade_type = form.cleaned_data['grade_type']
            students = Student.objects.filter(current_class=class_obj, is_active=True)
            count = 0
            for student in students:
                score_key = f'score_{student.id}'
                if score_key in request.POST:
                    grade = Grade(student=student, subject=subject, class_obj=class_obj, term=term, grade_type=grade_type, teacher=request.user)
                    grade.score = float(request.POST[score_key])
                    grade.remarks = request.POST.get(f'remarks_{student.id}', '')
                    grade.save()
                    count += 1
            messages.success(request, f'{count} grades recorded!')
            return redirect('grades:grade_list')
    else:
        form = GradeBulkForm()
    return render(request, 'grades/grade_bulk_form.html', {'form': form})

@login_required
@role_required(['admin','teacher'])
def grade_update(request, pk):
    grade = get_object_or_404(Grade, pk=pk)
    if request.method == 'POST':
        form = GradeForm(request.POST, instance=grade)
        if form.is_valid():
            form.save()
            messages.success(request, 'Grade updated!')
            return redirect('grades:grade_list')
    else:
        form = GradeForm(instance=grade)
    return render(request, 'grades/grade_form.html', {'form': form})

@login_required
def report_card_view(request, student_id=None):
    if request.user.role == 'student':
        student = request.user.student_profile
    elif student_id:
        student = get_object_or_404(Student, id=student_id)
    else:
        messages.error(request, 'Student not found')
        return redirect('dashboard')
    grades = Grade.objects.filter(student=student)
    return render(request, 'grades/report_card.html', {'student': student, 'grades': grades})
