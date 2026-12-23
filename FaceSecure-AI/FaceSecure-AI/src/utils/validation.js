export function validateCredentials({ email, password }) {
  const errors = {};
  const normalizedEmail = email.trim();

  if (!normalizedEmail) {
    errors.email = "Enter your email address.";
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(normalizedEmail)) {
    errors.email = "Enter a valid email address.";
  }

  if (!password) {
    errors.password = "Enter your password.";
  } else if (password.length < 8) {
    errors.password = "Password must be at least 8 characters.";
  } else if (password.length > 128) {
    errors.password = "Password must be at most 128 characters.";
  }

  return errors;
}

export function validateRegistration({ fullName, email, password, confirmPassword }) {
  const errors = validateCredentials({ email, password });
  const normalizedName = fullName.trim();

  if (!normalizedName) {
    errors.fullName = "Enter your name.";
  } else if (normalizedName.length > 80) {
    errors.fullName = "Name must be at most 80 characters.";
  }

  if (!confirmPassword) {
    errors.confirmPassword = "Confirm your password.";
  } else if (password !== confirmPassword) {
    errors.confirmPassword = "Passwords do not match.";
  }

  return errors;
}
