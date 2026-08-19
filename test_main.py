"""
Integration tests for main API endpoints (main.py)
Tests signup, login, and profile endpoints.
"""

import pytest
from fastapi import status


class TestSignupEndpoint:
    """Test POST /api/signup endpoint."""

    def test_signup_successful(self, client, clean_db):
        """Successful signup should return access token."""
        payload = {
            "name": "John Doe",
            "email": "john@example.com",
            "password": "SecurePassword123"
        }

        response = client.post("/api/signup", json=payload)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["name"] == "John Doe"
        assert data["email"] == "john@example.com"

    def test_signup_returns_valid_token(self, client, clean_db):
        """Signup token should be valid for protected endpoints."""
        payload = {
            "name": "Jane Doe",
            "email": "jane@example.com",
            "password": "SecurePassword123"
        }

        signup_response = client.post("/api/signup", json=payload)
        token = signup_response.json()["access_token"]

        # Use token to access protected endpoint
        headers = {"Authorization": f"Bearer {token}"}
        me_response = client.get("/api/me", headers=headers)

        assert me_response.status_code == status.HTTP_200_OK
        me_data = me_response.json()
        assert me_data["name"] == "Jane Doe"
        assert me_data["email"] == "jane@example.com"

    def test_signup_missing_name(self, client, clean_db):
        """Signup without name should fail."""
        payload = {
            "email": "test@example.com",
            "password": "SecurePassword123"
        }

        response = client.post("/api/signup", json=payload)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_signup_missing_email(self, client, clean_db):
        """Signup without email should fail."""
        payload = {
            "name": "Test User",
            "password": "SecurePassword123"
        }

        response = client.post("/api/signup", json=payload)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_signup_missing_password(self, client, clean_db):
        """Signup without password should fail."""
        payload = {
            "name": "Test User",
            "email": "test@example.com"
        }

        response = client.post("/api/signup", json=payload)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_signup_invalid_email(self, client, clean_db):
        """Signup with invalid email format should fail."""
        payload = {
            "name": "Test User",
            "email": "invalid-email",
            "password": "SecurePassword123"
        }

        response = client.post("/api/signup", json=payload)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_signup_password_too_short(self, client, clean_db):
        """Signup with password < 6 chars should fail."""
        payload = {
            "name": "Test User",
            "email": "test@example.com",
            "password": "pass"
        }

        response = client.post("/api/signup", json=payload)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_signup_password_exactly_6_chars(self, client, clean_db):
        """Signup with password = 6 chars should succeed."""
        payload = {
            "name": "Test User",
            "email": "test@example.com",
            "password": "pass12"
        }

        response = client.post("/api/signup", json=payload)

        assert response.status_code == status.HTTP_201_CREATED

    def test_signup_empty_name(self, client, clean_db):
        """Signup with empty name should fail."""
        payload = {
            "name": "",
            "email": "test@example.com",
            "password": "SecurePassword123"
        }

        response = client.post("/api/signup", json=payload)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_signup_duplicate_email(self, client, clean_db):
        """Signup with duplicate email should fail."""
        payload = {
            "name": "User 1",
            "email": "duplicate@example.com",
            "password": "SecurePassword123"
        }

        # First signup succeeds
        response1 = client.post("/api/signup", json=payload)
        assert response1.status_code == status.HTTP_201_CREATED

        # Second signup with same email fails
        payload["name"] = "User 2"
        response2 = client.post("/api/signup", json=payload)

        assert response2.status_code == status.HTTP_409_CONFLICT
        assert "already exists" in response2.json()["detail"]

    def test_signup_case_insensitive_email(self, client, clean_db):
        """Email should be case-insensitive for duplicate detection."""
        payload1 = {
            "name": "User 1",
            "email": "Test@Example.COM",
            "password": "SecurePassword123"
        }
        payload2 = {
            "name": "User 2",
            "email": "test@example.com",
            "password": "SecurePassword123"
        }

        # First signup
        response1 = client.post("/api/signup", json=payload1)
        assert response1.status_code == status.HTTP_201_CREATED

        # Second signup with different case should fail
        response2 = client.post("/api/signup", json=payload2)
        assert response2.status_code == status.HTTP_409_CONFLICT


class TestLoginEndpoint:
    """Test POST /api/login endpoint."""

    def test_login_successful(self, client, test_user_data, clean_db):
        """Successful login should return access token."""
        # First signup
        client.post("/api/signup", json=test_user_data)

        # Then login
        login_payload = {
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        }

        response = client.post("/api/login", json=login_payload)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["name"] == test_user_data["name"]
        assert data["email"] == test_user_data["email"]

    def test_login_invalid_email(self, client, clean_db):
        """Login with nonexistent email should fail."""
        payload = {
            "email": "nonexistent@example.com",
            "password": "AnyPassword123"
        }

        response = client.post("/api/login", json=payload)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Invalid" in response.json()["detail"]

    def test_login_wrong_password(self, client, test_user_data, clean_db):
        """Login with wrong password should fail."""
        # First signup
        client.post("/api/signup", json=test_user_data)

        # Then login with wrong password
        login_payload = {
            "email": test_user_data["email"],
            "password": "WrongPassword123"
        }

        response = client.post("/api/login", json=login_payload)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Invalid" in response.json()["detail"]

    def test_login_missing_email(self, client, clean_db):
        """Login without email should fail."""
        payload = {"password": "SecurePassword123"}

        response = client.post("/api/login", json=payload)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_login_missing_password(self, client, clean_db):
        """Login without password should fail."""
        payload = {"email": "test@example.com"}

        response = client.post("/api/login", json=payload)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_login_invalid_email_format(self, client, clean_db):
        """Login with invalid email format should fail."""
        payload = {
            "email": "invalid-email",
            "password": "SecurePassword123"
        }

        response = client.post("/api/login", json=payload)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_login_case_insensitive_email(self, client, test_user_data, clean_db):
        """Email should be case-insensitive for login."""
        # First signup
        client.post("/api/signup", json=test_user_data)

        # Login with different case
        login_payload = {
            "email": test_user_data["email"].upper(),
            "password": test_user_data["password"]
        }

        response = client.post("/api/login", json=login_payload)

        # Should succeed (email is case-insensitive in most DB systems)
        assert response.status_code == status.HTTP_200_OK

    def test_login_multiple_times(self, client, test_user_data, clean_db):
        """Should be able to login multiple times."""
        # Signup
        client.post("/api/signup", json=test_user_data)

        login_payload = {
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        }

        # Login multiple times
        for _ in range(3):
            response = client.post("/api/login", json=login_payload)
            assert response.status_code == status.HTTP_200_OK
            assert "access_token" in response.json()


