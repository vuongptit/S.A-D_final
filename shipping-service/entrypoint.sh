#!/bin/sh
set -e

if [ -n "$DATABASE_URL" ] && echo "$DATABASE_URL" | grep -q "shipping-db"; then
  echo "Waiting for database..."
  while ! nc -z shipping-db 5432; do
    sleep 1
  done
  echo "Database is ready!"
fi

echo "Running migrations..."
python manage.py migrate --noinput

echo "Starting server..."
exec gunicorn config.wsgi:application --bind 0.0.0.0:8000
