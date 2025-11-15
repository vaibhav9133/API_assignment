import unittest
import time
import threading
from concurrent.futures import ThreadPoolExecutor
from rate_limiters import TokenBucket, LeakyBucket, RateLimiter

class TestTokenBucket(unittest.TestCase):
    """Test cases for Token Bucket algorithm"""
    
    def test_initialization(self):
        """Test bucket initialization"""
        bucket = TokenBucket(capacity=10, refill_rate=5.0)
        self.assertEqual(bucket.capacity, 10)
        self.assertEqual(bucket.refill_rate, 5.0)
        self.assertEqual(bucket.tokens, 10)  # Should start full
    
    def test_initialization_with_custom_tokens(self):
        """Test bucket initialization with custom initial tokens"""
        bucket = TokenBucket(capacity=10, refill_rate=5.0, initial_tokens=3)
        self.assertEqual(bucket.tokens, 3)
    
    def test_token_consumption(self):
        """Test basic token consumption"""
        bucket = TokenBucket(capacity=5, refill_rate=1.0)
        
        # Should succeed - bucket starts full
        self.assertTrue(bucket.consume())
        self.assertEqual(bucket.tokens, 4)
        
        # Consume remaining tokens
        for _ in range(4):
            self.assertTrue(bucket.consume())
        
        # Should fail - no tokens left
        self.assertFalse(bucket.consume())
    
    def test_multiple_token_consumption(self):
        """Test consuming multiple tokens at once"""
        bucket = TokenBucket(capacity=10, refill_rate=1.0)
        
        # Consume 3 tokens
        self.assertTrue(bucket.consume(3))
        self.assertEqual(bucket.tokens, 7)
        
        # Try to consume more than available
        self.assertFalse(bucket.consume(8))
        self.assertEqual(bucket.tokens, 7)  # Should remain unchanged
    
    def test_token_refill(self):
        """Test token refill over time"""
        bucket = TokenBucket(capacity=5, refill_rate=2.0)  # 2 tokens per second
        
        # Consume all tokens
        for _ in range(5):
            bucket.consume()
        
        # Wait 1 second - should refill 2 tokens
        time.sleep(1.1)  # Small buffer for timing
        self.assertGreaterEqual(bucket.peek(), 2.0)
        self.assertLessEqual(bucket.peek(), 2.2)  # Account for timing variations
    
    def test_refill_cap(self):
        """Test that refill doesn't exceed capacity"""
        bucket = TokenBucket(capacity=3, refill_rate=10.0)
        
        # Consume one token
        bucket.consume()
        
        # Wait long enough to "over-refill"
        time.sleep(1.0)
        
        # Should be capped at capacity
        self.assertEqual(bucket.peek(), 3.0)
    
    def test_peek_functionality(self):
        """Test peek function doesn't modify bucket"""
        bucket = TokenBucket(capacity=5, refill_rate=1.0)
        
        initial_tokens = bucket.peek()
        second_peek = bucket.peek()
        
        self.assertEqual(initial_tokens, second_peek)
        self.assertEqual(bucket.tokens, initial_tokens)
    
    def test_wait_for_tokens(self):
        """Test wait time calculation"""
        bucket = TokenBucket(capacity=5, refill_rate=2.0)  # 2 tokens per second
        
        # Consume all tokens
        for _ in range(5):
            bucket.consume()
        
        # Should need 0.5 seconds for 1 token
        wait_time = bucket.wait_for_tokens(1)
        self.assertAlmostEqual(wait_time, 0.5, places=1)
        
        # Should need 2.5 seconds for 5 tokens
        wait_time = bucket.wait_for_tokens(5)
        self.assertAlmostEqual(wait_time, 2.5, places=1)
    
    def test_thread_safety(self):
        """Test thread safety with concurrent access"""
        bucket = TokenBucket(capacity=100, refill_rate=50.0)
        successful_consumptions = []
        
        def worker():
            count = 0
            for _ in range(10):
                if bucket.consume():
                    count += 1
                time.sleep(0.01)
            successful_consumptions.append(count)
        
        # Run 10 threads concurrently
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(worker) for _ in range(10)]
            for future in futures:
                future.result()
        
        total_consumed = sum(successful_consumptions)
        # Should not exceed the initial capacity plus some refill
        self.assertLessEqual(total_consumed, 110)  # 100 initial + some refill


