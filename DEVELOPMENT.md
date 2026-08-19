# Development Guide

## Project Setup

### Prerequisites

- A modern web browser (Chrome, Firefox, Safari, Edge)
- A text editor or IDE (VS Code, Sublime, etc.)
- Python or Node.js (optional, for local server)
- Git (optional, for version control)

### Installation

1. Clone or download the repository
2. No npm install or build step required
3. Open in editor and start making changes

### Local Development Server

**Python 3:**
```bash
python -m http.server 8000
# Visit http://localhost:8000
```

**Python 2:**
```bash
python -m SimpleHTTPServer 8000
# Visit http://localhost:8000
```

**Node.js:**
```bash
npx http-server -p 8000
# Visit http://localhost:8000
```

**PHP:**
```bash
php -S localhost:8000
# Visit http://localhost:8000
```

Serving over HTTP is required for localStorage and other browser APIs to work correctly.

## File Structure

```
congruent/
├── index.html           # Form markup and structure
├── style.css            # All styling
├── script.js            # All behavior and validation
├── CLAUDE.md            # Project overview (this file)
├── ARCHITECTURE.md      # System design and data flow
├── API.md               # Backend API contract
├── VALIDATION.md        # Validation logic and testing
└── DEVELOPMENT.md       # This file
```

## Editing Workflows

### Adding a New Form Field

**Example: Add "Username" field**

1. **In index.html:**
```html
<div class="field">
  <label for="username">Username</label>
  <input type="text" id="username" name="username" placeholder="Choose a username">
  <span class="error" id="usernameError"></span>
</div>
<!-- Place after email, before password -->
```

2. **In script.js:**
```javascript
// Add at top with other element references
const usernameInput = document.getElementById("username");
const usernameError = document.getElementById("usernameError");

// In clearErrors() function, add:
usernameError.textContent = "";
usernameInput.classList.remove("invalid");

// In validate() function, add:
if (!username) {
  usernameError.textContent = "Username is required.";
  usernameInput.classList.add("invalid");
  valid = false;
} else if (username.length < 3) {
  usernameError.textContent = "Username must be at least 3 characters.";
  usernameInput.classList.add("invalid");
  valid = false;
}

// In form submit handler, add to JSON body:
body: JSON.stringify({ 
  email, 
  password,
  username  // Add this line
}),

// In input listener, add:
usernameInput.addEventListener("input", () => {
  usernameInput.classList.remove("invalid");
  usernameError.textContent = "";
});
```

3. **Test:**
- Empty username → error shown
- Type 1-2 chars → error shown
- Type 3+ chars → error clears
- Submit with valid data → sent to API

### Changing Validation Rules

**Example: Require password to be 8+ characters**

In script.js, find the password validation:
```javascript
// BEFORE
} else if (password.length < 6) {
  passwordError.textContent = "Password must be at least 6 characters.";

// AFTER
} else if (password.length < 8) {
  passwordError.textContent = "Password must be at least 8 characters.";
```

Remember: Backend must enforce same rule.

### Changing Colors & Styling

All colors are defined in style.css:

**Primary color (purple):**
```css
/* BEFORE */
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.15); /* Focus ring */
color: #667eea; /* Links, toggle button */

/* AFTER - Change to blue */
background: linear-gradient(135deg, #3b82f6 0%, #1e40af 100%);
box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15);
color: #3b82f6;
```

**Error color (red):**
```css
/* Change all instances of #ef4444 */
border-color: #ef4444;   /* Input border */
color: #ef4444;          /* Error text */
```

**Success color (green):**
```css
/* Change all instances of #10b981 */
color: #10b981;          /* Success message */
```

**Background/typography:**
```css
/* Body background gradient */
body {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}
```

### Adding Placeholder Features

**Feature: Remember me functionality (checkbox exists, needs implementation)**

1. **On successful login, save preference:**
```javascript
if (res.ok) {
  const data = await res.json();
  localStorage.setItem("token", data.access_token);
  
  // Add remember me handling
  const remember = document.getElementById("remember").checked;
  if (remember) {
    localStorage.setItem("rememberMe", "true");
    localStorage.setItem("lastEmail", emailInput.value);
  }
  
  message.textContent = `Welcome back, ${data.name}! Login successful.`;
  message.classList.add("success");
}
```

2. **On page load, pre-fill if remembered:**
```javascript
// Add this at top level (outside any function)
window.addEventListener("DOMContentLoaded", () => {
  const rememberMe = localStorage.getItem("rememberMe");
  if (rememberMe === "true") {
    const lastEmail = localStorage.getItem("lastEmail");
    emailInput.value = lastEmail;
  }
});
```

3. **Test:**
- Check "Remember me" checkbox
- Login successfully
- Reload page
- Email field should be pre-filled

**Feature: Forgot password link (stub, needs implementation)**

