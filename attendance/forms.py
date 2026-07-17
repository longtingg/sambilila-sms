from django import forms
from .models import Attendance, DailyAttendance
from courses.models import Class, Subject

class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['student','subject','class_obj','date','status','remarks']
        widgets = {'date': forms.DateInput(attrs={'type':'date'})}

class AttendanceBulkForm(forms.Form):
    class_obj = forms.ModelChoiceField(queryset=Class.objects.filter(is_active=True))
    subject = forms.ModelChoiceField(queryset=Subject.objects.filter(is_active=True))
    date = forms.DateField(widget=forms.DateInput(attrs={'type':'date'}))
