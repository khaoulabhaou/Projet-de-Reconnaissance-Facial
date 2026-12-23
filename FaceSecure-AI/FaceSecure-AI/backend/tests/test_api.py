import io
import json
import os
import sqlite3
import time

import pytest

import security
from conftest import EMAIL, PASSWORD, login, make_image, register, verify


# ============================================================ registration
def test_register_success_stores_hashed_password_and_three_refs(client, app):
    r = register(client)
    assert r.status_code == 201 and r.get_json()["success"] is True
    con = sqlite3.connect(app.config["DATABASE_PATH"])
    pw_hash, = con.execute("SELECT password_hash FROM users WHERE email=?", (EMAIL,)).fetchone()
    assert PASSWORD not in pw_hash and pw_hash.startswith(("scrypt:", "pbkdf2:"))
    slots = [row[0] for row in con.execute("SELECT slot FROM reference_images ORDER BY slot")]
    assert slots == [1, 2, 3]


@pytest.mark.parametrize("count", [0, 1, 2, 4])
def test_register_requires_exactly_three_images(client, count):
    r = register(client, images=[make_image(i) for i in range(count)])
    assert r.status_code == 400
    assert "images" in r.get_json()["error"] or "images" in r.get_json()["fields"]


def test_register_field_validation(client):
    r = register(client, email="not-an-email", password="short")
    body = r.get_json()
    assert r.status_code == 400 and {"email", "password"} <= set(body["fields"])


def test_register_duplicate_email_conflict_and_no_orphan_files(client, app):
    assert register(client).status_code == 201
    before = sum(len(f) for _, _, f in os.walk(app.config["REFS_DIR"]))
    r = register(client, email=EMAIL.upper())  # emails are case-insensitive
    assert r.status_code == 409
    after = sum(len(f) for _, _, f in os.walk(app.config["REFS_DIR"]))
    assert before == after == 3


def test_register_rejects_bad_images(client):
    good = [make_image(i) for i in (1, 2, 3)]
    for bad, code in [
        (b"hello", "unsupported_format"),
        (b"\x89PNG\r\n\x1a\n" + b"x" * 40, "invalid_image"),
    ]:
        r = register(client, images=[good[0], bad, good[2]])
        assert r.status_code == 422 and r.get_json()["error"]["code"] == code
        assert r.get_json()["image_index"] == 2


def test_register_rejects_duplicate_captures(client):
    same = make_image(5)
    r = register(client, images=[same, same, make_image(6)])
    assert r.status_code == 422 and r.get_json()["error"]["code"] == "duplicate_images"


def test_register_rejects_oversized_upload(client, app):
    app.config["MAX_CONTENT_LENGTH"] = 50_000
    r = register(client)
    assert r.status_code == 413


def test_enrolment_consistency_check_when_enabled(client, app, fake):
    app.config["ENROLL_CONSISTENCY_THRESHOLD"] = 0.6
    fake.scores = [0.2]
    r = register(client)
    assert r.status_code == 422 and r.get_json()["error"]["code"] == "inconsistent_references"
    fake.scores = [0.9]
    assert register(client).status_code == 201


# ============================================================ password step
def test_login_wrong_password_and_unknown_email_look_identical(registered):
    a = login(registered, password="wrong-password")
    b = login(registered, email="nobody@example.com")
    assert a.status_code == b.status_code == 401
    assert a.get_json() == b.get_json()


def test_login_success_returns_only_a_face_token_never_access(registered):
    r = login(registered)
    body = r.get_json()
    assert r.status_code == 200 and body["next_step"] == "face_verification"
    assert "token" not in body and "user" not in body  # no access token / identity yet
    assert body["face_token"]


def test_login_validation(client):
    assert client.post("/api/auth/login", json={}).status_code == 400
    assert client.post("/api/auth/login", data="x", content_type="text/plain").status_code == 400


def test_account_lockout_after_repeated_failures(registered, app):
    app.config["MAX_FAILED_LOGINS"] = 3
    for _ in range(3):
        assert login(registered, password="bad-password-1").status_code == 401
    r = login(registered)  # even the CORRECT password is refused while locked
    assert r.status_code == 429 and "Retry-After" in r.headers


def test_lockout_applies_equally_to_unknown_accounts(client, app):
    app.config["MAX_FAILED_LOGINS"] = 2
    for _ in range(2):
        login(client, email="ghost@example.com", password="whatever1")
    assert login(client, email="ghost@example.com", password="whatever1").status_code == 429


def test_lockout_expires(registered, app):
    app.config.update(MAX_FAILED_LOGINS=2, LOCKOUT_SECONDS=1)
    for _ in range(2):
        login(registered, password="bad-password-1")
    time.sleep(1.2)
    assert login(registered).status_code == 200


