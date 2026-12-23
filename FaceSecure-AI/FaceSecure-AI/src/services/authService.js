const API_URL = import.meta.env.VITE_API_URL?.trim().replace(/\/+$/, "");
const ACCESS_TOKEN_KEY = "facesecure.accessToken";
const ACCESS_TOKEN_EXPIRY_KEY = "facesecure.accessTokenExpiry";

export class ApiError extends Error {
  constructor(message, { status, code, fields, restartLogin, attemptsRemaining } = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.fields = fields;
    this.restartLogin = restartLogin;
    this.attemptsRemaining = attemptsRemaining;
  }
}

async function request(path, options = {}) {
  if (!API_URL) {
    throw new Error("The API is not configured. Set VITE_API_URL and restart the frontend.");
  }

  let response;
  try {
    response = await fetch(`${API_URL}${path}`, options);
  } catch {
    throw new Error("Could not reach the FaceSecure API. Check that the backend is running and VITE_API_URL is correct.");
  }

  let payload;
  try {
    payload = await response.json();
  } catch {
    throw new Error("The FaceSecure API returned an invalid response.");
  }

  if (!response.ok || payload?.success !== true) {
    const apiError = payload?.error;
    throw new ApiError(
      typeof apiError?.message === "string" ? apiError.message : `The FaceSecure API returned HTTP ${response.status}.`,
      {
        status: response.status,
        code: apiError?.code,
        fields: payload?.fields,
        restartLogin: payload?.restart_login === true,
        attemptsRemaining: payload?.attempts_remaining,
      },
    );
  }

  return payload;
}

export async function registerAccount({ fullName, email, password, images }) {
  if (!Array.isArray(images) || images.length !== 3 || images.some((image) => !(image instanceof Blob) || !image.size)) {
    throw new TypeError("Exactly three non-empty face captures are required.");
  }

  const formData = new FormData();
  formData.append("full_name", fullName.trim());
  formData.append("email", email.trim());
  formData.append("password", password);
  images.forEach((image, index) => {
    formData.append("images", image, `face-${index + 1}.jpg`);
  });

  return request("/api/auth/register", { method: "POST", body: formData });
}

export async function beginLogin({ email, password }) {
  const payload = await request("/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: email.trim(), password }),
  });

  if (typeof payload.face_token !== "string" || payload.next_step !== "face_verification") {
    throw new Error("The FaceSecure API returned an invalid password-verification response.");
  }

  return payload;
}

export async function verifyFace(faceToken, image) {
  if (typeof faceToken !== "string" || !faceToken || !(image instanceof Blob) || !image.size) {
    throw new TypeError("A face-verification token and captured image are required.");
  }

  const formData = new FormData();
  formData.append("image", image, "login-face.jpg");
  const payload = await request("/api/auth/verify-face", {
    method: "POST",
    headers: { Authorization: `Bearer ${faceToken}` },
    body: formData,
  });

  if (
    typeof payload.token !== "string" ||
    !payload.token ||
    !Number.isFinite(payload.expires_in) ||
    !payload.user ||
    typeof payload.user.email !== "string"
  ) {
    throw new Error("The FaceSecure API returned an invalid authenticated-session response.");
  }

  return payload;
}

export function saveAccessSession(token, expiresIn) {
  if (typeof token !== "string" || !token || !Number.isFinite(expiresIn) || expiresIn <= 0) {
    throw new TypeError("A valid access token and expiry are required.");
  }

  sessionStorage.setItem(ACCESS_TOKEN_KEY, token);
  sessionStorage.setItem(ACCESS_TOKEN_EXPIRY_KEY, String(Date.now() + expiresIn * 1000));
}

export function getAccessToken() {
  const token = sessionStorage.getItem(ACCESS_TOKEN_KEY);
  const expiresAt = Number(sessionStorage.getItem(ACCESS_TOKEN_EXPIRY_KEY));
  if (!token || !Number.isFinite(expiresAt) || expiresAt <= Date.now()) {
    clearAccessSession();
    return null;
  }
  return token;
}

export function clearAccessSession() {
  sessionStorage.removeItem(ACCESS_TOKEN_KEY);
  sessionStorage.removeItem(ACCESS_TOKEN_EXPIRY_KEY);
}

export async function getCurrentUser(token) {
  if (typeof token !== "string" || !token) {
    throw new TypeError("An access token is required.");
  }

  const payload = await request("/api/auth/me", {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!payload.user || typeof payload.user.email !== "string") {
    throw new Error("The FaceSecure API returned an invalid account response.");
  }

  return payload.user;
}
