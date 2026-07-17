from django.db import models
from django.utils import timezone
from accounts.models import User
from courses.models import Class
from sambilila_core.encryption import aes_cipher

class Student(models.Model):
    GENDER_CHOICES = [('M','Male'),('F','Female')]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    student_id = models.CharField(max_length=20, unique=True)
    current_class = models.ForeignKey(Class, on_delete=models.SET_NULL, null=True, blank=True, related_name='students')
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    enrollment_date = models.DateField(default=timezone.now)
    is_boarder = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    guardian_name_encrypted = models.TextField(blank=True, null=True)
    guardian_phone_encrypted = models.TextField(blank=True, null=True)
    guardian_email_encrypted = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    _plain_guardian_name = None
    _plain_guardian_phone = None
    _plain_guardian_email = None
    
    class Meta: db_table = 'students_student'; ordering = ['student_id']
    def __str__(self): return f"{self.user.get_full_name()} ({self.student_id})"
    
    @property
    def guardian_name(self):
        if self._plain_guardian_name is not None: return self._plain_guardian_name
        return aes_cipher.decrypt(self.guardian_name_encrypted)
    @guardian_name.setter
    def guardian_name(self, value): self._plain_guardian_name = value
    
    @property
    def guardian_phone(self):
        if self._plain_guardian_phone is not None: return self._plain_guardian_phone
        return aes_cipher.decrypt(self.guardian_phone_encrypted)
    @guardian_phone.setter
    def guardian_phone(self, value): self._plain_guardian_phone = value
    
    @property
    def guardian_email(self):
        if self._plain_guardian_email is not None: return self._plain_guardian_email
        return aes_cipher.decrypt(self.guardian_email_encrypted)
    @guardian_email.setter
    def guardian_email(self, value): self._plain_guardian_email = value
    
    def save(self, *args, **kwargs):
        if not self.student_id:
            year = timezone.now().year
            count = Student.objects.filter(enrollment_date__year=year).count() + 1
            self.student_id = f"STU{year}{count:04d}"
        if self._plain_guardian_name is not None: self.guardian_name_encrypted = aes_cipher.encrypt(self._plain_guardian_name)
        if self._plain_guardian_phone is not None: self.guardian_phone_encrypted = aes_cipher.encrypt(self._plain_guardian_phone)
        if self._plain_guardian_email is not None: self.guardian_email_encrypted = aes_cipher.encrypt(self._plain_guardian_email)
        super().save(*args, **kwargs)
