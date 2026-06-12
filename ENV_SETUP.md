# Environment Configuration Setup

## Overview
This project uses environment variables for configuration. Both centralized and individual service configurations are provided.

## Files Created

### Centralized Configuration
- **`.env`** - Root level environment file with all configurations organized by service
- **`.env.example`** - Template file showing all available environment variables

### Individual Service Configurations
Each service has its own `.env` file for use with Docker Compose:
- `ai-service/.env`
- `cart-service/.env`
- `frontend/.env`
- `order-service/.env`
- `payment-service/.env`
- `product-service/.env`
- `shipping-service/.env`
- `user-service/.env`

## Configuration Structure

### Common Settings
- `DEBUG` - Enable/disable debug mode
- `JWT_SIGNING_KEY` - Secret key for JWT token signing
- `INTERNAL_API_KEY` - API key for inter-service communication

### Database Configurations
Each service has its own database:
- **User Service**: MySQL (port 3307)
- **Product Service**: PostgreSQL (port 5433)
- **Cart Service**: PostgreSQL (port 5434)
- **Order Service**: PostgreSQL (port 5435)
- **Payment Service**: PostgreSQL (port 5436)
- **Shipping Service**: PostgreSQL (port 5438)
- **AI Service**: PostgreSQL (port 5437)

### AI Service Special Configuration
- **Neo4j**: Knowledge graph database (ports 7474, 7687)
- **Embedding Model**: sentence-transformers/all-MiniLM-L6-v2
- **Recommendation Weights**: LSTM (0.5), Graph (0.3), RAG (0.2)

### Payment Service (VNPay)
Configure these for payment integration:
- `VNPAY_TMN_CODE` - VNPay merchant code
- `VNPAY_HASH_SECRET` - VNPay hash secret
- `VNPAY_RETURN_URL` - Payment return URL
- `VNPAY_IPN_URL` - Payment IPN callback URL

## Usage

### Development with Docker Compose
```bash
# Start all services
docker-compose up -d

# Start specific service
docker-compose up -d user-service

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

### Local Development
Each service can be run locally using its individual `.env` file:
```bash
cd user-service
python manage.py runserver
```

## Important Notes

1. **Security**: The default values are for development only. Change all `change-me` values in production.

2. **JWT Key**: Use the same `JWT_SIGNING_KEY` across all services for proper authentication.

3. **API Key**: The `INTERNAL_API_KEY` should match across services for inter-service communication.

4. **Database URLs**: 
   - For Docker: use service names (e.g., `user-db`, `product-db`)
   - For local: use `localhost` with exposed ports

5. **VNPay**: Register at VNPay sandbox to get real credentials for testing payments.

6. **OpenAI**: Optional - add `OPENAI_API_KEY` if you want to use GPT models in AI service.

## Service URLs

When running with Docker Compose:
- **API Gateway**: http://localhost (port 80)
- **Frontend**: http://localhost:3005
- **Neo4j Browser**: http://localhost:7474

Individual services are accessible through the API gateway.

## Troubleshooting

### Database Connection Issues
- Ensure database containers are running: `docker-compose ps`
- Check database logs: `docker-compose logs user-db`

### Service Communication Issues
- Verify `INTERNAL_API_KEY` matches across services
- Check service names in URLs match docker-compose service names

### AI Service Issues
- Neo4j must be running for graph features
- Allow time for PyTorch model downloads on first run
- Check `ai-service/data/` and `ai-service/artifacts/` directories exist

## Environment Variables Reference

See `.env.example` for complete list of available environment variables and their descriptions.
