from django.urls import path
from . import views
app_name = 'library'
urlpatterns = [
    path('books/', views.book_list, name='book_list'),
    path('books/create/', views.book_create, name='book_create'),
    path('borrowings/', views.borrowing_list, name='borrowing_list'),
    path('borrow/', views.borrow_book, name='borrow_book'),
    path('return/<int:pk>/', views.return_book, name='return_book'),
]
