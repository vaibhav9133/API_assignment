#!/bin/bash

# Kong API Gateway Setup and Configuration Script
# This script sets up services, routes, and plugins for rate limiting and request size limiting

echo "🚀 Starting Kong API Gateway Configuration..."

# Wait for Kong to be ready
echo "⏳ Waiting for Kong Admin API to be ready..."
until curl -f http://localhost:8001/status > /dev/null 2>&1; do
    echo "Waiting for Kong Admin API..."
    sleep 5
done
echo "✅ Kong Admin API is ready!"

# 1. Create a Service
echo "📦 Creating backend service..."
SERVICE_RESPONSE=$(curl -s -X POST http://localhost:8001/services \
  --data "name=backend-api" \
  --data "url=http://backend-service:80")

SERVICE_ID=$(echo $SERVICE_RESPONSE | grep -o '"id":"[^"]*' | cut -d'"' -f4)
echo "✅ Service created with ID: $SERVICE_ID"

# 2. Create Routes for the Service
echo "🛤️ Creating routes..."

# Route for /api/users
curl -s -X POST http://localhost:8001/services/backend-api/routes \
  --data "name=users-route" \
  --data "paths[]=/users" \
  --data "methods[]=GET" > /dev/null
echo "✅ Users route created"

# Route for /api/products  
curl -s -X POST http://localhost:8001/services/backend-api/routes \
  --data "name=products-route" \
  --data "paths[]=/products" \
  --data "methods[]=GET" > /dev/null
echo "✅ Products route created"

# Route for /api/orders
curl -s -X POST http://localhost:8001/services/backend-api/routes \
  --data "name=orders-route" \
  --data "paths[]=/orders" \
  --data "methods[]=GET,POST" > /dev/null
echo "✅ Orders route created"

# Route for /api/status
curl -s -X POST http://localhost:8001/services/backend-api/routes \
  --data "name=status-route" \
  --data "paths[]=/status" \
  --data "methods[]=GET" > /dev/null
echo "✅ Status route created"

# 3. Configure Rate Limiting Plugin
echo "⚡ Configuring Rate Limiting..."

# Global rate limiting (applies to all routes)
curl -s -X POST http://localhost:8001/plugins \
  --data "name=rate-limiting" \
  --data "config.minute=100" \
  --data "config.hour=1000" \
  --data "config.day=10000" \
  --data "config.policy=local" > /dev/null
echo "✅ Global rate limiting configured (100/min, 1000/hour, 10000/day)"

# Specific rate limiting for orders endpoint (more restrictive)
ORDERS_ROUTE_ID=$(curl -s http://localhost:8001/routes | grep -A 20 "orders-route" | grep '"id"' | head -1 | grep -o '"[^"]*"' | sed 's/"//g')
curl -s -X POST http://localhost:8001/routes/$ORDERS_ROUTE_ID/plugins \
  --data "name=rate-limiting" \
  --data "config.minute=20" \
  --data "config.hour=200" \
  --data "config.policy=local" > /dev/null
echo "✅ Orders endpoint rate limiting configured (20/min, 200/hour)"

# 4. Configure Request Size Limiting Plugin
echo "📏 Configuring Request Size Limiting..."

# Global request size limiting
curl -s -X POST http://localhost:8001/plugins \
  --data "name=request-size-limiting" \
  --data "config.allowed_payload_size=1" > /dev/null
echo "✅ Global request size limiting configured (1MB max)"

# Specific request size limiting for orders endpoint (smaller limit)
curl -s -X POST http://localhost:8001/routes/$ORDERS_ROUTE_ID/plugins \
  --data "name=request-size-limiting" \
  --data "config.allowed_payload_size=0.1" > /dev/null
echo "✅ Orders endpoint request size limiting configured (100KB max)"

# 5. Add Additional Security Plugins
echo "🔒 Adding security plugins..."

# CORS Plugin
curl -s -X POST http://localhost:8001/plugins \
  --data "name=cors" \
  --data "config.origins=*" \
  --data "config.methods=GET,POST,PUT,DELETE" \
  --data "config.headers=Accept,Accept-Version,Content-Length,Content-MD5,Content-Type,Date,X-Auth-Token" > /dev/null
echo "✅ CORS plugin enabled"

# Request/Response Transformer (add headers)
curl -s -X POST http://localhost:8001/plugins \
  --data "name=response-transformer" \
  --data "config.add.headers[]=X-Powered-By:Kong-Gateway" \
  --data "config.add.headers[]=X-API-Version:1.0" > /dev/null
echo "✅ Response transformer plugin enabled"

# 6. Create Consumer for API Key Authentication (Optional)
echo "👤 Creating consumer for API key demo..."
CONSUMER_RESPONSE=$(curl -s -X POST http://localhost:8001/consumers \
  --data "username=api-user" \
  --data "custom_id=user123")

# Create API Key for the consumer
API_KEY_RESPONSE=$(curl -s -X POST http://localhost:8001/consumers/api-user/key-auth \
  --data "key=demo-api-key-12345")
echo "✅ Consumer 'api-user' created with API key 'demo-api-key-12345'"

# 7. Display Configuration Summary
echo ""
echo "🎉 Kong API Gateway Configuration Complete!"
echo ""
echo "📋 CONFIGURATION SUMMARY:"
echo "========================"
echo "Kong Admin API:     http://localhost:8001"
echo "Kong Manager GUI:   http://localhost:8002"
echo "Kong Proxy:         http://localhost:8000"
echo "Backend Service:    http://localhost:8080"
echo ""
echo "🛤️ API ENDPOINTS (via Kong Proxy):"
echo "=================================="
echo "GET  http://localhost:8000/users     - Users API"
echo "GET  http://localhost:8000/products  - Products API" 
echo "GET  http://localhost:8000/orders    - Orders API"
echo "POST http://localhost:8000/orders    - Create Order"
echo "GET  http://localhost:8000/status    - Health Check"
echo ""
echo "⚡ RATE LIMITS:"
echo "=============="
echo "Global:     100/min, 1000/hour, 10000/day"
echo "Orders:     20/min, 200/hour (more restrictive)"
echo ""
echo "📏 REQUEST SIZE LIMITS:"
echo "======================"
echo "Global:     1MB maximum"
echo "Orders:     100KB maximum"
echo ""
echo "🔑 API KEY (optional):"
echo "====================="
echo "Header: X-API-Key: demo-api-key-12345"
echo ""
echo "🧪 TEST COMMANDS:"
echo "================"
echo "# Test rate limiting"
echo "for i in {1..25}; do curl http://localhost:8000/orders; echo; done"
echo ""
echo "# Test request size limiting"
echo "curl -X POST http://localhost:8000/orders -d '{\"data\":\"$(head -c 200000 /dev/zero | tr '\0' 'a')\"}'"
echo ""
echo "# Check Kong status"
echo "curl http://localhost:8001/status"
echo ""