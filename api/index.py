"""
Vercel Python Serverless entrypoint for Django REST Framework backend.
Routes all /api/* requests defined in vercel.json into Django WSGI.
"""
import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "portal_project.settings")

from portal_project.wsgi import application  # noqa: E402

# Vercel expects either `app` or `application`
app = application
