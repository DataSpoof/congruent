"""
Unit tests for authentication module (auth.py)
Tests password hashing, verification, and JWT token management.
"""

import pytest
from datetime import datetime, timezone
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
    SECRET_KEY,
    ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
from jose import jwt


class TestPasswordHashing:
    """Test password hashing and verification functions."""

    def test_hash_password_returns_string(self):
        """Hash should return a non-empty string."""
        password = "securePassword123"
        hashed = hash_password(password)

        assert isinstance(hashed, str)
        assert len(hashed) > 0
        assert hashed != password  # Should not be plaintext

    def test_hash_password_different_each_time(self):
        """Hash of same password should be different each time (bcrypt uses salt)."""
        password = "securePassword123"
        hash1 = hash_password(password)
        hash2 = hash_password(password)

        assert hash1 != hash2  # Different hashes due to salt

    def test_verify_password_with_correct_password(self):
        """verify_password should return True for correct password."""
        password = "securePassword123"
        hashed = hash_password(password)

        assert verify_password(password, hashed) is True

    def test_verify_password_with_wrong_password(self):
        """verify_password should return False for wrong password."""
        password = "securePassword123"
        hashed = hash_password(password)
        wrong_password = "wrongPassword456"

        assert verify_password(wrong_password, hashed) is False

    def test_verify_password_with_empty_password(self):
        """verify_password should return False for empty password."""
        password = "securePassword123"
        hashed = hash_password(password)

        assert verify_password("", hashed) is False

    def test_password_case_sensitive(self):
        """Password verification should be case-sensitive."""
        password = "SecurePassword123"
        hashed = hash_password(password)

        assert verify_password("securepassword123", hashed) is False
        assert verify_password("SECUREPASSWORD123", hashed) is False
        assert verify_password(password, hashed) is True

    def test_hash_with_special_characters(self):
        """Hash should work with special characters in password."""
        password = "P@ssw0rd!#$%^&*()"
        hashed = hash_password(password)

        assert verify_password(password, hashed) is True
        assert verify_password("P@ssw0rd!#$%^&*(", hashed) is False

    def test_hash_with_unicode_characters(self):
        """Hash should work with unicode characters."""
        password = "пароль密码🔒"
        hashed = hash_password(password)

        assert verify_password(password, hashed) is True


class TestAccessTokenCreation:
    """Test JWT access token creation and validation."""

    def test_create_access_token_returns_string(self):
        """create_access_token should return a string."""
        data = {"sub": "1", "email": "user@example.com"}
        token = create_access_token(data)

        assert isinstance(token, str)
        assert len(token) > 0

    def test_create_access_token_has_three_parts(self):
        """JWT should have three parts separated by dots (header.payload.signature)."""
        data = {"sub": "1", "email": "user@example.com"}
        token = create_access_token(data)

        parts = token.split(".")
        assert len(parts) == 3

    def test_create_access_token_includes_expiration(self):
        """Token should include expiration time."""
        data = {"sub": "1", "email": "user@example.com"}
        token = create_access_token(data)

        # Decode without verification to see payload
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert "exp" in decoded

    def test_create_access_token_includes_custom_data(self):
        """Token should include custom data passed in."""
        data = {"sub": "123", "email": "john@example.com"}
        token = create_access_token(data)

        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert decoded["sub"] == "123"
        assert decoded["email"] == "john@example.com"

    def test_create_access_token_expiration_time(self):
        """Token expiration should be set to ACCESS_TOKEN_EXPIRE_MINUTES."""
        before = datetime.now(timezone.utc)
        data = {"sub": "1"}
        token = create_access_token(data)
        after = datetime.now(timezone.utc)

        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        exp_time = datetime.fromtimestamp(decoded["exp"], tz=timezone.utc)

        expected_exp_min = before + __import__("datetime").timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )
        expected_exp_max = after + __import__("datetime").timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )

        assert expected_exp_min <= exp_time <= expected_exp_max


class TestAccessTokenDecoding:
    """Test JWT access token decoding and validation."""

    def test_decode_access_token_valid_token(self):
        """decode_access_token should return payload for valid token."""
        data = {"sub": "1", "email": "user@example.com"}
        token = create_access_token(data)

        decoded = decode_access_token(token)
        assert decoded is not None
        assert decoded["sub"] == "1"
        assert decoded["email"] == "user@example.com"

    def test_decode_access_token_invalid_token(self):
        """decode_access_token should return None for invalid token."""
        invalid_token = "invalid.token.here"

        decoded = decode_access_token(invalid_token)
        assert decoded is None

    def test_decode_access_token_wrong_secret(self):
        """Token signed with different secret should fail decoding."""
        data = {"sub": "1", "email": "user@example.com"}
        token = create_access_token(data)

        # Manually create a token with wrong secret
        wrong_token = jwt.encode(data, "wrong-secret", algorithm=ALGORITHM)

        decoded = decode_access_token(wrong_token)
        assert decoded is None

    def test_decode_access_token_expired_token(self):
        """decode_access_token should return None for expired token."""
        import time
        from datetime import timedelta

        # Create a token that expires immediately
        data = {"sub": "1", "email": "user@example.com"}
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) - timedelta(minutes=1)  # Already expired
        to_encode.update({"exp": expire})
        expired_token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

        decoded = decode_access_token(expired_token)
        assert decoded is None

    def test_decode_access_token_empty_string(self):
        """decode_access_token should handle empty string."""
        decoded = decode_access_token("")
        assert decoded is None

    def test_decode_access_token_preserves_all_data(self):
        """decode_access_token should preserve all original data."""
        data = {
            "sub": "999",
            "email": "test@example.com",
            "name": "Test User",
            "role": "admin"
        }
        token = create_access_token(data)

        decoded = decode_access_token(token)
        assert decoded["sub"] == "999"
        assert decoded["email"] == "test@example.com"
        assert decoded["name"] == "Test User"
        assert decoded["role"] == "admin"
        assert "exp" in decoded


class TestAuthIntegration:
    """Integration tests for authentication flow."""

    def test_full_password_flow(self):
        """Test complete password hashing and verification flow."""
        user_password = "MySecurePassword123!"

        # Hash password (as done during signup)
        password_hash = hash_password(user_password)

        # Verify password (as done during login)
        assert verify_password(user_password, password_hash) is True
        assert verify_password("wrong_password", password_hash) is False

    def test_full_token_flow(self):
        """Test complete token creation and verification flow."""
        user_data = {"sub": "123", "email": "user@example.com"}

        # Create token (as done during signup/login)
        token = create_access_token(user_data)
        assert token is not None

        # Decode and verify token (as done when accessing protected routes)
        decoded = decode_access_token(token)
        assert decoded is not None
        assert decoded["sub"] == "123"
        assert decoded["email"] == "user@example.com"

    def test_password_and_token_combination(self):
        """Test password hashing and token creation together (full auth flow)."""
        user_password = "SecurePass123"
        user_id = "1"
        user_email = "user@example.com"

        # Signup: hash password
        password_hash = hash_password(user_password)
        assert password_hash != user_password

        # Signup: create token
        token = create_access_token({"sub": user_id, "email": user_email})
        assert token is not None

        # Later login: verify password
        assert verify_password(user_password, password_hash) is True

        # Later login: create new token
        login_token = create_access_token({"sub": user_id, "email": user_email})
        assert login_token is not None

        # Verify both tokens can be decoded
        assert decode_access_token(token) is not None
        assert decode_access_token(login_token) is not None
