import io

import numpy as np
import pytest
from PIL import Image

from conftest import make_image
from decision import decide
from preprocessing import ImageValidationError, decode_upload, to_model_input

KW = dict(max_bytes=2_000_000, max_pixels=16_000_000, aspect_tolerance=0.10, min_stddev=8.0)


# ------------------------------------------------------------------ decision rule
@pytest.mark.parametrize(
    "scores, accepted, reason",
    [
        ([0.9, 0.9, 0.9], True, "accepted"),
        ([0.9, 0.8, 0.1], True, "accepted"),  # 2 of 3, mean 0.6667 >= 0.5
        ([0.99, 0.5, 0.0], False, "mean_below_threshold"),  # 2 matches but mean 0.497
        ([0.99, 0.2, 0.2], False, "too_few_matches"),  # a single lucky match is NOT enough
        ([0.4, 0.4, 0.4], False, "too_few_matches"),
        ([0.5, 0.5, 0.0], False, "mean_below_threshold"),  # >= is inclusive, mean 0.333
        ([0.5, 0.5, 0.5], True, "accepted"),  # exactly at threshold
    ],
)
def test_decision_rule(scores, accepted, reason):
    d = decide(scores, threshold=0.5, min_matches=2)
    assert (d.accepted, d.reason) == (accepted, reason)


def test_mean_threshold_is_independent():
    scores = [0.7, 0.7, 0.2]  # mean 0.533
    assert decide(scores, threshold=0.5, mean_threshold=0.5).accepted
    assert not decide(scores, threshold=0.5, mean_threshold=0.6).accepted


@pytest.mark.parametrize("bad", [[], [0.9], [float("nan"), 0.9, 0.9], [float("inf"), 0.9, 0.9]])
def test_decision_rejects_invalid_scores(bad):
    assert not decide(bad, threshold=0.5).accepted


# ------------------------------------------------------------------ preprocessing
def test_model_input_contract():
    gray = np.random.default_rng(0).integers(0, 256, (224, 184), dtype=np.uint8)
    x = to_model_input(gray)
    assert x.shape == (112, 92, 1)  # height 112, width 92
    assert x.dtype == np.float32
    assert 0.0 <= x.min() and x.max() <= 1.0


def test_resize_is_width_92_height_112_not_transposed():
    gray = np.zeros((224, 184), np.uint8)
    gray[:, :92] = 255  # left half white
    x = to_model_input(gray)
    assert x[:, :40].min() > 0.9 and x[:, 52:].max() < 0.1  # split along WIDTH


def test_decode_accepts_png_and_jpeg_and_grays_them():
    for fmt in ("PNG", "JPEG"):
        gray = decode_upload(make_image(1, fmt=fmt), **KW)
        assert gray.ndim == 2 and gray.dtype == np.uint8


def _png(size, color=None):
    buf = io.BytesIO()
    if color is None:
        arr = np.random.default_rng(0).integers(0, 256, (size[1], size[0]), dtype=np.uint8)
        Image.fromarray(arr).save(buf, "PNG")
    else:
        Image.new("L", size, color).save(buf, "PNG")
    return buf.getvalue()


@pytest.mark.parametrize(
    "data, code",
    [
        (b"", "empty_image"),
        (b"not an image at all", "unsupported_format"),
        (b"\x89PNG\r\n\x1a\n" + b"garbage" * 20, "invalid_image"),
        (b"\xff\xd8\xff" + b"garbage" * 20, "invalid_image"),
        (b"GIF89a" + b"x" * 50, "unsupported_format"),
        (_png((50, 60)), "image_too_small"),
        (_png((400, 200)), "wrong_aspect_ratio"),  # landscape webcam frame, not a portrait crop
        (_png((184, 224), color=0), "blank_image"),
        (_png((184, 224), color=128), "blank_image"),
    ],
)
def test_decode_rejects(data, code):
    with pytest.raises(ImageValidationError) as exc:
        decode_upload(data, **KW)
    assert exc.value.code == code


def test_decode_rejects_oversized_bytes_and_pixels():
    with pytest.raises(ImageValidationError) as exc:
        decode_upload(make_image(1), **{**KW, "max_bytes": 100})
    assert exc.value.code == "image_too_large" and exc.value.status == 413
    with pytest.raises(ImageValidationError) as exc:
        decode_upload(make_image(1), **{**KW, "max_pixels": 1000})
    assert exc.value.code == "image_too_large"


def test_svg_or_html_disguised_as_image_is_rejected():
    with pytest.raises(ImageValidationError):
        decode_upload(b"<svg xmlns='http://www.w3.org/2000/svg'><script>alert(1)</script></svg>", **KW)
