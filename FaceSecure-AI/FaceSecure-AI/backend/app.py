"""FaceSecure-AI backend.

Endpoints
    GET  /api/health
    POST /api/auth/register     multipart: email, password, full_name?, images x3
    POST /api/auth/login        json: email, password  -> short-lived `face_token`
    POST /api/auth/verify-face  Bearer face_token + multipart `image` -> access token
    GET  /api/auth/me           Bearer access token

Security invariant: the `face_token` proves only that the password was correct.
It is accepted by /verify-face and by nothing else. Only /verify-face can mint an
`access` token, and only after the password step AND the face decision passed.
"""
from __future__ import annotations

import hashlib
import json
import logging
import re
import sqlite3
import time
import uuid
from pathlib import Path

import numpy as np
from flask import Flask, g, jsonify, request
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

import db as database
import security
from config import default_config
from decision import decide
from preprocessing import (
    ImageValidationError,
    decode_stored,
    decode_upload,
    encode_png,
    to_model_input,
)

log = logging.getLogger("facesecure")
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
NUM_REFERENCES = 3


# ------------------------------------------------------------------------ helpers
def error(code: str, message: str, status: int, **extra):
    body = {"success": False, "error": {"code": code, "message": message}, **extra}
    resp = jsonify(body)
    resp.status_code = status
    return resp


def _bearer() -> str | None:
    header = request.headers.get("Authorization", "")
    if header.lower().startswith("bearer ") and len(header) > 7:
        return header[7:].strip()
    return None


def _log_event(user_id, event: str, detail: dict | None = None) -> None:
    db = database.get_db()
    db.execute(
        "INSERT INTO auth_events (user_id, event, ip, detail, created_at) VALUES (?,?,?,?,?)",
        (user_id, event, request.remote_addr, json.dumps(detail) if detail else None, time.time()),
    )
    db.commit()


def _read_image(storage, cfg) -> np.ndarray:
    """Validated upload -> uint8 grayscale."""
    return decode_upload(
        storage.read(),
        max_bytes=cfg["MAX_IMAGE_BYTES"],
        max_pixels=cfg["MAX_IMAGE_PIXELS"],
        aspect_tolerance=cfg["ASPECT_TOLERANCE"],
        min_stddev=cfg["MIN_IMAGE_STDDEV"],
    )


def _lock_remaining(db, email: str, now: float) -> int:
    row = db.execute("SELECT locked_until FROM login_attempts WHERE email=?", (email,)).fetchone()
    return max(0, int(row["locked_until"] - now) + 1) if row and row["locked_until"] > now else 0


def _record_failed_login(db, email: str, now: float, cfg) -> None:
    row = db.execute("SELECT failures, locked_until FROM login_attempts WHERE email=?", (email,)).fetchone()
    # failures from an expired lockout start a fresh count
    failures = 1 if (row is None or (row["locked_until"] and row["locked_until"] <= now)) else row["failures"] + 1
    locked_until = now + cfg["LOCKOUT_SECONDS"] if failures >= cfg["MAX_FAILED_LOGINS"] else 0
    db.execute(
        "INSERT INTO login_attempts (email, failures, locked_until, last_failure) VALUES (?,?,?,?) "
        "ON CONFLICT(email) DO UPDATE SET failures=excluded.failures, "
        "locked_until=excluded.locked_until, last_failure=excluded.last_failure",
        (email, failures, locked_until, now),
    )
    db.commit()


