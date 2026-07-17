from django.contrib import admin
from .models import Book, BookBorrowing

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['isbn', 'title', 'author', 'category', 'total_copies', 'available_copies', 'status']
    list_filter = ['category', 'status']
    search_fields = ['title', 'author', 'isbn']

@admin.register(BookBorrowing)
class BookBorrowingAdmin(admin.ModelAdmin):
    list_display = ['book', 'borrower', 'borrowed_date', 'due_date', 'is_returned', 'fine_amount']
    list_filter = ['is_returned']
    search_fields = ['book__title', 'borrower__user__first_name', 'borrower__user__last_name']