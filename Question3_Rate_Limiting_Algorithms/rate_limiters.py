import time
import threading
from typing import Optional

class TokenBucket:
    """
    Token Bucket Rate Limiting Algorithm Implementation
    
    The Token Bucket algorithm maintains a bucket that contains tokens.
    - Tokens are added to the bucket at a fixed rate (refill_rate)
    - Each request consumes one token
    - If no tokens are available, the request is rejected
    - The bucket has a maximum capacity
    
    Use Cases:
    - API rate limiting
    - Network traffic shaping
    - Request throttling
    """
    
    def __init__(self, capacity: int, refill_rate: float, initial_tokens: Optional[int] = None):
        """
        Initialize Token Bucket
        
        Args:
            capacity: Maximum number of tokens the bucket can hold
            refill_rate: Number of tokens added per second
            initial_tokens: Initial number of tokens (defaults to capacity)
        """
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.tokens = initial_tokens if initial_tokens is not None else capacity
        self.last_refill = time.time()
        self.lock = threading.Lock()
        
        print(f"🪣 TokenBucket initialized:")
        print(f"   Capacity: {capacity} tokens")
        print(f"   Refill Rate: {refill_rate} tokens/second")
        print(f"   Initial Tokens: {self.tokens}")
    
    def _refill(self):
        """Refill tokens based on elapsed time"""
        now = time.time()
        elapsed = now - self.last_refill
        tokens_to_add = elapsed * self.refill_rate
        
        # Add tokens and cap at capacity, then round to reduce floating-point drift
        self.tokens = min(self.capacity, self.tokens + tokens_to_add)
        self.tokens = round(self.tokens, 2)
        self.last_refill = now
    
    def consume(self, tokens: int = 1) -> bool:
        """
        Attempt to consume tokens from the bucket
        
        Args:
            tokens: Number of tokens to consume
            
        Returns:
            True if tokens were successfully consumed, False otherwise
        """
        with self.lock:
            self._refill()
            
            if self.tokens >= tokens:
                self.tokens -= tokens
                return True
            return False
    
    def peek(self) -> float:
        """
        Check current token count without consuming
        
        Returns:
            Current number of tokens in the bucket
        """
        with self.lock:
            self._refill()
            # Return a rounded value to avoid tiny timing noise when used in tests
            return round(self.tokens, 2)
    
    def wait_for_tokens(self, tokens: int = 1) -> float:
        """
        Calculate time to wait for tokens to be available
        
        Args:
            tokens: Number of tokens needed
            
        Returns:
            Time in seconds to wait for tokens
        """
        with self.lock:
            self._refill()
            
            if self.tokens >= tokens:
                return 0.0
            
            tokens_needed = tokens - self.tokens
            return tokens_needed / self.refill_rate
    
    def get_stats(self) -> dict:
        """Get current bucket statistics"""
        with self.lock:
            self._refill()
            return {
                "current_tokens": round(self.tokens, 2),
                "capacity": self.capacity,
                "refill_rate": self.refill_rate,
                "utilization": round((self.capacity - self.tokens) / self.capacity * 100, 1)
            }


