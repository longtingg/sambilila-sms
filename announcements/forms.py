from django import forms
from .models import Announcement

class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title','content','priority','target_audience','target_class','is_published','publish_date','expiry_date']
        widgets = {'content': forms.Textarea(attrs={'rows':5}), 'publish_date': forms.DateTimeInput(attrs={'type':'datetime-local'}), 'expiry_date': forms.DateTimeInput(attrs={'type':'datetime-local'})}
