"""Passwords, tokens, encrypted image vault and rate limiting."""
from __future__ import annotations

import os
import secrets
import threading
import time
import uuid
from collections import defaultdict, deque
from pathlib import Path

import jwt
from cryptography.fernet import Fernet, InvalidToken
from werkzeug.security import check_password_hash, generate_password_hash

SCOPE_FACE_PENDING = "face_pending"  # proves the PASSWORD step only; grants nothing else
SCOPE_ACCESS = "access"  # issued only after password AND face verification


# --------------------------------------------------------------------------- keys
def load_or_create_key(env_name: str, key_file: Path, factory) -> bytes:
    """Key from the environment if set, else a 0600 file created on first run.

    In production set the environment variable and keep the key off the disk
    that holds the data; the file fallback is for local development.
    """
    env = os.environ.get(env_name)
    if env:
        return env.encode()
    if key_file.exists():
        return key_file.read_bytes().strip()
    key_file.parent.mkdir(parents=True, exist_ok=True)
    key = factory()
    fd = os.open(key_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as fh:
        fh.write(key)
    return key


def new_secret_key() -> bytes:
    return secrets.token_urlsafe(48).encode()


# ------------------------------------------------------------------------ passwords
def hash_password(password: str) -> str:
    return generate_password_hash(password)  # scrypt + per-password salt


def verify_password(stored_hash: str, password: str) -> bool:
    return check_password_hash(stored_hash, password)


# Verified against when the e-mail is unknown, so response time does not reveal
# whether an account exists.
DUMMY_HASH = generate_password_hash(secrets.token_urlsafe(16))


# ---------------------------------------------------------------------------- tokens
class TokenError(Exception):
    pass


def issue_token(secret: str, *, scope: str, user_id: int, ttl: int, jti: str | None = None) -> tuple[str, str]:
    now = int(time.time())
    jti = jti or uuid.uuid4().hex
    payload = {"sub": str(user_id), "scope": scope, "jti": jti, "iat": now, "exp": now + ttl}
    return jwt.encode(payload, secret, algorithm="HS256"), jti


def decode_token(secret: str, token: str, *, expected_scope: str) -> dict:
    try:
        claims = jwt.decode(
            token, secret, algorithms=["HS256"], options={"require": ["exp", "sub", "scope", "jti"]}
        )
    except jwt.PyJWTError as exc:
        raise TokenError("invalid or expired token") from exc
    if claims.get("scope") != expected_scope:
        raise TokenError("token has the wrong scope")
    return claims


# ----------------------------------------------------------------------------- vault
class ImageVault:
    """Encrypted-at-rest storage for reference images.

    * lives under REFS_DIR (outside any static/served folder; no route reads it
      back to a client)
    * directory 0700, files 0600, random file names, Fernet (AES-128-CBC + HMAC)
    * the database stores only a relative path
    """

    def __init__(self, root: Path, key: bytes):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(self.root, 0o700)
        except OSError:  # pragma: no cover (Windows)
            pass
        self._fernet = Fernet(key)

    def _safe_path(self, rel: str) -> Path:
        path = (self.root / rel).resolve()
        if self.root not in path.parents:
            raise ValueError("path escapes vault")
        return path

    def save(self, owner_id: str, slot: int, data: bytes) -> str:
        rel = f"{owner_id}/ref{slot}_{secrets.token_hex(8)}.bin"
        path = self._safe_path(rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as fh:
            fh.write(self._fernet.encrypt(data))
        return rel

    def load(self, rel: str) -> bytes:
        try:
            return self._fernet.decrypt(self._safe_path(rel).read_bytes())
        except InvalidToken as exc:
            raise ValueError("reference image failed integrity check") from exc

    def delete(self, rel: str) -> None:
        try:
            self._safe_path(rel).unlink(missing_ok=True)
        except (OSError, ValueError):  # pragma: no cover
            pass


# ------------------------------------------------------------------------ rate limit
class RateLimiter:
    """Sliding-window limiter, per process. Behind several workers use a shared
    store (e.g. Redis / Flask-Limiter) instead."""

    def __init__(self):
        self._hits: dict[str, deque] = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key: str, limit: int, window: int) -> int:
        """Return 0 if allowed, else the number of seconds to wait."""
        now = time.monotonic()
        with self._lock:
            hits = self._hits[key]
            while hits and now - hits[0] >= window:
                hits.popleft()
            if len(hits) >= limit:
                return max(1, int(window - (now - hits[0])) + 1)
            hits.append(now)
            return 0
