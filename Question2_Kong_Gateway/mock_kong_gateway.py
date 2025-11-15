#!/usr/bin/env python3
"""
Mock Kong API Gateway Implementation
===================================

This script simulates Kong Gateway functionality including:
- API Gateway routing
- Rate limiting
- Request size limiting
- Load balancing
- Authentication
- Response transformation

Since Docker is not available, this demonstrates the concepts
that would be implemented with real Kong Gateway.
"""

import time
import json
import threading
from datetime import datetime, timedelta
from collections import defaultdict, deque
import hashlib
import random

class RateLimiter:
    """Rate limiting implementation using token bucket algorithm."""
    
    def __init__(self, rate_per_minute=100, rate_per_hour=1000):
        self.rate_per_minute = rate_per_minute
        self.rate_per_hour = rate_per_hour
        self.requests_per_minute = defaultdict(deque)
        self.requests_per_hour = defaultdict(deque)
        self.lock = threading.Lock()
    
    def is_allowed(self, client_id):
        """Check if request is allowed based on rate limits."""
        now = datetime.now()
        minute_ago = now - timedelta(minutes=1)
        hour_ago = now - timedelta(hours=1)
        
        with self.lock:
            # Clean old requests
            while (self.requests_per_minute[client_id] and 
                   self.requests_per_minute[client_id][0] < minute_ago):
                self.requests_per_minute[client_id].popleft()
            
            while (self.requests_per_hour[client_id] and 
                   self.requests_per_hour[client_id][0] < hour_ago):
                self.requests_per_hour[client_id].popleft()
            
            # Check limits
            minute_count = len(self.requests_per_minute[client_id])
            hour_count = len(self.requests_per_hour[client_id])
            
            if minute_count >= self.rate_per_minute:
                return False, "Rate limit exceeded: too many requests per minute"
            
            if hour_count >= self.rate_per_hour:
                return False, "Rate limit exceeded: too many requests per hour"
            
            # Add current request
            self.requests_per_minute[client_id].append(now)
            self.requests_per_hour[client_id].append(now)
            
            return True, f"Request allowed. Minute: {minute_count + 1}/{self.rate_per_minute}, Hour: {hour_count + 1}/{self.rate_per_hour}"

class RequestSizeLimiter:
    """Request size limiting implementation."""
    
    def __init__(self, max_size_mb=1):
        self.max_size_bytes = max_size_mb * 1024 * 1024
    
    def is_allowed(self, request_size):
        """Check if request size is within limits."""
        if request_size > self.max_size_bytes:
            return False, f"Request too large: {request_size} bytes > {self.max_size_bytes} bytes"
        return True, f"Request size OK: {request_size} bytes"

class MockBackendService:
    """Mock backend service responses."""
    
    def __init__(self):
        self.services = {
            'users': {
                'data': [
                    {'id': 1, 'name': 'John Doe', 'email': 'john@example.com'},
                    {'id': 2, 'name': 'Jane Smith', 'email': 'jane@example.com'},
                    {'id': 3, 'name': 'Bob Johnson', 'email': 'bob@example.com'}
                ]
            },
            'products': {
                'data': [
                    {'id': 1, 'name': 'Laptop', 'price': 999.99, 'category': 'Electronics'},
                    {'id': 2, 'name': 'Book', 'price': 19.99, 'category': 'Education'},
                    {'id': 3, 'name': 'Coffee Mug', 'price': 9.99, 'category': 'Kitchen'}
                ]
            },
            'orders': {
                'data': [
                    {'id': 1, 'user_id': 1, 'product_id': 1, 'quantity': 1, 'status': 'shipped'},
                    {'id': 2, 'user_id': 2, 'product_id': 2, 'quantity': 3, 'status': 'pending'}
                ]
            },
            'status': {
                'status': 'healthy',
                'timestamp': datetime.now().isoformat(),
                'version': '1.0.0',
                'uptime': '5 days, 3 hours'
            }
        }
    
    def get_response(self, endpoint, method='GET', payload=None):
        """Get mock response for endpoint."""
        endpoint = endpoint.strip('/')
        
        if endpoint not in self.services:
            return {
                'status_code': 404,
                'response': {'error': f'Endpoint /{endpoint} not found'}
            }
        
        if method == 'GET':
            return {
                'status_code': 200,
                'response': self.services[endpoint]
            }
        elif method == 'POST' and endpoint == 'orders':
            # Simulate creating a new order
            new_order = {
                'id': random.randint(100, 999),
                'user_id': payload.get('user_id', 1) if payload else 1,
                'product_id': payload.get('product_id', 1) if payload else 1,
                'quantity': payload.get('quantity', 1) if payload else 1,
                'status': 'created',
                'created_at': datetime.now().isoformat()
            }
            return {
                'status_code': 201,
                'response': {'message': 'Order created successfully', 'order': new_order}
            }
        else:
            return {
                'status_code': 405,
                'response': {'error': f'Method {method} not allowed for /{endpoint}'}
            }