def test_rate_limit(client, app):
    app.config.update(RATE_LIMIT_REQUESTS=3, RATE_LIMIT_WINDOW=60)
    codes = [client.post("/api/auth/login", json={"email": "a@b.co", "password": "x"}).status_code for _ in range(5)]
    assert codes[:3] == [401] * 3 and codes[3:] == [429] * 2


# ============================================= requirement: NEVER face-only access
def test_verify_face_without_any_token_is_refused(registered, fake):
    r = verify(registered, token=None)
    assert r.status_code == 401
    assert fake.calls == []  # the model was never even run


def test_verify_face_with_garbage_or_forged_token_is_refused(registered, app, fake):
    assert verify(registered, "garbage").status_code == 401
    forged, _ = security.issue_token("wrong-secret", scope=security.SCOPE_FACE_PENDING, user_id=1, ttl=60)
    assert verify(registered, forged).status_code == 401
    assert fake.calls == []


def test_access_token_cannot_be_used_as_face_token(registered, app):
    access, _ = security.issue_token(app.config["SECRET_KEY"], scope=security.SCOPE_ACCESS, user_id=1, ttl=60)
    assert verify(registered, access).status_code == 401


def test_face_token_is_not_a_session(registered):
    face_token = login(registered).get_json()["face_token"]
    r = registered.get("/api/auth/me", headers={"Authorization": f"Bearer {face_token}"})
    assert r.status_code == 401


def test_me_requires_token(client):
    assert client.get("/api/auth/me").status_code == 401


def test_face_token_for_one_user_cannot_verify_as_another(registered, app, fake):
    """A token whose user id does not own the challenge is dead."""
    registered.post(
        "/api/auth/register",
        data={"email": "bob@example.com", "password": PASSWORD,
              "images": [(io.BytesIO(make_image(i)), f"{i}.png") for i in (11, 12, 13)]},
        content_type="multipart/form-data",
    )
    token = login(registered).get_json()["face_token"]
    claims = security.decode_token(app.config["SECRET_KEY"], token, expected_scope=security.SCOPE_FACE_PENDING)
    forged, _ = security.issue_token(
        app.config["SECRET_KEY"], scope=security.SCOPE_FACE_PENDING, user_id=2, ttl=60, jti=claims["jti"]
    )
    assert verify(registered, forged).status_code == 401
    assert fake.calls == []


def test_full_happy_path_password_then_face(registered, fake):
    fake.scores = [0.9, 0.8, 0.7]
    token = login(registered).get_json()["face_token"]
    r = verify(registered, token)
    body = r.get_json()
    assert r.status_code == 200 and body["success"] is True
    assert body["user"]["email"] == EMAIL
    assert fake.calls == [(3, (112, 92, 1))]  # 3 references scored against 1 login image
    me = registered.get("/api/auth/me", headers={"Authorization": f"Bearer {body['token']}"})
    assert me.status_code == 200 and me.get_json()["user"]["email"] == EMAIL


def test_scores_are_not_leaked_to_the_client(registered, fake):
    fake.scores = [0.31337, 0.1, 0.1]
    token = login(registered).get_json()["face_token"]
    r = verify(registered, token)
    assert r.status_code == 401 and "0.31337" not in r.get_data(as_text=True)
    assert "debug_scores" not in r.get_json()


def test_rejected_face_gets_no_token(registered, fake):
    fake.scores = [0.99, 0.2, 0.2]  # one lucky match: rule demands 2 of 3
    token = login(registered).get_json()["face_token"]
    r = verify(registered, token)
    body = r.get_json()
    assert r.status_code == 401 and body["error"]["code"] == "face_mismatch"
    assert "token" not in body and body["attempts_remaining"] == 2


def test_mean_condition_is_enforced_end_to_end(registered, fake):
    fake.scores = [0.99, 0.5, 0.0]  # 2 matches but mean < 0.5
    token = login(registered).get_json()["face_token"]
    assert verify(registered, token).status_code == 401


def test_threshold_is_configurable(registered, app, fake):
    fake.scores = [0.6, 0.6, 0.6]
    app.config["FACE_THRESHOLD"] = 0.7
    assert verify(registered, login(registered).get_json()["face_token"]).status_code == 401
    app.config["FACE_THRESHOLD"] = 0.55
    assert verify(registered, login(registered).get_json()["face_token"]).status_code == 200


def test_attempt_limit_then_challenge_is_dead(registered, fake):
    fake.scores = [0.0, 0.0, 0.0]
    token = login(registered).get_json()["face_token"]
    remaining = [verify(registered, token).get_json()["attempts_remaining"] for _ in range(3)]
    assert remaining == [2, 1, 0]
    fake.scores = [0.99, 0.99, 0.99]  # even a perfect face is refused now
    r = verify(registered, token)
    assert r.status_code == 401 and r.get_json()["restart_login"] is True


