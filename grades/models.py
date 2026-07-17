from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from students.models import Student
from courses.models import Subject, Class
from sambilila_core.encryption import aes_cipher

class Grade(models.Model):
    TERM_CHOICES = [('1','Term 1'),('2','Term 2'),('3','Term 3')]
    GRADE_TYPE_CHOICES = [('TEST','Test'),('ASSIGNMENT','Assignment'),('MIDTERM','Mid-Term Exam'),('FINAL','Final Exam')]
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    class_obj = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='grade_records')
    teacher = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    term = models.CharField(max_length=1, choices=TERM_CHOICES)
    grade_type = models.CharField(max_length=10, choices=GRADE_TYPE_CHOICES)
    remarks = models.TextField(blank=True, null=True)
    date_recorded = models.DateField(auto_now_add=True)
    score_encrypted = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    _plain_score = None
    
    class Meta: db_table = 'grades_grade'; ordering = ['-date_recorded']
    def __str__(self): return f"{self.student} - {self.subject.name} - {self.score}%"
    
    @property
    def score(self):
        if self._plain_score is not None: return self._plain_score
        d = aes_cipher.decrypt(self.score_encrypted)
        return float(d) if d else 0
    @score.setter
    def score(self, value): self._plain_score = value
    
    def save(self, *args, **kwargs):
        if self._plain_score is not None: self.score_encrypted = aes_cipher.encrypt(str(self._plain_score))
        super().save(*args, **kwargs)
    
    def get_grade_letter(self):
        s = float(self.score) if self.score else 0
        if s >= 80: return 'A'
        elif s >= 70: return 'B'
        elif s >= 60: return 'C'
        elif s >= 50: return 'D'
        else: return 'F'

class ReportCard(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    class_obj = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='report_cards')
    term = models.CharField(max_length=1, choices=Grade.TERM_CHOICES)
    year = models.IntegerField()
    average_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    rank = models.IntegerField(null=True, blank=True)
    class_teacher_remarks = models.TextField(blank=True, null=True)
    head_teacher_remarks = models.TextField(blank=True, null=True)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta: db_table = 'grades_report_card'; unique_together = ['student','term','year']
    def __str__(self): return f"{self.student} - Term {self.term} {self.year}"
    def calculate_average(self):
        grades = Grade.objects.filter(student=self.student, class_obj=self.class_obj, term=self.term)
        if grades.exists():
            total = sum(float(g.score) for g in grades)
            self.average_score = total / grades.count()
            self.save()
        return self.average_score
