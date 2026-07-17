from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from sambilila_core.encryption import aes_cipher

class User(AbstractUser):
    ROLE_CHOICES = [('admin','Admin'),('teacher','Teacher'),('student','Student')]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    profile_picture = models.FileField(upload_to='profile_pics/', blank=True, null=True)
    date_of_birth = models.DateField(null=True, blank=True)
    phone_number_encrypted = models.TextField(blank=True, null=True)
    address_encrypted = models.TextField(blank=True, null=True)
    nrc_number_encrypted = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    _plain_phone = None
    _plain_address = None
    _plain_nrc = None
    
    @property
    def phone_number(self):
        if self._plain_phone is not None: return self._plain_phone
        return aes_cipher.decrypt(self.phone_number_encrypted)
    @phone_number.setter
    def phone_number(self, value): self._plain_phone = value
    
    @property
    def address(self):
        if self._plain_address is not None: return self._plain_address
        return aes_cipher.decrypt(self.address_encrypted)
    @address.setter
    def address(self, value): self._plain_address = value
    
    @property
    def nrc_number(self):
        if self._plain_nrc is not None: return self._plain_nrc
        return aes_cipher.decrypt(self.nrc_number_encrypted)
    @nrc_number.setter
    def nrc_number(self, value): self._plain_nrc = value
    
    def save(self, *args, **kwargs):
        if self._plain_phone is not None: self.phone_number_encrypted = aes_cipher.encrypt(self._plain_phone)
        if self._plain_address is not None: self.address_encrypted = aes_cipher.encrypt(self._plain_address)
        if self._plain_nrc is not None: self.nrc_number_encrypted = aes_cipher.encrypt(self._plain_nrc)
        super().save(*args, **kwargs)
    
    class Meta: db_table = 'accounts_user'
    def __str__(self): return f"{self.get_full_name()} ({self.get_role_display()})"

class LoginAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    username = models.CharField(max_length=150)
    ip_address = models.GenericIPAddressField()
    timestamp = models.DateTimeField(auto_now_add=True)
    successful = models.BooleanField(default=False)
    class Meta: db_table = 'accounts_login_attempt'; ordering = ['-timestamp']

class AuditLog(models.Model):
    ACTION_CHOICES = [('CREATE','Create'),('READ','Read'),('UPDATE','Update'),('DELETE','Delete'),('LOGIN','Login'),('LOGOUT','Logout'),('SECURITY','Security')]
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=10, choices=ACTION_CHOICES)
    model_name = models.CharField(max_length=100, blank=True, null=True)
    object_id = models.IntegerField(blank=True, null=True)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    previous_hash = models.CharField(max_length=64, blank=True, null=True)
    current_hash = models.CharField(max_length=64, blank=True, null=True)
    class Meta: db_table = 'accounts_audit_log'; ordering = ['-timestamp']
    def save(self, *args, **kwargs):
        import hashlib
        last = AuditLog.objects.order_by('-id').first()
        if last and last.current_hash: self.previous_hash = last.current_hash
        self.current_hash = hashlib.sha256(f"{self.user_id}{self.action}{self.timestamp}{self.previous_hash or ''}".encode()).hexdigest()
        super().save(*args, **kwargs)
