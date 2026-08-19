# Architecture & Design

## System Overview

This login page is a **stateless, client-side form interface** that communicates with a backend authentication API. The architecture follows a simple three-tier separation:

```
User → Browser (HTML/CSS/JS) → API Server (/api/login) → Database/Auth System
```

## Component Breakdown

### 1. Presentation Layer (HTML + CSS)

**Purpose:** Render the login form UI and provide visual feedback.

**Responsibilities:**
- Display form fields (email, password)
- Show validation error messages
- Display success/failure feedback messages
- Provide accessibility attributes (labels, aria-labels)
- Maintain responsive layout across screen sizes

**Structure:**
```
login-container (max-width: 400px)
  └─ login-form
      ├─ h1 (title)
      ├─ p (subtitle)
      ├─ field (email)
      │  ├─ label
      │  ├─ input[type="email"]
      │  └─ span.error (error message)
      ├─ field (password)
      │  ├─ label
      │  ├─ password-wrapper
      │  │  ├─ input[type="password"]
      │  │  └─ button (toggle visibility)
      │  └─ span.error (error message)
      ├─ options (remember me + forgot password)
      ├─ button (submit)
      ├─ p.message (feedback message)
      └─ p.signup (link to signup page)
```

**Styling Strategy:**
- **Gradient background:** Purple gradient on body creates immersive backdrop
- **Card layout:** White form card with shadow creates visual hierarchy
- **Focus states:** Blue outline on input focus guides user attention
- **Error states:** Red border + error text provides clear validation feedback
- **Color system:** Three semantic colors (primary/purple, success/green, error/red)

### 2. Behavior Layer (JavaScript)

**Purpose:** Handle user interactions, validation, and API communication.

**Responsibilities:**
- Validate email format and password length
- Toggle password visibility
- Communicate with backend API
- Store authentication token
- Display real-time error clearing
- Prevent form double-submission

**Data Flow:**

```
User Input
   ↓
Input Event Listeners (real-time error clearing)
   ↓
Form Submit
   ↓
clearErrors() → Validation → API Request → Response Handling
   ↓
Update UI (messages, button state, etc.)
```

**Key Functions:**

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `isValidEmail()` | Email format validation | string | boolean |
| `clearErrors()` | Reset validation state | none | none (side effects) |
| `validate()` | Check email & password | none | boolean |
| Form submit handler | API communication | FormSubmitEvent | Promise |
| Toggle listener | Password visibility | ClickEvent | none (side effects) |
| Input listeners | Real-time clearing | InputEvent | none (side effects) |

### 3. API Contract (HTTP Layer)

**Purpose:** Define communication protocol with backend.

**Endpoint:** `POST /api/login`

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Success Response (HTTP 200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "name": "User Name"
}
```

**Error Response (HTTP 401/400):**
```json
{
  "detail": "Invalid email or password"
}
```

**Error Response (HTTP 5xx):**
```json
{
  "detail": "Server error message"
}
```

**Token Storage:**
- Stored in `localStorage` with key `"token"`
- Persists across page reloads
- Not automatically sent with requests (caller must implement)

## State Management

### Form State

The form maintains three types of state:

1. **Input State:** Email and password values
   - Source: HTML input elements
   - Not persisted (cleared on page reload)

2. **Validation State:** Error messages and `.invalid` classes
   - Source: `emailError`, `passwordError` elements
   - Updated on submit and in real-time as user corrects input
   - Cleared before each submit attempt

3. **Submission State:** Button disabled/enabled
   - Source: `submitBtn.disabled` property
   - Disabled during API request to prevent double-submission
   - Re-enabled on error response or network failure

4. **Message State:** Success/failure feedback
   - Source: `message` element with `.success` or `.fail` class
   - Cleared before each submit attempt
   - Persists after successful login (button stays disabled)

### Persistent State

- **Token:** Stored in localStorage after successful login
- **Checkbox state:** Browser's default form memory (unchecked by default)

## Data Flow Examples

### Scenario 1: Successful Login

```
User types email & password
   ↓
User clicks "Sign in"
   ↓
Form submit handler fires
   ↓
clearErrors() removes old validation state
   ↓
validate() returns true
   ↓
submitBtn.disabled = true
   ↓
fetch POST /api/login with credentials
   ↓
Server responds with 200 + { access_token, name }
   ↓
localStorage.setItem("token", data.access_token)
   ↓
message element shows green "Welcome back, [name]! Login successful."
   ↓
submitBtn remains disabled
```

### Scenario 2: Invalid Email

```
User types invalid email (e.g., "notanemail")
   ↓
User clicks "Sign in"
   ↓
Form submit handler fires
   ↓
clearErrors() removes old validation state
   ↓
validate() checks email:
   - isValidEmail("notanemail") returns false
   - emailError.textContent = "Enter a valid email address."
   - emailInput.classList.add("invalid")
   - returns false
   ↓
Function returns early, no API call made
   ↓
User sees red border around email + error message
```

### Scenario 3: Server Error

```
User enters valid credentials
   ↓
User clicks "Sign in"
   ↓
Validation passes, API request sent
   ↓
Server responds with 401 + { detail: "Invalid credentials" }
   ↓
res.ok is false
   ↓
message.textContent = "Invalid credentials"
   ↓
message.classList.add("fail")
   ↓
submitBtn.disabled = false
   ↓
User sees red message, can retry
```

### Scenario 4: Network Failure

```
User enters credentials
   ↓
