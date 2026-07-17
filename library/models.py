from django.db import models
from django.utils import timezone
from datetime import timedelta
from students.models import Student
from accounts.models import User

class Book(models.Model):
    CATEGORY_CHOICES = [('TEXTBOOK','Textbook'),('REFERENCE','Reference'),('FICTION','Fiction'),('NON_FICTION','Non-Fiction'),('JOURNAL','Journal'),('MAGAZINE','Magazine')]
    STATUS_CHOICES = [('AVAILABLE','Available'),('BORROWED','Borrowed'),('RESERVED','Reserved'),('DAMAGED','Damaged'),('LOST','Lost')]
    isbn = models.CharField(max_length=13, unique=True)
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    publisher = models.CharField(max_length=200, blank=True, null=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    subject = models.ForeignKey('courses.Subject', on_delete=models.SET_NULL, null=True, blank=True)
    publication_year = models.IntegerField(null=True, blank=True)
    edition = models.CharField(max_length=50, blank=True, null=True)
    total_copies = models.IntegerField(default=1)
    available_copies = models.IntegerField(default=1)
    shelf_location = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='AVAILABLE')
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta: db_table = 'library_book'; ordering = ['title']
    def update_availability(self):
        borrowed = BookBorrowing.objects.filter(book=self, is_returned=False).count()
        self.available_copies = self.total_copies - borrowed
        self.status = 'AVAILABLE' if self.available_copies > 0 else 'BORROWED'
        self.save()

class BookBorrowing(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    borrower = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='book_borrowings')
    borrowed_date = models.DateField(default=timezone.now)
    due_date = models.DateField()
    returned_date = models.DateField(null=True, blank=True)
    is_returned = models.BooleanField(default=False)
    issued_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    fine_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    remarks = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta: db_table = 'library_book_borrowing'; ordering = ['-borrowed_date']
    def save(self, *args, **kwargs):
        if not self.due_date: self.due_date = self.borrowed_date + timedelta(days=14)
        if self.is_returned and not self.returned_date:
            self.returned_date = timezone.now().date()
            if self.returned_date > self.due_date: self.fine_amount = (self.returned_date - self.due_date).days * 2
        super().save(*args, **kwargs)
        self.book.update_availability()
