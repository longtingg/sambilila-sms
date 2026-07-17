from django.urls import path
from . import views
app_name = 'announcements'
urlpatterns = [
    path('', views.announcement_list, name='announcement_list'),
    path('create/', views.announcement_create, name='announcement_create'),
    path('<int:pk>/update/', views.announcement_update, name='announcement_update'),
    path('notifications/', views.notification_list, name='notification_list'),
]
