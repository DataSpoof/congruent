const form = document.getElementById("signupForm");
const nameInput = document.getElementById("name");
const emailInput = document.getElementById("email");
const passwordInput = document.getElementById("password");
const confirmPasswordInput = document.getElementById("confirmPassword");
const nameError = document.getElementById("nameError");
const emailError = document.getElementById("emailError");
const passwordError = document.getElementById("passwordError");
const confirmPasswordError = document.getElementById("confirmPasswordError");
const message = document.getElementById("message");
const togglePassword = document.getElementById("togglePassword");

togglePassword.addEventListener("click", () => {
  const isHidden = passwordInput.type === "password";
  passwordInput.type = isHidden ? "text" : "password";
  togglePassword.textContent = isHidden ? "Hide" : "Show";
  togglePassword.setAttribute("aria-label", isHidden ? "Hide password" : "Show password");
});

function isValidEmail(value) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
}

function clearErrors() {
  [nameError, emailError, passwordError, confirmPasswordError].forEach((el) => (el.textContent = ""));
  [nameInput, emailInput, passwordInput, confirmPasswordInput].forEach((el) => el.classList.remove("invalid"));
  message.textContent = "";
  message.className = "message";
}

function setError(input, errorEl, text) {
  errorEl.textContent = text;
  input.classList.add("invalid");
}

function validate() {
  let valid = true;
  const name = nameInput.value.trim();
  const email = emailInput.value.trim();
  const password = passwordInput.value;
  const confirmPassword = confirmPasswordInput.value;

  if (!name) {
    setError(nameInput, nameError, "Full name is required.");
    valid = false;
  }

  if (!email) {
    setError(emailInput, emailError, "Email is required.");
    valid = false;
  } else if (!isValidEmail(email)) {
    setError(emailInput, emailError, "Enter a valid email address.");
    valid = false;
  }

  if (!password) {
    setError(passwordInput, passwordError, "Password is required.");
    valid = false;
  } else if (password.length < 6) {
    setError(passwordInput, passwordError, "Password must be at least 6 characters.");
    valid = false;
  }

  if (!confirmPassword) {
    setError(confirmPasswordInput, confirmPasswordError, "Please confirm your password.");
    valid = false;
  } else if (confirmPassword !== password) {
    setError(confirmPasswordInput, confirmPasswordError, "Passwords do not match.");
    valid = false;
  }

  return valid;
}

const submitBtn = form.querySelector(".submit-btn");

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  clearErrors();

  if (!validate()) return;

  const name = nameInput.value.trim();
  const email = emailInput.value.trim();
  const password = passwordInput.value;

  submitBtn.disabled = true;
  try {
    const res = await fetch("/api/signup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, password }),
    });
    const data = await res.json();

    if (res.ok) {
      localStorage.setItem("token", data.access_token);
      message.textContent = "Account created! Redirecting to sign in...";
      message.classList.add("success");
      setTimeout(() => (window.location.href = "index.html"), 1200);
    } else {
      message.textContent = data.detail || "Sign up failed. Please try again.";
      message.classList.add("fail");
      submitBtn.disabled = false;
    }
  } catch {
    message.textContent = "Could not reach the server. Is it running?";
    message.classList.add("fail");
    submitBtn.disabled = false;
  }
});

[nameInput, emailInput, passwordInput, confirmPasswordInput].forEach((input) => {
  input.addEventListener("input", () => {
    input.classList.remove("invalid");
    const errorEl = document.getElementById(input.id + "Error");
    if (errorEl) errorEl.textContent = "";
  });
});