1. **Create forgot-password.html** (in same directory):
```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Reset Password</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <div class="login-container">
    <form class="login-form" id="resetForm">
      <h1>Reset Password</h1>
      <p class="subtitle">Enter your email to receive a reset link</p>
      
      <div class="field">
        <label for="email">Email</label>
        <input type="email" id="email" placeholder="you@example.com">
        <span class="error" id="emailError"></span>
      </div>
      
      <button type="submit" class="submit-btn">Send Reset Link</button>
      
      <p class="message" id="message"></p>
      
      <p class="signup">
        <a href="index.html">Back to Login</a>
      </p>
    </form>
  </div>
  <script src="forgot-password.js"></script>
</body>
</html>
```

2. **Update link in index.html:**
```html
<!-- BEFORE -->
<a href="#" class="forgot">Forgot password?</a>

<!-- AFTER -->
<a href="forgot-password.html" class="forgot">Forgot password?</a>
```

## Common Tasks

### Adjust Form Width

In style.css, find `.login-container`:
```css
.login-container {
  width: 100%;
  max-width: 400px;  /* Change this value */
}
```

- 350px = narrow
- 400px = default
- 500px = wider (more spacing)

### Change Form Padding

In style.css, find `.login-form`:
```css
.login-form {
  padding: 40px 32px;  /* Change these values */
  /* First number: vertical (top/bottom) */
  /* Second number: horizontal (left/right) */
}
```

- `40px 32px` = default
- `50px 40px` = more spacious
- `30px 24px` = more compact

### Adjust Input Styling

In style.css, find `input[type="email"], input[type="password"]`:
```css
input[type="email"],
input[type="password"] {
  padding: 12px 14px;      /* Input padding */
  border-radius: 8px;      /* Corner roundness */
  font-size: 15px;         /* Text size */
  border: 1px solid #d1d5db;  /* Border color */
}
```

### Change Button Text

In index.html:
```html
<!-- BEFORE -->
<button type="submit" class="submit-btn">Sign in</button>

<!-- AFTER -->
<button type="submit" class="submit-btn">Log In</button>
```

Only change the text content, not the button element itself.

### Add Form Instructions

In index.html, after subtitle:
```html
<p class="subtitle">Sign in to your account</p>
<!-- Add this -->
<p style="color: #6b7280; font-size: 13px; margin-bottom: 20px;">
  Demo account: demo@example.com / password123
</p>
```

## Debugging

### Enable Console Logging

Add to script.js to debug validation:

```javascript
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  clearErrors();

  if (!validate()) {
    console.log("Validation failed");
    return;
  }

  const email = emailInput.value.trim();
  const password = passwordInput.value;
  
  console.log("Submitting:", { email, password });
  // ... rest of code
});
```

Then open DevTools (F12) → Console to see logs.

### Check localStorage

In DevTools Console:
```javascript
localStorage.getItem("token")  // View stored token
localStorage.getItem("remember") // View other stored values
localStorage.clear()           // Clear all storage
```

### Monitor Network Requests

1. Open DevTools (F12)
2. Go to Network tab
3. Attempt login
4. See the POST /api/login request
5. Click it to view:
   - Request headers
   - Request body (email/password)
   - Response status
   - Response body (token or error)

### Test with Different Credentials

Create test cases in a comment:
```javascript
// Test cases:
// Valid: email=user@example.com, password=password123
// Invalid email: email=notanemail, password=password123
// Short password: email=user@example.com, password=pass
// Both invalid: email=invalid, password=pass
```

### Mock API Responses

For testing without backend, modify fetch in script.js:

```javascript
// TEMPORARY TEST CODE - Remove before shipping
const mockLogin = async (email, password) => {
  return new Promise((resolve) => {
    setTimeout(() => {
      if (email === "user@example.com" && password === "password123") {
        resolve({
          ok: true,
          json: async () => ({
            access_token: "fake-token-123",
            name: "John Doe"
          })
        });
      } else {
        resolve({
          ok: false,
          json: async () => ({
            detail: "Invalid credentials"
          })
        });
      }
    }, 1000);
  });
};

// In form submit handler, replace:
// const res = await fetch("/api/login", { ... });
// With:
const res = await mockLogin(email, password);
```

## Performance Tips

### Minimize DOM Queries

❌ Querying on every keystroke:
```javascript
emailInput.addEventListener("input", () => {
  const error = document.getElementById("emailError"); // Inefficient
  error.textContent = "";
});
```

✅ Query once at startup:
```javascript
const emailInput = document.getElementById("email"); // At top
const emailError = document.getElementById("emailError");

emailInput.addEventListener("input", () => {
  emailError.textContent = ""; // Reuse cached reference
});
```

All elements are already queried at the top of script.js — reuse them!

### Avoid Unnecessary Reflows

❌ Multiple DOM updates:
```javascript
error.textContent = "";
input.classList.remove("invalid");
input.style.borderColor = ""; // Separate style change
```