class MockKongGateway:
    """Mock Kong API Gateway implementation."""
    
    def __init__(self):
        self.rate_limiter = RateLimiter(rate_per_minute=20, rate_per_hour=200)  # More restrictive for demo
        self.size_limiter = RequestSizeLimiter(max_size_mb=0.1)  # 100KB for demo
        self.backend = MockBackendService()
        self.api_keys = {'demo-api-key-12345': {'user': 'api-user', 'active': True}}
        self.request_count = 0
        
        # Kong-like configuration
        self.services = {
            'backend-api': {
                'name': 'backend-api',
                'url': 'http://backend-service:80',
                'routes': [
                    {'name': 'users-route', 'paths': ['/users'], 'methods': ['GET']},
                    {'name': 'products-route', 'paths': ['/products'], 'methods': ['GET']},
                    {'name': 'orders-route', 'paths': ['/orders'], 'methods': ['GET', 'POST']},
                    {'name': 'status-route', 'paths': ['/status'], 'methods': ['GET']}
                ]
            }
        }
        
        self.plugins = [
            {'name': 'rate-limiting', 'config': {'minute': 20, 'hour': 200}},
            {'name': 'request-size-limiting', 'config': {'allowed_payload_size': 0.1}},
            {'name': 'cors', 'config': {'origins': '*'}},
            {'name': 'response-transformer', 'config': {'add_headers': ['X-Powered-By: Kong-Gateway', 'X-API-Version: 1.0']}}
        ]
    
    def get_client_id(self, headers):
        """Get client identifier from request headers."""
        # Use API key if provided, otherwise use IP simulation
        api_key = headers.get('X-API-Key')
        if api_key and api_key in self.api_keys:
            return f"api_key:{api_key}"
        
        # Simulate IP-based identification
        return f"ip:{hash(str(headers)) % 1000}"
    
    def authenticate(self, headers):
        """Check API key authentication if provided."""
        api_key = headers.get('X-API-Key')
        if api_key:
            if api_key in self.api_keys and self.api_keys[api_key]['active']:
                return True, f"Authenticated as {self.api_keys[api_key]['user']}"
            else:
                return False, "Invalid API key"
        return True, "No authentication required"  # Allow unauthenticated for demo
    
    def process_request(self, path, method='GET', headers=None, payload=None):
        """Process incoming request through Kong Gateway."""
        headers = headers or {}
        payload_size = len(json.dumps(payload).encode('utf-8')) if payload else 0
        
        self.request_count += 1
        request_id = f"req_{self.request_count}_{int(time.time())}"
        
        print(f"\n🌐 Kong Gateway Processing Request {request_id}")
        print(f"   Method: {method}")
        print(f"   Path: {path}")
        print(f"   Payload Size: {payload_size} bytes")
        print(f"   Headers: {list(headers.keys())}")
        
        # 1. Authentication
        auth_valid, auth_msg = self.authenticate(headers)
        if not auth_valid:
            return self._error_response(401, "Unauthorized", auth_msg)
        print(f"   🔐 Auth: {auth_msg}")
        
        # 2. Rate Limiting
        client_id = self.get_client_id(headers)
        rate_allowed, rate_msg = self.rate_limiter.is_allowed(client_id)
        if not rate_allowed:
            return self._error_response(429, "Too Many Requests", rate_msg)
        print(f"   ⚡ Rate Limit: {rate_msg}")
        
        # 3. Request Size Limiting
        size_allowed, size_msg = self.size_limiter.is_allowed(payload_size)
        if not size_allowed:
            return self._error_response(413, "Payload Too Large", size_msg)
        print(f"   📏 Size Check: {size_msg}")
        
        # 4. Route to backend service
        backend_response = self.backend.get_response(path, method, payload)
        
        # 5. Add Kong headers (response transformation)
        kong_headers = {
            'X-Powered-By': 'Kong-Gateway',
            'X-API-Version': '1.0',
            'X-Request-ID': request_id,
            'X-Kong-Proxy-Latency': f"{random.randint(1, 10)}ms",
            'X-Kong-Upstream-Latency': f"{random.randint(5, 50)}ms"
        }
        
        print(f"   ✅ Backend Response: {backend_response['status_code']}")
        print(f"   📤 Added Kong Headers: {list(kong_headers.keys())}")
        
        return {
            'status_code': backend_response['status_code'],
            'headers': kong_headers,
            'response': backend_response['response'],
            'request_id': request_id
        }
    
    def _error_response(self, status_code, error, message):
        """Generate error response."""
        return {
            'status_code': status_code,
            'headers': {'X-Powered-By': 'Kong-Gateway'},
            'response': {
                'error': error,
                'message': message,
                'timestamp': datetime.now().isoformat()
            }
        }
    
    def get_status(self):
        """Get Kong Gateway status."""
        return {
            'status': 'healthy',
            'version': '3.4.0.0',
            'services': len(self.services),
            'routes': sum(len(service['routes']) for service in self.services.values()),
            'plugins': len(self.plugins),
            'request_count': self.request_count
        }

