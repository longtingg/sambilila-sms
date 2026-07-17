from django import forms
from .models import Book, BookBorrowing

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['isbn','title','author','publisher','category','subject','publication_year','edition','total_copies','shelf_location','description']

class BookBorrowingForm(forms.ModelForm):
    class Meta:
        model = BookBorrowing
        fields = ['book','borrower','borrowed_date','due_date']
        widgets = {'borrowed_date': forms.DateInput(attrs={'type':'date'}), 'due_date': forms.DateInput(attrs={'type':'date'})}
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import Book
        from students.models import Student
        self.fields['book'].queryset = Book.objects.filter(status='AVAILABLE', available_copies__gt=0)
        self.fields['borrower'].queryset = Student.objects.filter(is_active=True)