User clicks "Sign in"
   ↓
Validation passes, API request sent
   ↓
Network error (server down, no internet, CORS failure)
   ↓
fetch() catches error
   ↓
message.textContent = "Could not reach the server. Is it running?"
   ↓
message.classList.add("fail")
   ↓
submitBtn.disabled = false
   ↓
User sees error message, can retry
```

## Performance Considerations

### Client-Side
- **Validation:** Runs synchronously in <1ms; no performance impact
- **DOM manipulation:** Minimal — only updates error messages and button state
- **No external libraries:** Reduces initial load time; pure vanilla JS

### Network
- **Single API call:** No polling or extra requests
- **Async/await:** Non-blocking; UI remains responsive during request
- **Timeout:** Falls back to catch handler if server takes >30s (browser default)

### Caching
- **No caching:** Every submit makes a fresh API request (correct for auth)
- **localStorage:** Persists token but is not automatically sent (caller's responsibility)

## Security Considerations

### What This Form Does NOT Do

⚠️ **No password hashing:** Passwords are sent as plaintext in JSON body
⚠️ **No HTTPS enforcement:** Works on HTTP (vulnerable to man-in-the-middle)
⚠️ **No CSRF protection:** No token validation; relies on CORS
⚠️ **No rate limiting:** Can attempt unlimited login failures
⚠️ **No secure cookie:** Token stored in localStorage (vulnerable to XSS)

### Production Recommendations

1. **Always use HTTPS** in production to encrypt traffic
2. **Set up CORS** on backend to restrict origin
3. **Implement rate limiting** to prevent brute-force attacks
4. **Return HttpOnly + Secure cookies** instead of tokens in JSON (immune to XSS)
5. **Add CSRF token** to form if backend requires it
6. **Hash passwords** on backend with bcrypt/Argon2
7. **Log failed attempts** for security auditing
8. **Expire tokens** with a TTL (e.g., 1 hour)
9. **Implement refresh tokens** for long-lived sessions
10. **Add 2FA** for sensitive accounts

## Extension Points

### Add "Remember Me" Feature
- Form has checkbox with `id="remember"`
- On successful login, call: `localStorage.setItem("rememberMe", "true")`
- On page load, check if token exists and user remembered; auto-redirect if so

### Add "Forgot Password" Flow
- `.forgot` link exists but points to `#`
- Could navigate to `/forgot-password` page
- Page would send email reset link via backend

### Add Sign-Up Flow
- `.signup` link points to `signup.html` (not included)
- Create `signup.html` with similar form structure
- POST to `/api/register` with email, password, name

### Add Social Login
- Add buttons for Google, GitHub, etc.
- Use OAuth 2.0 flow via backend
- On success, backend returns token (same as email/password flow)

### Add Session Persistence
- After successful login, check `localStorage.getItem("token")` on page load
- If token exists, fetch `/api/profile` to verify it's still valid
- If valid, redirect to dashboard; if invalid, clear token and show login form

### Add Multi-Step Verification
- First step: Email + password (current form)
- Second step: OTP sent to email or SMS
- Add verification code input and API call to `/api/verify-otp`

## Testing Strategy

### Unit Tests (Validation)
- `isValidEmail()` with valid/invalid emails
- `validate()` with empty fields, invalid formats, short passwords

### Integration Tests
- Form submit with mock API responses
- Success case: token stored, message displayed
- Error case: message shows error, button re-enabled

### End-to-End Tests
- User types email → password → clicks submit → sees success message
- User types invalid email → clicks submit → sees error message
- User corrects input → error message disappears in real-time

### Manual Testing
- Test on different browsers (Chrome, Firefox, Safari, Edge)
- Test on mobile (iPhone, Android)
- Test with screen reader (NVDA, JAWS, VoiceOver)
- Test network throttling (slow 3G, offline)

## Browser APIs Used

| API | Purpose | Fallback |
|-----|---------|----------|
| Fetch API | HTTP requests | XMLHttpRequest (older) |
| localStorage | Token persistence | In-memory or IndexedDB |
| Element selectors | DOM access | jQuery (heavier) |
| Flexbox | Layout | Float (older) |
| CSS Grid | (Not used, but CSS is modern) | CSS Flexbox |
| async/await | Async code | Promises or callbacks |

All APIs have broad browser support (Chrome 45+, Firefox 39+, Safari 10+, Edge 14+).

## Deployment

### Development
- Serve with `python -m http.server` on `http://localhost:8000`
- Open `index.html` directly in browser for quick testing
- Backend on `http://localhost:3000/api/login` (change fetch URL in script.js)

### Production
- Serve files from static host (nginx, S3, Cloudflare Pages, etc.)
- Update fetch URL in script.js to production backend domain
- Enable HTTPS
- Set Cache-Control headers for assets
- Consider CDN for faster delivery globally
- Set Security headers (CSP, X-Frame-Options, etc.)

### Environment Variables
- Form currently has hardcoded API URL: `/api/login`
- For environment-specific URLs, use build-time replacement or server-side templating
- OR: Move URL to a config object at top of script.js and load from a config file

Example config approach:
```javascript
// At top of script.js
const CONFIG = {
  API_URL: window.location.origin + "/api/login"
  // OR for production: "https://api.example.com/api/login"
};

// In form submit handler:
const res = await fetch(CONFIG.API_URL, { ... });
```
