from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.cache import cache
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView, ListView
from django.contrib.auth.views import PasswordChangeView
from django.db import models as db_models
from .models import User, LoginAttempt, AuditLog
from .forms import CustomUserCreationForm, CustomAuthenticationForm, UserUpdateForm
from .decorators import role_required

def login_view(request):
    if request.user.is_authenticated: return redirect('dashboard')
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            ip = request.META.get('REMOTE_ADDR','0.0.0.0')
            cache.delete(f'login_attempts_{ip}')
            login(request, user)
            LoginAttempt.objects.create(user=user, username=user.username, ip_address=ip, successful=True)
            AuditLog.objects.create(user=user, action='LOGIN', description=f'User {user.username} logged in', ip_address=ip)
            messages.success(request, f'Welcome back, {user.get_full_name()}!')
            return redirect('dashboard')
        else:
            ip = request.META.get('REMOTE_ADDR','0.0.0.0')
            LoginAttempt.objects.create(username=request.POST.get('username','unknown'), ip_address=ip, successful=False)
            AuditLog.objects.create(action='SECURITY', description=f'Failed login: {request.POST.get("username","unknown")}', ip_address=ip)
    else:
        form = CustomAuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})

@login_required
def logout_view(request):
    AuditLog.objects.create(user=request.user, action='LOGOUT', description=f'User {request.user.username} logged out', ip_address=request.META.get('REMOTE_ADDR','0.0.0.0'))
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('accounts:login')

class UserCreateView(CreateView):
    model = User; form_class = CustomUserCreationForm; template_name = 'accounts/user_form.html'; success_url = reverse_lazy('accounts:user_list')
    def form_valid(self, form):
        r = super().form_valid(form)
        AuditLog.objects.create(user=self.request.user, action='CREATE', model_name='User', object_id=self.object.id, description=f'Created user: {self.object.username}', ip_address=self.request.META.get('REMOTE_ADDR','0.0.0.0'))
        messages.success(self.request, 'User created!')
        return r

class UserUpdateView(UpdateView):
    model = User; form_class = UserUpdateForm; template_name = 'accounts/user_form.html'; success_url = reverse_lazy('accounts:user_list')
    def form_valid(self, form):
        r = super().form_valid(form)
        AuditLog.objects.create(user=self.request.user, action='UPDATE', model_name='User', object_id=self.object.id, description=f'Updated user: {self.object.username}', ip_address=self.request.META.get('REMOTE_ADDR','0.0.0.0'))
        messages.success(self.request, 'User updated!')
        return r

class UserListView(ListView):
    model = User; template_name = 'accounts/user_list.html'; context_object_name = 'users'; paginate_by = 20
    def get_queryset(self):
        qs = User.objects.all()
        role = self.request.GET.get('role')
        search = self.request.GET.get('search')
        if role and role != 'all': qs = qs.filter(role=role)
        if search: qs = qs.filter(db_models.Q(username__icontains=search)|db_models.Q(first_name__icontains=search)|db_models.Q(last_name__icontains=search)|db_models.Q(email__icontains=search))
        return qs

@login_required
@role_required(['admin'])
def toggle_user_status(request, pk):
    user = User.objects.get(pk=pk)
    user.is_active = not user.is_active
    user.save()
    a = 'activated' if user.is_active else 'deactivated'
    AuditLog.objects.create(user=request.user, action='UPDATE', model_name='User', object_id=user.id, description=f'{a} user: {user.username}', ip_address=request.META.get('REMOTE_ADDR','0.0.0.0'))
    messages.success(request, f'User {a}!')
    return redirect('accounts:user_list')

@login_required
def profile_view(request):
    if request.method == 'POST':
        form = UserUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated!')
            return redirect('accounts:profile')
    else:
        form = UserUpdateForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})

class CustomPasswordChangeView(PasswordChangeView):
    template_name = 'accounts/password_change.html'; success_url = reverse_lazy('accounts:profile')
    def form_valid(self, form):
        update_session_auth_hash(self.request, form.user)
        AuditLog.objects.create(user=self.request.user, action='SECURITY', description='Password changed', ip_address=self.request.META.get('REMOTE_ADDR','0.0.0.0'))
        messages.success(self.request, 'Password changed!')
        return super().form_valid(form)
