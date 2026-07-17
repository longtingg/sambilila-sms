from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from accounts.decorators import role_required
from .models import Attendance, DailyAttendance
from .forms import AttendanceForm, AttendanceBulkForm
from students.models import Student
from courses.models import Class

@login_required
@role_required(['admin','teacher'])
def attendance_list(request):
    attendances = Attendance.objects.all()
    if request.user.role == 'teacher':
        attendances = attendances.filter(teacher=request.user)
    return render(request, 'attendance/attendance_list.html', {'attendances': attendances, 'classes': Class.objects.filter(is_active=True)})

@login_required
@role_required(['admin','teacher'])
def attendance_create(request):
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            attendance = form.save(commit=False)
            attendance.teacher = request.user
            attendance.save()
            messages.success(request, 'Attendance recorded!')
            return redirect('attendance:attendance_list')
    else:
        form = AttendanceForm()
    return render(request, 'attendance/attendance_form.html', {'form': form})

@login_required
@role_required(['admin','teacher'])
def attendance_bulk_create(request):
    if request.method == 'POST':
        form = AttendanceBulkForm(request.POST)
        if form.is_valid():
            class_obj = form.cleaned_data['class_obj']
            subject = form.cleaned_data['subject']
            date = form.cleaned_data['date']
            students = Student.objects.filter(current_class=class_obj, is_active=True)
            count = 0
            for student in students:
                status_key = f'status_{student.id}'
                if status_key in request.POST:
                    Attendance.objects.create(student=student, subject=subject, class_obj=class_obj, date=date, status=request.POST[status_key], teacher=request.user)
                    count += 1
            messages.success(request, f'{count} records saved!')
            return redirect('attendance:attendance_list')
    else:
        form = AttendanceBulkForm()
    return render(request, 'attendance/attendance_bulk_form.html', {'form': form})

@login_required
@role_required(['admin','teacher'])
def daily_attendance(request):
    return render(request, 'attendance/daily_attendance.html', {'classes': Class.objects.filter(is_active=True)})

@login_required
def attendance_report(request):
    if request.user.role == 'student':
        student = request.user.student_profile
        attendances = Attendance.objects.filter(student=student)
    else:
        attendances = Attendance.objects.none()
        student = None
    return render(request, 'attendance/attendance_report.html', {'student': student, 'attendances': attendances})
