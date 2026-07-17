from django.db import models

class Class(models.Model):
    GRADE_CHOICES = [('8','Grade 8'),('9','Grade 9'),('10','Grade 10'),('11','Grade 11'),('12','Grade 12')]
    STREAM_CHOICES = [('STEM','STEM'),('REGULAR','Regular'),('ARTS','Arts')]
    name = models.CharField(max_length=50, unique=True)
    grade = models.CharField(max_length=2, choices=GRADE_CHOICES)
    stream = models.CharField(max_length=10, choices=STREAM_CHOICES)
    section = models.CharField(max_length=10, blank=True, null=True)
    class_teacher = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='managed_classes')
    capacity = models.IntegerField(default=40)
    room_number = models.CharField(max_length=10, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta: db_table = 'courses_class'; verbose_name = 'Class'; verbose_name_plural = 'Classes'; ordering = ['grade','stream','section']
    def __str__(self): return self.name
    def get_full_name(self): return f"Grade {self.grade} {self.stream}" + (f" ({self.section})" if self.section else "")
    def get_current_students_count(self):
        from students.models import Student
        return Student.objects.filter(current_class=self, is_active=True).count()

class Subject(models.Model):
    CATEGORY_CHOICES = [('STEM','STEM'),('REGULAR','Regular'),('COMMON','Common')]
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES)
    description = models.TextField(blank=True, null=True)
    credits = models.IntegerField(default=1)
    is_core = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta: db_table = 'courses_subject'; ordering = ['code']
    def __str__(self): return f"{self.name} ({self.code})"

class ClassSubject(models.Model):
    class_obj = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='class_subjects')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='class_subjects')
    teacher = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='teaching_subjects')
    periods_per_week = models.IntegerField(default=3)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta: db_table = 'courses_class_subject'; unique_together = ['class_obj','subject']; ordering = ['class_obj__grade','subject__name']
    def __str__(self): return f"{self.class_obj.name} - {self.subject.name}"
    def get_teacher_name(self): return self.teacher.get_full_name() if self.teacher else 'Not Assigned'
