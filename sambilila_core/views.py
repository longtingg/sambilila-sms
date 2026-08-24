from django.contrib.auth.decorators import login_required
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Count
from django.shortcuts import redirect, render
from django.utils import timezone

from accounts.models import AuditLog
from announcements.models import Announcement, Notification
from attendance.models import DailyAttendance
from courses.models import Class, Subject
from fees.models import FeeBalance, FeePayment
from grades.models import Grade
from library.models import Book, BookBorrowing
from students.models import Student
from teachers.models import Teacher


def home_redirect(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    quotes = [
        {
            'kind': 'Zambian reflection',
            'quote': 'Today I can stand here as President of this country. How can we thank this country called Zambia! See what education can do! See what anyone of us can become!',
            'attribution': 'President Hakainde Hichilema',
            'source': 'Official State House address, 2025',
            'source_url': 'https://www.sh.gov.zm/president-hichilema-tells-his-story-see-what-education-can-do/',
        },
        {
            'kind': 'Zambian reflection',
            'quote': 'Rain or no rain, we went to school.',
            'attribution': 'President Hakainde Hichilema',
            'source': 'Personal reflection shared at the 2025 Zambian Man of the Year awards',
            'source_url': 'https://www.sh.gov.zm/president-hichilema-tells-his-story-see-what-education-can-do/',
        },
        {
            'kind': 'African proverb',
            'quote': 'If you want to go fast, go alone. If you want to go far, go together.',
            'attribution': 'Widely shared African proverb',
            'source': 'A reminder that learning is a community practice.',
            'source_url': 'https://en.wikipedia.org/wiki/African_proverbs',
        },
        {
            'kind': 'Asian proverb',
            'quote': 'A journey of a thousand miles begins with a single step.',
            'attribution': 'Traditional Chinese proverb, commonly attributed to Laozi',
            'source': 'A small step in learning is still movement.',
            'source_url': 'https://en.wikipedia.org/wiki/A_journey_of_a_thousand_miles_begins_with_a_single_step',
        },
        {
            'kind': 'Sambilila voice',
            'quote': 'A curious mind is a seed. Give it patience, books, and a place to grow.',
            'attribution': 'Sambilila editorial',
            'source': 'For every learner who keeps asking one more question.',
            'source_url': '',
        },
        {
            'kind': 'Sambilila voice',
            'quote': 'Education is not a race to the front; it is a bridge we build so more people can cross.',
            'attribution': 'Sambilila editorial',
            'source': 'Learning becomes powerful when it is shared.',
            'source_url': '',
        },
    ]
    return render(request, 'core/home.html', {'quotes': quotes})


def _related_or_none(user, relation_name):
    try:
        return getattr(user, relation_name)
    except ObjectDoesNotExist:
        return None


@login_required
def dashboard(request):
    user = request.user
    today = timezone.localdate()
    unread = Notification.objects.filter(user=user, is_read=False)
    context = {
        'today': today,
        'notifications': unread[:5],
        'unread_count': unread.count(),
        'announcements': Announcement.objects.filter(is_published=True).select_related('author', 'target_class')[:5],
    }

    if user.role == 'admin':
        attendance_today = DailyAttendance.objects.filter(date=today)
        context.update({
            'total_students': Student.objects.filter(is_active=True).count(),
            'total_teachers': Teacher.objects.filter(is_active=True).count(),
            'total_classes': Class.objects.filter(is_active=True).count(),
            'total_subjects': Subject.objects.filter(is_active=True).count(),
            'total_books': Book.objects.count(),
            'books_borrowed': BookBorrowing.objects.filter(is_returned=False).count(),
            'present_today': attendance_today.filter(is_present=True).count(),
            'today_attendance_total': attendance_today.count(),
            'recent_payments': FeePayment.objects.filter(status='COMPLETED').select_related('student__user').order_by('-payment_date')[:5],
            'recent_activities': AuditLog.objects.select_related('user').all()[:8],
        })
        template = 'core/admin_dashboard.html'

    elif user.role == 'teacher':
        teacher = _related_or_none(user, 'teacher_profile')
        my_classes = user.managed_classes.filter(is_active=True)
        my_subjects = user.teaching_subjects.filter(is_active=True).select_related('class_obj', 'subject')
        taught_class_ids = my_classes.values_list('id', flat=True)
        context.update({
            'teacher': teacher,
            'my_classes': my_classes,
            'my_subjects': my_subjects,
            'class_count': my_classes.count(),
            'subject_count': my_subjects.count(),
            'student_count': Student.objects.filter(current_class_id__in=taught_class_ids, is_active=True).count(),
            'recent_grades': Grade.objects.filter(teacher=user).select_related('student__user', 'subject').order_by('-date_recorded')[:5],
            'today_attendance': DailyAttendance.objects.filter(date=today, class_obj__in=taught_class_ids),
        })
        template = 'core/teacher_dashboard.html'

    else:
        student = _related_or_none(user, 'student_profile')
        context.update({'student': student, 'fee_balances': [], 'borrowed_books': [], 'recent_grades': []})
        if student:
            if student.current_class:
                context['my_class'] = student.current_class
                context['my_subjects'] = student.current_class.class_subjects.filter(is_active=True).select_related('subject')
            total_days = DailyAttendance.objects.filter(student=student).count()
            present_days = DailyAttendance.objects.filter(student=student, is_present=True).count()
            context.update({
                'attendance_percentage': round((present_days / total_days * 100), 1) if total_days else 0,
                'total_days': total_days,
                'present_days': present_days,
                'recent_grades': Grade.objects.filter(student=student).select_related('subject').order_by('-date_recorded')[:5],
                'fee_balances': FeeBalance.objects.filter(student=student).select_related('fee_structure'),
                'borrowed_books': BookBorrowing.objects.filter(borrower=student, is_returned=False).select_related('book'),
            })
        else:
            context.update({'attendance_percentage': 0, 'total_days': 0, 'present_days': 0})
        template = 'core/student_dashboard.html'

    return render(request, template, context)


def custom_403(request, exception):
    return render(request, 'errors/403.html', status=403)


def custom_404(request, exception):
    return render(request, 'errors/404.html', status=404)


def custom_500(request):
    return render(request, 'errors/500.html', status=500)
