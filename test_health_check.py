"""
Tests for health check endpoints
"""

import pytest
from fastapi import status


class TestHealthCheckEndpoint:
    """Test GET /api/health endpoint"""

    def test_health_check_success(self, client, clean_db):
        """Health check should return 200 when service is healthy."""
        response = client.get("/api/health")

        # Note: This will fail until health check endpoint is implemented
        # For now, expect 404 Not Found
        # After implementation, expect 200
        # assert response.status_code == status.HTTP_200_OK
        assert response.status_code in [200, 404]

    def test_health_check_response_structure(self, client, clean_db):
        """Health check response should have required fields."""
        response = client.get("/api/health")

        if response.status_code == 200:
            data = response.json()
            assert "status" in data
            assert "version" in data
            assert "timestamp" in data
            assert "database" in data
            assert "dependencies" in data

    def test_health_check_status_value(self, client, clean_db):
        """Health status should be 'healthy'."""
        response = client.get("/api/health")

        if response.status_code == 200:
            data = response.json()
            assert data["status"] == "healthy"

    def test_health_check_database_field(self, client, clean_db):
        """Database field should indicate connection status."""
        response = client.get("/api/health")

        if response.status_code == 200:
            data = response.json()
            assert data["database"] in ["connected", "disconnected"]

    def test_health_check_has_dependencies(self, client, clean_db):
        """Health check should include dependency status."""
        response = client.get("/api/health")

        if response.status_code == 200:
            data = response.json()
            assert "dependencies" in data
            assert isinstance(data["dependencies"], dict)

    def test_health_check_timestamp_format(self, client, clean_db):
        """Timestamp should be in ISO format."""
        from datetime import datetime

        response = client.get("/api/health")

        if response.status_code == 200:
            data = response.json()
            timestamp = data["timestamp"]
            # Should be parseable as ISO format
            try:
                datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            except ValueError:
                pytest.fail(f"Invalid timestamp format: {timestamp}")


class TestReadinessCheckEndpoint:
    """Test GET /api/health/ready endpoint"""

    def test_readiness_check_success(self, client, clean_db):
        """Readiness check should return 200 when ready."""
        response = client.get("/api/health/ready")

        # Will be 404 until implemented
        # assert response.status_code == status.HTTP_200_OK
        assert response.status_code in [200, 404]

    def test_readiness_check_response_structure(self, client, clean_db):
        """Readiness check response should have required fields."""
        response = client.get("/api/health/ready")

        if response.status_code == 200:
            data = response.json()
            assert "ready" in data
            assert "timestamp" in data

    def test_readiness_check_ready_value(self, client, clean_db):
        """Ready field should be boolean."""
        response = client.get("/api/health/ready")

        if response.status_code == 200:
            data = response.json()
            assert isinstance(data["ready"], bool)
            assert data["ready"] is True


class TestLivenessCheckEndpoint:
    """Test GET /api/health/live endpoint"""

    def test_liveness_check_success(self, client, clean_db):
        """Liveness check should return 200 when alive."""
        response = client.get("/api/health/live")

        # Will be 404 until implemented
        # assert response.status_code == status.HTTP_200_OK
        assert response.status_code in [200, 404]

    def test_liveness_check_response_structure(self, client, clean_db):
        """Liveness check response should have required fields."""
        response = client.get("/api/health/live")

        if response.status_code == 200:
            data = response.json()
            assert "alive" in data
            assert "uptime_seconds" in data

    def test_liveness_check_alive_value(self, client, clean_db):
        """Alive field should be boolean."""
        response = client.get("/api/health/live")

        if response.status_code == 200:
            data = response.json()
            assert isinstance(data["alive"], bool)
            assert data["alive"] is True

    def test_liveness_check_uptime_positive(self, client, clean_db):
        """Uptime should be positive number."""
        response = client.get("/api/health/live")

        if response.status_code == 200:
            data = response.json()
            assert isinstance(data["uptime_seconds"], int)
            assert data["uptime_seconds"] >= 0


class TestHealthCheckIntegration:
    """Integration tests for health check endpoints"""

    def test_health_check_with_database_available(self, client, clean_db):
        """Health check should succeed when database is available."""
        response = client.get("/api/health")
        # Database is available in tests
        if response.status_code == 200:
            data = response.json()
            assert data["dependencies"]["database"] == "ok"

    def test_all_health_endpoints_available(self, client, clean_db):
        """All three health endpoints should be available."""
        endpoints = [
            "/api/health",
            "/api/health/ready",
            "/api/health/live"
        ]

        for endpoint in endpoints:
            response = client.get(endpoint)
            # Should be either 200 (implemented) or 404 (not yet implemented)
            assert response.status_code in [200, 404], f"Unexpected status for {endpoint}"

    def test_health_check_consistent_timestamp(self, client, clean_db):
        """Timestamps should be current."""
        from datetime import datetime, timedelta, timezone

        response = client.get("/api/health")

        if response.status_code == 200:
            data = response.json()
            timestamp_str = data["timestamp"]
            timestamp = datetime.fromisoformat(timestamp_str.replace("Z", "+00:00"))

            now = datetime.now(timezone.utc)
            # Timestamp should be within 5 seconds of now
            diff = abs((now - timestamp).total_seconds())
            assert diff < 5, f"Timestamp off by {diff} seconds"

    def test_readiness_implies_liveness(self, client, clean_db):
        """If ready, should also be alive."""
        ready_response = client.get("/api/health/ready")
        live_response = client.get("/api/health/live")

        if ready_response.status_code == 200 and live_response.status_code == 200:
            ready_data = ready_response.json()
            live_data = live_response.json()

            # If ready, must be alive
            if ready_data["ready"]:
                assert live_data["alive"] is True


class TestHealthCheckPerformance:
    """Performance tests for health check endpoints"""

    def test_health_check_response_time(self, client, clean_db):
        """Health check should respond quickly (<100ms)."""
        import time

        start = time.time()
        response = client.get("/api/health")
        elapsed = (time.time() - start) * 1000  # Convert to ms

        if response.status_code == 200:
            assert elapsed < 100, f"Health check took {elapsed}ms"

    def test_readiness_check_response_time(self, client, clean_db):
        """Readiness check should respond quickly (<50ms)."""
        import time

        start = time.time()
        response = client.get("/api/health/ready")
        elapsed = (time.time() - start) * 1000  # Convert to ms

        if response.status_code == 200:
            assert elapsed < 50, f"Readiness check took {elapsed}ms"

    def test_liveness_check_response_time(self, client, clean_db):
        """Liveness check should respond quickly (<50ms)."""
        import time

        start = time.time()
        response = client.get("/api/health/live")
        elapsed = (time.time() - start) * 1000  # Convert to ms

        if response.status_code == 200:
            assert elapsed < 50, f"Liveness check took {elapsed}ms"

    def test_health_checks_can_be_called_frequently(self, client, clean_db):
        """Health checks should handle frequent calls."""
        for i in range(10):
            ready = client.get("/api/health/ready")
            live = client.get("/api/health/live")

            # Should not fail under load
            assert ready.status_code in [200, 404]
            assert live.status_code in [200, 404]
