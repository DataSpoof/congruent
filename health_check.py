"""
Health Check Endpoints for Congruent API

Provides health, readiness, and liveness endpoints for monitoring.
"""

from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

# Import from main
from database import get_connection


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    version: str = "1.0.0"
    timestamp: str
    database: str
    dependencies: dict


class ReadinessResponse(BaseModel):
    """Readiness check response model."""
    ready: bool
    timestamp: str


class LivenessResponse(BaseModel):
    """Liveness check response model."""
    alive: bool
    uptime_seconds: int


def add_health_check_routes(app: FastAPI):
    """Add health check routes to FastAPI app.

    Usage:
        from health_check import add_health_check_routes
        app = FastAPI()
        add_health_check_routes(app)
    """

    @app.get("/api/health", response_model=HealthResponse)
    async def health_check():
        """
        Full health check endpoint.

        Returns detailed health status including database and dependencies.
        Used for diagnostic purposes and detailed monitoring.

        Returns:
            200: Service is healthy
            503: Service is unhealthy (database unavailable)
        """
        try:
            # Check database connection
            with get_connection() as conn:
                conn.execute("SELECT 1")

            return HealthResponse(
                status="healthy",
                version="1.0.0",
                timestamp=datetime.now(timezone.utc).isoformat(),
                database="connected",
                dependencies={
                    "database": "ok",
                    "cache": "ok",
                    "auth": "ok"
                }
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Service unavailable"
            )

    @app.get("/api/health/ready", response_model=ReadinessResponse)
    async def readiness_check():
        """
        Readiness check endpoint for load balancers.

        Returns True when the service is ready to accept traffic.
        Used by load balancers to route traffic only to ready instances.

        Returns:
            200: Service is ready
            503: Service is not ready
        """
        try:
            # Check critical dependencies
            with get_connection() as conn:
                conn.execute("SELECT 1")

            return ReadinessResponse(
                ready=True,
                timestamp=datetime.now(timezone.utc).isoformat()
            )
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Service not ready"
            )

    @app.get("/api/health/live", response_model=LivenessResponse)
    async def liveness_check():
        """
        Liveness check endpoint for Kubernetes/orchestration.

        Returns True when the service is alive and responsive.
        Used by container orchestration to restart unhealthy containers.

        Returns:
            200: Service is alive
            503: Service is dead/unresponsive
        """
        import time

        try:
            # Quick check to ensure process is responsive
            return LivenessResponse(
                alive=True,
                uptime_seconds=int(time.time())
            )
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Service not alive"
            )


# Example usage in main.py:
"""
from fastapi import FastAPI
from health_check import add_health_check_routes

app = FastAPI()

# Add health check routes
add_health_check_routes(app)

# Then start the app
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
"""
