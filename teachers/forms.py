from django import forms
from .models import Teacher
from accounts.validators import validate_zambian_phone

class TeacherForm(forms.ModelForm):
    # User fields
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput(), min_length=8, required=False)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    phone_number = forms.CharField(max_length=15, validators=[validate_zambian_phone], required=False)
    nrc_number = forms.CharField(max_length=20, required=False)
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={'type':'date'}), required=False)
    
    # Custom fields for encrypted data
    bank_account = forms.CharField(max_length=50, required=False)
    nssf_number = forms.CharField(max_length=50, required=False)
    tax_pin = forms.CharField(max_length=20, required=False)
    
    class Meta:
        model = Teacher
        fields = ['qualification', 'specialization', 'teaching_experience_years', 'joining_date']
        widgets = {
            'joining_date': forms.DateInput(attrs={'type': 'date'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.user:
            self.fields['username'].initial = self.instance.user.username
            self.fields['email'].initial = self.instance.user.email
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['phone_number'].initial = self.instance.user.phone_number
            self.fields['nrc_number'].initial = self.instance.user.nrc_number
            self.fields['date_of_birth'].initial = self.instance.user.date_of_birth
            self.fields['bank_account'].initial = self.instance.bank_account
            self.fields['nssf_number'].initial = self.instance.nssf_number
            self.fields['tax_pin'].initial = self.instance.tax_pin
            self.fields['password'].required = False
    
    def save(self, commit=True):
        teacher = super().save(commit=False)
        # Set encrypted fields using properties
        teacher.bank_account = self.cleaned_data.get('bank_account', '')
        teacher.nssf_number = self.cleaned_data.get('nssf_number', '')
        teacher.tax_pin = self.cleaned_data.get('tax_pin', '')
        if commit:
            teacher.save()
        return teacher
