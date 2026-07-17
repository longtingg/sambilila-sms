import os
import sys

# Add your project directory to the sys.path
path = '/home/encrypted/sambilila_core'
if path not in sys.path:
    sys.path.append(path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'sambilila_core.settings'

from django.core.wsgi import get_wsgi_application
from whitenoise import WhiteNoise

application = get_wsgi_application()
application = WhiteNoise(application, root='/home/encrypted/sambilila_core/staticfiles')