def demo_kong_gateway():
    """Demonstrate Kong Gateway functionality."""
    print("🚀 Kong API Gateway Simulation")
    print("=" * 60)
    print("Simulating Kong Gateway with rate limiting, request size limiting,")
    print("authentication, and response transformation")
    print("=" * 60)
    
    kong = MockKongGateway()
    
    # Demo 1: Normal requests
    print("\n📋 Demo 1: Normal API Requests")
    print("-" * 40)
    
    test_requests = [
        ('/users', 'GET'),
        ('/products', 'GET'),
        ('/status', 'GET'),
        ('/orders', 'GET')
    ]
    
    for path, method in test_requests:
        response = kong.process_request(path, method)
        print(f"Result: {response['status_code']} - {len(str(response['response']))} chars")
    
    # Demo 2: Rate limiting
    print("\n📋 Demo 2: Rate Limiting Test")
    print("-" * 40)
    print("Making rapid requests to trigger rate limiting...")
    
    success_count = 0
    rate_limited_count = 0
    
    for i in range(25):  # Try 25 requests (limit is 20/min)
        response = kong.process_request('/orders', 'GET')
        if response['status_code'] == 200:
            success_count += 1
        elif response['status_code'] == 429:
            rate_limited_count += 1
            print(f"   Request {i+1}: Rate limited! ⚠️")
        time.sleep(0.1)  # Small delay
    
    print(f"\n📊 Rate Limiting Results:")
    print(f"   Successful: {success_count}")
    print(f"   Rate Limited: {rate_limited_count}")
    print(f"   Total: 25")
    
    # Demo 3: Request size limiting
    print("\n📋 Demo 3: Request Size Limiting")
    print("-" * 40)
    
    # Small payload (should succeed)
    small_payload = {'data': 'small payload'}
    response = kong.process_request('/orders', 'POST', payload=small_payload)
    print(f"Small payload: {response['status_code']} ✅")
    
    # Large payload (should fail)
    large_payload = {'data': 'x' * 200000}  # ~200KB (exceeds 100KB limit)
    response = kong.process_request('/orders', 'POST', payload=large_payload)
    print(f"Large payload: {response['status_code']} ⚠️")
    if response['status_code'] == 413:
        print(f"   Rejected: {response['response']['message']}")
    
    # Demo 4: API Key authentication
    print("\n📋 Demo 4: API Key Authentication")
    print("-" * 40)
    
    # Request with valid API key
    headers_with_key = {'X-API-Key': 'demo-api-key-12345'}
    response = kong.process_request('/users', 'GET', headers=headers_with_key)
    print(f"Valid API key: {response['status_code']} ✅")
    
    # Request with invalid API key
    headers_invalid = {'X-API-Key': 'invalid-key'}
    response = kong.process_request('/users', 'GET', headers=headers_invalid)
    print(f"Invalid API key: {response['status_code']} ⚠️")
    if response['status_code'] == 401:
        print(f"   Rejected: {response['response']['message']}")
    
    # Demo 5: Kong status and configuration
    print("\n📋 Demo 5: Kong Gateway Status")
    print("-" * 40)
    
    status = kong.get_status()
    print(f"Kong Status: {json.dumps(status, indent=2)}")
    
    print("\n📋 Kong Configuration:")
    print("-" * 40)
    print("Services:")
    for service_name, service_config in kong.services.items():
        print(f"   - {service_name}: {service_config['url']}")
        for route in service_config['routes']:
            print(f"     • {route['name']}: {route['methods']} {route['paths']}")
    
    print("\nPlugins:")
    for plugin in kong.plugins:
        print(f"   - {plugin['name']}: {plugin['config']}")
    
    print("\n" + "=" * 60)
    print("🎉 Kong Gateway Simulation Complete!")
    print("=" * 60)
    
    print("\n💡 In a real Kong setup:")
    print("   • Kong runs in Docker containers")
    print("   • PostgreSQL database stores configuration")
    print("   • Kong Manager provides web GUI")
    print("   • Admin API allows configuration changes")
    print("   • Multiple Kong instances can be load balanced")
    print("   • Plugins provide advanced functionality")
    print("   • SSL/TLS termination and certificates")
    print("   • Detailed logging and monitoring")

if __name__ == "__main__":
    demo_kong_gateway()