class TestLeakyBucket(unittest.TestCase):
    """Test cases for Leaky Bucket algorithm"""
    
    def test_initialization(self):
        """Test bucket initialization"""
        bucket = LeakyBucket(capacity=10, leak_rate=2.0)
        self.assertEqual(bucket.capacity, 10)
        self.assertEqual(bucket.leak_rate, 2.0)
        self.assertEqual(bucket.current_level, 0.0)
    
    def test_add_request(self):
        """Test adding requests to bucket"""
        bucket = LeakyBucket(capacity=5, leak_rate=1.0)
        
        # Should succeed - bucket starts empty
        self.assertTrue(bucket.add_request())
        self.assertEqual(bucket.current_level, 1.0)
        
        # Add more requests up to capacity
        for _ in range(4):
            self.assertTrue(bucket.add_request())
        
        # Should fail - bucket is full
        self.assertFalse(bucket.add_request())
    
    def test_multiple_request_addition(self):
        """Test adding multiple requests at once"""
        bucket = LeakyBucket(capacity=10, leak_rate=1.0)
        
        # Add 3 requests
        self.assertTrue(bucket.add_request(3))
        self.assertEqual(bucket.current_level, 3.0)
        
        # Try to add more than capacity allows
        self.assertFalse(bucket.add_request(8))
        self.assertEqual(bucket.current_level, 3.0)  # Should remain unchanged
    
    def test_leak_behavior(self):
        """Test bucket leaking over time"""
        bucket = LeakyBucket(capacity=5, leak_rate=2.0)  # 2 requests per second
        
        # Fill bucket
        for _ in range(5):
            bucket.add_request()
        
        # Wait 1 second - should leak 2 requests
        time.sleep(1.1)  # Small buffer for timing
        current_level = bucket.peek()
        self.assertLessEqual(current_level, 3.2)
        self.assertGreaterEqual(current_level, 2.8)
    
    def test_leak_to_zero(self):
        """Test that bucket doesn't leak below zero"""
        bucket = LeakyBucket(capacity=3, leak_rate=10.0)
        
        # Add one request
        bucket.add_request()
        
        # Wait long enough to "over-leak"
        time.sleep(1.0)
        
        # Should be zero, not negative
        self.assertEqual(bucket.peek(), 0.0)
    
    def test_is_full(self):
        """Test is_full functionality"""
        bucket = LeakyBucket(capacity=3, leak_rate=1.0)
        
        self.assertFalse(bucket.is_full())
        
        # Fill bucket
        for _ in range(3):
            bucket.add_request()
        
        self.assertTrue(bucket.is_full())
    
    def test_time_until_space(self):
        """Test time calculation for space availability"""
        bucket = LeakyBucket(capacity=5, leak_rate=2.0)  # 2 requests per second
        
        # Fill bucket
        for _ in range(5):
            bucket.add_request()
        
        # Should need 0.5 seconds for 1 space
        wait_time = bucket.time_until_space(1)
        self.assertAlmostEqual(wait_time, 0.5, places=1)
        
        # Should need 2.5 seconds for 5 spaces
        wait_time = bucket.time_until_space(5)
        self.assertAlmostEqual(wait_time, 2.5, places=1)
    
    def test_thread_safety(self):
        """Test thread safety with concurrent access"""
        bucket = LeakyBucket(capacity=100, leak_rate=50.0)
        successful_additions = []
        
        def worker():
            count = 0
            for _ in range(10):
                if bucket.add_request():
                    count += 1
                time.sleep(0.01)
            successful_additions.append(count)
        
        # Run 10 threads concurrently
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(worker) for _ in range(10)]
            for future in futures:
                future.result()
        
        total_added = sum(successful_additions)
        # Should not exceed capacity
        self.assertLessEqual(total_added, 100)


