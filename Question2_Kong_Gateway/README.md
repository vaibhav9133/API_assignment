# Kong API Gateway - Question 2

This project demonstrates Kong API Gateway setup with rate limiting and request size limiting.

## 🏗️ Architecture

- **Kong Gateway**: API Gateway with proxy and admin interfaces
- **PostgreSQL**: Database backend for Kong
- **Backend Service**: Sample Nginx service with API endpoints
- **Rate Limiting**: Controls request frequency per consumer
- **Request Size Limiting**: Controls maximum payload size

## 📦 Prerequisites

- Docker and Docker Compose
- curl (for testing)
- Python 3.x with requests library (for automated testing)

## 🚀 Setup Instructions

### Step 1: Start the Stack
```bash
# Start all services
docker-compose up -d

# Check if all containers are running
docker-compose ps
```

### Step 2: Configure Kong (Linux/Mac)
```bash
# Make script executable
chmod +x setup-kong.sh

# Run configuration script
./setup-kong.sh
```

### Step 2: Configure Kong (Windows)
```cmd
# Run configuration script
setup-kong.bat
```

### Step 3: Verify Setup
```bash
# Check Kong status
curl http://localhost:8001/status

# Test backend service directly
curl http://localhost:8080/api/status

# Test via Kong proxy
curl http://localhost:8000/status
```

## 🔧 Kong Configuration

### Services and Routes
- **Service**: `backend-api` → `http://backend-service:80`
- **Routes**:
  - `/users` → GET requests
  - `/products` → GET requests  
  - `/orders` → GET, POST requests
  - `/status` → GET requests

### Rate Limiting
- **Global**: 100/minute, 1000/hour, 10000/day
- **Orders endpoint**: 20/minute, 200/hour (more restrictive)

### Request Size Limiting
- **Global**: 1MB maximum payload
- **Orders endpoint**: 100KB maximum payload

### Additional Plugins
- **CORS**: Cross-origin resource sharing
- **Response Transformer**: Adds custom headers
- **Consumer**: API key authentication demo

## 🧪 Testing

### Automated Testing
```bash
# Install Python dependencies
pip install requests

# Run comprehensive test suite
python test_kong.py
```

### Manual Testing

#### Test Rate Limiting
```bash
# Make rapid requests to trigger rate limiting
for i in {1..25}; do 
  curl -s http://localhost:8000/orders
  echo "Request $i completed"
done
```

#### Test Request Size Limiting
```bash
# Small request (should succeed)
curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"data": "small payload"}'

# Large request (should fail with 413)
curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"data": "'$(head -c 2000000 /dev/zero | tr '\0' 'a')'"}'
```

#### Test All Endpoints
```bash
curl http://localhost:8000/users
curl http://localhost:8000/products
curl http://localhost:8000/orders
curl http://localhost:8000/status
```

## 📊 Kong Management

### Admin API
- **URL**: http://localhost:8001
- **Status**: http://localhost:8001/status
- **Services**: http://localhost:8001/services
- **Routes**: http://localhost:8001/routes
- **Plugins**: http://localhost:8001/plugins

### Kong Manager GUI
- **URL**: http://localhost:8002
- **Features**: Visual configuration, monitoring, plugin management

## 🔍 Monitoring and Debugging

### View Rate Limiting Headers
```bash
curl -v http://localhost:8000/users
# Look for headers: X-RateLimit-Limit-*, X-RateLimit-Remaining-*
```

### Check Plugin Status
```bash
curl http://localhost:8001/plugins
```

### View Logs
```bash
# Kong logs
docker-compose logs kong

# Backend service logs
docker-compose logs backend-service
```

## 🛡️ Security Features

1. **Rate Limiting**: Prevents API abuse and DoS attacks
2. **Request Size Limiting**: Prevents large payload attacks
3. **CORS**: Controls cross-origin requests
4. **API Key Authentication**: Consumer-based access control
5. **Request/Response Transformation**: Header manipulation

## 📈 Performance Metrics

- **Throughput**: 100 requests/minute (global limit)
- **Payload**: 1MB maximum (global limit)
- **Latency**: Added ~1-5ms per request through Kong
- **Scalability**: Can handle thousands of concurrent connections

## 🏆 Assignment Deliverables

1. **Kong Gateway Setup**: Complete Docker Compose configuration
2. **Rate Limiting**: Implemented with different tiers
3. **Request Size Limiting**: Global and endpoint-specific limits
4. **Testing Scripts**: Automated and manual test procedures
5. **Documentation**: Complete setup and usage instructions
6. **Screenshots**: Captured during testing for assignment submission

## 🔧 Troubleshooting

### Common Issues
1. **Kong not starting**: Check if PostgreSQL is ready
2. **404 errors**: Verify routes are configured correctly
3. **Rate limiting not working**: Check plugin configuration
4. **Large requests not blocked**: Verify request-size-limiting plugin

### Reset Configuration
```bash
# Stop and remove containers
docker-compose down -v

# Start fresh
docker-compose up -d

# Reconfigure
./setup-kong.sh  # or setup-kong.bat on Windows
```