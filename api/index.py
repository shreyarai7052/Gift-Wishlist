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


def _ensure_remote_db_ready():
    """Run pending migrations and initial category seed once when a remote Postgres URL is configured."""
    if not (
        os.environ.get('DATABASE_URL')
        or os.environ.get('POSTGRES_URL')
        or os.environ.get('STORAGE_URL')
    ):
        return
    try:
        from django.db import connection
        from django.db.migrations.executor import MigrationExecutor
        from django.core.management import call_command

        executor = MigrationExecutor(connection)
        targets = executor.loader.graph.leaf_nodes()
        if executor.migration_plan(targets):
            call_command('migrate', interactive=False, verbosity=0)

        from apps.wishlists.models import Category
        if not Category.objects.exists():
            call_command('seed_demo', verbosity=0)
    except Exception as exc:
        print(f"Remote DB bootstrap warning: {exc}")


_ensure_remote_db_ready()
