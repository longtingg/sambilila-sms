from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse
from django.contrib.auth import get_user_model

from courses.models import Class, Subject
from students.models import Student
from .models import Grade, ReportCard


User = get_user_model()


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    DEFAULT_FROM_EMAIL='reports@sambilila-core.example',
    SECURE_SSL_REDIRECT=False,
    CSRF_COOKIE_SECURE=False,
    SESSION_COOKIE_SECURE=False,
)
class ReportCardTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username='report-admin', password='StrongPass123!', role='admin')
        self.teacher = User.objects.create_user(username='grade-teacher', password='StrongPass123!', role='teacher')
        self.student_user = User.objects.create_user(
            username='report-student', password='StrongPass123!', role='student', first_name='Mwaka', last_name='Banda'
        )
        self.subject = Subject.objects.create(name='Mathematics', code='MATH-RC', category='STEM', is_core=True)
        self.class_obj = Class.objects.create(name='Grade 10 STEM A', grade='10', stream='STEM', class_teacher=self.teacher)
        self.student = Student.objects.create(
            user=self.student_user,
            student_id='STU-REPORT-001',
            current_class=self.class_obj,
            gender='F',
        )
        self.student.guardian_email = 'guardian@example.com'
        self.student.guardian_phone = '+260971234567'
        self.student.save()

    def test_student_without_published_report_card_sees_helpful_message(self):
        self.client.force_login(self.student_user)
        response = self.client.get(reverse('grades:my_grades'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Your report card is not available yet.')
        self.assertContains(response, 'Please contact your grade teacher')

    def test_admin_can_view_published_report_card(self):
        report_card = ReportCard.objects.create(
            student=self.student,
            class_obj=self.class_obj,
            term='1',
            year=2026,
            average_score=82,
            is_published=True,
        )
        Grade.objects.create(
            student=self.student,
            subject=self.subject,
            class_obj=self.class_obj,
            teacher=self.teacher,
            term='1',
            grade_type='FINAL',
            score=82,
        )
        self.client.force_login(self.admin)
        response = self.client.get(reverse('grades:report_card', args=[self.student.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Published')
        self.assertContains(response, 'Mathematics')
        self.assertEqual(response.context['report_card'], report_card)

    def test_admin_can_send_published_report_card_by_email(self):
        ReportCard.objects.create(
            student=self.student,
            class_obj=self.class_obj,
            term='1',
            year=2026,
            average_score=82,
            is_published=True,
        )
        self.client.force_login(self.admin)
        response = self.client.post(reverse('grades:send_report_card', args=[self.student.id, 'email']))
        self.assertRedirects(response, reverse('grades:report_card', args=[self.student.id]))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Mwaka Banda', mail.outbox[0].body)
        self.assertEqual(mail.outbox[0].to, ['guardian@example.com'])

    def test_send_is_blocked_when_no_published_report_card_exists(self):
        self.client.force_login(self.admin)
        response = self.client.post(reverse('grades:send_report_card', args=[self.student.id, 'email']))
        self.assertRedirects(response, reverse('grades:report_card', args=[self.student.id]))
        self.assertEqual(len(mail.outbox), 0)
        messages = list(response.wsgi_request._messages)
        self.assertTrue(any('No published report card is available yet' in str(message) for message in messages))

    def test_non_grade_teacher_cannot_send_report_card(self):
        other_teacher = User.objects.create_user(username='other-teacher', password='StrongPass123!', role='teacher')
        ReportCard.objects.create(
            student=self.student,
            class_obj=self.class_obj,
            term='1',
            year=2026,
            average_score=82,
            is_published=True,
        )
        self.client.force_login(other_teacher)
        response = self.client.post(reverse('grades:send_report_card', args=[self.student.id, 'email']))
        self.assertEqual(response.status_code, 403)

    def test_assigned_teacher_can_download_class_list_pdf(self):
        self.client.force_login(self.teacher)
        response = self.client.get(reverse('class_class_list_pdf', args=[self.class_obj.id]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertTrue(response.content.startswith(b'%PDF'))

    def test_admin_can_download_whole_school_class_list_pdf(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse('class_list_pdf'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertTrue(response.content.startswith(b'%PDF'))

    def test_teacher_cannot_download_another_class_pdf(self):
        other_teacher = User.objects.create_user(username='another-teacher', password='StrongPass123!', role='teacher')
        other_class = Class.objects.create(name='Grade 11 Regular B', grade='11', stream='REGULAR', class_teacher=other_teacher)
        self.client.force_login(self.teacher)
        response = self.client.get(reverse('class_class_list_pdf', args=[other_class.id]))
        self.assertEqual(response.status_code, 403)

    def test_report_card_pdf_is_available_for_admin(self):
        report_card = ReportCard.objects.create(
            student=self.student,
            class_obj=self.class_obj,
            term='1',
            year=2026,
            average_score=82,
            is_published=True,
        )
        self.client.force_login(self.admin)
        response = self.client.get(reverse('report_card_pdf', args=[self.student.id]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertTrue(response.content.startswith(b'%PDF'))
        self.assertIn('report-card-', response['Content-Disposition'])