class TestMeEndpoint:
    """Test GET /api/me endpoint."""

    def test_me_with_valid_token(self, client, registered_user):
        """GET /api/me with valid token should return user info."""
        token = registered_user["token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = client.get("/api/me", headers=headers)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == registered_user["data"]["name"]
        assert data["email"] == registered_user["data"]["email"]
        assert "id" in data

    def test_me_without_token(self, client, clean_db):
        """GET /api/me without token should fail."""
        response = client.get("/api/me")

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_me_with_invalid_token(self, client, clean_db):
        """GET /api/me with invalid token should fail."""
        headers = {"Authorization": "Bearer invalid-token"}

        response = client.get("/api/me", headers=headers)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_me_with_malformed_header(self, client, clean_db):
        """GET /api/me with malformed auth header should fail."""
        headers = {"Authorization": "InvalidFormat"}

        response = client.get("/api/me", headers=headers)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_me_with_bearer_prefix(self, client, registered_user):
        """Authorization header should require Bearer prefix."""
        token = registered_user["token"]

        # Correct format
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/api/me", headers=headers)
        assert response.status_code == status.HTTP_200_OK

        # Without Bearer prefix should fail
        headers = {"Authorization": token}
        response = client.get("/api/me", headers=headers)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_me_returns_correct_user_info(self, client, registered_user):
        """GET /api/me should return only the authenticated user's info."""
        user_data = registered_user["data"]
        token = registered_user["token"]

        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/api/me", headers=headers)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert data["name"] == user_data["name"]
        assert data["email"] == user_data["email"]
        assert data["id"] > 0

    def test_me_with_deleted_user(self, client, registered_user, clean_db):
        """GET /api/me should fail if user is deleted."""
        from database import get_connection

        token = registered_user["token"]

        # Delete the user from database
        with get_connection() as conn:
            conn.execute(
                "DELETE FROM users WHERE email = ?",
                (registered_user["data"]["email"],)
            )
            conn.commit()

        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/api/me", headers=headers)

        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestAuthenticationFlow:
    """Integration tests for complete authentication flow."""

    def test_complete_signup_login_flow(self, client, clean_db):
        """Test complete signup → login flow."""
        user_data = {
            "name": "Complete Flow",
            "email": "flow@example.com",
            "password": "CompleteFlow123"
        }

        # Signup
        signup_response = client.post("/api/signup", json=user_data)
        assert signup_response.status_code == status.HTTP_201_CREATED
        signup_token = signup_response.json()["access_token"]

        # Can access /api/me with signup token
        headers = {"Authorization": f"Bearer {signup_token}"}
        me_response = client.get("/api/me", headers=headers)
        assert me_response.status_code == status.HTTP_200_OK

        # Can login
        login_response = client.post("/api/login", json={
            "email": user_data["email"],
            "password": user_data["password"]
        })
        assert login_response.status_code == status.HTTP_200_OK
        login_token = login_response.json()["access_token"]

        # Can access /api/me with login token
        headers = {"Authorization": f"Bearer {login_token}"}
        me_response = client.get("/api/me", headers=headers)
        assert me_response.status_code == status.HTTP_200_OK

    def test_multiple_users_isolated(self, client, clean_db):
        """Different users should not see each other's data."""
        user1_data = {
            "name": "User 1",
            "email": "user1@example.com",
            "password": "User1Pass123"
        }
        user2_data = {
            "name": "User 2",
            "email": "user2@example.com",
            "password": "User2Pass123"
        }

        # Signup both users
        signup1 = client.post("/api/signup", json=user1_data)
        signup2 = client.post("/api/signup", json=user2_data)

        token1 = signup1.json()["access_token"]
        token2 = signup2.json()["access_token"]

        # User 1 should see their own data
        headers1 = {"Authorization": f"Bearer {token1}"}
        me1 = client.get("/api/me", headers=headers1).json()
        assert me1["name"] == "User 1"
        assert me1["email"] == "user1@example.com"

        # User 2 should see their own data
        headers2 = {"Authorization": f"Bearer {token2}"}
        me2 = client.get("/api/me", headers=headers2).json()
        assert me2["name"] == "User 2"
        assert me2["email"] == "user2@example.com"

        # They should not see each other's data
        assert me1["id"] != me2["id"]
