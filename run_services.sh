#!/bin/bash

# Script to run all microservices

SERVICES=(
    "user-service:8001"
    "product-service:8002"
    "cart-service:8003"
    "order-service:8004"
)

echo "Starting all services..."

for service in "${SERVICES[@]}"; do
    IFS=':' read -r name port <<< "$service"
    echo "Starting $name on port $port..."
    
    # Run in background
    (cd "$name" && python manage.py runserver $port) &
done

echo ""
echo "All services started!"
echo "user-service:    http://localhost:8001"
echo "product-service: http://localhost:8002"
echo "cart-service:    http://localhost:8003"
echo "order-service:   http://localhost:8004"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for all background processes
wait
