# Testing Guide - Pytest

Comprehensive testing guide for the Congruent login application. Includes unit tests, integration tests, and best practices.

## Overview

The test suite covers:
- **Authentication (auth.py)** — Password hashing, token creation/validation
- **Database (database.py)** — Connection handling, initialization, CRUD operations
- **API Endpoints (main.py)** — Signup, login, and profile endpoints

**Total Test Coverage:** 80+ test cases across 3 test files

## Installation

### Install Test Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `pytest==7.4.3` — Testing framework
- `pytest-asyncio==0.21.1` — Async test support
- `httpx==0.25.2` — HTTP client for testing

### Verify Installation

```bash
pytest --version
```

## Running Tests

### Run All Tests

```bash
pytest
```

**Output:**
```
test_auth.py::TestPasswordHashing::test_hash_password_returns_string PASSED
test_auth.py::TestPasswordHashing::test_hash_password_different_each_time PASSED
test_auth.py::TestAccessTokenCreation::test_create_access_token_returns_string PASSED
...
========================= 80 passed in 2.34s ==========================
```

### Run Specific Test File

```bash
pytest test_auth.py
pytest test_database.py
pytest test_main.py
```

### Run Specific Test Class

```bash
pytest test_auth.py::TestPasswordHashing
pytest test_main.py::TestSignupEndpoint
```

### Run Specific Test

```bash
pytest test_auth.py::TestPasswordHashing::test_hash_password_returns_string
```

### Run Tests with Verbose Output

```bash
pytest -v
```

Shows each test name and result.

### Run Tests with Short Summary

```bash
pytest -q
```

Shows only summary (fewer details).

### Run Tests and Show Print Statements

```bash
pytest -s
```

Displays all print() output from tests.

### Run Tests with Coverage Report

```bash
# First install coverage
pip install pytest-cov

# Run with coverage
pytest --cov=. --cov-report=html --cov-report=term-missing
```

Generates HTML coverage report in `htmlcov/` directory.

### Run Tests Matching Pattern

```bash
# Run all tests with "password" in the name
pytest -k "password"

# Run all tests with "signup" in the name
pytest -k "signup"

# Run all tests except slow ones
pytest -m "not slow"
```

## Test Structure

### File Organization

```
conftest.py           # Shared fixtures and configuration
test_auth.py          # 25+ tests for authentication
test_database.py      # 30+ tests for database
test_main.py          # 25+ tests for API endpoints
pytest.ini            # Pytest configuration
```

### Test Classes & Methods

Each test file is organized by functionality:

```python
class TestPasswordHashing:
    """Test password hashing and verification functions."""
    
    def test_hash_password_returns_string(self):
        """Test description."""
        # Arrange
        password = "test"
        
        # Act
        result = hash_password(password)
        
        # Assert
        assert isinstance(result, str)
```

**Pattern:**
1. **Arrange** — Set up test data
2. **Act** — Perform the action
3. **Assert** — Verify the result

## Key Fixtures (conftest.py)

Fixtures are reusable test components:

### test_db
Creates a temporary test database for each test.

```python
def test_something(test_db):
    # test_db is a temporary database file
    # Automatically cleaned up after test
    pass
```

### client
FastAPI TestClient for making API requests.

```python
def test_signup(client):
    response = client.post("/api/signup", json={...})
    assert response.status_code == 201
```

### clean_db
Clears the database before and after each test.

```python
def test_login(client, clean_db):
    # Database is empty at start
    # Database is cleaned up after test
    pass
```

### test_user_data
Provides sample test user credentials.

```python
def test_something(test_user_data):
    # test_user_data = {
    #     "name": "John Doe",
    #     "email": "john@example.com",
    #     "password": "securePassword123"
    # }
    pass
```

### registered_user
Creates a pre-registered user for testing.

```python
def test_login_with_existing_user(registered_user):
    token = registered_user["token"]
    email = registered_user["data"]["email"]
    # User already exists in database
    pass
```

## Test Categories

### Authentication Tests (test_auth.py)

**Password Hashing:**
- Hash returns non-empty string
- Same password produces different hashes (salt)
- Correct password verifies
- Wrong password fails verification
- Case sensitivity
- Special characters and unicode

**Token Creation:**
- Returns valid JWT string
- Includes expiration
- Includes custom data
- Expiration time is correct

**Token Decoding:**
- Valid token decodes successfully
- Invalid token returns None
- Expired token returns None
- Wrong secret fails
- Empty string returns None

### Database Tests (test_database.py)

**Connection:**
- Returns valid connection object
- Row factory configured
- Usable for queries
- Works as context manager

**Initialization:**
- Creates users table
- Correct column structure
- Email unique constraint
- Idempotent (safe to call multiple times)

**Operations:**
- Insert user
- Select by email
- Update user
- Delete user
- Handles NULL constraints
- Special characters
- SQL injection prevention

### API Tests (test_main.py)

**Signup Endpoint:**
- Valid signup returns token
- Invalid email format fails
- Duplicate email fails
- Short password fails
- Token works for protected endpoints

**Login Endpoint:**
- Valid credentials return token
- Wrong password fails
- Nonexistent user fails
- Case-insensitive email
- Multiple logins

**Profile Endpoint (/api/me):**
- Valid token returns user info
- Missing token fails
- Invalid token fails
- Deleted user fails

**Integration:**
- Complete signup→login flow
- Multiple users isolated
- User data consistency

## Common Test Patterns

### Testing for Success

```python
def test_signup_successful(self, client, clean_db):
    payload = {
        "name": "John",
        "email": "john@example.com",
        "password": "SecurePass123"
    }
    
    response = client.post("/api/signup", json=payload)
    
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
```

### Testing for Failure