✅ Batch updates:
```javascript
error.textContent = "";
input.classList.remove("invalid"); // CSS handles border color
```

Class toggling is faster than inline styles because CSS is cached.

## Accessibility Checklist

- [ ] All inputs have `<label>` elements (not placeholder-only)
- [ ] Error messages are visible text (not color-only)
- [ ] Focus outline is visible (blue ring around inputs)
- [ ] Password toggle has `aria-label`
- [ ] Error messages use semantic text (not just icons)
- [ ] Form works with keyboard only (Tab, Enter)
- [ ] Color contrast meets WCAG AA (4.5:1 for text)
- [ ] Page works with screen reader (test with NVDA/JAWS/VoiceOver)

## Security Checklist

- [ ] No passwords logged or console.logged
- [ ] No credentials hardcoded in HTML/CSS/JS
- [ ] API endpoint is HTTPS in production
- [ ] Token is stored in localStorage (acceptable for SPA)
- [ ] No CSRF tokens in form (backend handles CORS)
- [ ] Form has `novalidate` (we handle validation)
- [ ] Backend validates all input (never trust client)
- [ ] Backend hashes passwords (bcrypt, Argon2)
- [ ] Error messages don't reveal user existence (generic messages)

## Testing Checklist

### Functional Testing

- [ ] Valid email + password → login succeeds
- [ ] Invalid email → shows error
- [ ] Short password → shows error
- [ ] Empty fields → shows errors
- [ ] Password toggle works
- [ ] Error clearing on input works
- [ ] Button disabled during submission
- [ ] Success/error messages display correctly

### Browser Compatibility

- [ ] Chrome (latest 2 versions)
- [ ] Firefox (latest 2 versions)
- [ ] Safari (latest 2 versions)
- [ ] Edge (latest version)
- [ ] Mobile Chrome (Android)
- [ ] Mobile Safari (iOS)

### Responsive Testing

- [ ] Mobile (375px width)
- [ ] Tablet (768px width)
- [ ] Desktop (1280px width)
- [ ] Form scales correctly
- [ ] Text is readable
- [ ] Inputs are easily clickable

### Accessibility Testing

- [ ] Keyboard navigation (Tab through inputs)
- [ ] Screen reader compatibility
- [ ] Focus outline visible
- [ ] Colors have contrast
- [ ] Error messages are clear

### Performance Testing

- [ ] Page loads quickly (<2s)
- [ ] No console errors
- [ ] No memory leaks (long session)
- [ ] Smooth password toggle
- [ ] Responsive button press

## Deployment Checklist

- [ ] Remove console.log statements
- [ ] Remove test/mock code
- [ ] Update API endpoint to production
- [ ] Set HTTPS in production
- [ ] Add proper error handling
- [ ] Test on production domain
- [ ] Monitor error logs
- [ ] Set up analytics if needed
- [ ] Enable CORS on backend
- [ ] Add rate limiting on backend
- [ ] Add logging on backend
- [ ] Test full login flow end-to-end

## File Size & Load Time

Current sizes:
- index.html: ~1.2 KB
- style.css: ~4.8 KB
- script.js: ~3.2 KB
- **Total: ~9.2 KB** (9 KB uncompressed, ~3 KB gzipped)

Load time at different speeds:
- 5Mbps: <1ms
- 3G (2Mbps): ~40ms
- Slow 3G (400kbps): ~200ms

The page is very lightweight — optimization not critical, but follow these principles:

1. **No external dependencies** → faster load
2. **System fonts only** → no font downloads
3. **Minimal CSS** → no unused styles
4. **Inline JavaScript** → one fewer request

## Version Control

Suggested .gitignore:
```
node_modules/
*.log
.DS_Store
.env
.env.local
```

Commit messages:
```
Add password strength indicator
Fix email validation regex
Update form styling
Add remember me feature
```

## Resources

### Documentation
- [MDN: Form Validation](https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Forms/Form_validation)
- [Web Accessibility Guidelines (WCAG)](https://www.w3.org/WAI/WCAG21/quickref/)
- [OWASP: Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)

### Tools
- [Can I Use](https://caniuse.com/) — Browser compatibility
- [CSS Validators](https://jigsaw.w3.org/css-validator/) — Validate CSS
- [WAVE Accessibility Tool](https://wave.webaim.org/) — Check accessibility
- [Lighthouse](https://developers.google.com/web/tools/lighthouse) — Performance audit

### Testing Libraries
- [Jest](https://jestjs.io/) — Unit testing
- [Playwright](https://playwright.dev/) — E2E testing
- [Accessibility Insights](https://accessibilityinsights.io/) — A11y testing

## Next Steps

1. Set up backend API at /api/login
2. Update API endpoint in script.js
3. Add CORS configuration on backend
4. Test login flow end-to-end
5. Deploy to production
6. Monitor error logs
7. Gather user feedback
8. Iterate on design/UX
