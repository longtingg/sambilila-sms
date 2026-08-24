from django.contrib import admin
from django.urls import path, include
from . import views as core_views
from . import public_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', core_views.home_redirect, name='home'),
    path('api/public-news/', public_views.public_news, name='public_news'),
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
