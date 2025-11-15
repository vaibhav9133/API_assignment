# Kong API Gateway - Architecture & Configuration Reference

## System Architecture Diagram

```
                                    KONG API GATEWAY ARCHITECTURE
                                    =============================

┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                                    CLIENT LAYER                                                │
├─────────────────────────────────────────────────────────────────────────────────────────────┤
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐                │
│  │   Web Apps    │  │  Mobile Apps  │  │ Third-party   │  │   CLI Tools   │                │
│  │               │  │               │  │   APIs        │  │               │                │
│  └───────┬───────┘  └───────┬───────┘  └───────┬───────┘  └───────┬───────┘                │
│          │                  │                  │                  │                        │
│          └──────────────────┼──────────────────┼──────────────────┘                        │
│                             │                  │                                           │
└─────────────────────────────┼──────────────────┼───────────────────────────────────────────┘
                              │                  │
                              ▼                  ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                                  KONG GATEWAY LAYER                                           │
├─────────────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                               │
│  ┌─────────────────────────────────────────────────────────────────────────────────────────┐ │
│  │                          KONG PROXY (Port 8000/8443)                                     │ │
│  ├─────────────────────────────────────────────────────────────────────────────────────────┤ │
│  │  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐        │ │
│  │  │  Authentication │ │ Rate Limiting   │ │Request Size     │ │ CORS & Headers  │        │ │
│  │  │     Plugin      │ │    Plugin       │ │   Limiting      │ │    Transform    │        │ │
│  │  │                 │ │                 │ │    Plugin       │ │     Plugin      │        │ │
│  │  │ • API Keys      │ │ • Token Bucket  │ │ • Payload Size  │ │ • Add Headers   │        │ │
│  │  │ • JWT           │ │ • Time Windows  │ │ • Content-Type  │ │ • Remove Headers│        │ │
│  │  │ • OAuth 2.0     │ │ • Per Consumer  │ │ • File Upload   │ │ • CORS Policy   │        │ │
│  │  └─────────────────┘ └─────────────────┘ └─────────────────┘ └─────────────────┘        │ │
│  └─────────────────────────────────────────────────────────────────────────────────────────┘ │
│                                            │                                                   │
│  ┌─────────────────────────────────────────┼─────────────────────────────────────────────┐   │
│  │                          ROUTING ENGINE │                                             │   │
│  ├─────────────────────────────────────────┼─────────────────────────────────────────────┤   │
│  │  ┌─────────────────┐ ┌─────────────────┐ │ ┌─────────────────┐ ┌─────────────────┐    │   │
│  │  │   Users Route   │ │ Products Route  │ │ │  Orders Route   │ │  Status Route   │    │   │
│  │  │                 │ │                 │ │ │                 │ │                 │    │   │
│  │  │ Path: /users    │ │ Path: /products │ │ │ Path: /orders   │ │ Path: /status   │    │   │
│  │  │ Methods: GET    │ │ Methods: GET    │ │ │ Methods: GET,   │ │ Methods: GET    │    │   │
│  │  │ Service: backend│ │ Service: backend│ │ │         POST    │ │ Service: backend│    │   │
│  │  └─────────────────┘ └─────────────────┘ │ │ Service: backend│ └─────────────────┘    │   │
│  └─────────────────────────────────────────┼─└─────────────────┘─────────────────────────┘   │
│                                            │                                                   │
│  ┌─────────────────────────────────────────┼─────────────────────────────────────────────┐   │
│  │                       LOAD BALANCER     │                                             │   │
│  ├─────────────────────────────────────────┼─────────────────────────────────────────────┤   │
│  │  ┌─────────────────┐ ┌─────────────────┐ │ ┌─────────────────┐                        │   │
│  │  │  Round Robin    │ │ Least Connected │ │ │Consistent Hash  │                        │   │
│  │  │   Algorithm     │ │    Algorithm    │ │ │   Algorithm     │                        │   │
│  │  └─────────────────┘ └─────────────────┘ │ └─────────────────┘                        │   │
│  └─────────────────────────────────────────┼─────────────────────────────────────────────┘   │
│                                            │                                                   │
└────────────────────────────────────────────┼───────────────────────────────────────────────────┘
                                             │
                                             ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                                 BACKEND SERVICES LAYER                                        │
├─────────────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                               │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐            │
│  │   Users API     │ │  Products API   │ │   Orders API    │ │   Status API    │            │
│  │                 │ │                 │ │                 │ │                 │            │
│  │ Port: 8080      │ │ Port: 8081      │ │ Port: 8082      │ │ Port: 8083      │            │
│  │ Health: /health │ │ Health: /health │ │ Health: /health │ │ Health: /health │            │
│  │                 │ │                 │ │                 │ │                 │            │
│  │ GET /users      │ │ GET /products   │ │ GET /orders     │ │ GET /status     │            │
│  │ POST /users     │ │ POST /products  │ │ POST /orders    │ │                 │            │
│  │ PUT /users/:id  │ │ PUT /products/id│ │ PUT /orders/:id │ │                 │            │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘ └─────────────────┘            │
└─────────────────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                                  MANAGEMENT LAYER                                             │
├─────────────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                               │
│  ┌─────────────────────────────────────┐    ┌─────────────────────────────────────────┐     │
│  │        Kong Manager GUI             │    │           Kong Admin API                │     │
│  │                                     │    │                                         │     │
│  │ Port: 8002                          │    │ Port: 8001                              │     │
│  │ URL: http://localhost:8002          │    │ URL: http://localhost:8001              │     │
│  │                                     │    │                                         │     │
│  │ Features:                           │    │ Endpoints:                              │     │
│  │ • Service Management                │    │ • GET /services                         │     │
│  │ • Route Configuration               │    │ • POST /services                        │     │
│  │ • Plugin Management                 │    │ • GET /routes                           │     │
│  │ • Consumer Management               │    │ • POST /routes                          │     │
│  │ • Certificate Management            │    │ • GET /plugins                          │     │
│  │ • Real-time Monitoring              │    │ • POST /plugins                         │     │
│  │ • Performance Metrics               │    │ • GET /consumers                        │     │
│  │ • Traffic Analytics                 │    │ • GET /status                           │     │
│  └─────────────────────────────────────┘    └─────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                                   PERSISTENCE LAYER                                           │
├─────────────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                               │
│  ┌─────────────────────────────────────────────────────────────────────────────────────────┐ │
│  │                              PostgreSQL Database                                         │ │
│  │                                                                                           │ │
│  │ Port: 5432                                                                                │ │
│  │ Database: kong                                                                            │ │
│  │ User: kong                                                                                │ │
│  │                                                                                           │ │
│  │ Tables:                                                                                   │ │
│  │ • services          - Backend service definitions                                         │ │
│  │ • routes            - API route configurations                                            │ │
│  │ • plugins           - Plugin configurations and state                                     │ │
│  │ • consumers         - API consumers and credentials                                       │ │
│  │ • certificates      - SSL/TLS certificates                                               │ │
│  │ • upstreams         - Load balancer configurations                                        │ │
│  │ • targets           - Backend server targets                                              │ │
│  │ • schema_meta       - Database schema versioning                                          │ │
│  └─────────────────────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

## Rate Limiting Flow Diagram

```
                                    RATE LIMITING FLOW
                                   ===================

