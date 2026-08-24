from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils.text import slugify
from django.views.decorators.http import require_GET

from accounts.decorators import role_required
from courses.models import Class
from grades.models import ReportCard
from students.models import Student
from .pdf_documents import build_class_list_pdf, build_report_card_pdf


def _is_admin(request):
    return request.user.is_superuser or request.user.role == 'admin'


def _staff_class(request, class_id):
    class_obj = get_object_or_404(Class.objects.filter(is_active=True), id=class_id)
    if _is_admin(request):
        return class_obj
    if request.user.role == 'teacher' and class_obj.class_teacher_id == request.user.id:
        return class_obj
    raise PermissionDenied('Teachers can download documents only for their assigned class.')


def _pdf_response(content, filename):
    response = HttpResponse(content, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    response['X-Content-Type-Options'] = 'nosniff'
    return response


@require_GET
@role_required(['admin', 'teacher'])
def report_card_pdf(request, student_id):
    student = get_object_or_404(Student.objects.select_related('user', 'current_class'), id=student_id)
    if not _is_admin(request):
        if request.user.role != 'teacher' or not student.current_class or student.current_class.class_teacher_id != request.user.id:
            raise PermissionDenied('Teachers can download report cards only for their assigned class.')
    report_card = ReportCard.objects.filter(student=student, is_published=True).select_related('student__user', 'class_obj').order_by('-year', '-term', '-updated_at').first()
    pdf = build_report_card_pdf([report_card] if report_card else [], title=f'Report Card · {student.user.get_full_name()}')
    filename = f'report-card-{slugify(student.user.get_full_name()) or student.student_id}.pdf'
    return _pdf_response(pdf, filename)


@require_GET
@role_required(['admin', 'teacher'])
def report_cards_pdf(request, class_id=None):
    if class_id is None and not _is_admin(request):
        raise PermissionDenied('Only school administrators can download whole-school report cards.')
    class_obj = _staff_class(request, class_id) if class_id is not None else None
    cards = ReportCard.objects.filter(is_published=True).select_related('student__user', 'class_obj').order_by('class_obj__grade', 'class_obj__stream', 'student__student_id')
    if class_obj:
        cards = cards.filter(class_obj=class_obj)
        title = f'Report Cards · {class_obj.get_full_name()}'
        filename = f'report-cards-{slugify(class_obj.get_full_name())}.pdf'
    else:
        title = 'Whole-School Report Cards'
        filename = 'sambilila-core-whole-school-report-cards.pdf'
    pdf = build_report_card_pdf(list(cards), title=title)
    return _pdf_response(pdf, filename)


@require_GET
@role_required(['admin', 'teacher'])
def class_list_pdf(request, class_id=None):
    if class_id is None and not _is_admin(request):
        raise PermissionDenied('Only school administrators can download the whole-school class list.')
    if class_id is not None:
        classes = [_staff_class(request, class_id)]
        title = f'Class List · {classes[0].get_full_name()}'
        filename = f'class-list-{slugify(classes[0].get_full_name())}.pdf'
    else:
        classes = list(Class.objects.filter(is_active=True).prefetch_related('students__user').order_by('grade', 'stream', 'section'))
        title = 'Whole-School Class List'
        filename = 'sambilila-core-whole-school-class-list.pdf'
    pdf = build_class_list_pdf(classes, title=title)
    return _pdf_response(pdf, filename)
