#!/bin/sh
set -e

if [ "$1" = "celery" ]; then
  exec "$@"
fi

python manage.py migrate --noinput

case "${SEED_DEMO:-False}" in
  True|true|TRUE|1|yes|YES)
    python manage.py seed_demo
    ;;
esac

python manage.py collectstatic --noinput
exec gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers "${GUNICORN_WORKERS:-3}" --timeout 120