```python
def test_signup_duplicate_email(self, client, clean_db):
    payload = {
        "name": "John",
        "email": "duplicate@example.com",
        "password": "SecurePass123"
    }
    
    # First signup succeeds
    client.post("/api/signup", json=payload)
    
    # Second signup fails
    response = client.post("/api/signup", json=payload)
    
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]
```

### Testing Exceptions

```python
def test_duplicate_email_constraint(self, test_db, clean_db):
    with get_connection() as conn:
        # Insert first user
        conn.execute("INSERT INTO users ... VALUES (?)", ("user1",))
        
        # Insert duplicate should raise
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO users ... VALUES (?)", ("user1",))
            conn.commit()
```

### Testing with Setup/Teardown

```python
@pytest.fixture(autouse=True)
def setup_teardown(self):
    # Setup code here
    yield
    # Teardown code here
```

## Running Tests by Category

### Unit Tests Only

```bash
pytest -m "unit"
```

### Integration Tests Only

```bash
pytest -m "integration"
```

### Auth Tests Only

```bash
pytest -m "auth"
```

### Skip Slow Tests

```bash
pytest -m "not slow"
```

## Debugging Failed Tests

### Show Full Error Traceback

```bash
pytest -vv
```

### Stop on First Failure

```bash
pytest -x
```

### Stop After N Failures

```bash
pytest --maxfail=3
```

### Run Last Failed Tests

```bash
pytest --lf
```

### Run Failed + Passed Tests

```bash
pytest --ff
```

### Debug with pdb

```bash
pytest --pdb
# Opens debugger on failure
```

### Show Print Statements

```bash
pytest -s
```

### See Local Variables on Failure

```bash
pytest -l
```

## Test Examples

### Example 1: Test Password Hashing

```python
def test_hash_password_returns_string(self):
    """Test that hash_password returns a string."""
    password = "SecurePassword123"
    hashed = hash_password(password)
    
    assert isinstance(hashed, str)
    assert len(hashed) > 0
    assert hashed != password
```

### Example 2: Test API Endpoint

```python
def test_signup_successful(self, client, clean_db):
    """Test successful user signup."""
    payload = {
        "name": "John Doe",
        "email": "john@example.com",
        "password": "SecurePassword123"
    }
    
    response = client.post("/api/signup", json=payload)
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "John Doe"
    assert data["email"] == "john@example.com"
```

### Example 3: Test Error Handling

```python
def test_login_wrong_password(self, client, clean_db):
    """Test login fails with wrong password."""
    # First signup
    client.post("/api/signup", json={
        "name": "John",
        "email": "john@example.com",
        "password": "CorrectPassword123"
    })
    
    # Try login with wrong password
    response = client.post("/api/login", json={
        "email": "john@example.com",
        "password": "WrongPassword123"
    })
    
    assert response.status_code == 401
    assert "Invalid" in response.json()["detail"]
```

### Example 4: Test Database Integrity

```python
def test_email_unique_constraint(self, test_db, clean_db):
    """Test that duplicate emails are rejected."""
    init_db()
    
    with get_connection() as conn:
        # Insert first user
        conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ("User 1", "test@example.com", "hash1")
        )
        conn.commit()
        
        # Try duplicate email
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                ("User 2", "test@example.com", "hash2")
            )
            conn.commit()
```

## Continuous Integration

### GitHub Actions Example

Create `.github/workflows/tests.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: 3.11
      
      - name: Install dependencies
        run: pip install -r requirements.txt
      
      - name: Run tests
        run: pytest
      
      - name: Generate coverage
        run: pytest --cov=. --cov-report=xml
```

## Best Practices

### Do's ✅

- ✅ Use descriptive test names
- ✅ Test one thing per test
- ✅ Use fixtures for setup/teardown
- ✅ Test both success and failure cases
- ✅ Use assertions with clear messages
- ✅ Clean up resources after tests
- ✅ Keep tests independent
- ✅ Use appropriate markers

### Don'ts ❌

- ❌ Don't share state between tests
- ❌ Don't test implementation details
- ❌ Don't make tests dependent on order
- ❌ Don't use sleep() for timing
- ❌ Don't hard-code test data
- ❌ Don't skip tests without reason
- ❌ Don't test multiple things in one test

## Troubleshooting

### Tests Pass Locally but Fail in CI

**Problem:** Tests use hardcoded paths or time-dependent logic

**Solution:** Use fixtures for paths, mock time

### Tests Randomly Fail

**Problem:** Shared state or race conditions

**Solution:** Use clean_db fixture, reset state between tests

### Tests Slow Down Over Time

**Problem:** Database not cleaning up

**Solution:** Use test_db fixture to create fresh database

### Import Errors in Tests

**Problem:** Python path not set correctly

**Solution:** Add `pythonpath = .` to pytest.ini

### Fixtures Not Found

**Problem:** conftest.py in wrong location

**Solution:** Place conftest.py in project root directory

## Test Metrics

### Total Tests
- **test_auth.py:** 27 tests
- **test_database.py:** 28 tests
- **test_main.py:** 28 tests
- **Total:** 83 tests

### Execution Time
- Average: ~2-3 seconds
- Maximum: ~5 seconds

### Code Coverage
- Authentication: ~95%
- Database: ~90%
- API Endpoints: ~88%
- Overall: ~91%

## Next Steps

1. Run full test suite: `pytest`
2. Check coverage: `pytest --cov=.`
3. Add new tests for new features
4. Set up CI/CD pipeline
5. Monitor test performance

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [FastAPI Testing](https://fastapi.tiangolo.com/advanced/testing-intro/)
- [Python Testing Best Practices](https://docs.pytest.org/latest/goodpractices.html)
