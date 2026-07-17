from django.db import models
from django.utils import timezone
from students.models import Student
from courses.models import Subject, Class

class Attendance(models.Model):
    STATUS_CHOICES = [('PRESENT','Present'),('ABSENT','Absent'),('LATE','Late'),('EXCUSED','Excused')]
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    class_obj = models.ForeignKey(Class, on_delete=models.CASCADE)
    teacher = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PRESENT')
    remarks = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta: db_table = 'attendance_attendance'; unique_together = ['student','subject','date']; ordering = ['-date']

class DailyAttendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    class_obj = models.ForeignKey(Class, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.now)
    is_present = models.BooleanField(default=False)
    arrival_time = models.TimeField(null=True, blank=True)
    remarks = models.CharField(max_length=200, blank=True, null=True)
    recorded_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta: db_table = 'attendance_daily_attendance'; unique_together = ['student','date']; ordering = ['-date']