┌─────────────────┐
│   Client        │
│   Request       │
└─────────┬───────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Kong Proxy                                    │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │              1. Request Interception                        │ │
│  │                                                             │ │
│  │  • Extract client identifier (IP, API Key, Consumer)       │ │
│  │  • Determine applicable rate limiting rules                │ │
│  │  • Check route-specific vs global limits                   │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                              │                                   │
│                              ▼                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │              2. Rate Limit Check                            │ │
│  │                                                             │ │
│  │  Token Bucket Algorithm:                                    │ │
│  │  ┌─────────────────────────────────────────────────────────┐ │ │
│  │  │  • Bucket Capacity: 100 tokens (per minute)            │ │ │
│  │  │  • Refill Rate: 100 tokens / 60 seconds                │ │ │
│  │  │  • Current Tokens: Check available tokens              │ │ │
│  │  │  • Request Cost: 1 token per request                   │ │ │
│  │  └─────────────────────────────────────────────────────────┘ │ │
│  │                                                             │ │
│  │  Time Window Tracking:                                      │ │
│  │  ┌─────────────────────────────────────────────────────────┐ │ │
│  │  │  • Minute: 0-60 seconds (reset every minute)           │ │ │
│  │  │  • Hour: 0-3600 seconds (reset every hour)             │ │ │
│  │  │  • Day: 0-86400 seconds (reset every day)              │ │ │
│  │  └─────────────────────────────────────────────────────────┘ │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                              │                                   │
│                              ▼                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │               3. Decision Logic                             │ │
│  │                                                             │ │
│  │  IF tokens_available >= 1:                                 │ │
│  │    ├── Consume 1 token                                     │ │
│  │    ├── Update counters                                     │ │
│  │    ├── Add rate limit headers                              │ │
│  │    └── ALLOW request → Forward to backend                  │ │
│  │                                                             │ │
│  │  ELSE:                                                      │ │
│  │    ├── Log rate limit violation                            │ │
│  │    ├── Add rate limit headers                              │ │
│  │    └── BLOCK request → Return 429 Too Many Requests        │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
          │                                   │
          ▼                                   ▼
