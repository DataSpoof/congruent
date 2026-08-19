"""
Pytest configuration and shared fixtures for all tests.
"""

import os
import sqlite3
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Set test environment
os.environ["SECRET_KEY"] = "test-secret-key-do-not-use"

# Import after setting environment
from main import app
from database import get_connection, init_db, DB_PATH


@pytest.fixture
def test_db():
    """Create a temporary test database."""
    # Create temporary database
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        temp_db_path = f.name

    # Override DB_PATH
    original_db_path = DB_PATH
    import database
    database.DB_PATH = Path(temp_db_path)

    # Initialize test database
    init_db()

    yield temp_db_path

    # Cleanup
    database.DB_PATH = original_db_path
    if os.path.exists(temp_db_path):
        os.unlink(temp_db_path)


@pytest.fixture
def client(test_db):
    """Create a TestClient for making API requests."""
    return TestClient(app)


@pytest.fixture
def clean_db():
    """Clean database before each test."""
    with get_connection() as conn:
        conn.execute("DELETE FROM users")
        conn.commit()
    yield
    with get_connection() as conn:
        conn.execute("DELETE FROM users")
        conn.commit()


@pytest.fixture
def test_user_data():
    """Provide test user data."""
    return {
        "name": "John Doe",
        "email": "john@example.com",
        "password": "securePassword123"
    }


@pytest.fixture
def registered_user(client, test_user_data, clean_db):
    """Create a registered user for testing."""
    response = client.post("/api/signup", json=test_user_data)
    assert response.status_code == 201
    return {
        "data": test_user_data,
        "token": response.json()["access_token"]
    }
