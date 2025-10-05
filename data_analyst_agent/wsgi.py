"""
WSGI config for data_analyst_agent project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'data_analyst_agent.settings')

application = get_wsgi_application()