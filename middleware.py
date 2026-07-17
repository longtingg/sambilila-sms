import logging
from django.utils import timezone
from django.core.cache import cache
from django.contrib import messages
from django.shortcuts import redirect
from accounts.models import LoginAttempt

logger = logging.getLogger('django')

class SecurityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/accounts/login/') and request.method == 'POST':
            ip = self.get_client_ip(request)
            cache_key = f'login_attempts_{ip}'
            attempts = cache.get(cache_key, 0)

            if attempts >= 5:
                messages.error(request, 'Too many login attempts. Please try again in 15 minutes.')
                return redirect('accounts:login')

            cache.set(cache_key, attempts + 1, 900)

        response = self.get_response(request)
        return response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip