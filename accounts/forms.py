from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import authenticate
from .models import User
from .validators import validate_zambian_phone
import re

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone_number = forms.CharField(max_length=15, required=True, validators=[validate_zambian_phone])
    nrc_number = forms.CharField(max_length=20, required=True)
    class Meta:
        model = User
        fields = ['username','email','first_name','last_name','role','phone_number','nrc_number','date_of_birth','password1','password2']
        widgets = {'date_of_birth': forms.DateInput(attrs={'type':'date'})}
    def clean_phone_number(self):
        phone = self.cleaned_data['phone_number']
        if phone.startswith('0'): phone = '+26' + phone
        elif not phone.startswith('+260'): phone = '+260' + phone.lstrip('260')
        return phone
    def clean_nrc_number(self):
        nrc = self.cleaned_data['nrc_number']
        if not re.match(r'^\d{6}/\d{2}/\d{1}$', nrc): raise forms.ValidationError('NRC must be format: 123456/78/9')
        return nrc
    def save(self, commit=True):
        user = super().save(commit=False)
        user.phone_number = self.cleaned_data['phone_number']
        user.nrc_number = self.cleaned_data['nrc_number']
        if commit: user.save()
        return user

class CustomAuthenticationForm(AuthenticationForm):
    username = forms.CharField(label='Username or Email', max_length=254)
    def clean(self):
        username = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')
        if username and password:
            if '@' in username:
                try:
                    u = User.objects.get(email=username)
                    username = u.username
                except User.DoesNotExist: pass
            self.user_cache = authenticate(self.request, username=username, password=password)
            if self.user_cache is None: raise forms.ValidationError(self.error_messages['invalid_login'], code='invalid_login')
            else: self.confirm_login_allowed(self.user_cache)
        return self.cleaned_data

class UserUpdateForm(forms.ModelForm):
    phone_number = forms.CharField(max_length=15, validators=[validate_zambian_phone], required=False)
    nrc_number = forms.CharField(max_length=20, required=False)
    address = forms.CharField(widget=forms.Textarea(attrs={'rows':3}), required=False)
    class Meta:
        model = User
        fields = ['first_name','last_name','email','date_of_birth','profile_picture']
        widgets = {'date_of_birth': forms.DateInput(attrs={'type':'date'})}
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['phone_number'].initial = self.instance.phone_number
            self.fields['nrc_number'].initial = self.instance.nrc_number
            self.fields['address'].initial = self.instance.address
    def save(self, commit=True):
        user = super().save(commit=False)
        user.phone_number = self.cleaned_data.get('phone_number','')
        user.nrc_number = self.cleaned_data.get('nrc_number','')
        user.address = self.cleaned_data.get('address','')
        if commit: user.save()
        return user
