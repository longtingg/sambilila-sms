from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DetailView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from accounts.decorators import role_required
from accounts.models import AuditLog, User
from .models import Teacher
from .forms import TeacherForm

@method_decorator([login_required, role_required(['admin'])], name='dispatch')
class TeacherListView(ListView):
    model = Teacher
    template_name = 'teachers/teacher_list.html'
    context_object_name = 'teachers'
    paginate_by = 20

    def get_queryset(self):
        queryset = Teacher.objects.filter(is_active=True)
        search = self.request.GET.get('search')
        qualification = self.request.GET.get('qualification')

        if search:
            queryset = queryset.filter(
                models.Q(user__first_name__icontains=search) |
                models.Q(user__last_name__icontains=search) |
                models.Q(employee_id__icontains=search) |
                models.Q(specialization__icontains=search)
            )
        if qualification:
            queryset = queryset.filter(qualification=qualification)

        return queryset.select_related('user')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['qualifications'] = Teacher.QUALIFICATION_CHOICES
        return context

@method_decorator([login_required, role_required(['admin'])], name='dispatch')
class TeacherCreateView(CreateView):
    model = Teacher
    form_class = TeacherForm
    template_name = 'teachers/teacher_form.html'
    success_url = reverse_lazy('teachers:teacher_list')

    def form_valid(self, form):
        # Create user account first
        user = User.objects.create_user(
            username=form.cleaned_data['username'],
            email=form.cleaned_data['email'],
            password=form.cleaned_data['password'],
            first_name=form.cleaned_data['first_name'],
            last_name=form.cleaned_data['last_name'],
            role='teacher',
            phone_number=form.cleaned_data.get('phone_number', ''),
            nrc_number=form.cleaned_data.get('nrc_number', ''),
            date_of_birth=form.cleaned_data.get('date_of_birth')
        )

        teacher = form.save(commit=False)
        teacher.user = user
        teacher.save()

        AuditLog.objects.create(
            user=self.request.user,
            action='CREATE',
            model_name='Teacher',
            object_id=teacher.id,
            description=f'Created teacher: {user.get_full_name()} ({teacher.employee_id})',
            ip_address=self.request.META.get('REMOTE_ADDR', '0.0.0.0')
        )

        messages.success(self.request, f'Teacher {user.get_full_name()} created successfully!')
        return redirect(self.success_url)

@method_decorator([login_required, role_required(['admin'])], name='dispatch')
class TeacherDetailView(DetailView):
    model = Teacher
    template_name = 'teachers/teacher_detail.html'
    context_object_name = 'teacher'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        teacher = self.object
        context['teaching_subjects'] = teacher.user.teaching_subjects.filter(is_active=True)
        context['managed_classes'] = teacher.user.managed_classes.filter(is_active=True)
        return context

@method_decorator([login_required, role_required(['admin'])], name='dispatch')
class TeacherUpdateView(UpdateView):
    model = Teacher
    form_class = TeacherForm
    template_name = 'teachers/teacher_form.html'
    success_url = reverse_lazy('teachers:teacher_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        AuditLog.objects.create(
            user=self.request.user,
            action='UPDATE',
            model_name='Teacher',
            object_id=self.object.id,
            description=f'Updated teacher: {self.object.user.get_full_name()}',
            ip_address=self.request.META.get('REMOTE_ADDR', '0.0.0.0')
        )
        messages.success(self.request, 'Teacher updated successfully!')
        return response

@login_required
@role_required(['admin'])
def teacher_deactivate(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    teacher.is_active = False
    teacher.user.is_active = False
    teacher.user.save()
    teacher.save()

    AuditLog.objects.create(
        user=request.user,
        action='UPDATE',
        model_name='Teacher',
        object_id=teacher.id,
        description=f'Deactivated teacher: {teacher.user.get_full_name()}',
        ip_address=request.META.get('REMOTE_ADDR', '0.0.0.0')
    )
    messages.success(request, 'Teacher deactivated successfully!')
    return redirect('teachers:teacher_list')