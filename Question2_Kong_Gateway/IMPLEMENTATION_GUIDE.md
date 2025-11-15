# Question 2: Kong API Gateway Implementation Guide

## Quick Start Guide

### Prerequisites
- Docker and Docker Compose installed
- curl command-line tool
- Basic understanding of REST APIs
- 4GB+ available RAM for containers

### 1. **Environment Setup**

#### **Windows Setup:**
```powershell
# Check Docker installation
docker --version
docker-compose --version

# Clone or navigate to project directory
cd "Question2_Kong_Gateway"

# Start Kong stack
docker-compose up -d

# Wait for services to be ready (2-3 minutes)
docker-compose ps
```

#### **Linux/Mac Setup:**
```bash
# Check Docker installation
docker --version
docker-compose --version

# Navigate to project directory
cd Question2_Kong_Gateway

# Start Kong stack
docker-compose up -d

# Monitor startup
docker-compose logs -f kong
```

### 2. **Service Verification**
```bash
# Check all containers are running
docker-compose ps

# Expected output:
#   kong-database    postgres:13         Up      5432/tcp
#   kong-migration   kong:3.4.0.0        Exit 0  
#   kong-gateway     kong:3.4.0.0        Up      8000-8002/tcp
#   backend-service  nginx:alpine        Up      8080/tcp

# Test Kong Admin API
curl http://localhost:8001/status

# Test Kong Proxy
curl http://localhost:8000/
```

### 3. **Initial Configuration**
Run the setup script to configure services, routes, and plugins:

#### **Windows:**
```powershell
# Run configuration script
.\setup-kong.bat

# Or manually configure (see manual setup section)
```

#### **Linux/Mac:**
```bash
# Make script executable
chmod +x setup-kong.sh

# Run configuration script
./setup-kong.sh
```

## Manual Configuration Steps

### 1. **Create Backend Service**
```bash
# Create a service pointing to backend
curl -X POST http://localhost:8001/services \
  --data "name=backend-api" \
  --data "url=http://backend-service:80"

# Verify service creation
curl http://localhost:8001/services/backend-api
```

### 2. **Configure Routes**
```bash
# Users API route
curl -X POST http://localhost:8001/services/backend-api/routes \
  --data "name=users-route" \
  --data "paths[]=/users" \
  --data "methods[]=GET"

# Products API route  
curl -X POST http://localhost:8001/services/backend-api/routes \
  --data "name=products-route" \
  --data "paths[]=/products" \
  --data "methods[]=GET"

# Orders API route (GET and POST)
curl -X POST http://localhost:8001/services/backend-api/routes \
  --data "name=orders-route" \
  --data "paths[]=/orders" \
  --data "methods[]=GET" \
  --data "methods[]=POST"

# Health check route
curl -X POST http://localhost:8001/services/backend-api/routes \
  --data "name=status-route" \
  --data "paths[]=/status" \
  --data "methods[]=GET"
```

### 3. **Enable Rate Limiting**
```bash
# Global rate limiting
curl -X POST http://localhost:8001/plugins \
  --data "name=rate-limiting" \
  --data "config.minute=100" \
  --data "config.hour=1000" \
  --data "config.day=10000" \
  --data "config.policy=local"

# More restrictive for orders endpoint
curl -X POST http://localhost:8001/routes/orders-route/plugins \
  --data "name=rate-limiting" \
  --data "config.minute=20" \
  --data "config.hour=200"
```

### 4. **Configure Request Size Limiting**
```bash
# Global request size limit (1MB)
curl -X POST http://localhost:8001/plugins \
  --data "name=request-size-limiting" \
  --data "config.allowed_payload_size=1"

# Smaller limit for orders (100KB)
curl -X POST http://localhost:8001/routes/orders-route/plugins \
  --data "name=request-size-limiting" \
  --data "config.allowed_payload_size=0.1"
```

### 5. **Setup Authentication (Optional)**
```bash
# Create consumer
curl -X POST http://localhost:8001/consumers \
  --data "username=api-user" \
  --data "custom_id=user123"

# Generate API key for consumer
curl -X POST http://localhost:8001/consumers/api-user/key-auth \
  --data "key=demo-api-key-12345"

# Enable API key authentication (optional - can be enabled per route)
curl -X POST http://localhost:8001/routes/orders-route/plugins \
  --data "name=key-auth" \
  --data "config.key_names[]=X-API-Key"
```

### 6. **Additional Security Plugins**
```bash
# CORS support
curl -X POST http://localhost:8001/plugins \
  --data "name=cors" \
  --data "config.origins=*" \
  --data "config.methods=GET,POST,PUT,DELETE" \
  --data "config.headers=Accept,Content-Type,X-API-Key"

# Response transformation (add custom headers)
curl -X POST http://localhost:8001/plugins \
  --data "name=response-transformer" \
  --data "config.add.headers[]=X-Powered-By:Kong-Gateway" \
  --data "config.add.headers[]=X-API-Version:1.0"
```

