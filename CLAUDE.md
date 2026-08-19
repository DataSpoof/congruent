# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

A static, front-end login page built with vanilla HTML, CSS, and JavaScript. The page is designed as a client-side form interface that:
- Validates user input (email format and password length)
- Provides password visibility toggle
- Communicates with a backend API for authentication
- Stores authentication tokens in localStorage
- Displays success/failure messages to the user

No build step, framework, package manager, or backend is included in this repository.

## Quick Start

### Running the Application

Open `index.html` directly in a browser, or serve the folder over HTTP:

```bash
python -m http.server
# Then navigate to http://localhost:8000
```

Serving over HTTP is recommended because some browser APIs are restricted on the `file://` protocol.

### Expected Backend API

The form expects a backend server at `/api/login` that:

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Success Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "name": "User Name"
}
```

**Error Response (4xx/5xx):**
```json
{
  "detail": "Invalid credentials"
}
```

## Architecture

Three files comprise the application:

### 1. index.html — Markup & Structure

The HTML file defines the form structure and includes semantic elements for accessibility:

**Form Container:**
- `.login-container` wraps everything with a max-width for centered layout
- `.login-form` is the actual form element with `novalidate` (we handle validation in JS)

**Form Fields:**
- Email input: text field with email autocomplete; `id="email"` wired to script.js
- Password input: password field with visibility toggle button; `id="password"` wired to script.js
- Error spans: `emailError` and `passwordError` display validation messages below each field
- Password toggle: button with `id="togglePassword"` switches input type between password/text

**Additional Elements:**
- Remember me checkbox: `id="remember"` (for future backend integration)
- Forgot password link: `href="#"` (stub for future implementation)
- Message element: `id="message"` displays success/failure feedback after submit
- Signup link: Points to `signup.html` (not included in this repo)

**Key IDs to keep in sync with script.js:**
- `loginForm` — the form element
- `email` — email input
- `password` — password input
- `emailError` — email error message container
- `passwordError` — password error message container
- `togglePassword` — password visibility toggle button
- `message` — message display container
- `remember` — remember me checkbox

### 2. style.css — Styling & Layout

The stylesheet provides a modern, responsive login interface with a gradient background.

**Global Reset:**
- Universal selector removes default margins/padding and sets `box-sizing: border-box`

**Background & Layout:**
- Body has a purple gradient background (`#667eea` to `#764ba2`)
- Flexbox centers the form vertically and horizontally
- Form has a white card with `border-radius: 16px` and subtle shadow

**Form Fields:**
- Inputs have 1px gray border with blue focus state
- Focus adds a colored box-shadow for visual feedback
- `.invalid` class changes border to red when validation fails
- Labels are 14px font-weight 600 for prominence