┌─────────────────┐                ┌─────────────────┐
│   ALLOWED       │                │   RATE LIMITED  │
│   Response      │                │   Response      │
│                 │                │                 │
│ Status: 200     │                │ Status: 429     │
│ Headers:        │                │ Headers:        │
│ X-RateLimit-    │                │ X-RateLimit-    │
│   Limit: 100    │                │   Limit: 100    │
│ X-RateLimit-    │                │ X-RateLimit-    │
│   Remaining: 85 │                │   Remaining: 0  │
│ X-RateLimit-    │                │ Retry-After: 60 │
│   Reset: 1699.. │                │                 │
│                 │                │ Body:           │
│ Backend Data    │                │ {"message":     │
│                 │                │  "API rate      │
│                 │                │   limit         │
│                 │                │   exceeded"}    │
└─────────────────┘                └─────────────────┘
```

## Plugin Configuration Reference

### 1. Rate Limiting Plugin

```bash
# Global Configuration
curl -X POST http://localhost:8001/plugins \
  --data "name=rate-limiting" \
  --data "config.minute=100" \
  --data "config.hour=1000" \
  --data "config.day=10000" \
  --data "config.policy=local" \
  --data "config.fault_tolerant=true" \
  --data "config.hide_client_headers=false" \
  --data "config.redis_timeout=2000"
```

#### Configuration Options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `minute` | integer | - | Requests per minute limit |
| `hour` | integer | - | Requests per hour limit |
| `day` | integer | - | Requests per day limit |
| `month` | integer | - | Requests per month limit |
| `year` | integer | - | Requests per year limit |
| `policy` | enum | `local` | Rate limiting policy (`local`, `cluster`, `redis`) |
| `fault_tolerant` | boolean | true | Continue on policy failure |
| `hide_client_headers` | boolean | false | Hide rate limit headers from client |
| `redis_host` | string | `127.0.0.1` | Redis host (for redis policy) |
| `redis_port` | integer | 6379 | Redis port |
| `redis_timeout` | integer | 2000 | Redis timeout in ms |
| `redis_password` | string | - | Redis password |
| `redis_database` | integer | 0 | Redis database number |

### 2. Request Size Limiting Plugin

```bash
# Global Configuration
curl -X POST http://localhost:8001/plugins \
  --data "name=request-size-limiting" \
  --data "config.allowed_payload_size=1" \
  --data "config.size_unit=megabytes" \
  --data "config.require_content_length=false"
```

#### Configuration Options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `allowed_payload_size` | integer | 128 | Maximum request size |
| `size_unit` | enum | `megabytes` | Size unit (`bytes`, `kilobytes`, `megabytes`) |
| `require_content_length` | boolean | false | Require Content-Length header |

### 3. Key Authentication Plugin

```bash
# Enable API Key Authentication
curl -X POST http://localhost:8001/plugins \
  --data "name=key-auth" \
  --data "config.key_names[]=X-API-Key" \
  --data "config.key_names[]=apikey" \
  --data "config.key_in_body=false" \
  --data "config.key_in_query=true" \
  --data "config.hide_credentials=false" \
  --data "config.anonymous=" \
  --data "config.run_on_preflight=true"
```

#### Configuration Options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `key_names` | array | `["apikey"]` | Key names to look for |
| `key_in_body` | boolean | false | Accept key in request body |
| `key_in_query` | boolean | true | Accept key in query parameters |
| `key_in_header` | boolean | true | Accept key in headers |
| `hide_credentials` | boolean | false | Hide key from upstream |
| `anonymous` | string | - | Anonymous consumer UUID |
| `run_on_preflight` | boolean | true | Run on CORS preflight |

### 4. CORS Plugin

```bash
# Configure CORS
curl -X POST http://localhost:8001/plugins \
  --data "name=cors" \
  --data "config.origins=*" \
  --data "config.origins=https://example.com" \
  --data "config.origins=https://app.example.com" \
  --data "config.methods=GET,POST,PUT,DELETE,OPTIONS" \
  --data "config.headers=Accept,Accept-Version,Content-Length,Content-MD5,Content-Type,Date,X-Auth-Token,X-API-Key" \
  --data "config.exposed_headers=X-Auth-Token" \
  --data "config.credentials=true" \
  --data "config.max_age=3600" \
  --data "config.preflight_continue=false"
```

#### Configuration Options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `origins` | array | `["*"]` | Allowed origins |
| `methods` | array | `["GET","HEAD","PUT","PATCH","POST","DELETE","OPTIONS","TRACE","CONNECT"]` | Allowed methods |
| `headers` | array | `["Accept","Accept-Version","Content-Length","Content-MD5","Content-Type","Date","X-Auth-Token"]` | Allowed headers |
| `exposed_headers` | array | - | Headers exposed to client |
| `credentials` | boolean | false | Allow credentials |
| `max_age` | integer | - | Preflight cache time |
| `preflight_continue` | boolean | false | Continue on preflight |

### 5. Response Transformer Plugin

```bash
# Transform responses
curl -X POST http://localhost:8001/plugins \
  --data "name=response-transformer" \
  --data "config.remove.headers=Server,X-Powered-By" \
  --data "config.add.headers=X-Powered-By:Kong-Gateway,X-API-Version:1.0" \
  --data "config.append.headers=X-Kong-Response-Latency:10ms" \
  --data "config.replace.headers=Cache-Control:no-cache"
```

#### Configuration Options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `remove.headers` | array | - | Headers to remove |
| `rename.headers` | array | - | Headers to rename |
| `replace.headers` | array | - | Headers to replace |
| `add.headers` | array | - | Headers to add |
| `append.headers` | array | - | Headers to append |
| `remove.json` | array | - | JSON fields to remove |
| `rename.json` | array | - | JSON fields to rename |
| `replace.json` | array | - | JSON fields to replace |
| `add.json` | array | - | JSON fields to add |
| `append.json` | array | - | JSON fields to append |

## Service and Route Configuration

### Service Configuration Schema

```json
{
  "id": "service-uuid",
  "name": "backend-api",
  "protocol": "http",
  "host": "backend-service",
  "port": 80,
  "path": "/api/v1",
  "retries": 5,
  "connect_timeout": 60000,
  "write_timeout": 60000,
  "read_timeout": 60000,
  "tags": ["production", "api"],
  "client_certificate": null,
  "tls_verify": null,
  "tls_verify_depth": null,
  "ca_certificates": null,
  "created_at": 1699360800,
  "updated_at": 1699360800
}
```

### Route Configuration Schema

```json
{
  "id": "route-uuid",
  "name": "users-route",
  "protocols": ["http", "https"],
  "methods": ["GET", "POST"],
  "hosts": null,
  "paths": ["/users"],
  "headers": null,
  "https_redirect_status_code": 426,
  "regex_priority": 0,
  "strip_path": true,
  "preserve_host": false,
  "request_buffering": true,
  "response_buffering": true,
  "tags": ["users", "api"],
  "service": {
    "id": "service-uuid"
  },
  "created_at": 1699360800,
  "updated_at": 1699360800
}
```

## Environment Configuration

### Development Environment

```env
# Kong Configuration
KONG_DATABASE=postgres
KONG_PG_HOST=localhost
KONG_PG_PORT=5432
KONG_PG_USER=kong
KONG_PG_PASSWORD=kong
KONG_PG_DATABASE=kong

# Proxy Configuration
KONG_PROXY_LISTEN=0.0.0.0:8000, 0.0.0.0:8443 ssl
KONG_ADMIN_LISTEN=0.0.0.0:8001, 0.0.0.0:8444 ssl

# Logging
KONG_PROXY_ACCESS_LOG=/dev/stdout
KONG_ADMIN_ACCESS_LOG=/dev/stdout
KONG_PROXY_ERROR_LOG=/dev/stderr
KONG_ADMIN_ERROR_LOG=/dev/stderr
KONG_LOG_LEVEL=info

# Performance
KONG_WORKER_PROCESSES=auto
KONG_WORKER_CONNECTIONS=1024
```

### Production Environment

```env
# Kong Configuration
KONG_DATABASE=postgres
KONG_PG_HOST=kong-postgres.example.com
KONG_PG_PORT=5432
KONG_PG_USER=kong_prod
KONG_PG_PASSWORD=${KONG_DB_PASSWORD}
KONG_PG_DATABASE=kong_prod
KONG_PG_SSL=on
KONG_PG_SSL_VERIFY=on

# Proxy Configuration (SSL only in production)
KONG_PROXY_LISTEN=0.0.0.0:8000, 0.0.0.0:8443 ssl
KONG_ADMIN_LISTEN=127.0.0.1:8001, 127.0.0.1:8444 ssl
KONG_REAL_IP_HEADER=X-Forwarded-For
KONG_REAL_IP_RECURSIVE=on
KONG_TRUSTED_IPS=0.0.0.0/0,::/0

# Security
KONG_HEADERS=off
KONG_ANONYMOUS_REPORTS=off

# Performance
KONG_WORKER_PROCESSES=8
KONG_WORKER_CONNECTIONS=4096
KONG_UPSTREAM_KEEPALIVE=60

# Logging (production should use structured logging)
KONG_PROXY_ACCESS_LOG=logs/access.log
KONG_ADMIN_ACCESS_LOG=logs/admin.log
KONG_PROXY_ERROR_LOG=logs/error.log
KONG_ADMIN_ERROR_LOG=logs/admin_error.log
KONG_LOG_LEVEL=warn
```

## Monitoring and Metrics

### Health Check Endpoints

```bash
# Kong Health
curl http://localhost:8001/status
# Response:
{
  "database": {
    "reachable": true
  },
  "memory": {
    "workers_lua_vms": [
      {
        "http_allocated_gc": "0.023 MiB",
        "pid": 1234
      }
    ],
    "lua_shared_dicts": {
      "kong": {
        "allocated_slabs": "0.04 MiB",
        "capacity": "5.00 MiB"
      }
    }
  },
  "server": {
    "connections_accepted": 1000,
    "connections_active": 10,
    "connections_handled": 1000,
    "connections_reading": 0,
    "connections_waiting": 9,
    "connections_writing": 1,
    "total_requests": 5000
  }
}
```

### Prometheus Metrics

```bash
# Enable Prometheus plugin
curl -X POST http://localhost:8001/plugins \
  --data "name=prometheus"

# Access metrics
curl http://localhost:8001/metrics
```

### Key Metrics to Monitor

| Metric | Description | Threshold |
|--------|-------------|-----------|
| `kong_http_status` | HTTP status code distribution | Monitor 4xx/5xx rates |
| `kong_latency` | Request latency percentiles | P95 < 100ms |
| `kong_bandwidth` | Bytes transferred | Monitor growth trends |
| `kong_nginx_http_current_connections` | Active connections | < 80% of worker connections |
| `kong_memory_workers_lua_vms` | Memory usage | < 80% of available memory |
| `kong_database_reachable` | Database connectivity | Should always be 1 |

This comprehensive reference provides all the architectural details and configuration options needed to understand and implement Kong API Gateway with rate limiting in production environments.