## Testing the Setup

### 1. **Basic API Tests**
```bash
# Test all endpoints
curl http://localhost:8000/users
curl http://localhost:8000/products  
curl http://localhost:8000/orders
curl http://localhost:8000/status

# Expected responses should show backend data
```

### 2. **Rate Limiting Tests**
```bash
# Test normal usage (should work)
for i in {1..10}; do
  echo "Request $i:"
  curl -w "HTTP Status: %{http_code}\n" http://localhost:8000/orders
done

# Test rate limiting (should start failing after limit)
echo "Testing rate limiting with rapid requests..."
for i in {1..25}; do
  response=$(curl -s -w "%{http_code}" http://localhost:8000/orders)
  status_code=${response: -3}
  if [ "$status_code" == "429" ]; then
    echo "Request $i: Rate limited (429) ⚠️"
  else
    echo "Request $i: Success (200) ✅"
  fi
  sleep 0.1
done
```

### 3. **Request Size Limiting Tests**
```bash
# Small payload test (should succeed)
curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "product_id": 1, "quantity": 2}' \
  -w "HTTP Status: %{http_code}\n"

# Large payload test (should fail with 413)
large_data=$(python -c "print('x' * 200000)")
curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -d "{\"data\": \"$large_data\"}" \
  -w "HTTP Status: %{http_code}\n"
```

### 4. **Authentication Tests**
```bash
# Test with valid API key
curl -H "X-API-Key: demo-api-key-12345" \
  http://localhost:8000/orders \
  -w "HTTP Status: %{http_code}\n"

# Test with invalid API key  
curl -H "X-API-Key: invalid-key" \
  http://localhost:8000/orders \
  -w "HTTP Status: %{http_code}\n"

# Test without API key (if authentication required)
curl http://localhost:8000/orders \
  -w "HTTP Status: %{http_code}\n"
```

### 5. **Performance Testing with curl**
```bash
# Simple load test
echo "Running load test (100 concurrent requests)..."
seq 1 100 | xargs -n1 -P10 -I{} curl -s http://localhost:8000/users > /dev/null
echo "Load test completed"

# Measure response times
echo "Measuring response times..."
for i in {1..5}; do
  curl -w "Response time: %{time_total}s\n" -s -o /dev/null http://localhost:8000/users
done
```

## Python Test Suite

Run the comprehensive Python test suite:

```bash
# Install required Python packages
pip install requests

# Run the test suite
python test_kong.py
```

### Test Suite Features:
- **Health Check**: Verify Kong and backend services
- **Configuration Check**: Validate services, routes, and plugins
- **Rate Limiting**: Automated rate limit testing
- **Request Size**: Payload size limit validation
- **Authentication**: API key authentication testing
- **Concurrent Requests**: Multi-threaded load testing

## Kong Manager GUI

Access the web-based administration interface:

### URL: `http://localhost:8002`

### Features:
- **Dashboard**: Overview of API traffic and health
- **Services**: Visual service configuration
- **Routes**: Route management and testing
- **Plugins**: Plugin configuration and monitoring
- **Consumers**: User and authentication management
- **Certificates**: SSL certificate management

### Navigation:
1. **Workspaces**: Select default workspace
2. **Services**: View and configure backend services
3. **Routes**: Manage API routes and paths
4. **Plugins**: Enable and configure plugins
5. **Consumers**: Manage API consumers and credentials

## Configuration Management

### 1. **View Current Configuration**
```bash
# List all services
curl http://localhost:8001/services | jq '.'

# List all routes
curl http://localhost:8001/routes | jq '.'

# List all plugins
curl http://localhost:8001/plugins | jq '.'

# List all consumers
curl http://localhost:8001/consumers | jq '.'
```

### 2. **Update Configuration**
```bash
# Update service
curl -X PATCH http://localhost:8001/services/backend-api \
  --data "url=http://new-backend:8080"

# Update rate limits
curl -X PATCH http://localhost:8001/plugins/{plugin-id} \
  --data "config.minute=200"

# Add new route
curl -X POST http://localhost:8001/services/backend-api/routes \
  --data "name=new-route" \
  --data "paths[]=/new-endpoint"
```

### 3. **Remove Configuration**
```bash
# Remove plugin
curl -X DELETE http://localhost:8001/plugins/{plugin-id}

# Remove route
curl -X DELETE http://localhost:8001/routes/{route-id}

# Remove service (removes associated routes)
curl -X DELETE http://localhost:8001/services/{service-id}
```

## Monitoring and Logging

### 1. **Kong Status and Metrics**
```bash
# Kong health status
curl http://localhost:8001/status

# Plugin status
curl http://localhost:8001/plugins/enabled

# Service health
curl http://localhost:8001/services/backend-api/health
```

