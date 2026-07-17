import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _

class PasswordComplexityValidator:
    def validate(self, password, user=None):
        if not re.findall('[A-Z]', password): raise ValidationError(_('Password must contain at least one uppercase letter.'))
        if not re.findall('[a-z]', password): raise ValidationError(_('Password must contain at least one lowercase letter.'))
        if not re.findall('[0-9]', password): raise ValidationError(_('Password must contain at least one digit.'))
        if not re.findall('[!@#$%^&*(),.?":{}|<>]', password): raise ValidationError(_('Password must contain at least one special character.'))
    def get_help_text(self): return _('Password must contain uppercase, lowercase, digit, and special character.')

def validate_zambian_phone(value):
    if not re.match(r'^(\+260|0)?[79]\d{8}$', value): raise ValidationError(_('Enter a valid Zambian phone number.'))
