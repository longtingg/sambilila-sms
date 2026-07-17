from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path('classes/', views.ClassListView.as_view(), name='class_list'),
    path('classes/create/', views.ClassCreateView.as_view(), name='class_create'),
    path('classes/<int:pk>/update/', views.ClassUpdateView.as_view(), name='class_update'),
    path('classes/<int:pk>/delete/', views.ClassDeleteView.as_view(), name='class_delete'),
    path('classes/<int:class_id>/subjects/', views.class_subject_list, name='class_subject_list'),
    path('class-subjects/<int:pk>/delete/', views.class_subject_delete, name='class_subject_delete'),
    path('subjects/', views.SubjectListView.as_view(), name='subject_list'),
    path('subjects/create/', views.SubjectCreateView.as_view(), name='subject_create'),
]