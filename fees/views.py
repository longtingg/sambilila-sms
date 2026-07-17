from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from accounts.decorators import role_required
from .models import FeeStructure, FeePayment, FeeBalance
from .forms import FeeStructureForm, FeePaymentForm

@login_required
@role_required(['admin'])
def fee_structure_list(request):
    structures = FeeStructure.objects.all()
    return render(request, 'fees/fee_structure_list.html', {'fee_structures': structures})

@login_required
@role_required(['admin'])
def fee_structure_create(request):
    if request.method == 'POST':
        form = FeeStructureForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Fee structure created!')
            return redirect('fees:fee_structure_list')
    else:
        form = FeeStructureForm()
    return render(request, 'fees/fee_structure_form.html', {'form': form})

@login_required
@role_required(['admin','teacher'])
def payment_list(request):
    payments = FeePayment.objects.all()
    if request.user.role == 'student':
        payments = payments.filter(student=request.user.student_profile)
    return render(request, 'fees/fee_payment_list.html', {'payments': payments})

@login_required
@role_required(['admin'])
def record_payment(request):
    if request.method == 'POST':
        form = FeePaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.received_by = request.user
            payment.transaction_reference = form.cleaned_data.get('transaction_reference','')
            payment.save()
            messages.success(request, 'Payment recorded!')
            return redirect('fees:payment_list')
    else:
        form = FeePaymentForm()
    return render(request, 'fees/payment_form.html', {'form': form})

@login_required
def fee_balance_view(request):
    if request.user.role == 'student':
        student = request.user.student_profile
        balances = FeeBalance.objects.filter(student=student)
        payments = FeePayment.objects.filter(student=student)
        return render(request, 'fees/fee_balance.html', {'student': student, 'balances': balances, 'payments': payments})
    return render(request, 'fees/fee_balance.html', {})
