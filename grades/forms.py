from django import forms
from .models import Grade
from students.models import Student
from courses.models import Class, Subject

class GradeForm(forms.ModelForm):
    score = forms.DecimalField(max_digits=5, decimal_places=2, min_value=0, max_value=100)
    class Meta:
        model = Grade
        fields = ['student','subject','class_obj','term','grade_type','remarks']
        widgets = {'remarks': forms.Textarea(attrs={'rows':3})}
    def save(self, commit=True):
        grade = super().save(commit=False)
        grade.score = self.cleaned_data['score']
        if commit: grade.save()
        return grade

class GradeBulkForm(forms.Form):
    class_obj = forms.ModelChoiceField(queryset=Class.objects.filter(is_active=True))
    subject = forms.ModelChoiceField(queryset=Subject.objects.filter(is_active=True))
    term = forms.ChoiceField(choices=Grade.TERM_CHOICES)
    grade_type = forms.ChoiceField(choices=Grade.GRADE_TYPE_CHOICES)
