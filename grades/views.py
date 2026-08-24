from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.views.decorators.http import require_POST
from accounts.decorators import role_required
from .models import Grade, ReportCard
from .forms import GradeForm, GradeBulkForm
from .delivery import DeliveryError, send_email_report_card, send_sms_report_card, send_whatsapp_report_card
from .reporting import build_grade_rows, latest_published_report_card, report_card_average
from students.models import Student
from courses.models import Class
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
@role_required(['admin', 'teacher'])
def report_card_workspace(request):
    if request.user.role == 'teacher':
        classes = Class.objects.filter(class_teacher=request.user, is_active=True).order_by('grade', 'stream', 'section')
    else:
        classes = Class.objects.filter(is_active=True).order_by('grade', 'stream', 'section')
    return render(request, 'grades/report_card_workspace.html', {
        'classes': classes,
        'is_school_admin': request.user.role == 'admin' or request.user.is_superuser,
    })


@login_required
def report_card_view(request, student_id=None):
    if request.user.role == 'student':
        try:
            student = request.user.student_profile
        except Student.DoesNotExist:
            student = None
        if student is None:
            messages.info(request, 'Your student profile is not ready yet. Please contact the school office.')
            return redirect('dashboard')
    elif student_id:
        student = get_object_or_404(Student.objects.select_related('user', 'current_class'), id=student_id)
    else:
        messages.info(request, 'Choose a student to view a report card.')
        return redirect('dashboard')

    report_card = latest_published_report_card(student)
    grade_rows = build_grade_rows(report_card)
    context = {
        'student': student,
        'report_card': report_card,
        'grade_rows': grade_rows,
        'average': report_card_average(report_card, grade_rows),
        'can_send_report': request.user.role in {'admin', 'teacher'} or request.user.is_superuser,
    }
    return render(request, 'grades/report_card.html', context)


@login_required
@role_required(['admin', 'teacher'])
@require_POST
def send_report_card(request, student_id, channel):
    if channel not in {'email', 'whatsapp', 'sms'}:
        raise PermissionDenied('Unsupported report-card delivery channel.')

    student = get_object_or_404(Student.objects.select_related('user', 'current_class'), id=student_id)
    if request.user.role == 'teacher':
        if not student.current_class or student.current_class.class_teacher_id != request.user.id:
            raise PermissionDenied('Only the assigned grade teacher can send this report card.')

    report_card = latest_published_report_card(student)
    if report_card is None:
        messages.warning(request, 'No published report card is available yet. Please contact the grade teacher.')
        return redirect('grades:report_card', student_id=student.id)

    senders = {
        'email': send_email_report_card,
        'whatsapp': send_whatsapp_report_card,
        'sms': send_sms_report_card,
    }
    try:
        recipient = senders[channel](report_card)
    except DeliveryError as exc:
        messages.error(request, str(exc))
        return redirect('grades:report_card', student_id=student.id)

    labels = {'email': 'email', 'whatsapp': 'WhatsApp', 'sms': 'SMS'}
    messages.success(request, f'Report card sent by {labels[channel]} to {recipient}.')
    return redirect('grades:report_card', student_id=student.id)
