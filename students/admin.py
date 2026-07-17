from django.contrib import admin
from .models import Student
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id','user','current_class','gender','is_active']
    list_filter = ['current_class__grade','gender','is_active']
    search_fields = ['student_id','user__first_name','user__last_name']
