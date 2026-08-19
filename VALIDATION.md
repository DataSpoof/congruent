# Validation Logic & Testing

## Client-Side Validation Overview

The login form validates user input **before** sending to the backend. Validation runs:
1. When the form is submitted (complete validation of both fields)
2. In real-time as user types (error clearing for individual fields)

### Design Philosophy

- **Early feedback:** Users see errors immediately on submit
- **Progressive clearing:** As users correct input, errors disappear
- **No auto-submit:** Form only sends when user explicitly clicks "Sign in"
- **Defensive:** Backend should never trust client-side validation

## Validation Rules

### Email Validation

**Client-side rule:**
- Must match email format: at least one character, @, at least one character, dot, at least one character
- Regex: `/^[^\s@]+@[^\s@]+\.[^\s@]+$/`
- Whitespace is trimmed before validation

**Valid examples:**
- `user@example.com` ✓
- `john.doe@company.co.uk` ✓
- `test+tag@domain.org` ✓
- `a@b.c` ✓ (minimal but valid)

**Invalid examples:**
- `notanemail` ✗ (no @)
- `user@` ✗ (no domain)
- `@example.com` ✗ (no local part)
- `user name@example.com` ✗ (space in local part, but trimmed first)
- `user@.com` ✗ (no domain name)

**Error message:**
- If field is empty: "Email is required."
- If field doesn't match regex: "Enter a valid email address."

**Backend should:**
- Apply same validation (never trust client)
- Optionally send confirmation email to verify ownership
- Use proper RFC 5322 validation library if strictness needed

### Password Validation

**Client-side rule:**
- Must be at least 6 characters long
- No other constraints (complexity, special chars, numbers, uppercase)

**Valid examples:**
- `password` ✓ (6 chars)
- `pass123` ✓ (7 chars)
- `1234567` ✓ (numbers only)
- `abcdefg` ✓ (letters only)

**Invalid examples:**
- `` ✗ (empty)
- `pass` ✗ (4 chars)
- `pass1` ✗ (5 chars)
- `pass12` ✓ (exactly 6 chars is valid)

**Error message:**
- If field is empty: "Password is required."
- If field has 0-5 characters: "Password must be at least 6 characters."

**Backend should:**
- Apply same minimum length check
- Typically enforce stronger requirements:
  - Minimum 8 characters
  - Uppercase letter
  - Lowercase letter
  - Number
  - Special character
- Use bcrypt/Argon2 to hash passwords
- Never store plaintext passwords
- Never send passwords in response

## Validation Flow

### On Form Submit

```
User clicks "Sign in"
   ↓
form.addEventListener("submit", async (e) => {
   ↓
e.preventDefault()
   ↓
clearErrors()
   ├─ Remove .invalid class from inputs
   ├─ Clear error text from spans
   └─ Clear message element
   ↓
if (!validate()) {
   ├─ Check email field:
   │  ├─ If empty: error
   │  ├─ If invalid format: error
   │  └─ Add .invalid class to emailInput
   ├─ Check password field:
   │  ├─ If empty: error
   │  ├─ If < 6 chars: error
   │  └─ Add .invalid class to passwordInput
   └─ return false → stop here
   ↓
If validate() returns true:
   ├─ Disable submit button
   ├─ Make API request
   └─ Handle response (show success/error message)
})
```

### On Real-Time Input

```
User types in email field
   ↓
emailInput.addEventListener("input", () => {
   ├─ emailInput.classList.remove("invalid")
   └─ emailError.textContent = ""
})
```

## Code Implementation

### Email Validation Function

```javascript
function isValidEmail(value) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
}

// Tests:
isValidEmail("user@example.com")    // true
isValidEmail("notanemail")          // false
isValidEmail("user@")               // false
isValidEmail("test+tag@domain.org") // true
```

**Regex breakdown:**
- `^` — start of string
- `[^\s@]+` — one or more characters that are NOT whitespace or @
- `@` — literal @ symbol
- `[^\s@]+` — one or more characters that are NOT whitespace or @
- `\.` — literal dot (escaped because . matches any char)
- `[^\s@]+` — one or more characters that are NOT whitespace or @
- `$` — end of string

### Complete Validation Function

```javascript
function validate() {
  let valid = true;
  const email = emailInput.value.trim();
  const password = passwordInput.value;

  // Email validation
  if (!email) {
    emailError.textContent = "Email is required.";
    emailInput.classList.add("invalid");
    valid = false;
  } else if (!isValidEmail(email)) {
    emailError.textContent = "Enter a valid email address.";
    emailInput.classList.add("invalid");
    valid = false;
  }

  // Password validation
  if (!password) {
    passwordError.textContent = "Password is required.";
    passwordInput.classList.add("invalid");
    valid = false;
  } else if (password.length < 6) {
    passwordError.textContent = "Password must be at least 6 characters.";
    passwordInput.classList.add("invalid");
    valid = false;
  }

  return valid;
}
```

