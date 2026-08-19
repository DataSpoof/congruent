"""
Unit tests for database module (database.py)
Tests database connection, initialization, and operations.
"""

import pytest
import sqlite3
import tempfile
from pathlib import Path
from database import get_connection, init_db


class TestDatabaseConnection:
    """Test database connection handling."""

    def test_get_connection_returns_connection_object(self, test_db):
        """get_connection should return a valid sqlite3 Connection object."""
        conn = get_connection()

        assert isinstance(conn, sqlite3.Connection)
        conn.close()

    def test_get_connection_has_row_factory(self, test_db):
        """Connection should have row_factory set to sqlite3.Row."""
        conn = get_connection()

        assert conn.row_factory is sqlite3.Row
        conn.close()

    def test_get_connection_is_usable(self, test_db):
        """Connection should be usable for database operations."""
        conn = get_connection()

        try:
            cursor = conn.execute("SELECT 1")
            result = cursor.fetchone()
            assert result[0] == 1
        finally:
            conn.close()

    def test_multiple_connections(self, test_db):
        """Should be able to create multiple connections."""
        conn1 = get_connection()
        conn2 = get_connection()

        try:
            assert isinstance(conn1, sqlite3.Connection)
            assert isinstance(conn2, sqlite3.Connection)
            assert conn1 is not conn2  # Different objects
        finally:
            conn1.close()
            conn2.close()

    def test_connection_context_manager(self, test_db):
        """Connection should work as context manager."""
        with get_connection() as conn:
            assert isinstance(conn, sqlite3.Connection)
            cursor = conn.execute("SELECT 1")
            assert cursor.fetchone()[0] == 1


class TestDatabaseInitialization:
    """Test database initialization."""

    def test_init_db_creates_users_table(self, test_db):
        """init_db should create users table."""
        init_db()

        with get_connection() as conn:
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='users'"
            )
            result = cursor.fetchone()

        assert result is not None
        assert result[0] == "users"

    def test_init_db_users_table_structure(self, test_db):
        """users table should have correct columns."""
        init_db()

        with get_connection() as conn:
            cursor = conn.execute("PRAGMA table_info(users)")
            columns = cursor.fetchall()

        column_names = [col[1] for col in columns]
        assert "id" in column_names
        assert "name" in column_names
        assert "email" in column_names
        assert "password_hash" in column_names
        assert "created_at" in column_names

    def test_init_db_email_unique_constraint(self, test_db):
        """Email column should have unique constraint."""
        init_db()

        with get_connection() as conn:
            # Insert first user
            conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                ("User 1", "test@example.com", "hash1")
            )
            conn.commit()

            # Try to insert duplicate email
            with pytest.raises(sqlite3.IntegrityError):
                conn.execute(
                    "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                    ("User 2", "test@example.com", "hash2")
                )
                conn.commit()

    def test_init_db_idempotent(self, test_db):
        """init_db should be safe to call multiple times."""
        init_db()
        init_db()  # Should not raise error

        with get_connection() as conn:
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='users'"
            )
            result = cursor.fetchone()

        assert result is not None

    def test_init_db_creates_at_correct_path(self, test_db):
        """Database should be created at expected path."""
        init_db()

        from database import DB_PATH
        assert DB_PATH.exists()
        assert DB_PATH.is_file()