# -------------------------------------------------------------------------- factory
def create_app(overrides: dict | None = None, verifier=None) -> Flask:
    """`verifier` may be injected (tests); otherwise the real model is loaded."""
    app = Flask(__name__, static_folder=None)  # pure JSON API: no static route exists
    app.config.update(default_config())
    if overrides:
        app.config.update(overrides)
    cfg = app.config

    instance = Path(cfg["INSTANCE_DIR"])
    instance.mkdir(parents=True, exist_ok=True)
    cfg["SECRET_KEY"] = security.load_or_create_key(
        "FACESECURE_SECRET_KEY", instance / "secret.key", security.new_secret_key
    ).decode()
    vault_key = security.load_or_create_key(
        "FACESECURE_ENCRYPTION_KEY", instance / "vault.key", lambda: security.Fernet.generate_key()
    )
    app.vault = security.ImageVault(Path(cfg["REFS_DIR"]), vault_key)
    app.rate_limiter = security.RateLimiter()
    database.init_db(cfg["DATABASE_PATH"])
    app.teardown_appcontext(database.close_db)

    if verifier is None:
        from model_service import SiameseVerifier

        verifier = SiameseVerifier.load(cfg["MODEL_PATH"], cfg["MODEL_LOAD_MODE"])
        log.info("Siamese model loaded (%s mode)", cfg["MODEL_LOAD_MODE"])
    app.verifier = verifier

    CORS(
        app,
        resources={r"/api/*": {"origins": cfg["CORS_ORIGINS"]}},
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "OPTIONS"],
        supports_credentials=False,
    )

    # ------------------------------------------------------------- global hooks
    @app.before_request
    def _rate_limit():
        if request.method == "OPTIONS" or not request.path.startswith("/api/auth/"):
            return None
        wait = app.rate_limiter.check(
            f"{request.remote_addr}:{request.path}", cfg["RATE_LIMIT_REQUESTS"], cfg["RATE_LIMIT_WINDOW"]
        )
        if wait:
            resp = error("rate_limited", "Too many requests. Please wait and try again.", 429)
            resp.headers["Retry-After"] = str(wait)
            return resp
        return None

    @app.after_request
    def _headers(resp):
        resp.headers["Cache-Control"] = "no-store"
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["Referrer-Policy"] = "no-referrer"
        return resp

    @app.errorhandler(ImageValidationError)
    def _image_error(exc: ImageValidationError):
        return error(exc.code, exc.message, exc.status)

    @app.errorhandler(HTTPException)
    def _http_error(exc: HTTPException):
        code = {413: "payload_too_large", 404: "not_found", 405: "method_not_allowed"}.get(exc.code, "http_error")
        message = "Upload is too large." if exc.code == 413 else exc.description
        return error(code, message, exc.code)

    @app.errorhandler(Exception)
    def _unhandled(exc: Exception):
        log.exception("Unhandled error")  # details stay in the server log only
        return error("server_error", "Something went wrong on the server.", 500)

    # ------------------------------------------------------------------- routes
    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "model_loaded": app.verifier is not None})

    @app.post("/api/auth/register")
    def register():
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        full_name = re.sub(r"[\x00-\x1f\x7f]", "", (request.form.get("full_name") or "")).strip()

        fields = {}
        if not EMAIL_RE.match(email) or len(email) > 254:
            fields["email"] = "Enter a valid email address."
        if len(password) < cfg["MIN_PASSWORD_LENGTH"]:
            fields["password"] = f"Password must be at least {cfg['MIN_PASSWORD_LENGTH']} characters."
        elif len(password) > 128:
            fields["password"] = "Password must be at most 128 characters."
        if len(full_name) > 80:
            fields["full_name"] = "Name must be at most 80 characters."
        files = request.files.getlist("images")
        if len(files) != NUM_REFERENCES:
            fields["images"] = f"Exactly {NUM_REFERENCES} face images are required (received {len(files)})."
        if fields:
            return error("validation_error", "Please correct the highlighted fields.", 400, fields=fields)

        grays, tensors = [], []
        for index, storage in enumerate(files, start=1):
            try:
                gray = _read_image(storage, cfg)
            except ImageValidationError as exc:
                return error(exc.code, f"Image {index}: {exc.message}", exc.status, image_index=index)
            grays.append(gray)
            tensors.append(to_model_input(gray, cfg["PREPROCESS_INTERPOLATION"]))

        digests = [hashlib.sha256(t.tobytes()).hexdigest() for t in tensors]
        if len(set(digests)) != NUM_REFERENCES:
            return error(
                "duplicate_images",
                "The three reference images must be three separate captures.",
                422,
            )

        threshold = cfg["ENROLL_CONSISTENCY_THRESHOLD"]
        if threshold is not None:
            pair_scores = []
            for i, j in ((0, 1), (0, 2), (1, 2)):
                pair_scores += app.verifier.score_pairs([tensors[i]], tensors[j])
            if float(np.mean(pair_scores)) < threshold:
                return error(
                    "inconsistent_references",
                    "The three images do not appear to show the same person. Please retake them.",
                    422,
                )

        db = database.get_db()
        if db.execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone():
            return error("email_taken", "An account with this email already exists.", 409)

        public_id = uuid.uuid4().hex
        saved: list[str] = []
        try:
            for slot, gray in enumerate(grays, start=1):
                saved.append(app.vault.save(public_id, slot, encode_png(gray)))
            cursor = db.execute(
                "INSERT INTO users (public_id, email, full_name, password_hash, created_at) VALUES (?,?,?,?,?)",
                (public_id, email, full_name, security.hash_password(password), time.time()),
            )
            user_id = cursor.lastrowid
            for slot, (rel, digest) in enumerate(zip(saved, digests), start=1):
                db.execute(
                    "INSERT INTO reference_images (user_id, slot, path, sha256, created_at) VALUES (?,?,?,?,?)",
                    (user_id, slot, rel, digest, time.time()),
                )
            db.commit()
        except sqlite3.IntegrityError:
            db.rollback()
            for rel in saved:
                app.vault.delete(rel)
            return error("email_taken", "An account with this email already exists.", 409)
        except Exception:
            db.rollback()
            for rel in saved:
                app.vault.delete(rel)
            raise

        _log_event(user_id, "register")
        return jsonify({"success": True, "message": "Account created. You can now sign in."}), 201

    @app.post("/api/auth/login")
    def login():
        data = request.get_json(silent=True) or {}
        email = str(data.get("email") or "").strip().lower()
        password = str(data.get("password") or "")
        if not email or not password or len(email) > 254 or len(password) > 128:
            return error("validation_error", "Email and password are required.", 400)

        db = database.get_db()
        now = time.time()
        wait = _lock_remaining(db, email, now)
        if wait:
            resp = error("too_many_attempts", "Too many failed attempts. Try again later.", 429)
            resp.headers["Retry-After"] = str(wait)
            return resp

        user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        password_ok = security.verify_password(user["password_hash"] if user else security.DUMMY_HASH, password)
        if not (user and password_ok):
            _record_failed_login(db, email, now, cfg)
            _log_event(user["id"] if user else None, "login_password_failed")
            return error("invalid_credentials", "Invalid email or password.", 401)

        db.execute("DELETE FROM login_attempts WHERE email=?", (email,))
        token, jti = security.issue_token(
            cfg["SECRET_KEY"], scope=security.SCOPE_FACE_PENDING, user_id=user["id"], ttl=cfg["FACE_TOKEN_TTL"]
        )
        db.execute(
            "INSERT INTO face_challenges (jti, user_id, expires_at, created_at) VALUES (?,?,?,?)",
            (jti, user["id"], now + cfg["FACE_TOKEN_TTL"], now),
        )
        db.commit()
        _log_event(user["id"], "login_password_ok")
        return jsonify(
            {
                "success": True,
                "next_step": "face_verification",
                "face_token": token,
                "expires_in": cfg["FACE_TOKEN_TTL"],
                "max_attempts": cfg["FACE_MAX_ATTEMPTS_PER_CHALLENGE"],
            }
        )

    @app.post("/api/auth/verify-face")
    def verify_face():
        raw = _bearer()
        if not raw:
            return error("unauthorized", "Sign in with your password first.", 401)
        try:
            claims = security.decode_token(cfg["SECRET_KEY"], raw, expected_scope=security.SCOPE_FACE_PENDING)
        except security.TokenError:
            return error("unauthorized", "Your session expired. Please sign in again.", 401)

        storage = request.files.get("image")
        if storage is None:
            return error("validation_error", "A face image is required.", 400)
        probe_gray = _read_image(storage, cfg)  # 413/422 here do not consume an attempt
        probe = to_model_input(probe_gray, cfg["PREPROCESS_INTERPOLATION"])

        db = database.get_db()
        user_id, jti, now = int(claims["sub"]), claims["jti"], time.time()
        max_attempts = cfg["FACE_MAX_ATTEMPTS_PER_CHALLENGE"]

        # Atomically claim one attempt BEFORE scoring so parallel requests cannot
        # exceed the limit. Also enforces single use and expiry server-side.
        claimed = db.execute(
            "UPDATE face_challenges SET attempts = attempts + 1 "
            "WHERE jti=? AND user_id=? AND used=0 AND attempts < ? AND expires_at > ?",
            (jti, user_id, max_attempts, now),
        ).rowcount
        db.commit()
        if claimed != 1:
            return error(
                "challenge_invalid",
                "This verification session is no longer valid. Please sign in again.",
                401,
                restart_login=True,
            )

        rows = db.execute(
            "SELECT path FROM reference_images WHERE user_id=? ORDER BY slot", (user_id,)
        ).fetchall()
        if len(rows) != NUM_REFERENCES:
            log.error("User %s has %d reference images", user_id, len(rows))
            return error("reference_unavailable", "Face verification is unavailable for this account.", 500)
        try:
            refs = [
                to_model_input(decode_stored(app.vault.load(r["path"])), cfg["PREPROCESS_INTERPOLATION"])
                for r in rows
            ]
        except Exception:
            log.exception("Reference image for user %s unreadable", user_id)
            return error("reference_unavailable", "Face verification is unavailable for this account.", 500)

        scores = app.verifier.score_pairs(refs, probe)  # login image vs each reference, separately
        decision = decide(
            scores,
            threshold=cfg["FACE_THRESHOLD"],
            min_matches=cfg["FACE_MIN_MATCHES"],
            mean_threshold=cfg["FACE_MEAN_THRESHOLD"],
        )
        _log_event(
            user_id,
            "face_accepted" if decision.accepted else "face_rejected",
            {
                "scores": [round(s, 4) for s in scores],
                "matches": decision.matches,
                "mean": None if np.isnan(decision.mean_score) else round(decision.mean_score, 4),
                "reason": decision.reason,
            },
        )

        if not decision.accepted:
            attempts = db.execute("SELECT attempts FROM face_challenges WHERE jti=?", (jti,)).fetchone()["attempts"]
            remaining = max(0, max_attempts - attempts)
            if remaining == 0:
                db.execute("UPDATE face_challenges SET used=1 WHERE jti=?", (jti,))
                db.commit()
            body = {"attempts_remaining": remaining, "restart_login": remaining == 0}
            if cfg["EXPOSE_SCORES"]:
                body["debug_scores"] = scores
            return error("face_mismatch", "Face verification failed.", 401, **body)

        # Single-use: mark consumed; if a parallel request already did, refuse.
        consumed = db.execute("UPDATE face_challenges SET used=1 WHERE jti=? AND used=0", (jti,)).rowcount
        db.commit()
        if consumed != 1:
            return error("challenge_invalid", "This verification session is no longer valid.", 401, restart_login=True)

        user = db.execute("SELECT id, email, full_name FROM users WHERE id=?", (user_id,)).fetchone()
        access, _ = security.issue_token(
            cfg["SECRET_KEY"], scope=security.SCOPE_ACCESS, user_id=user_id, ttl=cfg["ACCESS_TOKEN_TTL"]
        )
        body = {
            "success": True,
            "token": access,
            "expires_in": cfg["ACCESS_TOKEN_TTL"],
            "user": {"id": user["id"], "email": user["email"], "full_name": user["full_name"]},
        }
        if cfg["EXPOSE_SCORES"]:
            body["debug_scores"] = scores
        return jsonify(body)

    @app.get("/api/auth/me")
    def me():
        raw = _bearer()
        if not raw:
            return error("unauthorized", "Authentication required.", 401)
        try:
            claims = security.decode_token(cfg["SECRET_KEY"], raw, expected_scope=security.SCOPE_ACCESS)
        except security.TokenError:
            return error("unauthorized", "Authentication required.", 401)
        user = database.get_db().execute(
            "SELECT id, email, full_name FROM users WHERE id=?", (int(claims["sub"]),)
        ).fetchone()
        if user is None:
            return error("unauthorized", "Authentication required.", 401)
        return jsonify({"success": True, "user": dict(user)})

    return app


if __name__ == "__main__":  # python app.py  (development server only)
    logging.basicConfig(level=logging.INFO)
    create_app().run(host="127.0.0.1", port=5000, debug=False)
