from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from accounts.decorators import role_required
from accounts.models import AuditLog, User
from .models import Student
from .forms import StudentForm, StudentEnrollmentForm
from django.db import models as db_models
from grades.reporting import latest_published_report_card
from courses.models import Class

@method_decorator([login_required, role_required(['admin','teacher'])], name='dispatch')
class StudentListView(ListView):
    model = Student; template_name = 'students/student_list.html'; context_object_name = 'students'; paginate_by = 20
    def get_queryset(self):
        qs = Student.objects.filter(is_active=True).select_related('user','current_class')
        grade = self.request.GET.get('grade')
        search = self.request.GET.get('search')
        if grade: qs = qs.filter(current_class__grade=grade)
        if search: qs = qs.filter(db_models.Q(user__first_name__icontains=search)|db_models.Q(user__last_name__icontains=search)|db_models.Q(student_id__icontains=search))
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.role == 'teacher':
            context['managed_classes'] = Class.objects.filter(class_teacher=self.request.user, is_active=True)
        else:
            context['managed_classes'] = Class.objects.filter(is_active=True)
        context['is_school_admin'] = self.request.user.role == 'admin' or self.request.user.is_superuser
        return context

@method_decorator([login_required, role_required(['admin'])], name='dispatch')
class StudentCreateView(CreateView):
    model = Student; form_class = StudentEnrollmentForm; template_name = 'students/student_form.html'; success_url = reverse_lazy('students:student_list')
    def form_valid(self, form):
        user = User.objects.create_user(username=form.cleaned_data['username'], email=form.cleaned_data['email'], password=form.cleaned_data['password'], first_name=form.cleaned_data['first_name'], last_name=form.cleaned_data['last_name'], role='student')
        user.phone_number = form.cleaned_data.get('phone_number','')
        user.nrc_number = form.cleaned_data.get('nrc_number','')
        user.date_of_birth = form.cleaned_data.get('date_of_birth')
        user.save()
        student = form.save(commit=False)
        student.user = user
        student.save()
        AuditLog.objects.create(user=self.request.user, action='CREATE', model_name='Student', object_id=student.id, description=f'Enrolled student: {user.get_full_name()}', ip_address=self.request.META.get('REMOTE_ADDR','0.0.0.0'))
        messages.success(self.request, f'Student {user.get_full_name()} enrolled!')
        return redirect(self.success_url)

@method_decorator([login_required, role_required(['admin','teacher'])], name='dispatch')
class StudentDetailView(DetailView):
    model = Student; template_name = 'students/student_detail.html'; context_object_name = 'student'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['report_card'] = latest_published_report_card(self.object)
        context['can_send_report'] = self.request.user.role in {'admin', 'teacher'} or self.request.user.is_superuser
        return context

@method_decorator([login_required, role_required(['admin'])], name='dispatch')
class StudentUpdateView(UpdateView):
    model = Student; form_class = StudentForm; template_name = 'students/student_form.html'; success_url = reverse_lazy('students:student_list')
    def form_valid(self, form):
        r = super().form_valid(form)
        AuditLog.objects.create(user=self.request.user, action='UPDATE', model_name='Student', object_id=self.object.id, description=f'Updated student: {self.object.user.get_full_name()}', ip_address=self.request.META.get('REMOTE_ADDR','0.0.0.0'))
        messages.success(self.request, 'Student updated!')
        return r

@login_required
@role_required(['admin'])
def student_deactivate(request, pk):
    student = get_object_or_404(Student, pk=pk)
    student.is_active = False
    student.user.is_active = False
    student.user.save()
    student.save()
    AuditLog.objects.create(user=request.user, action='UPDATE', model_name='Student', object_id=student.id, description=f'Deactivated student: {student.user.get_full_name()}', ip_address=request.META.get('REMOTE_ADDR','0.0.0.0'))
    messages.success(request, 'Student deactivated!')
    return redirect('students:student_list')
