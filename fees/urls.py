from django.urls import path
from . import views
app_name = 'fees'
urlpatterns = [
    path('structures/', views.fee_structure_list, name='fee_structure_list'),
    path('structures/create/', views.fee_structure_create, name='fee_structure_create'),
    path('payments/', views.payment_list, name='payment_list'),
    path('payments/record/', views.record_payment, name='record_payment'),
    path('balance/', views.fee_balance_view, name='my_fee_balance'),
]
