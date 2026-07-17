#!/bin/sh

# Exit immediately if a command exits with a non-zero status
set -e

echo "Waiting for database to be ready..."
until python -c "
import os, sys, django
from django.db import connections
from django.db.utils import OperationalError
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nutri_project.settings')
django.setup()
try:
    connections['default'].cursor()
except OperationalError:
    sys.exit(1)
sys.exit(0)
" do
  echo "Database is not ready yet, sleeping..."
  sleep 2
done

echo "Database is ready!"

# Run migrations
echo "Running database migrations..."
python manage.py migrate --no-input

# Run seed data script if needed
if [ -f "seed_recettes.py" ]; then
    echo "Seeding default recipes..."
    python seed_recettes.py || echo "Seeding script execution skipped/failed, proceeding..."
fi

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --no-input

# Execute the main command passed to the container (usually Gunicorn)
exec "$@"
