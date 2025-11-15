import time
import threading
import random
from concurrent.futures import ThreadPoolExecutor
from rate_limiters import TokenBucket, LeakyBucket, RateLimiter

def demo_token_bucket():
    """Demonstrate Token Bucket algorithm"""
    print("\n" + "="*60)
    print("🪣 TOKEN BUCKET ALGORITHM DEMONSTRATION")
    print("="*60)
    
    # Create a token bucket: 5 tokens capacity, 2 tokens/second refill rate
    bucket = TokenBucket(capacity=5, refill_rate=2.0)
    
    print("\n📋 Test Scenario:")
    print("   - Bucket Capacity: 5 tokens")
    print("   - Refill Rate: 2 tokens/second")
    print("   - Initial Tokens: 5")
    
    print(f"\n🧪 Test 1: Consuming tokens rapidly")
    print("-" * 40)
    
    # Test rapid consumption
    for i in range(8):
        success = bucket.consume()
        stats = bucket.get_stats()
        status = "✅ ALLOWED" if success else "❌ DENIED"
        print(f"Request {i+1:2d}: {status} | Tokens: {stats['current_tokens']:4.1f}/{stats['capacity']}")
        time.sleep(0.1)  # Small delay between requests
    
    print(f"\n🧪 Test 2: Waiting for refill")
    print("-" * 40)
    print("Waiting 3 seconds for token refill...")
    time.sleep(3)
    
    stats = bucket.get_stats()
    print(f"After 3 seconds: {stats['current_tokens']:.1f} tokens available")
    
    # Test again after refill
    for i in range(3):
        success = bucket.consume()
        stats = bucket.get_stats()
        status = "✅ ALLOWED" if success else "❌ DENIED"
        print(f"Request {i+1:2d}: {status} | Tokens: {stats['current_tokens']:4.1f}/{stats['capacity']}")
    
    print(f"\n📊 Final Statistics:")
    final_stats = bucket.get_stats()
    for key, value in final_stats.items():
        print(f"   {key.replace('_', ' ').title()}: {value}")


def demo_leaky_bucket():
    """Demonstrate Leaky Bucket algorithm"""
    print("\n" + "="*60)
    print("🪣 LEAKY BUCKET ALGORITHM DEMONSTRATION")
    print("="*60)
    
    # Create a leaky bucket: 3 requests capacity, 1 request/second leak rate
    bucket = LeakyBucket(capacity=3, leak_rate=1.0)
    
    print("\n📋 Test Scenario:")
    print("   - Bucket Capacity: 3 requests")
    print("   - Leak Rate: 1 request/second")
    print("   - Initial Level: 0")
    
    print(f"\n🧪 Test 1: Adding requests rapidly")
    print("-" * 40)
    
    # Test rapid addition
    for i in range(6):
        success = bucket.add_request()
        stats = bucket.get_stats()
        status = "✅ ACCEPTED" if success else "❌ REJECTED"
        print(f"Request {i+1:2d}: {status} | Level: {stats['current_level']:4.1f}/{stats['capacity']} | Utilization: {stats['utilization']:5.1f}%")
        time.sleep(0.2)  # Small delay between requests
    
    print(f"\n🧪 Test 2: Observing leak behavior")
    print("-" * 40)
    print("Monitoring bucket level over 5 seconds (no new requests)...")
    
    for i in range(6):
        stats = bucket.get_stats()
        print(f"Time {i:2d}s: Level: {stats['current_level']:4.1f}/{stats['capacity']} | Space: {stats['space_available']:4.1f}")
        time.sleep(1)
    
    print(f"\n📊 Final Statistics:")
    final_stats = bucket.get_stats()
    for key, value in final_stats.items():
        print(f"   {key.replace('_', ' ').title()}: {value}")


