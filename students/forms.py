from django import forms
from .models import Student
from accounts.validators import validate_zambian_phone

class StudentForm(forms.ModelForm):
    guardian_name = forms.CharField(max_length=100, required=False)
    guardian_phone = forms.CharField(max_length=15, required=False, validators=[validate_zambian_phone])
    guardian_email = forms.EmailField(required=False)
    class Meta:
        model = Student
        fields = ['current_class','gender','is_boarder']
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['guardian_name'].initial = self.instance.guardian_name
            self.fields['guardian_phone'].initial = self.instance.guardian_phone
            self.fields['guardian_email'].initial = self.instance.guardian_email
    def save(self, commit=True):
        student = super().save(commit=False)
        student.guardian_name = self.cleaned_data.get('guardian_name','')
        student.guardian_phone = self.cleaned_data.get('guardian_phone','')
        student.guardian_email = self.cleaned_data.get('guardian_email','')
        if commit: student.save()
        return student

class StudentEnrollmentForm(StudentForm):
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput(), min_length=8)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    phone_number = forms.CharField(max_length=15, validators=[validate_zambian_phone])
    nrc_number = forms.CharField(max_length=20)
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={'type':'date'}), required=False)
    class Meta(StudentForm.Meta):
        fields = StudentForm.Meta.fields + ['guardian_name','guardian_phone','guardian_email']
