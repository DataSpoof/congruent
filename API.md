# API Documentation

## Overview

The login form communicates with a single backend endpoint: `POST /api/login`. This document specifies the exact request/response format, error codes, and example implementations.

## Endpoint: POST /api/login

### Purpose
Authenticate a user by email and password. Returns an access token on success or an error message on failure.

### Base URL
- Development: `http://localhost:3000` (change in script.js)
- Production: Should be configured per environment

### Full URL
`POST http://localhost:3000/api/login` (or production equivalent)

## Request Format

### Content-Type
```
Content-Type: application/json
```

### Body

**Type:** JSON object

**Fields:**

| Field | Type | Required | Constraints | Example |
|-------|------|----------|-------------|---------|
| `email` | string | Yes | Valid email format, trimmed | `"user@example.com"` |
| `password` | string | Yes | Min 6 characters (enforced client-side) | `"password123"` |

### Example Request

```bash
curl -X POST http://localhost:3000/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "securePassword123"
  }'
```

### JavaScript Fetch Example

```javascript
const response = await fetch("/api/login", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    email: "john@example.com",
    password: "securePassword123"
  })
});
const data = await response.json();
```

## Response Format

### Success Response (HTTP 200)

**Content-Type:** `application/json`

**Body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `access_token` | string | Yes | JWT or bearer token for authenticated requests |
| `name` | string | Yes | User's display name for greeting |

**Example:**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
  "name": "John Doe"
}
```

**Handling in script.js:**

```javascript
if (res.ok) {
  const data = await res.json();
  localStorage.setItem("token", data.access_token);
  message.textContent = `Welcome back, ${data.name}! Login successful.`;
  message.classList.add("success");
  // Typically: redirect to dashboard
  // window.location.href = "/dashboard";
}
```

### Error Response: Invalid Credentials (HTTP 401)

**Content-Type:** `application/json`

**Body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `detail` | string | Yes | User-friendly error message |

**Example:**

```json
{
  "detail": "Invalid email or password"
}
```

**Handling in script.js:**

```javascript
if (!res.ok) {
  const data = await res.json();
  message.textContent = data.detail || "Login failed. Please try again.";
  message.classList.add("fail");
  submitBtn.disabled = false;
}
```

### Error Response: User Not Found (HTTP 404)

**Example:**

```json
{
  "detail": "User not found"
}
```

The form treats all 4xx responses the same: display the error and re-enable button.

### Error Response: Server Error (HTTP 5xx)

**Example:**

```json
{
  "detail": "Database connection failed"
}
```

The form displays the error message and allows user to retry.

### Error Response: Malformed Request (HTTP 400)

**Example (missing email):**

```json
{
  "detail": "Email is required"
}
```

The form displays the error. Client-side validation should prevent this.

### Network Error (No Response)

**Scenario:** Server is down, no internet connection, CORS failure, request timeout.

**Handling in script.js:**

```javascript
catch {
  message.textContent = "Could not reach the server. Is it running?";
  message.classList.add("fail");
  submitBtn.disabled = false;
}
```

## Status Codes Reference

| Code | Meaning | Action |
|------|---------|--------|
| 200 | Success | Store token, show success message |
| 400 | Bad Request | Display error, re-enable button |
| 401 | Unauthorized | Display error, re-enable button |
| 403 | Forbidden | Display error, re-enable button |
| 404 | Not Found | Display error, re-enable button |
| 429 | Too Many Requests | Display "Too many attempts", suggest retry later |
| 500 | Server Error | Display error, re-enable button |
| Other | Unknown | Display generic error message |

## Backend Implementation Examples

### Node.js + Express

```javascript
const express = require("express");
const bcrypt = require("bcrypt");
const jwt = require("jsonwebtoken");
const app = express();

app.use(express.json());

// In-memory database (use real DB in production)
const users = [
  {
    id: 1,
    email: "john@example.com",
    passwordHash: "$2b$10$...", // bcrypt hash of "password123"
    name: "John Doe"
  }
];

app.post("/api/login", async (req, res) => {
  const { email, password } = req.body;

  // Validate input
  if (!email || !password) {
    return res.status(400).json({ detail: "Email and password required" });
  }

  // Find user
  const user = users.find(u => u.email === email);
  if (!user) {
    return res.status(401).json({ detail: "Invalid email or password" });
  }

  // Verify password
  const isValid = await bcrypt.compare(password, user.passwordHash);
  if (!isValid) {
    return res.status(401).json({ detail: "Invalid email or password" });
  }

  // Generate token
  const token = jwt.sign(
    { id: user.id, email: user.email },
    process.env.JWT_SECRET,
    { expiresIn: "1h" }
  );

  res.json({ access_token: token, name: user.name });
});

app.listen(3000, () => console.log("Server running on port 3000"));
```

### Python + Flask

```python
from flask import Flask, request, jsonify
from werkzeug.security import check_password_hash
import jwt
from datetime import datetime, timedelta

app = Flask(__name__)

users = [
    {
        "id": 1,
        "email": "john@example.com",
        "password_hash": "...",
        "name": "John Doe"
    }
]

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email", "").strip()
    password = data.get("password", "")

    if not email or not password:
        return {"detail": "Email and password required"}, 400

    user = next((u for u in users if u["email"] == email), None)
    if not user:
        return {"detail": "Invalid email or password"}, 401

    if not check_password_hash(user["password_hash"], password):
        return {"detail": "Invalid email or password"}, 401

    token = jwt.encode(
        {
            "id": user["id"],
            "email": user["email"],
            "exp": datetime.utcnow() + timedelta(hours=1)
        },
        "your-secret-key"
    )

    return {"access_token": token, "name": user["name"]}