def demo_concurrent_access():
    """Demonstrate concurrent access to rate limiters"""
    print("\n" + "="*60)
    print("🔀 CONCURRENT ACCESS DEMONSTRATION")
    print("="*60)
    
    # Create token bucket for concurrent testing
    bucket = TokenBucket(capacity=10, refill_rate=5.0)
    
    print("\n📋 Test Scenario:")
    print("   - 10 concurrent threads")
    print("   - Each makes 5 requests")
    print("   - Bucket: 10 capacity, 5 tokens/second")
    
    results = []
    
    def worker(worker_id):
        """Worker function for concurrent testing"""
        worker_results = []
        for i in range(5):
            success = bucket.consume()
            timestamp = time.time()
            worker_results.append((worker_id, i+1, success, timestamp))
            time.sleep(random.uniform(0.1, 0.3))  # Random delay
        return worker_results
    
    print(f"\n🧪 Running concurrent test...")
    print("-" * 40)
    
    start_time = time.time()
    
    # Run concurrent workers
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(worker, i) for i in range(1, 11)]
        all_results = []
        for future in futures:
            all_results.extend(future.result())
    
    # Sort results by timestamp
    all_results.sort(key=lambda x: x[3])
    
    # Display results
    allowed_count = 0
    denied_count = 0
    
    for worker_id, request_num, success, timestamp in all_results[:20]:  # Show first 20
        status = "✅ ALLOWED" if success else "❌ DENIED"
        elapsed = timestamp - start_time
        print(f"Worker {worker_id:2d} Req {request_num}: {status} at {elapsed:5.2f}s")
        
        if success:
            allowed_count += 1
        else:
            denied_count += 1
    
    if len(all_results) > 20:
        print(f"... and {len(all_results) - 20} more requests")
    
    print(f"\n📊 Concurrent Test Results:")
    print(f"   Total Requests: {len(all_results)}")
    print(f"   Allowed: {allowed_count}")
    print(f"   Denied: {denied_count}")
    print(f"   Success Rate: {allowed_count/len(all_results)*100:.1f}%")


def demo_combined_rate_limiter():
    """Demonstrate combined rate limiter"""
    print("\n" + "="*60)
    print("🔄 COMBINED RATE LIMITER DEMONSTRATION")
    print("="*60)
    
    # Create combined rate limiter
    limiter = RateLimiter(
        token_capacity=5, token_refill_rate=2.0,
        leaky_capacity=3, leak_rate=1.0
    )
    
    print("\n📋 Test Scenario:")
    print("   - Token Bucket: 5 capacity, 2/second refill")
    print("   - Leaky Bucket: 3 capacity, 1/second leak")
    print("   - Both must allow request")
    
    print(f"\n🧪 Testing combined rate limiter")
    print("-" * 40)
    
    for i in range(10):
        allowed, reason = limiter.allow_request()
        status = "✅ ALLOWED" if allowed else "❌ DENIED"
        print(f"Request {i+1:2d}: {status} - {reason}")
        
        # Show stats every few requests
        if i % 3 == 2:
            stats = limiter.get_combined_stats()
            print(f"   Token Bucket: {stats['token_bucket']['current_tokens']:.1f} tokens")
            print(f"   Leaky Bucket: {stats['leaky_bucket']['current_level']:.1f} level")
            print()
        
        time.sleep(0.5)
    
    print(f"\n📊 Final Combined Statistics:")
    final_stats = limiter.get_combined_stats()
    print("Token Bucket:")
    for key, value in final_stats['token_bucket'].items():
        print(f"   {key.replace('_', ' ').title()}: {value}")
    print("Leaky Bucket:")
    for key, value in final_stats['leaky_bucket'].items():
        print(f"   {key.replace('_', ' ').title()}: {value}")


