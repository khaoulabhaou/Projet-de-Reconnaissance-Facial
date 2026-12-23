"""Full register -> login -> verify flow through the real HTTP API and the real
Siamese CNN (no fake scorer).

These tests prove the PLUMBING (3 comparisons, same preprocessing, lossless
reference storage, rule applied to real model output). They deliberately do not
assert that a given face is accepted: synthetic noise images say nothing about
recognition accuracy. Use calibrate.py with labelled faces for that.
"""
import json
import sqlite3

import numpy as np
import pytest

from app import create_app
from conftest import EMAIL, MODEL_PATH, login, make_image, register, verify
from decision import decide
from preprocessing import decode_upload, to_model_input

pytestmark = pytest.mark.skipif(not MODEL_PATH.exists(), reason="model file not present")


@pytest.fixture()
def real_client(tmp_path, real_verifier):
    app = create_app(
        {
            "TESTING": True,
            "INSTANCE_DIR": str(tmp_path / "i"),
            "DATABASE_PATH": str(tmp_path / "i" / "t.db"),
            "REFS_DIR": str(tmp_path / "i" / "refs"),
            "RATE_LIMIT_REQUESTS": 1000,
        },
        verifier=real_verifier,
    )
    return app.test_client(), app


def _scores_from_audit(app, event):
    con = sqlite3.connect(app.config["DATABASE_PATH"])
    rows = con.execute("SELECT detail FROM auth_events WHERE event=? ORDER BY id", (event,)).fetchall()
    return [json.loads(r[0]) for r in rows]


def test_real_pipeline_end_to_end(real_client, real_verifier):
    client, app = real_client
    refs = [make_image(s) for s in (21, 22, 23)]
    probe_bytes = refs[0]  # login image identical to reference #1

    assert register(client, images=refs).status_code == 201
    token = login(client).get_json()["face_token"]
    r = verify(client, token, image=probe_bytes)
    assert r.status_code in (200, 401)  # outcome depends on the model, not asserted here

    event = "face_accepted" if r.status_code == 200 else "face_rejected"
    detail = _scores_from_audit(app, event)[-1]
    scores = detail["scores"]
    assert len(scores) == 3 and all(0.0 <= s <= 1.0 for s in scores)

    # 1) Storage is lossless and preprocessing is shared: the encrypted reference
    #    round-trips to EXACTLY the tensor direct preprocessing gives, so
    #    "login image == reference 1" must equal the model's own self-comparison.
    cfg = app.config
    kw = dict(max_bytes=cfg["MAX_IMAGE_BYTES"], max_pixels=cfg["MAX_IMAGE_PIXELS"],
              aspect_tolerance=cfg["ASPECT_TOLERANCE"], min_stddev=cfg["MIN_IMAGE_STDDEV"])
    tensors = [to_model_input(decode_upload(b, **kw)) for b in refs]
    expected = real_verifier.score_pairs(tensors, tensors[0])
    assert np.allclose(scores, expected, atol=1e-4)  # audit log rounds to 4 d.p.

    # 2) The reported decision is exactly the configured rule applied to those scores.
    rule = decide(expected, threshold=cfg["FACE_THRESHOLD"], min_matches=cfg["FACE_MIN_MATCHES"])
    assert (r.status_code == 200) == rule.accepted


def test_real_model_login_with_wrong_password_never_reaches_model(real_client):
    client, app = real_client
    register(client, images=[make_image(s) for s in (31, 32, 33)])
    assert login(client, password="wrong-password").status_code == 401
    assert _scores_from_audit(app, "face_accepted") == [] and _scores_from_audit(app, "face_rejected") == []


def test_real_model_registration_consistency_check(real_client, real_verifier):
    client, app = real_client
    app.config["ENROLL_CONSISTENCY_THRESHOLD"] = 1.01  # unreachable: must reject
    r = register(client, images=[make_image(s) for s in (41, 42, 43)])
    assert r.status_code == 422 and r.get_json()["error"]["code"] == "inconsistent_references"
    app.config["ENROLL_CONSISTENCY_THRESHOLD"] = 0.0  # always satisfied
    assert register(client, images=[make_image(s) for s in (41, 42, 43)]).status_code == 201
