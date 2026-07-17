from django.db import models
from django.utils import timezone
from accounts.models import User
from sambilila_core.encryption import aes_cipher

class Teacher(models.Model):
    QUALIFICATION_CHOICES = [('DIPLOMA','Diploma'),('BACHELORS','Bachelors Degree'),('MASTERS','Masters Degree'),('PHD','Doctorate')]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='teacher_profile')
    employee_id = models.CharField(max_length=20, unique=True)
    qualification = models.CharField(max_length=20, choices=QUALIFICATION_CHOICES)
    specialization = models.CharField(max_length=100)
    teaching_experience_years = models.IntegerField(default=0)
    joining_date = models.DateField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    bank_account_encrypted = models.TextField(blank=True, null=True)
    nssf_number_encrypted = models.TextField(blank=True, null=True)
    tax_pin_encrypted = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    _plain_bank_account = None
    _plain_nssf_number = None
    _plain_tax_pin = None
    
    class Meta: db_table = 'teachers_teacher'; ordering = ['employee_id']
    def __str__(self): return f"{self.user.get_full_name()} ({self.employee_id})"
    
    @property
    def bank_account(self):
        if self._plain_bank_account is not None: return self._plain_bank_account
        return aes_cipher.decrypt(self.bank_account_encrypted)
    @bank_account.setter
    def bank_account(self, value): self._plain_bank_account = value
    
    @property
    def nssf_number(self):
        if self._plain_nssf_number is not None: return self._plain_nssf_number
        return aes_cipher.decrypt(self.nssf_number_encrypted)
    @nssf_number.setter
    def nssf_number(self, value): self._plain_nssf_number = value
    
    @property
    def tax_pin(self):
        if self._plain_tax_pin is not None: return self._plain_tax_pin
        return aes_cipher.decrypt(self.tax_pin_encrypted)
    @tax_pin.setter
    def tax_pin(self, value): self._plain_tax_pin = value
    
    def save(self, *args, **kwargs):
        if not self.employee_id:
            count = Teacher.objects.count() + 1
            self.employee_id = f"EMP{count:04d}"
        if self._plain_bank_account is not None: self.bank_account_encrypted = aes_cipher.encrypt(self._plain_bank_account)
        if self._plain_nssf_number is not None: self.nssf_number_encrypted = aes_cipher.encrypt(self._plain_nssf_number)
        if self._plain_tax_pin is not None: self.tax_pin_encrypted = aes_cipher.encrypt(self._plain_tax_pin)
        super().save(*args, **kwargs)