def demo_real_world_scenarios():
    """Demonstrate real-world rate limiting scenarios"""
    print("\n" + "="*60)
    print("🌍 REAL-WORLD SCENARIOS DEMONSTRATION")
    print("="*60)
    
    print("\n🎯 Scenario 1: API Rate Limiting")
    print("-" * 40)
    print("   Use Case: REST API with 100 requests/minute limit")
    
    # API rate limiter: 100 requests, 100/60 = 1.67 per second
    api_limiter = TokenBucket(capacity=100, refill_rate=100/60)
    
    print(f"   Configuration: {api_limiter.capacity} requests, {api_limiter.refill_rate:.2f}/second refill")
    
    # Simulate API requests
    api_allowed = 0
    api_denied = 0
    
    for i in range(150):  # Try 150 requests
        if api_limiter.consume():
            api_allowed += 1
        else:
            api_denied += 1
        
        if i % 50 == 49:  # Status every 50 requests
            print(f"   After {i+1} requests: {api_allowed} allowed, {api_denied} denied")
    
    print("\n🎯 Scenario 2: Traffic Smoothing")
    print("-" * 40)
    print("   Use Case: Smooth bursty traffic to backend")
    
    # Traffic smoother: 20 request buffer, process 10/second
    traffic_smoother = LeakyBucket(capacity=20, leak_rate=10.0)
    
    print(f"   Configuration: {traffic_smoother.capacity} buffer, {traffic_smoother.leak_rate}/second processing")
    
    # Simulate bursty traffic
    burst_accepted = 0
    burst_rejected = 0
    
    # Send 30 requests in burst
    for i in range(30):
        if traffic_smoother.add_request():
            burst_accepted += 1
        else:
            burst_rejected += 1
    
    print(f"   Burst results: {burst_accepted} buffered, {burst_rejected} rejected")
    
    # Wait and check processing
    time.sleep(2)
    stats = traffic_smoother.get_stats()
    print(f"   After 2 seconds: {stats['current_level']:.1f} requests remaining in buffer")
    
    print("\n🎯 Scenario 3: User-based Rate Limiting")
    print("-" * 40)
    print("   Use Case: Different limits for different user tiers")
    
    # Create different limiters for user tiers
    free_user = TokenBucket(capacity=10, refill_rate=0.5)    # 10 requests, refill slowly
    premium_user = TokenBucket(capacity=100, refill_rate=5.0)  # 100 requests, refill faster
    
    print("   Free User: 10 capacity, 0.5/second refill")
    print("   Premium User: 100 capacity, 5/second refill")
    
    # Test both user types
    free_success = sum(1 for _ in range(15) if free_user.consume())
    premium_success = sum(1 for _ in range(15) if premium_user.consume())
    
    print(f"   Free user (15 requests): {free_success} allowed")
    print(f"   Premium user (15 requests): {premium_success} allowed")


def interactive_demo():
    """Interactive demonstration"""
    print("\n" + "="*60)
    print("🎮 INTERACTIVE DEMONSTRATION")
    print("="*60)
    
    bucket = TokenBucket(capacity=5, refill_rate=1.0)
    
    print("\nInteractive Token Bucket Demo")
    print("Commands: 'request' to make request, 'stats' to view stats, 'wait X' to wait X seconds, 'quit' to exit")
    print(f"Bucket: {bucket.capacity} capacity, {bucket.refill_rate}/second refill")
    
    while True:
        try:
            command = input("\n> ").strip().lower()
            
            if command == 'quit':
                break
            elif command == 'request':
                success = bucket.consume()
                status = "✅ ALLOWED" if success else "❌ DENIED"
                print(f"Request: {status}")
            elif command == 'stats':
                stats = bucket.get_stats()
                print("Current Statistics:")
                for key, value in stats.items():
                    print(f"   {key.replace('_', ' ').title()}: {value}")
            elif command.startswith('wait '):
                try:
                    seconds = float(command.split()[1])
                    print(f"Waiting {seconds} seconds...")
                    time.sleep(seconds)
                    print("Done waiting")
                except (IndexError, ValueError):
                    print("Usage: wait <seconds>")
            else:
                print("Unknown command. Use: 'request', 'stats', 'wait X', or 'quit'")
                
        except KeyboardInterrupt:
            break
        except EOFError:
            break
    
    print("\nInteractive demo ended.")


def main():
    """Main demonstration function"""
    print("🚀 RATE LIMITING ALGORITHMS DEMONSTRATION")
    print("="*60)
    print("Implementation of Token Bucket and Leaky Bucket algorithms")
    print("BITS Pilani - API Assignment - Question 3")
    print("="*60)
    
    try:
        # Run all demonstrations
        demo_token_bucket()
        demo_leaky_bucket()
        demo_concurrent_access()
        demo_combined_rate_limiter()
        demo_real_world_scenarios()
        
        # Ask if user wants interactive demo
        print("\n" + "="*60)
        response = input("Would you like to try the interactive demo? (y/n): ").strip().lower()
        if response in ['y', 'yes']:
            interactive_demo()
        
        print("\n" + "="*60)
        print("🎉 DEMONSTRATION COMPLETE!")
        print("="*60)
        print("\n📚 Summary:")
        print("   ✅ Token Bucket: Controls rate of requests (tokens/time)")
        print("   ✅ Leaky Bucket: Smooths traffic bursts (queue/buffer)")
        print("   ✅ Combined: Comprehensive rate limiting")
        print("   ✅ Concurrent: Thread-safe implementation")
        print("   ✅ Real-world: Practical use cases")
        
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user.")
    except Exception as e:
        print(f"\nDemo error: {e}")


if __name__ == "__main__":
    main()