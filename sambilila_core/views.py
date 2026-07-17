from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db import models
from django.utils import timezone
from accounts.models import User
from students.models import Student
from teachers.models import Teacher
from courses.models import Class, Subject
from attendance.models import Attendance, DailyAttendance
from announcements.models import Announcement, Notification
from fees.models import FeePayment
from library.models import Book, BookBorrowing

def home_redirect(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('accounts:login')

@login_required
def dashboard(request):
    context = {}
    user = request.user

    # Notifications
    context['notifications'] = Notification.objects.filter(
        user=user, is_read=False
    )[:5]
    context['unread_count'] = Notification.objects.filter(
        user=user, is_read=False
    ).count()

    # Recent announcements
    context['announcements'] = Announcement.objects.filter(
        is_published=True
    ).order_by('-publish_date')[:5]

    if user.role == 'admin':
        # Admin dashboard stats
        context['total_students'] = Student.objects.filter(is_active=True).count()
        context['total_teachers'] = Teacher.objects.filter(is_active=True).count()
        context['total_classes'] = Class.objects.filter(is_active=True).count()
        context['total_subjects'] = Subject.objects.filter(is_active=True).count()
        context['total_books'] = Book.objects.count()
        context['books_borrowed'] = BookBorrowing.objects.filter(is_returned=False).count()

        # Recent payments
        context['recent_payments'] = FeePayment.objects.filter(
            status='COMPLETED'
        ).order_by('-payment_date')[:5]

        # Today's attendance
        today = timezone.now().date()
        context['today_attendance'] = DailyAttendance.objects.filter(date=today)
        context['present_today'] = context['today_attendance'].filter(is_present=True).count()

        # Recent activities (from audit log)
        from accounts.models import AuditLog
        context['recent_activities'] = AuditLog.objects.all()[:10]

        template = 'core/admin_dashboard.html'

    elif user.role == 'teacher':
        # Teacher dashboard stats
        teacher = user.teacher_profile
        context['teacher'] = teacher
        context['my_classes'] = user.managed_classes.filter(is_active=True)
        context['my_subjects'] = user.teaching_subjects.filter(is_active=True)

        # Classes count
        context['class_count'] = user.managed_classes.filter(is_active=True).count()
        context['subject_count'] = user.teaching_subjects.filter(is_active=True).count()

        # Students taught
        taught_class_ids = user.managed_classes.values_list('id', flat=True)
        context['student_count'] = Student.objects.filter(
            current_class_id__in=taught_class_ids,
            is_active=True
        ).count()

        # Recent grades entered
        from grades.models import Grade
        context['recent_grades'] = Grade.objects.filter(
            teacher=user
        ).order_by('-date_recorded')[:5]

        # Today's classes
        today = timezone.now().date()
        context['today_attendance'] = DailyAttendance.objects.filter(
            date=today,
            class_obj__in=taught_class_ids
        )

        template = 'core/teacher_dashboard.html'

    else:
        # Student dashboard stats
        student = user.student_profile
        context['student'] = student

        if student.current_class:
            context['my_class'] = student.current_class
            context['my_subjects'] = student.current_class.class_subjects.filter(is_active=True)

        # Attendance stats
        total_days = DailyAttendance.objects.filter(student=student).count()
        present_days = DailyAttendance.objects.filter(
            student=student, is_present=True
        ).count()
        context['attendance_percentage'] = (
            (present_days / total_days * 100) if total_days > 0 else 0
        )
        context['total_days'] = total_days
        context['present_days'] = present_days

        # Recent grades
        from grades.models import Grade
        context['recent_grades'] = Grade.objects.filter(
            student=student
        ).order_by('-date_recorded')[:5]

        # Fee status
        from fees.models import FeeBalance
        context['fee_balances'] = FeeBalance.objects.filter(student=student)

        # Borrowed books
        context['borrowed_books'] = BookBorrowing.objects.filter(
            borrower=student,
            is_returned=False
        )

        template = 'core/student_dashboard.html'

    return render(request, template, context)

def custom_403(request, exception):
    return render(request, 'errors/403.html', status=403)

def custom_404(request, exception):
    return render(request, 'errors/404.html', status=404)

def custom_500(request):
    return render(request, 'errors/500.html', status=500)