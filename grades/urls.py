from django.urls import path
from . import views
app_name = 'grades'
urlpatterns = [
    path('', views.grade_list, name='grade_list'),
    path('create/', views.grade_create, name='grade_create'),
    path('bulk-create/', views.grade_bulk_create, name='grade_bulk_create'),
    path('<int:pk>/update/', views.grade_update, name='grade_update'),
    path('report-cards/', views.report_card_workspace, name='report_card_workspace'),
    path('report-card/', views.report_card_view, name='my_grades'),
    path('report-card/<int:student_id>/', views.report_card_view, name='report_card'),
    path('report-card/<int:student_id>/send/<str:channel>/', views.send_report_card, name='send_report_card'),
]
