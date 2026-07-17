from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, LoginAttempt, AuditLog

class CustomUserAdmin(UserAdmin):
    list_display = ['username','email','first_name','last_name','role','is_active']
    list_filter = ['role','is_active']
    fieldsets = UserAdmin.fieldsets + (('Additional Info', {'fields': ('role','date_of_birth','profile_picture')}),)
    add_fieldsets = UserAdmin.add_fieldsets + (('Additional Info', {'fields': ('role','date_of_birth')}),)

admin.site.register(User, CustomUserAdmin)
admin.site.register(LoginAttempt)
admin.site.register(AuditLog)