class TestDatabaseOperations:
    """Test basic database operations."""

    def test_insert_user(self, test_db, clean_db):
        """Should be able to insert a user."""
        init_db()

        with get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                ("John Doe", "john@example.com", "hashed_password")
            )
            conn.commit()
            user_id = cursor.lastrowid

        assert user_id > 0

    def test_select_user_by_email(self, test_db, clean_db):
        """Should be able to select user by email."""
        init_db()

        # Insert user
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                ("Jane Doe", "jane@example.com", "hashed_password")
            )
            conn.commit()

        # Select user
        with get_connection() as conn:
            row = conn.execute(
                "SELECT id, name, email, password_hash FROM users WHERE email = ?",
                ("jane@example.com",)
            ).fetchone()

        assert row is not None
        assert row["name"] == "Jane Doe"
        assert row["email"] == "jane@example.com"
        assert row["password_hash"] == "hashed_password"

    def test_select_nonexistent_user(self, test_db, clean_db):
        """Selecting nonexistent user should return None."""
        init_db()

        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE email = ?",
                ("nonexistent@example.com",)
            ).fetchone()

        assert row is None

    def test_update_user(self, test_db, clean_db):
        """Should be able to update user data."""
        init_db()

        # Insert user
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                ("Original Name", "test@example.com", "hash1")
            )
            conn.commit()

        # Update user
        with get_connection() as conn:
            conn.execute(
                "UPDATE users SET name = ? WHERE email = ?",
                ("Updated Name", "test@example.com")
            )
            conn.commit()

        # Verify update
        with get_connection() as conn:
            row = conn.execute(
                "SELECT name FROM users WHERE email = ?",
                ("test@example.com",)
            ).fetchone()

        assert row["name"] == "Updated Name"

    def test_delete_user(self, test_db, clean_db):
        """Should be able to delete user."""
        init_db()

        # Insert user
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                ("To Delete", "delete@example.com", "hash")
            )
            conn.commit()

        # Delete user
        with get_connection() as conn:
            conn.execute("DELETE FROM users WHERE email = ?", ("delete@example.com",))
            conn.commit()

        # Verify deletion
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE email = ?",
                ("delete@example.com",)
            ).fetchone()

        assert row is None

    def test_created_at_timestamp(self, test_db, clean_db):
        """created_at should be automatically set."""
        init_db()

        with get_connection() as conn:
            conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                ("Timestamp Test", "time@example.com", "hash")
            )
            conn.commit()

            row = conn.execute(
                "SELECT created_at FROM users WHERE email = ?",
                ("time@example.com",)
            ).fetchone()

        assert row["created_at"] is not None
        assert len(row["created_at"]) > 0


class TestDatabaseEdgeCases:
    """Test database edge cases and error handling."""

    def test_insert_with_null_name(self, test_db, clean_db):
        """Insert with NULL name should fail (NOT NULL constraint)."""
        init_db()

        with get_connection() as conn:
            with pytest.raises(sqlite3.IntegrityError):
                conn.execute(
                    "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                    (None, "test@example.com", "hash")
                )
                conn.commit()

    def test_insert_with_null_email(self, test_db, clean_db):
        """Insert with NULL email should fail (NOT NULL constraint)."""
        init_db()

        with get_connection() as conn:
            with pytest.raises(sqlite3.IntegrityError):
                conn.execute(
                    "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                    ("User", None, "hash")
                )
                conn.commit()

    def test_insert_with_null_password_hash(self, test_db, clean_db):
        """Insert with NULL password_hash should fail (NOT NULL constraint)."""
        init_db()

        with get_connection() as conn:
            with pytest.raises(sqlite3.IntegrityError):
                conn.execute(
                    "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                    ("User", "test@example.com", None)
                )
                conn.commit()

    def test_insert_with_long_name(self, test_db, clean_db):
        """Should handle very long name."""
        init_db()

        long_name = "A" * 1000

        with get_connection() as conn:
            conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (long_name, "long@example.com", "hash")
            )
            conn.commit()

            row = conn.execute(
                "SELECT name FROM users WHERE email = ?",
                ("long@example.com",)
            ).fetchone()

        assert row["name"] == long_name

    def test_insert_with_special_characters(self, test_db, clean_db):
        """Should handle special characters in data."""
        init_db()

        special_name = "User's & Co. (Ltd.)"
        special_email = "user+test@example.co.uk"

        with get_connection() as conn:
            conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (special_name, special_email, "hash")
            )
            conn.commit()

            row = conn.execute(
                "SELECT name FROM users WHERE email = ?",
                (special_email,)
            ).fetchone()

        assert row["name"] == special_name
        assert row["email"] == special_email

    def test_query_with_sql_injection_attempt(self, test_db, clean_db):
        """Parameterized queries should prevent SQL injection."""
        init_db()

        # Insert a user
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                ("Admin", "admin@example.com", "hash")
            )
            conn.commit()

        # Attempt SQL injection (should be safe with parameterized query)
        malicious_input = "admin' OR '1'='1"

        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE email = ?",
                (malicious_input,)
            ).fetchone()

        # Should not return the admin user
        assert row is None
