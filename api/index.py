import os
import sys

# Ensure root directory is on Python path so all modules/blueprints resolve properly
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from app import app

# WSGI middleware to normalize PATH_INFO if Vercel routes through /api/index
class StripApiPrefixMiddleware:
    def __init__(self, wsgi_app):
        self.wsgi_app = wsgi_app

    def __call__(self, environ, start_response):
        path_info = environ.get('PATH_INFO', '')
        if path_info.startswith('/api/index'):
            environ['PATH_INFO'] = path_info[len('/api/index'):] or '/'
        return self.wsgi_app(environ, start_response)

app.wsgi_app = StripApiPrefixMiddleware(app.wsgi_app)
