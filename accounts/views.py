from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import PasswordChangeView
from django.core.cache import cache
from django.db import models as db_models
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView

from .decorators import role_required
from .forms import CustomAuthenticationForm, CustomUserCreationForm, UserUpdateForm
from .models import AuditLog, LoginAttempt, User


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
            cache.delete(f'login_attempts_{ip}')
            login(request, user)
            LoginAttempt.objects.create(user=user, username=user.username, ip_address=ip, successful=True)
            AuditLog.objects.create(user=user, action='LOGIN', description=f'User {user.username} logged in', ip_address=ip)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            return redirect('dashboard')
        ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
        LoginAttempt.objects.create(username=request.POST.get('username', 'unknown'), ip_address=ip, successful=False)
        AuditLog.objects.create(action='SECURITY', description=f'Failed login: {request.POST.get("username", "unknown")}', ip_address=ip)
    else:
        form = CustomAuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    AuditLog.objects.create(user=request.user, action='LOGOUT', description=f'User {request.user.username} logged out', ip_address=request.META.get('REMOTE_ADDR', '0.0.0.0'))
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('accounts:login')


class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = reverse_lazy('accounts:login')

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.role == 'admin'


class UserCreateView(AdminRequiredMixin, CreateView):
    model = User
    form_class = CustomUserCreationForm
    template_name = 'accounts/user_form.html'
    success_url = reverse_lazy('accounts:user_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        AuditLog.objects.create(user=self.request.user, action='CREATE', model_name='User', object_id=self.object.id, description=f'Created user: {self.object.username}', ip_address=self.request.META.get('REMOTE_ADDR', '0.0.0.0'))
        messages.success(self.request, 'User created.')
        return response


class UserUpdateView(AdminRequiredMixin, UpdateView):
    model = User
    form_class = UserUpdateForm
    template_name = 'accounts/user_form.html'
    success_url = reverse_lazy('accounts:user_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        AuditLog.objects.create(user=self.request.user, action='UPDATE', model_name='User', object_id=self.object.id, description=f'Updated user: {self.object.username}', ip_address=self.request.META.get('REMOTE_ADDR', '0.0.0.0'))
        messages.success(self.request, 'User updated.')
        return response


class UserListView(AdminRequiredMixin, ListView):
    model = User
    template_name = 'accounts/user_list.html'
    context_object_name = 'users'
    paginate_by = 20

    def get_queryset(self):
        queryset = User.objects.all().order_by('last_name', 'first_name', 'username')
        role = self.request.GET.get('role')
        search = self.request.GET.get('search')
        if role and role != 'all':
            queryset = queryset.filter(role=role)
        if search:
            queryset = queryset.filter(
                db_models.Q(username__icontains=search)
                | db_models.Q(first_name__icontains=search)
                | db_models.Q(last_name__icontains=search)
                | db_models.Q(email__icontains=search)
            )
        return queryset


@login_required
@role_required(['admin'])
def toggle_user_status(request, pk):
    user = get_object_or_404(User, pk=pk)
    user.is_active = not user.is_active
    user.save(update_fields=['is_active', 'updated_at'])
    status = 'activated' if user.is_active else 'deactivated'
    AuditLog.objects.create(user=request.user, action='UPDATE', model_name='User', object_id=user.id, description=f'{status} user: {user.username}', ip_address=request.META.get('REMOTE_ADDR', '0.0.0.0'))
    messages.success(request, f'User {status}.')
    return redirect('accounts:user_list')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = UserUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('accounts:profile')
    else:
        form = UserUpdateForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})


class CustomPasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    template_name = 'accounts/password_change.html'
    success_url = reverse_lazy('accounts:profile')

    def form_valid(self, form):
        update_session_auth_hash(self.request, form.user)
        AuditLog.objects.create(user=self.request.user, action='SECURITY', description='Password changed', ip_address=self.request.META.get('REMOTE_ADDR', '0.0.0.0'))
        messages.success(self.request, 'Password changed.')
        return super().form_valid(form)
