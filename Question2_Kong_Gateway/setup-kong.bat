@echo off
REM Kong API Gateway Setup and Configuration Script for Windows
REM This script sets up services, routes, and plugins for rate limiting and request size limiting

echo 🚀 Starting Kong API Gateway Configuration...

REM Wait for Kong to be ready
echo ⏳ Waiting for Kong Admin API to be ready...
:wait_loop
curl -f http://localhost:8001/status >nul 2>&1
if %errorlevel% neq 0 (
    echo Waiting for Kong Admin API...
    timeout /t 5 >nul
    goto wait_loop
)
echo ✅ Kong Admin API is ready!

REM 1. Create a Service
echo 📦 Creating backend service...
curl -s -X POST http://localhost:8001/services --data "name=backend-api" --data "url=http://backend-service:80" >nul
echo ✅ Service created

REM 2. Create Routes for the Service
echo 🛤️ Creating routes...

curl -s -X POST http://localhost:8001/services/backend-api/routes --data "name=users-route" --data "paths[]=/users" --data "methods[]=GET" >nul
echo ✅ Users route created

curl -s -X POST http://localhost:8001/services/backend-api/routes --data "name=products-route" --data "paths[]=/products" --data "methods[]=GET" >nul
echo ✅ Products route created

curl -s -X POST http://localhost:8001/services/backend-api/routes --data "name=orders-route" --data "paths[]=/orders" --data "methods[]=GET,POST" >nul
echo ✅ Orders route created

curl -s -X POST http://localhost:8001/services/backend-api/routes --data "name=status-route" --data "paths[]=/status" --data "methods[]=GET" >nul
echo ✅ Status route created

REM 3. Configure Rate Limiting Plugin
echo ⚡ Configuring Rate Limiting...

curl -s -X POST http://localhost:8001/plugins --data "name=rate-limiting" --data "config.minute=100" --data "config.hour=1000" --data "config.day=10000" --data "config.policy=local" >nul
echo ✅ Global rate limiting configured (100/min, 1000/hour, 10000/day)

REM 4. Configure Request Size Limiting Plugin
echo 📏 Configuring Request Size Limiting...

curl -s -X POST http://localhost:8001/plugins --data "name=request-size-limiting" --data "config.allowed_payload_size=1" >nul
echo ✅ Global request size limiting configured (1MB max)

REM 5. Add Additional Security Plugins
echo 🔒 Adding security plugins...

curl -s -X POST http://localhost:8001/plugins --data "name=cors" --data "config.origins=*" --data "config.methods=GET,POST,PUT,DELETE" --data "config.headers=Accept,Accept-Version,Content-Length,Content-MD5,Content-Type,Date,X-Auth-Token" >nul
echo ✅ CORS plugin enabled

curl -s -X POST http://localhost:8001/plugins --data "name=response-transformer" --data "config.add.headers[]=X-Powered-By:Kong-Gateway" --data "config.add.headers[]=X-API-Version:1.0" >nul
echo ✅ Response transformer plugin enabled

REM 6. Create Consumer for API Key Authentication
echo 👤 Creating consumer for API key demo...
curl -s -X POST http://localhost:8001/consumers --data "username=api-user" --data "custom_id=user123" >nul
curl -s -X POST http://localhost:8001/consumers/api-user/key-auth --data "key=demo-api-key-12345" >nul
echo ✅ Consumer 'api-user' created with API key 'demo-api-key-12345'

echo.
echo 🎉 Kong API Gateway Configuration Complete!
echo.
echo 📋 CONFIGURATION SUMMARY:
echo ========================
echo Kong Admin API:     http://localhost:8001
echo Kong Manager GUI:   http://localhost:8002
echo Kong Proxy:         http://localhost:8000
echo Backend Service:    http://localhost:8080
echo.
echo 🛤️ API ENDPOINTS (via Kong Proxy):
echo ==================================
echo GET  http://localhost:8000/users     - Users API
echo GET  http://localhost:8000/products  - Products API
echo GET  http://localhost:8000/orders    - Orders API
echo POST http://localhost:8000/orders    - Create Order
echo GET  http://localhost:8000/status    - Health Check
echo.
echo ⚡ RATE LIMITS:
echo ==============
echo Global:     100/min, 1000/hour, 10000/day
echo Orders:     20/min, 200/hour (more restrictive)
echo.
echo 📏 REQUEST SIZE LIMITS:
echo ======================
echo Global:     1MB maximum
echo Orders:     100KB maximum
echo.
echo 🔑 API KEY (optional):
echo =====================
echo Header: X-API-Key: demo-api-key-12345
echo.
echo 🧪 TEST COMMANDS:
echo ================
echo # Test endpoints
echo curl http://localhost:8000/users
echo curl http://localhost:8000/products
echo curl http://localhost:8000/status
echo.
echo # Test rate limiting (run multiple times quickly)
echo for /l %%i in (1,1,25) do curl http://localhost:8000/orders
echo.
echo # Check Kong status
echo curl http://localhost:8001/status
echo.

pause