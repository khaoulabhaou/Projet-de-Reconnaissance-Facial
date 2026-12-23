import io
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app  # noqa: E402

MODEL_PATH = Path(__file__).resolve().parents[1] / "siamese_cnn_fei.keras"


def make_image(seed: int = 0, size=(184, 224), fmt="PNG") -> bytes:
    """Synthetic textured portrait (aspect ~0.82). Not a face; for plumbing tests."""
    rng = np.random.default_rng(seed)
    arr = rng.integers(0, 256, (size[1], size[0], 3), dtype=np.uint8)
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format=fmt)
    return buf.getvalue()


class FakeVerifier:
    """Returns whatever scores the test sets; records what it was asked."""

    def __init__(self):
        self.scores = [0.9, 0.9, 0.9]
        self.calls = []

    def score_pairs(self, refs, probe):
        self.calls.append((len(refs), probe.shape))
        return list(self.scores)


@pytest.fixture()
def fake():
    return FakeVerifier()


@pytest.fixture()
def app(tmp_path, fake):
    application = create_app(
        {
            "TESTING": True,
            "INSTANCE_DIR": str(tmp_path / "instance"),
            "DATABASE_PATH": str(tmp_path / "instance" / "test.db"),
            "REFS_DIR": str(tmp_path / "instance" / "refs"),
            "RATE_LIMIT_REQUESTS": 1000,
        },
        verifier=fake,
    )
    return application


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture(scope="session")
def real_verifier():
    if not MODEL_PATH.exists():
        pytest.skip("model file not present")
    from model_service import SiameseVerifier

    return SiameseVerifier.load(str(MODEL_PATH), "weights")


EMAIL = "alice@example.com"
PASSWORD = "correct horse battery"


def register(client, email=EMAIL, password=PASSWORD, images=None, **extra):
    images = images if images is not None else [make_image(i) for i in (1, 2, 3)]
    data = {"email": email, "password": password, "full_name": "Alice", **extra}
    data["images"] = [(io.BytesIO(b), f"img{i}.png") for i, b in enumerate(images)]
    return client.post("/api/auth/register", data=data, content_type="multipart/form-data")


def login(client, email=EMAIL, password=PASSWORD):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def verify(client, token, image=None, **kw):
    image = image if image is not None else make_image(9)
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    return client.post(
        "/api/auth/verify-face",
        data={"image": (io.BytesIO(image), "login.png")},
        content_type="multipart/form-data",
        headers=headers,
        **kw,
    )


@pytest.fixture()
def registered(client):
    assert register(client).status_code == 201
    return client