### 2. **Access Logs**
```bash
# View Kong container logs
docker logs kong-gateway

# Follow real-time logs
docker logs -f kong-gateway

# View specific log lines
docker logs kong-gateway | grep "rate-limiting"
```

### 3. **Enable Additional Logging**
```bash
# File logging plugin
curl -X POST http://localhost:8001/plugins \
  --data "name=file-log" \
  --data "config.path=/tmp/kong.log"

# HTTP logging to external service
curl -X POST http://localhost:8001/plugins \
  --data "name=http-log" \
  --data "config.http_endpoint=http://logging-service/logs"
```

## Production Deployment

### 1. **Environment Variables**
```bash
# Database configuration
KONG_DATABASE=postgres
KONG_PG_HOST=your-postgres-host
KONG_PG_USER=kong
KONG_PG_PASSWORD=secure-password
KONG_PG_DATABASE=kong

# Performance tuning
KONG_WORKER_PROCESSES=auto
KONG_WORKER_CONNECTIONS=1024

# Security
KONG_ADMIN_LISTEN=127.0.0.1:8001
KONG_PROXY_LISTEN=0.0.0.0:8000 ssl
```

### 2. **SSL Configuration**
```bash
# Add SSL certificate
curl -X POST http://localhost:8001/certificates \
  --form "cert=@cert.pem" \
  --form "key=@key.pem"

# Create SNI for domain
curl -X POST http://localhost:8001/snis \
  --data "name=api.yourdomain.com" \
  --data "certificate.id={certificate-id}"
```

### 3. **Load Balancing**
```bash
# Create upstream
curl -X POST http://localhost:8001/upstreams \
  --data "name=backend-cluster" \
  --data "algorithm=round-robin"

# Add targets
curl -X POST http://localhost:8001/upstreams/backend-cluster/targets \
  --data "target=backend-1:80"
curl -X POST http://localhost:8001/upstreams/backend-cluster/targets \
  --data "target=backend-2:80"

# Update service to use upstream
curl -X PATCH http://localhost:8001/services/backend-api \
  --data "host=backend-cluster"
```

## Troubleshooting

### 1. **Common Issues**

#### **Kong won't start:**
```bash
# Check container status
docker-compose ps

# View startup logs
docker-compose logs kong-migration
docker-compose logs kong-gateway

# Check database connectivity
docker-compose exec kong-database psql -U kong -d kong -c "SELECT 1;"
```

#### **502 Bad Gateway:**
```bash
# Check backend service
curl http://localhost:8080/

# Verify service configuration
curl http://localhost:8001/services/backend-api

# Check upstream health
curl http://localhost:8001/upstreams/backend-cluster/health
```

#### **Rate limiting not working:**
```bash
# Check plugin configuration
curl http://localhost:8001/plugins | jq '.data[] | select(.name=="rate-limiting")'

# Test with verbose output
curl -v http://localhost:8000/orders

# Check rate limit headers
curl -I http://localhost:8000/orders | grep -i rate
```

### 2. **Debug Commands**
```bash
# Check Kong configuration
curl http://localhost:8001/status | jq '.'

# Validate configuration
docker-compose exec kong kong config parse /usr/local/kong/kong.conf

# Test backend connectivity from Kong
docker-compose exec kong curl http://backend-service:80/
```

### 3. **Performance Issues**
```bash
# Check container resources
docker stats kong-gateway

# Monitor database connections
docker-compose exec kong-database psql -U kong -d kong -c "SELECT * FROM pg_stat_activity;"

# Check Kong worker processes
docker-compose exec kong ps aux | grep nginx
```

## Advanced Configuration

### 1. **Custom Plugin Development**
```lua
-- custom-plugin/handler.lua
local CustomHandler = {}

function CustomHandler:access(conf)
  kong.log.info("Custom plugin executed")
  -- Custom logic here
end

return CustomHandler
```

### 2. **Rate Limiting with Redis**
```bash
# Configure Redis policy
curl -X PATCH http://localhost:8001/plugins/{rate-limiting-plugin-id} \
  --data "config.policy=redis" \
  --data "config.redis_host=redis.example.com" \
  --data "config.redis_port=6379"
```

### 3. **Advanced Authentication**
```bash
# JWT authentication
curl -X POST http://localhost:8001/plugins \
  --data "name=jwt" \
  --data "config.secret_is_base64=false"

# OAuth 2.0 setup
curl -X POST http://localhost:8001/plugins \
  --data "name=oauth2" \
  --data "config.scopes=read,write" \
  --data "config.mandatory_scope=true"
```

This implementation guide provides everything needed to deploy and configure Kong API Gateway with comprehensive rate limiting and security features. The step-by-step instructions ensure proper setup and testing of all components.