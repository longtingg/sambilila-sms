from django.db import models
from django.utils import timezone
from accounts.models import User

class Announcement(models.Model):
    PRIORITY_CHOICES = [('LOW','Low'),('MEDIUM','Medium'),('HIGH','High'),('URGENT','Urgent')]
    TARGET_CHOICES = [('ALL','All Users'),('ADMIN','Admins Only'),('TEACHER','Teachers Only'),('STUDENT','Students Only'),('CLASS','Specific Class')]
    title = models.CharField(max_length=200)
    content = models.TextField()
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM')
    target_audience = models.CharField(max_length=10, choices=TARGET_CHOICES, default='ALL')
    target_class = models.ForeignKey('courses.Class', on_delete=models.SET_NULL, null=True, blank=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    is_published = models.BooleanField(default=True)
    publish_date = models.DateTimeField(default=timezone.now)
    expiry_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta: db_table = 'announcements_announcement'; ordering = ['-publish_date']
    def get_priority_color(self): return {'LOW':'info','MEDIUM':'success','HIGH':'warning','URGENT':'danger'}.get(self.priority,'primary')

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    announcement = models.ForeignKey(Announcement, on_delete=models.CASCADE, null=True, blank=True)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta: db_table = 'announcements_notification'; ordering = ['-created_at']
