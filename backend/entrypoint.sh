#!/bin/bash
set -e

echo "Waiting for PostgreSQL..."
while ! pg_isready -h "${DB_HOST:-db}" -p "${DB_PORT:-5432}" -U "${DB_USER:-postgres}" 2>/dev/null; do
  sleep 1
done
echo "PostgreSQL is ready."

echo "Waiting for Redis..."
while ! python -c "import redis; r=redis.from_url('${REDIS_URL:-redis://redis:6379/0}'); r.ping()" 2>/dev/null; do
  sleep 1
done
echo "Redis is ready."

python manage.py migrate --noinput
python manage.py collectstatic --noinput

if [ "${CREATE_SUPERUSER:-false}" = "true" ]; then
  python manage.py shell -c "
from django.contrib.auth import get_user_model;
User = get_user_model();
if not User.objects.filter(username='${SUPERUSER_USERNAME:-admin}').exists():
    User.objects.create_superuser(
        username='${SUPERUSER_USERNAME:-admin}',
        email='${SUPERUSER_EMAIL:-admin@example.com}',
        password='${SUPERUSER_PASSWORD:-admin123}'
    );
    print('Superuser created.')
else:
    print('Superuser already exists.')
"
fi

exec "$@"
