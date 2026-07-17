from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from accounts.decorators import role_required
from .models import Book, BookBorrowing
from .forms import BookForm, BookBorrowingForm

@login_required
def book_list(request):
    books = Book.objects.all()
    return render(request, 'library/book_list.html', {'books': books, 'categories': Book.CATEGORY_CHOICES})

@login_required
@role_required(['admin'])
def book_create(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.available_copies = book.total_copies
            book.save()
            messages.success(request, 'Book added!')
            return redirect('library:book_list')
    else:
        form = BookForm()
    return render(request, 'library/book_form.html', {'form': form})

@login_required
@role_required(['admin','teacher'])
def borrowing_list(request):
    borrowings = BookBorrowing.objects.all()
    if request.user.role == 'student':
        borrowings = borrowings.filter(borrower=request.user.student_profile)
    return render(request, 'library/borrowing_list.html', {'borrowings': borrowings})

@login_required
@role_required(['admin'])
def borrow_book(request):
    if request.method == 'POST':
        form = BookBorrowingForm(request.POST)
        if form.is_valid():
            borrowing = form.save(commit=False)
            borrowing.issued_by = request.user
            borrowing.save()
            messages.success(request, 'Book issued!')
            return redirect('library:borrowing_list')
    else:
        form = BookBorrowingForm()
    return render(request, 'library/borrowing_form.html', {'form': form})

@login_required
@role_required(['admin'])
def return_book(request, pk):
    borrowing = get_object_or_404(BookBorrowing, pk=pk, is_returned=False)
    if request.method == 'POST':
        borrowing.is_returned = True
        borrowing.save()
        if borrowing.fine_amount > 0:
            messages.warning(request, f'Book returned. Fine: K{borrowing.fine_amount}')
        else:
            messages.success(request, 'Book returned!')
        return redirect('library:borrowing_list')
    return render(request, 'library/return_book.html', {'borrowing': borrowing})