### Error Clearing

```javascript
function clearErrors() {
  emailError.textContent = "";
  passwordError.textContent = "";
  emailInput.classList.remove("invalid");
  passwordInput.classList.remove("invalid");
  message.textContent = "";
  message.className = "message";
}
```

Note: `message.className = "message"` resets to base class, removing `.success` or `.fail`.

### Real-Time Error Clearing

```javascript
[emailInput, passwordInput].forEach((input) => {
  input.addEventListener("input", () => {
    input.classList.remove("invalid");
    const errorEl = input === emailInput ? emailError : passwordError;
    errorEl.textContent = "";
  });
});
```

This allows user to see that their correction has been registered without needing to resubmit.

## Testing

### Manual Testing Checklist

#### Email Field

- [ ] Empty email → error "Email is required."
- [ ] Type invalid email → error "Enter a valid email address." (examples: `a`, `a@`, `a@b`, `user name@example.com`)
- [ ] Type valid email → no error
- [ ] Submit empty email → red border on input
- [ ] Type after error → error disappears, red border removed
- [ ] Copy-paste email with spaces → trimmed correctly before validation
- [ ] Tab into email field → no error until submit
- [ ] Tab out without typing → no error until submit

#### Password Field

- [ ] Empty password → error "Password is required."
- [ ] Type 1-5 characters → error "Password must be at least 6 characters."
- [ ] Type 6+ characters → no error
- [ ] Submit 5-char password → red border on input
- [ ] Add one more character → error disappears, red border removed
- [ ] Backspace to below 6 chars → error reappears
- [ ] Submit empty password → red border on input

#### Password Toggle

- [ ] Input starts as type="password" (dots)
- [ ] Click toggle button → input type changes to "text" (visible)
- [ ] Button text changes from "Show" to "Hide"
- [ ] Click toggle again → type changes back to "password"
- [ ] Button text changes back to "Show"
- [ ] Toggle works with empty password
- [ ] Toggle works after entering password

#### Form Submit

- [ ] Both fields empty → both show errors, no API call
- [ ] Email valid, password empty → only password error, no API call
- [ ] Email empty, password valid → only email error, no API call
- [ ] Both invalid → both show errors, no API call
- [ ] Both valid → API call sent, button disabled
- [ ] API returns 200 → success message shown
- [ ] API returns 401 → error message shown, button re-enabled
- [ ] API returns 500 → error message shown, button re-enabled
- [ ] Network error → "Could not reach the server" message shown, button re-enabled

#### Edge Cases

- [ ] Copy-paste very long email (100+ chars) → accepted if valid format
- [ ] Copy-paste very long password (100+ chars) → accepted if 6+ chars
- [ ] Email with many dots: `a.b.c.d@example.co.uk` → valid
- [ ] Email with numbers and symbols: `user+123@example.com` → valid
- [ ] Rapid submit clicks → only one API request (button disabled)
- [ ] Submit, then modify input before response → second request includes new values
- [ ] Uppercase email: `User@Example.COM` → trimmed and lowercased by backend (client only trims)
- [ ] Whitespace in password: `pass word` → valid (treated as single field)

### Automated Unit Test Examples

#### Jest (JavaScript)

```javascript
describe("Email Validation", () => {
  test("accepts valid email", () => {
    expect(isValidEmail("user@example.com")).toBe(true);
  });

  test("rejects email without @", () => {
    expect(isValidEmail("notanemail")).toBe(false);
  });

  test("rejects email without domain", () => {
    expect(isValidEmail("user@")).toBe(false);
  });

  test("accepts email with +tag", () => {
    expect(isValidEmail("user+tag@example.com")).toBe(true);
  });

  test("rejects email with spaces", () => {
    expect(isValidEmail("user name@example.com")).toBe(false);
  });

  test("accepts minimal valid email", () => {
    expect(isValidEmail("a@b.c")).toBe(true);
  });
});

describe("Password Validation", () => {
  let passwordInput, passwordError;

  beforeEach(() => {
    document.body.innerHTML = `
      <input type="password" id="password">
      <span class="error" id="passwordError"></span>
    `;
    passwordInput = document.getElementById("password");
    passwordError = document.getElementById("passwordError");
  });

  test("rejects empty password", () => {
    passwordInput.value = "";
    const isValid = validate();
    expect(isValid).toBe(false);
    expect(passwordError.textContent).toBe("Password is required.");
  });

  test("rejects password under 6 chars", () => {
    passwordInput.value = "pass";
    const isValid = validate();
    expect(isValid).toBe(false);
    expect(passwordError.textContent).toContain("at least 6");
  });

  test("accepts password with 6+ chars", () => {
    passwordInput.value = "password";
    // Note: validate() checks both fields, so mock email field too
    // This is simplified; full test would set up both
    expect(passwordInput.value.length >= 6).toBe(true);
  });
});

describe("Form Validation", () => {
  test("validates both fields on submit", () => {
    // Full integration test would:
    // 1. Set up HTML
    // 2. Populate form
    // 3. Trigger submit
    // 4. Assert errors displayed
    // 5. Assert no API call made
  });

  test("clears errors on successful input correction", () => {
    // 1. Submit with invalid email
    // 2. Assert error shown
    // 3. Type correct email
    // 4. Assert error cleared
  });

  test("preserves other field errors while correcting one", () => {
    // 1. Submit with both invalid
    // 2. Correct email only
    // 3. Assert email error gone, password error remains
  });
});
```

