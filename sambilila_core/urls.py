from django.contrib import admin
from django.urls import path, include
from . import views as core_views
from . import public_views
from . import pdf_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', core_views.home_redirect, name='home'),
    path('api/public-news/', public_views.public_news, name='public_news'),
    path('downloads/report-card/<int:student_id>.pdf', pdf_views.report_card_pdf, name='report_card_pdf'),
    path('downloads/report-cards.pdf', pdf_views.report_cards_pdf, name='report_cards_pdf'),
    path('downloads/report-cards/<int:class_id>.pdf', pdf_views.report_cards_pdf, name='class_report_cards_pdf'),
    path('downloads/class-list.pdf', pdf_views.class_list_pdf, name='class_list_pdf'),
    path('downloads/class-list/<int:class_id>.pdf', pdf_views.class_list_pdf, name='class_class_list_pdf'),
    path('dashboard/', core_views.dashboard, name='dashboard'),
    path('accounts/', include('accounts.urls')),
    path('students/', include('students.urls')),
    path('teachers/', include('teachers.urls')),
    path('courses/', include('courses.urls')),
    path('grades/', include('grades.urls')),
    path('attendance/', include('attendance.urls')),
    path('announcements/', include('announcements.urls')),
    path('fees/', include('fees.urls')),
    path('library/', include('library.urls')),
]

handler403 = 'sambilila_core.views.custom_403'
handler404 = 'sambilila_core.views.custom_404'
handler500 = 'sambilila_core.views.custom_500'
