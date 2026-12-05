import os
import shutil
from pathlib import Path

# Ensure sqlite DB is in writable /tmp before Django loads
BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / 'db.sqlite3'
TMP_DB = Path('/tmp/db.sqlite3')

if not TMP_DB.exists() and DB_FILE.exists():
    try:
        shutil.copyfile(DB_FILE, TMP_DB)
    except Exception as e:
        print(f"Error copying db: {e}")

if TMP_DB.exists():
    try:
        os.chmod(TMP_DB, 0o666)
    except Exception as e:
        print(f"Error setting db permissions: {e}")

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

from django.core.wsgi import get_wsgi_application
app = get_wsgi_application()
