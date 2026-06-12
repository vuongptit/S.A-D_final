#!/usr/bin/env bash

set -e

SERVICE_NAME=$1
PORT=${2:-8000}

if [ -z "$SERVICE_NAME" ]; then
  echo "Usage: ./init-service.sh <service-name> [port]"
  echo "Example: ./init-service.sh order-service 8001"
  exit 1
fi

echo "Initializing Django microservice: $SERVICE_NAME"
echo "Port: $PORT"

# Validate service name
if [[ ! "$SERVICE_NAME" =~ ^[a-zA-Z0-9_-]+$ ]]; then
  echo "Invalid service name. Use only letters, numbers, hyphen, or underscore."
  exit 1
fi

# Create .env from example
if [ ! -f ".env" ]; then
  if [ -f ".env.example" ]; then
    cp .env.example .env
    echo "Created .env from .env.example"
  else
    echo "Warning: .env.example not found"
  fi
else
  echo ".env already exists, skipped"
fi

# Update docker-compose.yml
if [ -f "docker-compose.yml" ]; then
  sed -i.bak "s/container_name: .*/container_name: $SERVICE_NAME/g" docker-compose.yml
  sed -i.bak "s/- \"[0-9]\+:8000\"/- \"$PORT:8000\"/g" docker-compose.yml
  sed -i.bak "s/django-ms:/$SERVICE_NAME:/g" docker-compose.yml
  rm -f docker-compose.yml.bak
  echo "Updated docker-compose.yml"
else
  echo "Warning: docker-compose.yml not found"
fi

# Update health check service name in app/views.py
if [ -f "app/views.py" ]; then
  sed -i.bak "s/\"service\": \".*\"/\"service\": \"$SERVICE_NAME\"/g" app/views.py
  rm -f app/views.py.bak
  echo "Updated app/views.py"
fi

# Remove old git history
if [ -d ".git" ]; then
  rm -rf .git
  echo "Removed old .git"
fi

# Init new git repo
git init
git add .
git commit -m "init $SERVICE_NAME" || true

echo ""
echo "Done."
echo ""
echo "Next steps:"
echo "  python -m venv venv"
echo "  source venv/bin/activate"
echo "  pip install -r requirements.txt"
echo "  python manage.py migrate"
echo "  python manage.py runserver"
echo ""
echo "Or with Docker:"
echo "  docker compose up --build"
echo ""
echo "Health check:"
echo "  http://localhost:$PORT/api/health"