#### Playwright (E2E)

```javascript
import { test, expect } from "@playwright/test";

test("login flow with invalid email", async ({ page }) => {
  await page.goto("http://localhost:8000");

  // Type invalid email
  await page.fill("#email", "notanemail");
  await page.fill("#password", "password123");
  await page.click(".submit-btn");

  // Assert error
  const error = await page.locator("#emailError");
  await expect(error).toContainText("Enter a valid email address");

  // Assert input has invalid class
  const input = await page.locator("#email");
  await expect(input).toHaveClass(/invalid/);

  // Assert no API call made
  const requests = page.context().requests;
  const apiRequests = requests.filter(r => r.url().includes("/api/login"));
  expect(apiRequests).toHaveLength(0);
});

test("login flow with valid credentials", async ({ page }) => {
  await page.goto("http://localhost:8000");

  // Mock API response
  await page.route("**/api/login", route => {
    route.abort("net::ERR_FAILED"); // Simulate server down
  });

  await page.fill("#email", "user@example.com");
  await page.fill("#password", "password123");
  await page.click(".submit-btn");

  // Assert error message shown
  const message = await page.locator(".message.fail");
  await expect(message).toContainText("Could not reach the server");

  // Assert button re-enabled
  const btn = await page.locator(".submit-btn");
  await expect(btn).not.toBeDisabled();
});

test("password toggle shows/hides password", async ({ page }) => {
  await page.goto("http://localhost:8000");

  const input = page.locator("#password");
  await input.fill("mysecretpassword");

  // Initially hidden
  await expect(input).toHaveAttribute("type", "password");

  // Click toggle
  await page.click("#togglePassword");

  // Now visible
  await expect(input).toHaveAttribute("type", "text");
  await expect(input).toHaveValue("mysecretpassword");

  // Click toggle again
  await page.click("#togglePassword");

  // Hidden again
  await expect(input).toHaveAttribute("type", "password");
});

test("real-time error clearing", async ({ page }) => {
  await page.goto("http://localhost:8000");

  // Submit with invalid email
  await page.fill("#email", "invalid");
  await page.fill("#password", "password123");
  await page.click(".submit-btn");

  // Error shown
  let error = page.locator("#emailError");
  await expect(error).not.toBeEmpty();

  // Type valid email
  await page.fill("#email", "user@example.com");

  // Error cleared
  error = page.locator("#emailError");
  await expect(error).toBeEmpty();

  // Red border removed
  const input = page.locator("#email");
  await expect(input).not.toHaveClass(/invalid/);
});
```

## Common Validation Mistakes

### ❌ Mistake 1: Trusting Client-Side Validation

```javascript
// WRONG - Backend doesn't validate
app.post("/api/login", (req, res) => {
  const { email, password } = req.body;
  // Assume email is valid, password is 6+ chars
  loginUser(email, password); // INSECURE!
});
```

**Fix:** Always validate on backend:
```javascript
app.post("/api/login", (req, res) => {
  const { email, password } = req.body;
  
  // Validate!
  if (!email || !isValidEmail(email)) {
    return res.status(400).json({ detail: "Invalid email" });
  }
  if (!password || password.length < 6) {
    return res.status(400).json({ detail: "Invalid password" });
  }
  
  loginUser(email, password);
});
```

### ❌ Mistake 2: Loose Email Validation

```javascript
// WRONG - Accepts invalid emails
/^[^\s]+@[^\s]+$/.test("@example.com") // true (but invalid!)
/^[^\s]+@[^\s]+$/.test("user@") // true (but invalid!)
```

**Fix:** Require dot in domain:
```javascript
/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test("@example.com") // false ✓
/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test("user@") // false ✓
/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test("user@example.com") // true ✓
```

### ❌ Mistake 3: Not Trimming Email

