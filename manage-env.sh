#!/bin/bash
# Environment Configuration Management Script
# This script helps manage environment variables across services

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_ENV="${PROJECT_ROOT}/.env"

echo "=================================="
echo "Environment Configuration Manager"
echo "=================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to check if .env files exist
check_env_files() {
    echo "Checking environment files..."
    echo ""

    local all_exist=true

    # Check root .env
    if [ -f "$ROOT_ENV" ]; then
        echo -e "${GREEN}✓${NC} Root .env exists"
    else
        echo -e "${RED}✗${NC} Root .env missing"
        all_exist=false
    fi

    # Check service .env files
    services=("ai-service" "cart-service" "frontend" "order-service" "payment-service" "product-service" "shipping-service" "user-service")

    for service in "${services[@]}"; do
        if [ -f "${PROJECT_ROOT}/${service}/.env" ]; then
            echo -e "${GREEN}✓${NC} ${service}/.env exists"
        else
            echo -e "${RED}✗${NC} ${service}/.env missing"
            all_exist=false
        fi
    done

    echo ""
    if [ "$all_exist" = true ]; then
        echo -e "${GREEN}All environment files are present!${NC}"
    else
        echo -e "${YELLOW}Some environment files are missing. Run 'init' to create them.${NC}"
    fi
}

# Function to validate environment variables
validate_env() {
    echo "Validating environment configuration..."
    echo ""

    local warnings=0

    # Check for default/insecure values that should be changed
    if grep -q "change-me" "$ROOT_ENV" 2>/dev/null; then
        echo -e "${YELLOW}⚠${NC} WARNING: Some SECRET_KEY values are still set to 'change-me'"
        warnings=$((warnings + 1))
    fi

    if grep -q "VNPAY_TMN_CODE=change-me" "$ROOT_ENV" 2>/dev/null; then
        echo -e "${YELLOW}⚠${NC} WARNING: VNPay credentials are not configured"
        warnings=$((warnings + 1))
    fi

    # Check if JWT keys match across services
    if [ -f "$ROOT_ENV" ]; then
        jwt_key=$(grep "JWT_SIGNING_KEY=" "$ROOT_ENV" | head -1 | cut -d'=' -f2)
        if [ "$jwt_key" = "dev-jwt-secret-key" ]; then
            echo -e "${YELLOW}⚠${NC} INFO: Using development JWT key"
        fi
    fi

    echo ""
    if [ $warnings -eq 0 ]; then
        echo -e "${GREEN}No critical warnings found!${NC}"
    else
        echo -e "${YELLOW}Found $warnings warning(s). Review the configuration before deploying to production.${NC}"
    fi
}

# Function to show service status
show_status() {
    echo "Checking Docker services status..."
    echo ""

    if command -v docker-compose &> /dev/null; then
        docker-compose ps
    else
        echo -e "${YELLOW}docker-compose not found${NC}"
    fi
}

# Function to copy .env.example to .env files if they don't exist
init_env() {
    echo "Initializing environment files..."
    echo ""

    if [ ! -f "$ROOT_ENV" ] && [ -f "${ROOT_ENV}.example" ]; then
        cp "${ROOT_ENV}.example" "$ROOT_ENV"
        echo -e "${GREEN}✓${NC} Created root .env from .env.example"
    fi

    services=("ai-service" "cart-service" "frontend" "order-service" "payment-service" "product-service" "shipping-service" "user-service")

    for service in "${services[@]}"; do
        service_env="${PROJECT_ROOT}/${service}/.env"
        service_example="${PROJECT_ROOT}/${service}/.env.example"

        if [ ! -f "$service_env" ] && [ -f "$service_example" ]; then
            cp "$service_example" "$service_env"
            echo -e "${GREEN}✓${NC} Created ${service}/.env"
        fi
    done

    echo ""
    echo -e "${GREEN}Environment initialization complete!${NC}"
    echo "Remember to update default values (change-me, VNPay credentials, etc.)"
}

# Main menu
case "${1:-help}" in
    check)
        check_env_files
        ;;
    validate)
        validate_env
        ;;
    status)
        show_status
        ;;
    init)
        init_env
        ;;
    help|*)
        echo "Usage: $0 {check|validate|status|init}"
        echo ""
        echo "Commands:"
        echo "  check     - Check if all .env files exist"
        echo "  validate  - Validate environment configuration"
        echo "  status    - Show Docker services status"
        echo "  init      - Initialize .env files from .env.example templates"
        echo ""
        echo "Examples:"
        echo "  $0 check       # Check which .env files exist"
        echo "  $0 validate    # Validate configuration"
        echo "  $0 init        # Create missing .env files"
        echo ""
        ;;
esac
