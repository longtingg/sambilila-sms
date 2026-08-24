from unittest.mock import patch

from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User


@override_settings(DEBUG=True, SECURE_SSL_REDIRECT=False, ALLOWED_HOSTS=['testserver'])
class DashboardAccessTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username='admin-test', password='StrongPass123!', role='admin', first_name='Admin')
        self.teacher = User.objects.create_user(username='teacher-test', password='StrongPass123!', role='teacher', first_name='Teacher')
        self.student = User.objects.create_user(username='student-test', password='StrongPass123!', role='student', first_name='Student')

    def test_anonymous_home_renders_public_landing_page(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Learning is a shared journey.')

    def test_each_role_dashboard_renders_without_optional_profile(self):
        for user in (self.admin, self.teacher, self.student):
            with self.subTest(role=user.role):
                self.client.force_login(user)
                response = self.client.get(reverse('dashboard'))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'Sambilila')

    def test_user_management_is_admin_only(self):
        self.client.force_login(self.teacher)
        response = self.client.get(reverse('accounts:user_list'))
        self.assertEqual(response.status_code, 403)

        self.client.force_login(self.admin)
        response = self.client.get(reverse('accounts:user_list'))
        self.assertEqual(response.status_code, 200)

    def test_public_home_renders_for_anonymous_visitors(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Learning is a shared journey.')

    @patch('sambilila_core.public_views.urllib.request.urlopen', side_effect=OSError('offline during test'))
    def test_public_news_endpoint_has_safe_fallback(self, mocked_urlopen):
        response = self.client.get(reverse('public_news'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'BBC Africa')

    def test_report_card_navigation_is_role_aware(self):
        cases = (
            (self.admin, 'report_card_workspace'),
            (self.teacher, 'report_card_workspace'),
            (self.student, 'my_grades'),
        )
        for user, route_name in cases:
            with self.subTest(role=user.role):
                self.client.force_login(user)
                response = self.client.get(reverse('dashboard'))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'Report card')
                self.assertContains(response, reverse(f'grades:{route_name}'))
