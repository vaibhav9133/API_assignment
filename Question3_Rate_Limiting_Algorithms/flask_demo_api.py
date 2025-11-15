from flask import Flask, request, jsonify, g
import time
from rate_limiters import TokenBucket, LeakyBucket
from functools import wraps

app = Flask(__name__)

# Global rate limiters
rate_limiters = {
    'global': TokenBucket(capacity=100, refill_rate=10.0),  # 100 requests, 10/second refill
    'api': TokenBucket(capacity=50, refill_rate=5.0),       # API specific limits
    'upload': LeakyBucket(capacity=10, leak_rate=2.0),      # Upload traffic smoothing
}

# User-specific rate limiters (in-memory, would use Redis in production)
user_limiters = {}

def get_client_id():
    """Get client identifier (IP address or API key)"""
    # In production, you might use API keys, user IDs, etc.
    return request.remote_addr or 'unknown'

def get_user_limiter(client_id, limiter_type='default'):
    """Get or create user-specific rate limiter"""
    key = f"{client_id}:{limiter_type}"
    
    if key not in user_limiters:
        if limiter_type == 'premium':
            user_limiters[key] = TokenBucket(capacity=200, refill_rate=20.0)
        elif limiter_type == 'free':
            user_limiters[key] = TokenBucket(capacity=20, refill_rate=2.0)
        else:  # default
            user_limiters[key] = TokenBucket(capacity=50, refill_rate=5.0)
    
    return user_limiters[key]

