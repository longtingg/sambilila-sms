from django.urls import path
from . import views
app_name = 'attendance'
urlpatterns = [
    path('', views.attendance_list, name='attendance_list'),
    path('create/', views.attendance_create, name='attendance_create'),
    path('bulk-create/', views.attendance_bulk_create, name='attendance_bulk_create'),
    path('daily/', views.daily_attendance, name='daily_attendance'),
    path('report/', views.attendance_report, name='my_attendance'),
]