if __name__ == "__main__":
    app.run(debug=True, port=3000)
```

### Ruby + Rails

```ruby
# config/routes.rb
post "/api/login", to: "auth#login"

# app/controllers/auth_controller.rb
class AuthController < ApplicationController
  skip_before_action :verify_authenticity_token

  def login
    email = params[:email]&.strip
    password = params[:password]

    return render json: { detail: "Email and password required" }, status: 400 if email.blank? || password.blank?

    user = User.find_by(email: email)
    return render json: { detail: "Invalid email or password" }, status: 401 unless user

    unless user.authenticate(password)
      return render json: { detail: "Invalid email or password" }, status: 401
    end

    token = encode_token({ id: user.id })
    render json: { access_token: token, name: user.name }
  end

  private

  def encode_token(payload)
    JWT.encode(payload, Rails.application.secrets.jwt_secret, "HS256")
  end
end
```

## CORS Configuration

If frontend and backend are on different origins, configure CORS:

### Express

```javascript
const cors = require("cors");

app.use(cors({
  origin: "http://localhost:8000", // frontend origin
  credentials: true
}));

app.post("/api/login", (req, res) => { ... });
```

### Flask

```python
from flask_cors import CORS

CORS(app, origins=["http://localhost:8000"], supports_credentials=True)

@app.route("/api/login", methods=["POST"])
def login():
    ...
```

### Ruby

```ruby
# config/initializers/cors.rb
Rails.application.config.middleware.insert_before 0, Rack::Cors do
  allow do
    origins "localhost:8000"
    resource "/api/login", headers: :any, methods: [:post], credentials: true
  end
end
```

## Rate Limiting Recommendations

Implement on backend to prevent brute-force attacks:

### Express Example

```javascript
const rateLimit = require("express-rate-limit");

const loginLimiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 5, // 5 attempts per window
  message: "Too many login attempts, please try again later"
});

app.post("/api/login", loginLimiter, (req, res) => { ... });
```

## Token Usage After Login

The form stores token but does NOT automatically send it. The caller is responsible for:

1. **Retrieving token:**
```javascript
const token = localStorage.getItem("token");
```

2. **Sending with requests:**
```javascript
const response = await fetch("/api/protected", {
  headers: {
    "Authorization": `Bearer ${token}`
  }
});
```

3. **Handling token expiration:**
```javascript
if (response.status === 401) {
  // Token expired, redirect to login
  localStorage.removeItem("token");
  window.location.href = "/";
}
```

## Alternative: HttpOnly Cookies (Recommended)

For better security, backend can return token via HttpOnly cookie instead of JSON:

**Backend response:**
```javascript
res.cookie("authToken", token, {
  httpOnly: true,
  secure: true, // HTTPS only
  sameSite: "strict",
  maxAge: 3600000 // 1 hour
});
res.json({ name: user.name }); // No token in response
```

**Frontend (automatic):**
```javascript
// Cookie is automatically sent by browser on all requests
// No need to manually add Authorization header
```

**Update form success handler:**
```javascript
if (res.ok) {
  const data = await res.json();
  message.textContent = `Welcome back, ${data.name}! Login successful.`;
  message.classList.add("success");
  // Redirect since cookie handles auth
  window.location.href = "/dashboard";
}
```

## Refresh Token Flow (Optional)

For longer sessions with security:

**Initial login response:**
```json
{
  "access_token": "short-lived-jwt",
  "refresh_token": "long-lived-jwt",
  "name": "John Doe",
  "expires_in": 3600
}
```

**Store both tokens:**
```javascript
localStorage.setItem("token", data.access_token);
localStorage.setItem("refreshToken", data.refresh_token);
```

**On token expiration, refresh:**
```javascript
const refreshToken = localStorage.getItem("refreshToken");
const response = await fetch("/api/refresh", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ refreshToken })
});
const newData = await response.json();
localStorage.setItem("token", newData.access_token);
// Retry original request
```

## Logging & Monitoring

### What to Log (Backend)

- Failed login attempts (email, timestamp, IP)
- Successful logins (user ID, timestamp, IP)
- Rate limit hits
- Server errors in login handler

### What NOT to Log

- Passwords (ever!)
- Full tokens (only log token prefix for debugging)
- Personally identifying information beyond what's necessary

## Troubleshooting

### "Could not reach the server. Is it running?"

- Check backend is running and listening on correct port
- Check CORS configuration if frontend and backend are on different origins
- Check network tab in browser DevTools for failed request
- Check backend logs for errors

### "Invalid email or password" (Correct credentials)

- Verify password hashing algorithm on backend (bcrypt, Argon2, etc.)
- Check if backend is case-sensitive for email (should not be)
- Check if password trimming is applied correctly
- Verify database has test user

### Token stored but requests still unauthorized

- Make sure to include token in Authorization header: `Bearer ${token}`
- Check if token is expired on backend
- Check if backend is validating token signature correctly
- Verify JWT secret matches on backend

### CORS errors

```
Access to XMLHttpRequest at 'http://localhost:3000/api/login' 
from origin 'http://localhost:8000' has been blocked by CORS policy
```

Solution: Add CORS headers on backend (see examples above)

### Requests work locally but not in production

- Check if API URL in script.js is updated to production domain
- Check if CORS is configured for production origin
- Check if HTTPS is required (and enforced in script)
- Check if credentials need to be sent with requests (add `credentials: "include"`)
