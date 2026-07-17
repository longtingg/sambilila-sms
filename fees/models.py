from django.db import models
from django.utils import timezone
from students.models import Student
from sambilila_core.encryption import aes_cipher

class FeeStructure(models.Model):
    TERM_CHOICES = [('1','Term 1'),('2','Term 2'),('3','Term 3')]
    name = models.CharField(max_length=100)
    term = models.CharField(max_length=1, choices=TERM_CHOICES)
    year = models.IntegerField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    is_boarder_fee = models.BooleanField(default=False)
    due_date = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta: db_table = 'fees_fee_structure'; unique_together = ['name','term','year']

class FeePayment(models.Model):
    PAYMENT_METHOD_CHOICES = [('CASH','Cash'),('BANK_TRANSFER','Bank Transfer'),('MOBILE_MONEY','Mobile Money'),('CHEQUE','Cheque')]
    STATUS_CHOICES = [('PENDING','Pending'),('COMPLETED','Completed'),('FAILED','Failed'),('REFUNDED','Refunded')]
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='fee_payments')
    fee_structure = models.ForeignKey(FeeStructure, on_delete=models.CASCADE)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='PENDING')
    payment_date = models.DateTimeField(default=timezone.now)
    received_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    remarks = models.TextField(blank=True, null=True)
    transaction_reference_encrypted = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    _plain_transaction_reference = None
    
    class Meta: db_table = 'fees_fee_payment'; ordering = ['-payment_date']
    
    @property
    def transaction_reference(self):
        if self._plain_transaction_reference is not None: return self._plain_transaction_reference
        return aes_cipher.decrypt(self.transaction_reference_encrypted)
    @transaction_reference.setter
    def transaction_reference(self, value): self._plain_transaction_reference = value
    
    def save(self, *args, **kwargs):
        if self._plain_transaction_reference is not None: self.transaction_reference_encrypted = aes_cipher.encrypt(self._plain_transaction_reference)
        super().save(*args, **kwargs)

class FeeBalance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='fee_balances')
    fee_structure = models.ForeignKey(FeeStructure, on_delete=models.CASCADE)
    total_fee = models.DecimalField(max_digits=10, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    balance = models.DecimalField(max_digits=10, decimal_places=2)
    last_payment_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta: db_table = 'fees_fee_balance'; unique_together = ['student','fee_structure']
    def update_balance(self):
        total_paid = FeePayment.objects.filter(student=self.student, fee_structure=self.fee_structure, status='COMPLETED').aggregate(total=models.Sum('amount_paid'))['total'] or 0
        self.amount_paid = total_paid
        self.balance = self.total_fee - total_paid
        self.save()