def rate_limit(limiter_name=None, per_user=False, user_type='default'):
    """
    Rate limiting decorator
    
    Args:
        limiter_name: Name of global rate limiter to use
        per_user: Whether to apply per-user rate limiting
        user_type: Type of user rate limiter (free, premium, default)
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            client_id = get_client_id()
            
            # Check global rate limiter if specified
            if limiter_name and limiter_name in rate_limiters:
                if not rate_limiters[limiter_name].consume():
                    stats = rate_limiters[limiter_name].get_stats()
                    wait_time = rate_limiters[limiter_name].wait_for_tokens()
                    
                    return jsonify({
                        'error': 'Rate limit exceeded',
                        'limiter': limiter_name,
                        'retry_after': round(wait_time, 2),
                        'current_tokens': stats['current_tokens'],
                        'capacity': stats['capacity']
                    }), 429
            
            # Check per-user rate limiter if specified
            if per_user:
                user_limiter = get_user_limiter(client_id, user_type)
                if not user_limiter.consume():
                    stats = user_limiter.get_stats()
                    wait_time = user_limiter.wait_for_tokens()
                    
                    return jsonify({
                        'error': 'User rate limit exceeded',
                        'user_type': user_type,
                        'retry_after': round(wait_time, 2),
                        'current_tokens': stats['current_tokens'],
                        'capacity': stats['capacity']
                    }), 429
            
            # Store rate limiting info in request context
            g.rate_limit_info = {
                'client_id': client_id,
                'limiter_used': limiter_name,
                'per_user': per_user,
                'user_type': user_type if per_user else None
            }
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route('/')
def home():
    """Home endpoint with basic rate limiting"""
    return jsonify({
        'message': 'Rate Limiting Demo API',
        'endpoints': {
            '/': 'Home (no rate limiting)',
            '/api/data': 'API endpoint (global rate limiting)',
            '/api/users': 'User endpoint (per-user rate limiting)',
            '/api/upload': 'Upload endpoint (leaky bucket)',
            '/api/premium': 'Premium endpoint (premium user limits)',
            '/status': 'Rate limiter status',
            '/stats': 'Detailed statistics'
        },
        'client_id': get_client_id(),
        'timestamp': time.time()
    })

@app.route('/api/data')
@rate_limit(limiter_name='api')
def api_data():
    """API endpoint with global rate limiting"""
    return jsonify({
        'data': 'This endpoint is rate limited globally',
        'message': 'API data endpoint',
        'timestamp': time.time(),
        'rate_limit_info': getattr(g, 'rate_limit_info', None)
    })

@app.route('/api/users')
@rate_limit(per_user=True, user_type='default')
def api_users():
    """User endpoint with per-user rate limiting"""
    return jsonify({
        'users': [
            {'id': 1, 'name': 'John Doe'},
            {'id': 2, 'name': 'Jane Smith'}
        ],
        'message': 'Users endpoint with per-user rate limiting',
        'timestamp': time.time(),
        'rate_limit_info': getattr(g, 'rate_limit_info', None)
    })

@app.route('/api/upload', methods=['POST'])
@rate_limit(limiter_name='upload')
def api_upload():
    """Upload endpoint using leaky bucket for traffic smoothing"""
    # Check if the leaky bucket (for uploads) can accept the request
    if not rate_limiters['upload'].add_request():
        stats = rate_limiters['upload'].get_stats()
        wait_time = rate_limiters['upload'].time_until_space()
        
        return jsonify({
            'error': 'Upload queue full',
            'queue_level': stats['current_level'],
            'capacity': stats['capacity'],
            'retry_after': round(wait_time, 2)
        }), 429
    
    # Simulate upload processing
    data = request.get_json() or {}
    file_size = len(str(data))
    
    return jsonify({
        'message': 'Upload accepted',
        'file_size': file_size,
        'queue_position': rate_limiters['upload'].peek(),
        'timestamp': time.time()
    })

@app.route('/api/premium')
@rate_limit(per_user=True, user_type='premium')
def api_premium():
    """Premium endpoint with higher rate limits"""
    return jsonify({
        'data': 'Premium content with higher rate limits',
        'features': ['Higher rate limits', 'Priority support', 'Advanced features'],
        'timestamp': time.time(),
        'rate_limit_info': getattr(g, 'rate_limit_info', None)
    })

@app.route('/api/free')
@rate_limit(per_user=True, user_type='free')
def api_free():
    """Free tier endpoint with lower rate limits"""
    return jsonify({
        'data': 'Free tier content with basic rate limits',
        'message': 'Consider upgrading for higher limits',
        'timestamp': time.time(),
        'rate_limit_info': getattr(g, 'rate_limit_info', None)
    })

@app.route('/status')
def status():
    """Rate limiter status endpoint"""
    client_id = get_client_id()
    
    # Get global rate limiter stats
    global_stats = {}
    for name, limiter in rate_limiters.items():
        if hasattr(limiter, 'get_stats'):
            global_stats[name] = limiter.get_stats()
        else:
            # For leaky bucket
            global_stats[name] = {
                'current_level': limiter.peek(),
                'capacity': limiter.capacity,
                'leak_rate': limiter.leak_rate,
                'utilization': round(limiter.peek() / limiter.capacity * 100, 1)
            }
    
    # Get user-specific stats
    user_stats = {}
    for user_type in ['default', 'premium', 'free']:
        key = f"{client_id}:{user_type}"
        if key in user_limiters:
            user_stats[user_type] = user_limiters[key].get_stats()
    
    return jsonify({
        'client_id': client_id,
        'global_limiters': global_stats,
        'user_limiters': user_stats,
        'total_user_limiters': len(user_limiters),
        'timestamp': time.time()
    })

@app.route('/stats')
def detailed_stats():
    """Detailed statistics endpoint"""
    client_id = get_client_id()
    
    stats = {
        'system': {
            'total_limiters': len(rate_limiters) + len(user_limiters),
            'global_limiters': len(rate_limiters),
            'user_limiters': len(user_limiters),
            'unique_clients': len(set(key.split(':')[0] for key in user_limiters.keys())),
        },
        'global_limiters': {},
        'user_limiters': {},
        'client_info': {
            'id': client_id,
            'limiters': []
        }
    }
    
    # Global limiter details
    for name, limiter in rate_limiters.items():
        if hasattr(limiter, 'get_stats'):
            stats['global_limiters'][name] = limiter.get_stats()
        else:
            stats['global_limiters'][name] = {
                'type': 'LeakyBucket',
                'current_level': limiter.peek(),
                'capacity': limiter.capacity,
                'leak_rate': limiter.leak_rate
            }
    
    # User limiter details
    for key, limiter in user_limiters.items():
        client, limiter_type = key.split(':')
        if client not in stats['user_limiters']:
            stats['user_limiters'][client] = {}
        stats['user_limiters'][client][limiter_type] = limiter.get_stats()
        
        # Add to client info if it's the current client
        if client == client_id:
            stats['client_info']['limiters'].append({
                'type': limiter_type,
                'stats': limiter.get_stats()
            })
    
    return jsonify(stats)

@app.route('/reset', methods=['POST'])
def reset_limiters():
    """Reset all rate limiters (for testing)"""
    global user_limiters
    
    # Reset global limiters
    rate_limiters['global'] = TokenBucket(capacity=100, refill_rate=10.0)
    rate_limiters['api'] = TokenBucket(capacity=50, refill_rate=5.0)
    rate_limiters['upload'] = LeakyBucket(capacity=10, leak_rate=2.0)
    
    # Clear user limiters
    user_limiters.clear()
    
    return jsonify({
        'message': 'All rate limiters reset',
        'timestamp': time.time()
    })

@app.after_request
def after_request(response):
    """Add rate limiting headers to responses"""
    if hasattr(g, 'rate_limit_info'):
        info = g.rate_limit_info
        
        # Add general rate limiting headers
        response.headers['X-RateLimit-Client'] = info['client_id']
        
        if info['limiter_used'] and info['limiter_used'] in rate_limiters:
            limiter = rate_limiters[info['limiter_used']]
            if hasattr(limiter, 'get_stats'):
                stats = limiter.get_stats()
                response.headers['X-RateLimit-Limit'] = str(stats['capacity'])
                response.headers['X-RateLimit-Remaining'] = str(int(stats['current_tokens']))
                response.headers['X-RateLimit-Reset'] = str(int(time.time() + (stats['capacity'] - stats['current_tokens']) / limiter.refill_rate))
        
        if info['per_user']:
            user_limiter = get_user_limiter(info['client_id'], info['user_type'])
            user_stats = user_limiter.get_stats()
            response.headers['X-RateLimit-User-Limit'] = str(user_stats['capacity'])
            response.headers['X-RateLimit-User-Remaining'] = str(int(user_stats['current_tokens']))
            response.headers['X-RateLimit-User-Type'] = info['user_type']
    
    return response

@app.errorhandler(429)
def rate_limit_handler(e):
    """Custom handler for rate limit errors"""
    return jsonify({
        'error': 'Rate limit exceeded',
        'message': 'Too many requests. Please try again later.',
        'status': 429,
        'timestamp': time.time()
    }), 429

if __name__ == '__main__':
    print("🚀 Starting Rate Limiting Demo API Server...")
    print("="*60)
    print("API Endpoints:")
    print("  GET  /                 - Home (no limits)")
    print("  GET  /api/data         - Global rate limited")
    print("  GET  /api/users        - Per-user rate limited")
    print("  POST /api/upload       - Leaky bucket limited")
    print("  GET  /api/premium      - Premium user limits")
    print("  GET  /api/free         - Free user limits")
    print("  GET  /status           - Rate limiter status")
    print("  GET  /stats            - Detailed statistics")
    print("  POST /reset            - Reset all limiters")
    print("="*60)
    print("Rate Limiting Configuration:")
    print("  Global: 100 capacity, 10/sec refill")
    print("  API: 50 capacity, 5/sec refill")
    print("  Upload: 10 capacity, 2/sec leak")
    print("  Premium Users: 200 capacity, 20/sec refill")
    print("  Free Users: 20 capacity, 2/sec refill")
    print("  Default Users: 50 capacity, 5/sec refill")
    print("="*60)
    print("Server will be available at: http://localhost:5001")
    print("="*60)
    
    app.run(debug=True, port=5001, host='0.0.0.0')