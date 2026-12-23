"""Image validation and the ONE preprocessing pipeline used for both
registration and login (and for calibration).

Model contract (from training):
    grayscale -> resize to width 92 x height 112 -> float32 / 255 -> (112, 92, 1)
"""
from __future__ import annotations

from io import BytesIO

import cv2
import numpy as np
from PIL import Image

TARGET_W = 92
TARGET_H = 112
TARGET_ASPECT = TARGET_W / TARGET_H  # ~0.821, portrait

_JPEG_MAGIC = b"\xff\xd8\xff"
_PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


class ImageValidationError(ValueError):
    """Raised for any unusable upload. `code` is machine readable."""

    def __init__(self, code: str, message: str, status: int = 422):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


def decode_upload(
    data: bytes,
    *,
    max_bytes: int,
    max_pixels: int,
    aspect_tolerance: float,
    min_stddev: float,
) -> np.ndarray:
    """Validate an uploaded JPEG/PNG and return it as a 2-D uint8 grayscale array.

    Rejects: empty, oversized, non-JPEG/PNG (checked by magic bytes AND by
    Pillow), corrupt, too small, decompression bombs, wrong aspect ratio, and
    near-uniform frames (covered camera / black screen).
    """
    if not data:
        raise ImageValidationError("empty_image", "The uploaded image is empty.")
    if len(data) > max_bytes:
        raise ImageValidationError(
            "image_too_large", f"Image exceeds the {max_bytes // 1024} KB limit.", 413
        )
    if not (data.startswith(_JPEG_MAGIC) or data.startswith(_PNG_MAGIC)):
        raise ImageValidationError("unsupported_format", "Only JPEG and PNG images are accepted.")

    try:
        with Image.open(BytesIO(data)) as probe:
            fmt = probe.format
            width, height = probe.size
            probe.verify()
    except Exception as exc:  # Pillow raises many exception types
        raise ImageValidationError("invalid_image", "The image file is corrupt or unreadable.") from exc
    if fmt not in {"JPEG", "PNG"}:
        raise ImageValidationError("unsupported_format", "Only JPEG and PNG images are accepted.")
    if width * height > max_pixels:
        raise ImageValidationError("image_too_large", "Image dimensions are too large.", 413)
    if width < TARGET_W or height < TARGET_H:
        raise ImageValidationError(
            "image_too_small", f"Image must be at least {TARGET_W}x{TARGET_H} pixels."
        )
    aspect = width / height
    if abs(aspect - TARGET_ASPECT) / TARGET_ASPECT > aspect_tolerance:
        raise ImageValidationError(
            "wrong_aspect_ratio",
            "Image must be a portrait face crop (about 92:112). "
            "Use the capture screen rather than uploading arbitrary photos.",
        )

    gray = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE)
    if gray is None:
        raise ImageValidationError("invalid_image", "The image file is corrupt or unreadable.")
    if float(gray.std()) < min_stddev:
        raise ImageValidationError(
            "blank_image", "The image is blank or too dark. Check that your camera is uncovered."
        )
    return gray


def to_model_input(gray: np.ndarray, interpolation: str = "linear") -> np.ndarray:
    """uint8 gray (H, W) -> float32 (112, 92, 1) in [0, 1]. Training-identical."""
    interp = {"linear": cv2.INTER_LINEAR, "area": cv2.INTER_AREA}.get(interpolation)
    if interp is None:
        raise ValueError(f"Unknown interpolation {interpolation!r}")
    resized = cv2.resize(gray, (TARGET_W, TARGET_H), interpolation=interp)  # dsize = (w, h)
    return (resized.astype(np.float32) / 255.0)[..., np.newaxis]


def encode_png(gray: np.ndarray) -> bytes:
    """Lossless, metadata-free storage format for reference images."""
    ok, buf = cv2.imencode(".png", gray)
    if not ok:  # pragma: no cover
        raise RuntimeError("PNG encoding failed")
    return buf.tobytes()


def decode_stored(png_bytes: bytes) -> np.ndarray:
    gray = cv2.imdecode(np.frombuffer(png_bytes, np.uint8), cv2.IMREAD_GRAYSCALE)
    if gray is None:
        raise ValueError("Stored reference image could not be decoded")
    return gray
