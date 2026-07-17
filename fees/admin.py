from django.contrib import admin
from .models import FeeStructure, FeePayment, FeeBalance

@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ['name', 'term', 'year', 'amount', 'due_date', 'is_active']
    list_filter = ['term', 'year', 'is_active']

@admin.register(FeePayment)
class FeePaymentAdmin(admin.ModelAdmin):
    list_display = ['student', 'fee_structure', 'amount_paid', 'payment_method', 'status', 'payment_date']
    list_filter = ['status', 'payment_method']

@admin.register(FeeBalance)
class FeeBalanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'fee_structure', 'total_fee', 'amount_paid', 'balance']