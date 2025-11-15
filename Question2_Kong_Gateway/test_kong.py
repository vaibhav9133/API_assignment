import requests
import time
import json
import threading
from concurrent.futures import ThreadPoolExecutor

class KongTester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.admin_url = "http://localhost:8001"
        
    def test_rate_limiting(self):
        """Test rate limiting by making rapid requests."""
        print("🧪 Testing Rate Limiting...")
        print("=" * 50)
        
        endpoint = f"{self.base_url}/orders"
        success_count = 0
        rate_limited_count = 0
        
        # Make 30 rapid requests to trigger rate limiting
        for i in range(1, 31):
            try:
                response = requests.get(endpoint, timeout=5)
                if response.status_code == 200:
                    success_count += 1
                    print(f"Request {i:2d}: ✅ Success (200)")
                elif response.status_code == 429:
                    rate_limited_count += 1
                    print(f"Request {i:2d}: ⚠️  Rate Limited (429) - {response.text[:50]}")
                else:
                    print(f"Request {i:2d}: ❌ Error ({response.status_code})")
                    
            except requests.RequestException as e:
                print(f"Request {i:2d}: ❌ Exception: {e}")
            
            time.sleep(0.1)  # Small delay between requests
        
        print(f"\n📊 Rate Limiting Test Results:")
        print(f"   Successful requests: {success_count}")
        print(f"   Rate limited requests: {rate_limited_count}")
        print(f"   Total requests: 30")
        
    def test_request_size_limiting(self):
        """Test request size limiting with large payloads."""
        print("\n🧪 Testing Request Size Limiting...")
        print("=" * 50)
        
        endpoint = f"{self.base_url}/orders"
        
        # Test 1: Small payload (should succeed)
        small_payload = {"data": "small data"}
        try:
            response = requests.post(endpoint, json=small_payload, timeout=5)
            print(f"Small payload (< 1KB): ✅ Status {response.status_code}")
        except requests.RequestException as e:
            print(f"Small payload: ❌ Exception: {e}")
        
        # Test 2: Medium payload (should succeed - under 1MB)
        medium_payload = {"data": "x" * 10000}  # ~10KB
        try:
            response = requests.post(endpoint, json=medium_payload, timeout=5)
            print(f"Medium payload (~10KB): ✅ Status {response.status_code}")
        except requests.RequestException as e:
            print(f"Medium payload: ❌ Exception: {e}")
        
        # Test 3: Large payload (should fail - over 1MB)
        large_payload = {"data": "x" * 2000000}  # ~2MB
        try:
            response = requests.post(endpoint, json=large_payload, timeout=10)
            if response.status_code == 413:
                print(f"Large payload (~2MB): ⚠️  Rejected (413) - Request too large ✅")
            else:
                print(f"Large payload (~2MB): ❌ Unexpected status {response.status_code}")
        except requests.RequestException as e:
            print(f"Large payload: ⚠️  Rejected - {str(e)[:100]} ✅")
    
    def test_all_endpoints(self):
        """Test all configured endpoints."""
        print("\n🧪 Testing All Endpoints...")
        print("=" * 50)
        
        endpoints = [
            ("/users", "GET"),
            ("/products", "GET"),
            ("/orders", "GET"),
            ("/status", "GET")
        ]
        
        for path, method in endpoints:
            url = f"{self.base_url}{path}"
            try:
                if method == "GET":
                    response = requests.get(url, timeout=5)
                else:
                    response = requests.post(url, timeout=5)
                
                if response.status_code == 200:
                    print(f"{method} {path}: ✅ Success (200)")
                    # Print first 100 chars of response
                    content = response.text[:100].replace('\n', ' ')
                    print(f"   Response: {content}...")
                else:
                    print(f"{method} {path}: ⚠️  Status {response.status_code}")
                    
            except requests.RequestException as e:
                print(f"{method} {path}: ❌ Exception: {e}")
    
    def check_kong_status(self):
        """Check Kong gateway status."""
        print("\n🧪 Checking Kong Gateway Status...")
        print("=" * 50)
        
        try:
            # Check Kong Admin API
            admin_response = requests.get(f"{self.admin_url}/status", timeout=5)
            if admin_response.status_code == 200:
                print("Kong Admin API: ✅ Healthy")
                status_data = admin_response.json()
                print(f"   Database: {status_data.get('database', {}).get('reachable', 'Unknown')}")
            else:
                print(f"Kong Admin API: ⚠️  Status {admin_response.status_code}")
                
        except requests.RequestException as e:
            print(f"Kong Admin API: ❌ Exception: {e}")
        
        try:
            # Check Kong Proxy
            proxy_response = requests.get(f"{self.base_url}/status", timeout=5)
            if proxy_response.status_code == 200:
                print("Kong Proxy: ✅ Healthy")
            else:
                print(f"Kong Proxy: ⚠️  Status {proxy_response.status_code}")
                
        except requests.RequestException as e:
            print(f"Kong Proxy: ❌ Exception: {e}")
    
    def get_kong_config(self):
        """Display Kong configuration."""
        print("\n📋 Kong Gateway Configuration...")
        print("=" * 50)
        
        try:
            # Get services
            services_response = requests.get(f"{self.admin_url}/services", timeout=5)
            if services_response.status_code == 200:
                services = services_response.json()
                print(f"Services: {len(services.get('data', []))}")
                for service in services.get('data', [])[:3]:
                    print(f"   - {service.get('name')}: {service.get('url')}")
            
            # Get routes
            routes_response = requests.get(f"{self.admin_url}/routes", timeout=5)
            if routes_response.status_code == 200:
                routes = routes_response.json()
                print(f"Routes: {len(routes.get('data', []))}")
                for route in routes.get('data', [])[:5]:
                    paths = route.get('paths', [])
                    methods = route.get('methods', [])
                    print(f"   - {route.get('name')}: {methods} {paths}")
            
            # Get plugins
            plugins_response = requests.get(f"{self.admin_url}/plugins", timeout=5)
            if plugins_response.status_code == 200:
                plugins = plugins_response.json()
                print(f"Plugins: {len(plugins.get('data', []))}")
                for plugin in plugins.get('data', []):
                    print(f"   - {plugin.get('name')}: {plugin.get('enabled', False)}")
                    
        except requests.RequestException as e:
            print(f"Configuration check failed: {e}")
    
    def run_concurrent_test(self):
        """Test with concurrent requests."""
        print("\n🧪 Testing Concurrent Requests...")
        print("=" * 50)
        
        def make_request(request_id):
            try:
                response = requests.get(f"{self.base_url}/users", timeout=5)
                return f"Request {request_id}: Status {response.status_code}"
            except Exception as e:
                return f"Request {request_id}: Exception {e}"
        
        # Make 10 concurrent requests
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request, i) for i in range(1, 11)]
            results = [future.result() for future in futures]
        
        for result in results:
            print(f"   {result}")

def main():
    """Main test function."""
    print("🚀 Kong API Gateway Test Suite")
    print("=" * 60)
    print("Testing Kong Gateway setup with rate limiting and request size limiting")
    print("=" * 60)
    
    tester = KongTester()
    
    # Run all tests
    tester.check_kong_status()
    tester.get_kong_config()
    tester.test_all_endpoints()
    tester.test_rate_limiting()
    tester.test_request_size_limiting()
    tester.run_concurrent_test()
    
    print("\n" + "=" * 60)
    print("🎉 Test Suite Complete!")
    print("=" * 60)
    print("\n💡 To manually test:")
    print("   - Kong Manager GUI: http://localhost:8002")
    print("   - Kong Admin API: http://localhost:8001")
    print("   - API Endpoints: http://localhost:8000/{endpoint}")

if __name__ == "__main__":
    main()