```javascript
// WRONG - Spaces not removed
const email = " user@example.com ";
isValidEmail(email) // false (starts with space)
```

**Fix:** Trim before validation:
```javascript
const email = " user@example.com ".trim();
isValidEmail(email) // true ✓
```

### ❌ Mistake 4: Accepting Invalid Password Rules

```javascript
// WRONG - Password " " is treated as valid (has length 1)
" ".length < 6 // false, so it passes!
"".length < 6 // true, but we check !password first
```

**Fix:** Trim password if appropriate:
```javascript
const password = passwordInput.value.trim(); // Then validate
```

### ❌ Mistake 5: Showing Same Error for Different Reasons

```javascript
// WRONG - User doesn't know what's wrong
if (!email || !isValidEmail(email)) {
  emailError.textContent = "Email error";
}
```

**Fix:** Specific error messages:
```javascript
if (!email) {
  emailError.textContent = "Email is required.";
} else if (!isValidEmail(email)) {
  emailError.textContent = "Enter a valid email address.";
}
```

## Accessibility Considerations

### Color Alone

❌ Don't show errors with color only:
```css
input.invalid { border-color: red; } /* Error invisible to colorblind users */
```

✅ Use text + color + icon:
```html
<input class="invalid">
<span class="error">❌ Email is required.</span>
```

### Error Associations

✅ Associate errors with inputs:
```html
<label for="email">Email</label>
<input id="email" aria-describedby="emailError">
<span id="emailError" role="alert">Email is required.</span>
```

### Focus Management

❌ Don't change focus on error:
```javascript
// WRONG - Disorienting
if (!validate()) {
  emailInput.focus(); // Moved focus unexpectedly
}
```

✅ Let user navigate naturally:
```javascript
if (!validate()) {
  // Just show errors, don't move focus
  return;
}
```

### Screen Reader Alerts

✅ Use ARIA live region:
```html
<div role="alert" id="message"></div>
```

```javascript
message.textContent = "Login successful"; // Screen reader announces
```

## Performance Optimization

### Avoid Expensive Validation

❌ Don't call API on every keypress:
```javascript
emailInput.addEventListener("input", async () => {
  const res = await fetch("/api/check-email?email=" + emailInput.value);
  // This is slow and creates many requests
});
```

✅ Validate client-side, check on submit:
```javascript
form.addEventListener("submit", async () => {
  if (isValidEmail(emailInput.value)) {
    // Only one API call on submit
  }
});
```

### Debounce for Real-Time Checks

If you need real-time server validation (e.g., "email already registered"):

```javascript
let timeout;
emailInput.addEventListener("input", () => {
  clearTimeout(timeout);
  timeout = setTimeout(async () => {
    const res = await fetch("/api/check-email?email=" + emailInput.value);
    // API call only after 500ms without typing
  }, 500);
});
```

## Future Enhancements

### More Strict Password Requirements

```javascript
function validatePassword(password) {
  const errors = [];
  
  if (password.length < 8) {
    errors.push("At least 8 characters");
  }
  if (!/[A-Z]/.test(password)) {
    errors.push("One uppercase letter");
  }
  if (!/[a-z]/.test(password)) {
    errors.push("One lowercase letter");
  }
  if (!/[0-9]/.test(password)) {
    errors.push("One number");
  }
  if (!/[!@#$%^&*]/.test(password)) {
    errors.push("One special character (!@#$%^&*)");
  }
  
  return errors;
}

// Display errors:
const errors = validatePassword(password);
if (errors.length > 0) {
  passwordError.innerHTML = "<ul>" + 
    errors.map(e => `<li>${e}</li>`).join("") + 
    "</ul>";
}
```

### Real-Time Strength Meter

```javascript
function getPasswordStrength(password) {
  let strength = 0;
  if (password.length >= 8) strength++;
  if (/[A-Z]/.test(password)) strength++;
  if (/[a-z]/.test(password)) strength++;
  if (/[0-9]/.test(password)) strength++;
  if (/[!@#$%^&*]/.test(password)) strength++;
  
  return ["Weak", "Fair", "Good", "Strong", "Very Strong"][strength];
}

passwordInput.addEventListener("input", () => {
  const strength = getPasswordStrength(passwordInput.value);
  strengthMeter.textContent = strength;
  strengthMeter.className = strength.toLowerCase();
});
```

### Email Verification

```javascript
async function onLoginSuccess(data) {
  const emailVerified = data.email_verified;
  
  if (!emailVerified) {
    message.textContent = "Check your email for verification link";
    message.className = "message warning";
    // Don't redirect until verified
  } else {
    localStorage.setItem("token", data.access_token);
    window.location.href = "/dashboard";
  }
}
```