**Password Toggle Button:**
- Positioned absolutely inside `.password-wrapper` 
- "Show"/"Hide" text updates based on visibility state
- Styled as a text link (no background/border)
- Color matches the primary purple (#667eea)

**Error Display:**
- `.error` spans are 12px red text below each field
- `min-height: 14px` reserves space to prevent layout shift

**Submit Button:**
- Full-width button with gradient background (same as page background)
- Hover effect reduces opacity; active effect scales down
- Disabled state applied during submission to prevent double-click

**Message Feedback:**
- `.message` element centered below form
- `.success` adds green color (#10b981)
- `.fail` adds red color (#ef4444)
- `min-height: 18px` reserves space for text

**Responsive Design:**
- `padding: 20px` on body for mobile
- `max-width: 400px` on container for tablet/desktop
- Uses system fonts for cross-platform consistency

### 3. script.js — Behavior & Validation

JavaScript handles all interactivity: validation, password toggle, and API communication.

**Element References:**
- All interactive elements grabbed at startup via `getElementById`
- Stored in module-level constants for reuse

**Password Visibility Toggle:**
- Click listener on toggle button switches input type: `password` ↔ `text`
- Button text updates: "Show" ↔ "Hide"
- `aria-label` attribute updates for accessibility

**Email Validation:**
- `isValidEmail()` function checks format with regex: `/^[^\s@]+@[^\s@]+\.[^\s@]+$/`
- Allows basic email formats; does not enforce strict RFC 5322 compliance
- Used on submit and when user clears input field

**Validation Logic (validate function):**

Runs when form is submitted:
1. Email validation:
   - Checks that field is not empty
   - If empty: "Email is required." error
   - If populated but invalid format: "Enter a valid email address." error
   - Adds `.invalid` class to input for red border

2. Password validation:
   - Checks that field is not empty
   - If empty: "Password is required." error
   - If 0-5 characters: "Password must be at least 6 characters." error
   - Adds `.invalid` class to input for red border

Returns `true` if both fields pass, `false` if any field fails.

**Error Clearing:**
- `clearErrors()` removes all validation errors and success/fail messages
- Runs before validation on each submit attempt
- Removes `.invalid` class from inputs and clears error text

**Form Submit Handler:**
- Prevents default form submission with `e.preventDefault()`
- Calls `clearErrors()` to reset previous state
- Runs `validate()` and returns early if validation fails
- If valid, extracts trimmed email and password
- Disables submit button to prevent double-submission
- Makes async `POST` request to `/api/login`

**API Communication:**
- Sends JSON body with email and password
- Handles success (200 status):
  - Stores access token in localStorage: `localStorage.setItem("token", data.access_token)`
  - Displays green success message with user name
  - Note: Does NOT redirect; button stays disabled
- Handles errors (4xx/5xx):
  - Displays red error message from server (`data.detail`)
  - Re-enables button so user can retry
- Handles network errors (catch block):
  - Displays "Could not reach the server. Is it running?" message
  - Re-enables button so user can retry

**Real-Time Validation Clearing:**
- Listeners on email and password inputs remove validation state as user types
- Clears `.invalid` class and error message text
- Allows user to see corrections in real-time without needing to resubmit

## Key Points for Making Changes

### Authentication Model

**Current state:** Client makes POST request to `/api/login` endpoint.
- The form does NOT have hardcoded demo credentials
- Backend is expected to exist at `/api/login`
- Token is stored in localStorage but NOT automatically sent with requests

**To add automatic token sending:**
```javascript
// In script.js, add to form submit handler after successful login:
// OR set up a fetch interceptor to auto-include token with all requests
```

### Adding New Form Fields

When adding new email/password fields:
1. Add input and error span in `index.html` with unique `id`
2. Add element reference in `script.js` with `getElementById`
3. Add validation logic in the `validate()` function
4. Add error clearing logic in `clearErrors()` function
5. Add input listener to remove `.invalid` class as user types

Example for a "confirm password" field:
```html
<!-- In index.html -->
<div class="field">
  <label for="confirmPassword">Confirm Password</label>
  <input type="password" id="confirmPassword" placeholder="...">
  <span class="error" id="confirmPasswordError"></span>
</div>
```

```javascript
// In script.js
const confirmPasswordInput = document.getElementById("confirmPassword");
const confirmPasswordError = document.getElementById("confirmPasswordError");

// In clearErrors():
confirmPasswordError.textContent = "";
confirmPasswordInput.classList.remove("invalid");

// In validate():
if (passwordInput.value !== confirmPasswordInput.value) {
  confirmPasswordError.textContent = "Passwords do not match.";
  confirmPasswordInput.classList.add("invalid");
  valid = false;
}

// In input listener:
confirmPasswordInput.addEventListener("input", () => {
  confirmPasswordInput.classList.remove("invalid");
  confirmPasswordError.textContent = "";
});
```

### Styling Customization

All colors and spacing are defined as CSS values:
- Primary color: `#667eea` (purple) — change in background gradient, button, links, focus states
- Error color: `#ef4444` (red) — change in `.invalid` border and `.error` text
- Success color: `#10b981` (green) — change in `.message.success`
- Background gradient: top-left to bottom-right with two stops — adjust in `body` background property

Typography uses system fonts; to change globally, update the `font-family` in the `body` rule.

### Validation Rules

Email validation uses a simple regex that accepts standard email formats. To make it stricter:
- Use a library like `email-validator` or `validator.js`
- Or implement RFC 5322 regex (very complex)

Password validation enforces minimum 6 characters. To change:
- Edit the `password.length < 6` condition in the `validate()` function
- Add complexity requirements (uppercase, numbers, symbols) by adding regex checks

### Making a Real Login

The form currently expects a `/api/login` endpoint. A minimal Node.js/Express backend:

```javascript
app.post("/api/login", (req, res) => {
  const { email, password } = req.body;
  // Check credentials against database
  if (isValid) {
    res.json({ access_token: "jwt_token_here", name: "User Name" });
  } else {
    res.status(401).json({ detail: "Invalid credentials" });
  }
});
```

The form will:
1. Display success message
2. Store token in localStorage
3. You should redirect to a dashboard or home page (add after `message.classList.add("success")`)

### Accessibility Notes

- All inputs have associated `<label>` elements (not placeholder-only)
- Error messages are associated with inputs via proximity (semantic grouping)
- Password toggle button has `aria-label` for screen readers
- Form uses `novalidate` to prevent native browser validation UI (we show custom messages)
- Colors have sufficient contrast for WCAG AA compliance

## File Dependencies

- `index.html` loads `style.css` and `script.js` in order
- `script.js` has no external dependencies — pure vanilla JavaScript
- `style.css` has no imports or external fonts (uses system fonts)

## Browser Support

Targets modern browsers (Chrome, Firefox, Safari, Edge):
- CSS Flexbox and Grid
- ES6 JavaScript (`const`, arrow functions, async/await)
- Fetch API for HTTP requests
- localStorage API for token storage
- Template literals in error messages

## No Tooling

There is no build, lint, or test configuration:
- Serve `index.html` directly
- Edit files directly; no compilation needed
- Changes live-reload if using a dev server with auto-reload
- All JavaScript is module-level (no bundler needed)