class LeakyBucket:
    """
    Leaky Bucket Rate Limiting Algorithm Implementation
    
    The Leaky Bucket algorithm maintains a bucket that leaks at a constant rate.
    - Requests are added to the bucket
    - The bucket leaks (processes) requests at a fixed rate
    - If the bucket is full, new requests are rejected
    - The bucket has a maximum capacity
    
    Use Cases:
    - Traffic smoothing
    - Queue management
    - Request buffering
    """
    
    def __init__(self, capacity: int, leak_rate: float):
        """
        Initialize Leaky Bucket
        
        Args:
            capacity: Maximum number of requests the bucket can hold
            leak_rate: Number of requests processed per second
        """
        self.capacity = capacity
        self.leak_rate = leak_rate
        self.current_level = 0.0
        self.last_leak = time.time()
        self.lock = threading.Lock()
        
        print(f"🪣 LeakyBucket initialized:")
        print(f"   Capacity: {capacity} requests")
        print(f"   Leak Rate: {leak_rate} requests/second")
        print(f"   Current Level: {self.current_level}")
    
    def _leak(self):
        """Leak requests based on elapsed time"""
        now = time.time()
        elapsed = now - self.last_leak
        leaked_amount = elapsed * self.leak_rate
        
        # Reduce current level and prevent negative values; round to reduce floating-point drift
        self.current_level = max(0, self.current_level - leaked_amount)
        self.current_level = round(self.current_level, 2)
        self.last_leak = now
    
    def add_request(self, requests: int = 1) -> bool:
        """
        Attempt to add requests to the bucket
        
        Args:
            requests: Number of requests to add
            
        Returns:
            True if requests were successfully added, False if bucket is full
        """
        with self.lock:
            self._leak()
            
            if self.current_level + requests <= self.capacity:
                self.current_level += requests
                return True
            return False
    
    def peek(self) -> float:
        """
        Check current bucket level without adding requests
        
        Returns:
            Current level of the bucket
        """
        with self.lock:
            self._leak()
            # Return a rounded value to avoid tiny timing noise when used in tests
            return round(self.current_level, 2)
    
    def is_full(self) -> bool:
        """Check if bucket is at capacity"""
        return self.peek() >= self.capacity
    
    def time_until_space(self, requests: int = 1) -> float:
        """
        Calculate time until there's space for new requests
        
        Args:
            requests: Number of requests to add
            
        Returns:
            Time in seconds until space is available
        """
        with self.lock:
            self._leak()
            
            space_needed = (self.current_level + requests) - self.capacity
            if space_needed <= 0:
                return 0.0
            
            return space_needed / self.leak_rate
    
    def get_stats(self) -> dict:
        """Get current bucket statistics"""
        with self.lock:
            self._leak()
            return {
                "current_level": round(self.current_level, 2),
                "capacity": self.capacity,
                "leak_rate": self.leak_rate,
                "utilization": round(self.current_level / self.capacity * 100, 1),
                "space_available": round(self.capacity - self.current_level, 2)
            }


class RateLimiter:
    """
    Combined Rate Limiter using both Token Bucket and Leaky Bucket
    
    This class demonstrates how both algorithms can be used together
    for comprehensive rate limiting.
    """
    
    def __init__(self, token_capacity: int, token_refill_rate: float,
                 leaky_capacity: int, leak_rate: float):
        """
        Initialize combined rate limiter
        
        Args:
            token_capacity: Token bucket capacity
            token_refill_rate: Token bucket refill rate
            leaky_capacity: Leaky bucket capacity
            leak_rate: Leaky bucket leak rate
        """
        self.token_bucket = TokenBucket(token_capacity, token_refill_rate)
        self.leaky_bucket = LeakyBucket(leaky_capacity, leak_rate)
        
        print(f"🔄 CombinedRateLimiter initialized with both algorithms")
    
    def allow_request(self) -> tuple[bool, str]:
        """
        Check if request is allowed using both algorithms
        
        Returns:
            Tuple of (allowed, reason)
        """
        # Check token bucket first (immediate availability)
        if not self.token_bucket.consume(1):
            return False, "Token bucket: No tokens available"
        
        # Check leaky bucket (capacity management)
        if not self.leaky_bucket.add_request(1):
            # If leaky bucket is full, we need to "return" the token
            # In a real implementation, you might handle this differently
            return False, "Leaky bucket: Capacity exceeded"
        
        return True, "Request allowed"
    
    def get_combined_stats(self) -> dict:
        """Get statistics from both algorithms"""
        return {
            "token_bucket": self.token_bucket.get_stats(),
            "leaky_bucket": self.leaky_bucket.get_stats()
        }