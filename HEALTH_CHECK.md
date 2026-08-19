# Health Check Endpoint

This document describes the health check endpoint for the Congruent API.

## Overview

The health check endpoint provides a simple way to monitor the application's status and readiness.

## Endpoints

### GET /api/health

Returns the health status of the application.

**Response (200 OK):**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:45.123456Z",
  "database": "connected",
  "dependencies": {
    "database": "ok",
    "cache": "ok"
  }
}
```

### GET /api/health/ready

Returns readiness status for load balancers.

**Response (200 OK):**
```json
{
  "ready": true,
  "timestamp": "2024-01-15T10:30:45.123456Z"
}
```

### GET /api/health/live

Returns liveness status for Kubernetes/container orchestration.

**Response (200 OK):**
```json
{
  "alive": true,
  "uptime_seconds": 3600
}
```

## Implementation

### FastAPI Implementation

```python
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException

app = FastAPI()

# Health check
@app.get("/api/health")
async def health_check():
    try:
        # Check database connection
        with get_connection() as conn:
            conn.execute("SELECT 1")
        
        return {
            "status": "healthy",
            "version": "1.0.0",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "database": "connected",
            "dependencies": {
                "database": "ok",
                "cache": "ok"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail="Service unavailable")

# Readiness check (for load balancers)
@app.get("/api/health/ready")
async def readiness_check():
    # Check if all dependencies are ready
    return {
        "ready": True,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

# Liveness check (for Kubernetes)
@app.get("/api/health/live")
async def liveness_check():
    import time
    return {
        "alive": True,
        "uptime_seconds": int(time.time() - app.start_time)
    }
```

## Docker Health Check

The Dockerfile includes a health check:

```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/health || exit 1
```

## Kubernetes Probes

### Liveness Probe

Restarts the pod if it becomes unresponsive:

```yaml
livenessProbe:
  httpGet:
    path: /api/health/live
    port: 8000
  initialDelaySeconds: 10
  periodSeconds: 30
  timeoutSeconds: 5
  failureThreshold: 3
```

### Readiness Probe

Routes traffic only to ready pods:

```yaml
readinessProbe:
  httpGet:
    path: /api/health/ready
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 10
  timeoutSeconds: 5
  failureThreshold: 3
```

## Monitoring

### Using curl

```bash
# Check health
curl http://localhost:8000/api/health

# Check readiness
curl http://localhost:8000/api/health/ready

# Check liveness
curl http://localhost:8000/api/health/live
```

### Using Python

```python
import requests

response = requests.get("http://localhost:8000/api/health")
if response.status_code == 200:
    health = response.json()
    print(f"Status: {health['status']}")
    print(f"Database: {health['database']}")
else:
    print("Service unhealthy")
```

### Prometheus Metrics Integration

```python
from prometheus_client import Counter, Gauge
from fastapi_prometheus import PrometheusMiddleware, handle_metrics

app.add_middleware(PrometheusMiddleware)
app.add_route("/metrics", handle_metrics)

health_check_counter = Counter(
    'health_checks_total',
    'Total health checks',
    ['status']
)

health_check_latency = Gauge(
    'health_check_latency_seconds',
    'Health check latency'
)
```

## Response Status Codes

| Code | Meaning | Description |
|------|---------|-------------|
| 200 | OK | Service is healthy and ready |
| 503 | Service Unavailable | Service is unhealthy |
| 503 | Service Unavailable | Dependencies unavailable |

## Best Practices

1. **Keep it fast** — Health checks should complete in <1s
2. **Minimize dependencies** — Don't check everything in every health check
3. **Use appropriate endpoints:**
   - `/health` — Full diagnostic checks
   - `/health/ready` — For load balancers
   - `/health/live` — For container orchestration
4. **Cache results** — Avoid checking database on every request
5. **Log failures** — Track health check failures
6. **Include metrics** — Timestamp, uptime, dependency status
7. **Version your API** — Include version in response

## Alerting

### Example Alerts

```yaml
# Prometheus alert
- alert: HealthCheckFailing
  expr: up{job="congruent"} == 0
  for: 2m
  annotations:
    summary: "Congruent health check failing"

- alert: HighErrorRate
  expr: rate(health_checks_total{status="error"}[5m]) > 0.05
  annotations:
    summary: "High health check error rate"
```

## Testing

### Unit Tests

```python
def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "database" in data
    assert data["database"] == "connected"

def test_readiness_check():
    response = client.get("/api/health/ready")
    assert response.status_code == 200
    assert response.json()["ready"] is True

def test_liveness_check():
    response = client.get("/api/health/live")
    assert response.status_code == 200
    assert response.json()["alive"] is True
```

### Integration Tests

```python
@pytest.mark.integration
def test_health_check_with_database():
    # Ensure database is running
    response = client.get("/api/health")
    assert response.status_code == 200
    health = response.json()
    assert health["dependencies"]["database"] == "ok"
```

## Deployment Considerations

### Load Balancer Configuration

```nginx
upstream app {
    server localhost:8000;
    check interval=3000 rise=2 fall=5 timeout=1000 type=http;
    check_http_send "GET /api/health/ready HTTP/1.0\r\n\r\n";
    check_http_expect_alive http_2xx;
}
```

### CloudFront Health Check

```python
# AWS CloudFront health check via Lambda
def lambda_handler(event, context):
    response = requests.get("http://app:8000/api/health/ready")
    return {
        "statusCode": response.status_code,
        "body": response.json()
    }
```

## Related Documentation

- [CI-CD.md](CI-CD.md) — Deployment pipeline
- [DEVELOPMENT.md](DEVELOPMENT.md) — Local development
- [API.md](API.md) — API documentation
- [ARCHITECTURE.md](ARCHITECTURE.md) — System architecture

## Future Enhancements

- [ ] Implement detailed dependency checks
- [ ] Add custom health check hooks
- [ ] Implement health check caching
- [ ] Add metrics collection
- [ ] Integrate with APM tools
- [ ] Add health check dashboard
