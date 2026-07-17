from django.contrib import admin
from .models import Class, Subject, ClassSubject

class ClassSubjectInline(admin.TabularInline):
    model = ClassSubject
    extra = 1

@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ['name', 'grade', 'stream', 'class_teacher', 'capacity', 'is_active']
    list_filter = ['grade', 'stream', 'is_active']
    search_fields = ['name']
    inlines = [ClassSubjectInline]

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'category', 'credits', 'is_core', 'is_active']
    list_filter = ['category', 'is_core', 'is_active']
    search_fields = ['name', 'code']

@admin.register(ClassSubject)
class ClassSubjectAdmin(admin.ModelAdmin):
    list_display = ['class_obj', 'subject', 'teacher', 'periods_per_week']
    list_filter = ['class_obj__grade', 'subject__category']