def test_face_token_is_single_use_after_success(registered, fake):
    token = login(registered).get_json()["face_token"]
    assert verify(registered, token).status_code == 200
    assert verify(registered, token).status_code == 401


def test_expired_face_token_is_refused(registered, app, fake):
    app.config["FACE_TOKEN_TTL"] = -5
    token = login(registered).get_json()["face_token"]
    assert verify(registered, token).status_code == 401
    assert fake.calls == []


def test_invalid_login_image_is_422_and_does_not_burn_an_attempt(registered, fake):
    token = login(registered).get_json()["face_token"]
    assert verify(registered, token, image=b"not an image").status_code == 422
    assert fake.calls == []
    fake.scores = [0.9] * 3
    assert verify(registered, token).status_code == 200  # still has all its attempts


def test_verify_requires_image_field(registered):
    token = login(registered).get_json()["face_token"]
    r = registered.post("/api/auth/verify-face", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 400


def test_events_are_audited_with_scores_server_side(registered, app, fake):
    fake.scores = [0.9, 0.8, 0.7]
    verify(registered, login(registered).get_json()["face_token"])
    con = sqlite3.connect(app.config["DATABASE_PATH"])
    detail, = con.execute("SELECT detail FROM auth_events WHERE event='face_accepted'").fetchone()
    assert json.loads(detail)["scores"] == [0.9, 0.8, 0.7]


# ============================================================ privacy of refs
def test_reference_images_are_encrypted_private_and_unreachable(registered, app):
    refs = app.config["REFS_DIR"]
    files = [os.path.join(d, f) for d, _, fs in os.walk(refs) for f in fs]
    assert len(files) == 3
    for path in files:
        data = open(path, "rb").read()
        assert not data.startswith((b"\x89PNG", b"\xff\xd8")), "reference stored unencrypted"
        if os.name == "posix":
            assert (os.stat(path).st_mode & 0o077) == 0, "file must not be group/world accessible"
    for p in ("/refs", "/instance/refs", "/static/refs", "/api/refs", "/api/auth/refs", "/api/auth/reference"):
        assert registered.get(p).status_code in (404, 405)
    routes = {r.rule for r in app.url_map.iter_rules()}
    assert routes == {"/api/health", "/api/auth/register", "/api/auth/login", "/api/auth/verify-face", "/api/auth/me"}
    # the refs directory is not inside the backend source tree that could be served
    assert app.static_folder is None


@pytest.mark.skipif(os.name != "posix", reason="POSIX permissions")
def test_database_and_keys_are_owner_only(registered, app):
    for path in (app.config["DATABASE_PATH"], os.path.join(app.config["INSTANCE_DIR"], "secret.key"),
                 os.path.join(app.config["INSTANCE_DIR"], "vault.key")):
        assert (os.stat(path).st_mode & 0o077) == 0, path


def test_vault_detects_tampering_and_path_escape(app):
    rel = app.vault.save("owner", 1, b"secret-bytes")
    assert app.vault.load(rel) == b"secret-bytes"
    path = app.vault._safe_path(rel)
    path.write_bytes(path.read_bytes()[:-3] + b"xyz")
    with pytest.raises(ValueError):
        app.vault.load(rel)
    with pytest.raises(ValueError):
        app.vault.load("../../etc/passwd")


def test_tampered_reference_returns_safe_500_not_a_pass(registered, app, fake):
    for d, _, fs in os.walk(app.config["REFS_DIR"]):
        for f in fs:
            os.remove(os.path.join(d, f))
    token = login(registered).get_json()["face_token"]
    r = verify(registered, token)
    assert r.status_code == 500 and "token" not in r.get_json()


# ============================================================== misc hardening
def test_errors_do_not_leak_internals(registered, app):
    app.verifier = None  # force an unexpected exception
    token = login(registered).get_json()["face_token"]
    r = verify(registered, token)
    assert r.status_code == 500
    text = r.get_data(as_text=True)
    assert "Traceback" not in text and "NoneType" not in text


def test_security_headers_and_cors(client, app):
    ok = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    assert ok.headers["Access-Control-Allow-Origin"] == "http://localhost:5173"
    assert ok.headers["Cache-Control"] == "no-store" and ok.headers["X-Content-Type-Options"] == "nosniff"
    evil = client.get("/api/health", headers={"Origin": "https://evil.example"})
    assert "Access-Control-Allow-Origin" not in evil.headers


def test_unknown_route_is_json_404(client):
    r = client.get("/nope")
    assert r.status_code == 404 and r.get_json()["error"]["code"] == "not_found"
