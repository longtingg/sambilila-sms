from django import forms
from .models import FeeStructure, FeePayment

class FeeStructureForm(forms.ModelForm):
    class Meta:
        model = FeeStructure
        fields = ['name','term','year','amount','description','is_boarder_fee','due_date']
        widgets = {'due_date': forms.DateInput(attrs={'type':'date'}), 'description': forms.Textarea(attrs={'rows':3})}

class FeePaymentForm(forms.ModelForm):
    transaction_reference = forms.CharField(max_length=100, required=False)
    class Meta:
        model = FeePayment
        fields = ['student','fee_structure','amount_paid','payment_method','status','remarks']
        widgets = {'remarks': forms.Textarea(attrs={'rows':2})}
