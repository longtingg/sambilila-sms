from django.db import models
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from accounts.decorators import role_required
from accounts.models import AuditLog
from .models import Class, Subject, ClassSubject
from .forms import ClassForm, SubjectForm, ClassSubjectForm

@method_decorator([login_required, role_required(['admin', 'teacher'])], name='dispatch')
class ClassListView(ListView):
    model = Class
    template_name = 'courses/class_list.html'
    context_object_name = 'classes'

    def get_queryset(self):
        queryset = Class.objects.all()
        grade = self.request.GET.get('grade')
        stream = self.request.GET.get('stream')

        if grade:
            queryset = queryset.filter(grade=grade)
        if stream:
            queryset = queryset.filter(stream=stream)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['grades'] = Class.GRADE_CHOICES
        context['streams'] = Class.STREAM_CHOICES
        return context

@method_decorator([login_required, role_required(['admin'])], name='dispatch')
class ClassCreateView(CreateView):
    model = Class
    form_class = ClassForm
    template_name = 'courses/class_form.html'
    success_url = reverse_lazy('courses:class_list')

    def form_valid(self, form):
        class_obj = form.save(commit=False)
        class_obj.name = f"Grade {class_obj.grade} {class_obj.stream}"
        if class_obj.section:
            class_obj.name += f" ({class_obj.section})"
        class_obj.save()

        # Auto-assign subjects based on stream
        self.assign_subjects(class_obj)

        AuditLog.objects.create(
            user=self.request.user,
            action='CREATE',
            model_name='Class',
            object_id=class_obj.id,
            description=f'Created class: {class_obj.name}',
            ip_address=self.request.META.get('REMOTE_ADDR', '0.0.0.0')
        )
        messages.success(self.request, f'Class {class_obj.name} created successfully with appropriate subjects!')
        return redirect(self.success_url)

    def assign_subjects(self, class_obj):
        # Common subjects for all streams
        common_subjects = Subject.objects.filter(category='COMMON', is_active=True)
        for subject in common_subjects:
            ClassSubject.objects.create(class_obj=class_obj, subject=subject)

        # Stream-specific subjects
        if class_obj.stream == 'STEM':
            stream_subjects = Subject.objects.filter(category='STEM', is_active=True)
        elif class_obj.stream == 'REGULAR':
            stream_subjects = Subject.objects.filter(category='REGULAR', is_active=True)
        elif class_obj.stream == 'ARTS':
            # Arts stream gets a mix of Regular subjects plus Art & Design
            stream_subjects = Subject.objects.filter(
                models.Q(category='REGULAR') | models.Q(code='ART_AND_DESIGN'),
                is_active=True
            )

        for subject in stream_subjects:
            ClassSubject.objects.create(class_obj=class_obj, subject=subject)

@method_decorator([login_required, role_required(['admin'])], name='dispatch')
class ClassUpdateView(UpdateView):
    model = Class
    form_class = ClassForm
    template_name = 'courses/class_form.html'
    success_url = reverse_lazy('courses:class_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        AuditLog.objects.create(
            user=self.request.user,
            action='UPDATE',
            model_name='Class',
            object_id=self.object.id,
            description=f'Updated class: {self.object.name}',
            ip_address=self.request.META.get('REMOTE_ADDR', '0.0.0.0')
        )
        messages.success(self.request, 'Class updated successfully!')
        return response

@method_decorator([login_required, role_required(['admin'])], name='dispatch')
class ClassDeleteView(DeleteView):
    model = Class
    template_name = 'courses/class_confirm_delete.html'
    success_url = reverse_lazy('courses:class_list')

    def delete(self, request, *args, **kwargs):
        class_obj = self.get_object()
        AuditLog.objects.create(
            user=request.user,
            action='DELETE',
            model_name='Class',
            object_id=class_obj.id,
            description=f'Deleted class: {class_obj.name}',
            ip_address=request.META.get('REMOTE_ADDR', '0.0.0.0')
        )
        messages.success(request, 'Class deleted successfully!')
        return super().delete(request, *args, **kwargs)

@method_decorator([login_required, role_required(['admin', 'teacher'])], name='dispatch')
class SubjectListView(ListView):
    model = Subject
    template_name = 'courses/subject_list.html'
    context_object_name = 'subjects'

    def get_queryset(self):
        queryset = Subject.objects.all()
        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(category=category)
        return queryset

@method_decorator([login_required, role_required(['admin'])], name='dispatch')
class SubjectCreateView(CreateView):
    model = Subject
    form_class = SubjectForm
    template_name = 'courses/subject_form.html'
    success_url = reverse_lazy('courses:subject_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        AuditLog.objects.create(
            user=self.request.user,
            action='CREATE',
            model_name='Subject',
            object_id=self.object.id,
            description=f'Created subject: {self.object.name}',
            ip_address=self.request.META.get('REMOTE_ADDR', '0.0.0.0')
        )
        messages.success(self.request, 'Subject created successfully!')
        return response

@login_required
@role_required(['admin', 'teacher'])
def class_subject_list(request, class_id):
    class_obj = get_object_or_404(Class, id=class_id)
    class_subjects = ClassSubject.objects.filter(class_obj=class_obj)

    if request.method == 'POST':
        form = ClassSubjectForm(request.POST, class_obj=class_obj)
        if form.is_valid():
            class_subject = form.save(commit=False)
            class_subject.class_obj = class_obj
            class_subject.save()
            messages.success(request, 'Subject assigned to class successfully!')
            return redirect('courses:class_subject_list', class_id=class_id)
    else:
        form = ClassSubjectForm(class_obj=class_obj)

    return render(request, 'courses/class_subject_list.html', {
        'class_obj': class_obj,
        'class_subjects': class_subjects,
        'form': form
    })

@login_required
@role_required(['admin'])
def class_subject_delete(request, pk):
    class_subject = get_object_or_404(ClassSubject, pk=pk)
    class_id = class_subject.class_obj.id
    class_subject.delete()
    messages.success(request, 'Subject removed from class successfully!')
    return redirect('courses:class_subject_list', class_id=class_id)