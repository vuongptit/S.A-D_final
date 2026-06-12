#!/bin/sh
set -e

echo "Waiting for database..."
while ! nc -z product-db 5432; do
  sleep 1
done
echo "Database is ready!"

echo "Running migrations..."
python manage.py migrate --noinput

echo "Starting server..."
exec gunicorn config.wsgi:application --bind 0.0.0.0:8000
