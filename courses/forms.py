from django import forms
from .models import Class, Subject, ClassSubject

class ClassForm(forms.ModelForm):
    class Meta:
        model = Class
        fields = ['grade', 'stream', 'section', 'class_teacher', 'capacity', 'room_number']
        widgets = {
            'grade': forms.Select(attrs={'class': 'form-control'}),
            'stream': forms.Select(attrs={'class': 'form-control'}),
            'section': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., A, B, C'}),
            'class_teacher': forms.Select(attrs={'class': 'form-control'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control'}),
            'room_number': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from accounts.models import User
        self.fields['class_teacher'].queryset = User.objects.filter(role='teacher', is_active=True)

class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['name', 'code', 'category', 'description', 'credits', 'is_core']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'credits': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_core': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class ClassSubjectForm(forms.ModelForm):
    class Meta:
        model = ClassSubject
        fields = ['subject', 'teacher', 'periods_per_week']
        widgets = {
            'subject': forms.Select(attrs={'class': 'form-control'}),
            'teacher': forms.Select(attrs={'class': 'form-control'}),
            'periods_per_week': forms.NumberInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        class_obj = kwargs.pop('class_obj', None)
        super().__init__(*args, **kwargs)
        from accounts.models import User
        self.fields['teacher'].queryset = User.objects.filter(role='teacher', is_active=True)

        if class_obj:
            # Show only subjects not already assigned to this class
            assigned_subjects = ClassSubject.objects.filter(
                class_obj=class_obj
            ).values_list('subject_id', flat=True)
            self.fields['subject'].queryset = Subject.objects.exclude(id__in=assigned_subjects)