class TestRateLimiter(unittest.TestCase):
    """Test cases for combined Rate Limiter"""
    
    def test_initialization(self):
        """Test rate limiter initialization"""
        limiter = RateLimiter(
            token_capacity=10, token_refill_rate=5.0,
            leaky_capacity=8, leak_rate=3.0
        )
        
        self.assertEqual(limiter.token_bucket.capacity, 10)
        self.assertEqual(limiter.leaky_bucket.capacity, 8)
    
    def test_allow_request_success(self):
        """Test successful request allowance"""
        limiter = RateLimiter(
            token_capacity=10, token_refill_rate=5.0,
            leaky_capacity=10, leak_rate=3.0
        )
        
        allowed, reason = limiter.allow_request()
        self.assertTrue(allowed)
        self.assertEqual(reason, "Request allowed")
    
    def test_token_bucket_limitation(self):
        """Test limitation by token bucket"""
        limiter = RateLimiter(
            token_capacity=1, token_refill_rate=0.1,  # Very limited tokens
            leaky_capacity=10, leak_rate=3.0
        )
        
        # First request should succeed
        allowed, _ = limiter.allow_request()
        self.assertTrue(allowed)
        
        # Second request should fail due to token bucket
        allowed, reason = limiter.allow_request()
        self.assertFalse(allowed)
        self.assertIn("Token bucket", reason)
    
    def test_leaky_bucket_limitation(self):
        """Test limitation by leaky bucket"""
        limiter = RateLimiter(
            token_capacity=10, token_refill_rate=5.0,
            leaky_capacity=1, leak_rate=0.1  # Very limited capacity
        )
        
        # First request should succeed
        allowed, _ = limiter.allow_request()
        self.assertTrue(allowed)
        
        # Second request should fail due to leaky bucket
        allowed, reason = limiter.allow_request()
        self.assertFalse(allowed)
        self.assertIn("Leaky bucket", reason)
    
    def test_combined_stats(self):
        """Test combined statistics"""
        limiter = RateLimiter(
            token_capacity=5, token_refill_rate=2.0,
            leaky_capacity=3, leak_rate=1.0
        )
        
        stats = limiter.get_combined_stats()
        
        self.assertIn('token_bucket', stats)
        self.assertIn('leaky_bucket', stats)
        self.assertEqual(stats['token_bucket']['capacity'], 5)
        self.assertEqual(stats['leaky_bucket']['capacity'], 3)


class TestPerformance(unittest.TestCase):
    """Performance and stress tests"""
    
    def test_high_frequency_token_bucket(self):
        """Test token bucket under high frequency access"""
        bucket = TokenBucket(capacity=1000, refill_rate=500.0)
        
        start_time = time.time()
        success_count = 0
        
        # Make 10000 requests as fast as possible
        for _ in range(10000):
            if bucket.consume():
                success_count += 1
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"\nHigh frequency test: {success_count}/10000 requests in {duration:.3f}s")
        print(f"Rate: {success_count/duration:.0f} requests/second")
        
        # Should handle at least 1000 requests per second
        self.assertGreater(success_count/duration, 1000)
    
    def test_concurrent_performance(self):
        """Test performance under concurrent load"""
        bucket = TokenBucket(capacity=1000, refill_rate=100.0)
        
        def worker():
            count = 0
            for _ in range(100):
                if bucket.consume():
                    count += 1
            return count
        
        start_time = time.time()
        
        # Run 50 threads concurrently
        with ThreadPoolExecutor(max_workers=50) as executor:
            futures = [executor.submit(worker) for _ in range(50)]
            results = [future.result() for future in futures]
        
        end_time = time.time()
        duration = end_time - start_time
        total_success = sum(results)
        
        print(f"\nConcurrent test: {total_success}/5000 requests in {duration:.3f}s")
        print(f"Rate: {total_success/duration:.0f} requests/second")
        
        # Should complete within reasonable time
        self.assertLess(duration, 10.0)  # Should finish within 10 seconds


def run_benchmarks():
    """Run performance benchmarks"""
    print("\n" + "="*60)
    print("🏃 PERFORMANCE BENCHMARKS")
    print("="*60)
    
    # Benchmark 1: Token Bucket Performance
    print("\n🎯 Benchmark 1: Token Bucket Operations")
    bucket = TokenBucket(capacity=10000, refill_rate=1000.0)
    
    start_time = time.time()
    operations = 100000
    
    for _ in range(operations):
        bucket.consume()
        bucket.peek()
    
    duration = time.time() - start_time
    ops_per_second = operations / duration
    
    print(f"   Operations: {operations}")
    print(f"   Duration: {duration:.3f} seconds")
    print(f"   Rate: {ops_per_second:.0f} ops/second")
    
    # Benchmark 2: Leaky Bucket Performance
    print("\n🎯 Benchmark 2: Leaky Bucket Operations")
    bucket = LeakyBucket(capacity=10000, leak_rate=1000.0)
    
    start_time = time.time()
    
    for _ in range(operations):
        bucket.add_request()
        bucket.peek()
    
    duration = time.time() - start_time
    ops_per_second = operations / duration
    
    print(f"   Operations: {operations}")
    print(f"   Duration: {duration:.3f} seconds")
    print(f"   Rate: {ops_per_second:.0f} ops/second")


if __name__ == "__main__":
    print("🧪 RATE LIMITING ALGORITHMS - TEST SUITE")
    print("="*60)
    
    # Run unit tests
    unittest.main(argv=[''], exit=False, verbosity=2)
    
    # Run performance benchmarks
    run_benchmarks()
    
    print("\n" + "="*60)
    print("✅ ALL TESTS COMPLETED")
    print("="*60)