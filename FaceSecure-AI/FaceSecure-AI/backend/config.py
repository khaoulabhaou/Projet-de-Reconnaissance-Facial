"""Central configuration. Every value can be overridden with an environment
variable (prefix FACESECURE_) or, in tests, with create_app(overrides).

The face-verification numbers below (FACE_THRESHOLD etc.) are NOT calibrated.
They are placeholders until you run `python calibrate.py` on labelled data.
"""
from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def _env(name: str, default):
    raw = os.environ.get(f"FACESECURE_{name}")
    if raw is None or raw == "":
        return default
    if isinstance(default, bool):
        return raw.strip().lower() in {"1", "true", "yes", "on"}
    if isinstance(default, int):
        return int(raw)
    if isinstance(default, float):
        return float(raw)
    return raw


def _env_optional_float(name: str):
    raw = os.environ.get(f"FACESECURE_{name}")
    return float(raw) if raw not in (None, "") else None


def default_config() -> dict:
    instance = Path(_env("INSTANCE_DIR", str(BASE_DIR / "instance")))
    return {
        # ---- paths -------------------------------------------------------
        "MODEL_PATH": _env("MODEL_PATH", str(BASE_DIR / "siamese_cnn_fei.keras")),
        # "weights": rebuild the identical architecture in code and load only the
        #            trained weights (safe: executes no code from the model file).
        # "full":    Keras full deserialisation with safe_mode=False (runs the
        #            Lambda bytecode stored in the file; trusted files only).
        "MODEL_LOAD_MODE": _env("MODEL_LOAD_MODE", "weights"),
        "INSTANCE_DIR": str(instance),
        "DATABASE_PATH": _env("DATABASE_PATH", str(instance / "facesecure.db")),
        # Private, never served by Flask, never under a static folder.
        "REFS_DIR": _env("REFS_DIR", str(instance / "refs")),
        # ---- face verification (UNCALIBRATED defaults) ---------------------
        "FACE_THRESHOLD": _env("FACE_THRESHOLD", 0.5),
        "FACE_MIN_MATCHES": _env("FACE_MIN_MATCHES", 2),
        # Mean-score condition; None -> same value as FACE_THRESHOLD.
        "FACE_MEAN_THRESHOLD": _env_optional_float("FACE_MEAN_THRESHOLD"),
        "FACE_MAX_ATTEMPTS_PER_CHALLENGE": _env("FACE_MAX_ATTEMPTS", 3),
        # Optional enrolment check: mean pairwise score between the 3 reference
        # images must reach this value. None = disabled until calibrated.
        "ENROLL_CONSISTENCY_THRESHOLD": _env_optional_float("ENROLL_CONSISTENCY_THRESHOLD"),
        # Debug only. Returning scores to clients helps an attacker tune an attack.
        "EXPOSE_SCORES": _env("EXPOSE_SCORES", False),
        # ---- preprocessing -------------------------------------------------
        # Training used "resize to 92x112"; the interpolation was not stated.
        # "linear" == cv2.resize default. Verify with calibrate.py.
        "PREPROCESS_INTERPOLATION": _env("PREPROCESS_INTERPOLATION", "linear"),
        # ---- uploads -------------------------------------------------------
        "MAX_IMAGE_BYTES": _env("MAX_IMAGE_BYTES", 2 * 1024 * 1024),
        "MAX_CONTENT_LENGTH": _env("MAX_CONTENT_LENGTH", 8 * 1024 * 1024),
        "MAX_IMAGE_PIXELS": _env("MAX_IMAGE_PIXELS", 16_000_000),
        "ASPECT_TOLERANCE": _env("ASPECT_TOLERANCE", 0.10),
        "MIN_IMAGE_STDDEV": _env("MIN_IMAGE_STDDEV", 8.0),
        # ---- sessions / abuse protection ----------------------------------
        "FACE_TOKEN_TTL": _env("FACE_TOKEN_TTL", 300),
        "ACCESS_TOKEN_TTL": _env("ACCESS_TOKEN_TTL", 1800),
        "MAX_FAILED_LOGINS": _env("MAX_FAILED_LOGINS", 5),
        "LOCKOUT_SECONDS": _env("LOCKOUT_SECONDS", 900),
        "RATE_LIMIT_REQUESTS": _env("RATE_LIMIT_REQUESTS", 30),
        "RATE_LIMIT_WINDOW": _env("RATE_LIMIT_WINDOW", 60),
        "MIN_PASSWORD_LENGTH": _env("MIN_PASSWORD_LENGTH", 8),
        # ---- CORS ----------------------------------------------------------
        
        "CORS_ORIGINS": [
            o.strip()
            for o in _env(
                "CORS_ORIGINS",
                "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174"
            ).split(",")
            if o.strip()
        ],

    }
