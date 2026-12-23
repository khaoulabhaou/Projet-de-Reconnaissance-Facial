# FaceSecure-AI backend

Flask API that registers an account with **3 reference face images** and signs in with
**email + password, then 1:1 face verification** using your existing Siamese CNN
(`siamese_cnn_fei.keras`). The model is never retrained or modified.

## Run it

```bash
cd backend
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q                                      # 84 tests, ~15 s
python app.py                                            # http://127.0.0.1:5000
```

Production: `gunicorn -w 1 -b 127.0.0.1:5000 "app:create_app()"` (Windows: `waitress-serve --call app:create_app`).
Use **one worker** unless you move the rate limiter to a shared store; each worker loads its own copy of the model.
Serve over HTTPS and set `FACESECURE_SECRET_KEY` and `FACESECURE_ENCRYPTION_KEY` (see `.env.example`).

The model file must be at `backend/siamese_cnn_fei.keras` (or set `FACESECURE_MODEL_PATH`).

## Login flow (why a face alone can never log anyone in)

```
POST /api/auth/login        {email, password}            -> {face_token}   (proves PASSWORD only)
POST /api/auth/verify-face  Bearer face_token + image    -> {token}        (only after the face rule passes)
GET  /api/auth/me           Bearer token                 -> {user}
```

* `face_token` (5 min, single use, max 3 face attempts) is accepted by `/verify-face` and **nothing else**;
  `/me` rejects it. An `access` token is minted only by `/verify-face` on success.
* `/verify-face` without a valid `face_token` returns 401 **before the model runs**.
* Wrong password and unknown e-mail give identical responses; 5 failures lock the e-mail for 15 min.
* Scores are written to the server-side audit table (`auth_events`) but **never returned** to the client
  (`FACESECURE_EXPOSE_SCORES=1` is for debugging only).

### Decision rule
The login image is compared with each of the 3 references separately. Accept if and only if
**at least 2 of 3 scores >= threshold AND the mean score >= threshold**. Threshold, minimum matches and mean threshold are
configurable (`FACESECURE_FACE_THRESHOLD`, `_FACE_MIN_MATCHES`, `_FACE_MEAN_THRESHOLD`).

> **The default threshold 0.5 is NOT calibrated.** Run `python calibrate.py <labelled dataset>` before relying on it.
> In a smoke test, unrelated random-noise images scored about 0.63 against each other and passed at 0.5.

## Registration
`POST /api/auth/register` (multipart): `email`, `password` (8-128 chars), `full_name` (optional), `images` x 3.
Exactly 3 separate captures are required; duplicates are rejected. Optional
`FACESECURE_ENROLL_CONSISTENCY_THRESHOLD` rejects enrolments whose 3 photos do not look like the same person
(leave it off until calibrated).

## Image handling (identical for registration, login and calibration)
Uploads must be JPEG/PNG (magic bytes + Pillow), <= 2 MB, <= 16 MP, >= 92x112, aspect about 92:112 (+-10 %), and not blank.
Then: grayscale -> resize to **width 92 x height 112** -> float32 / 255 -> `(112, 92, 1)`.
The **frontend must send a portrait face crop**; the backend rejects landscape webcam frames rather than squashing them.

## Private storage of reference images
* Stored as lossless grayscale PNG, **encrypted at rest (Fernet)** in `instance/refs/<random-id>/` with random file names,
  directory `0700`, files `0600`. The database holds only relative paths.
* Flask has no static route and no endpoint returns a reference image.
* Passwords: scrypt with per-password salt. Database and key files are `0600`.
* Back up `instance/` **and** the keys together; without `vault.key` the references are unrecoverable.

## Model loading
Default `MODEL_LOAD_MODE=weights`: the identical architecture is rebuilt in `model_service.py` and only the trained weights
are read from the `.keras` file, so nothing inside the file is executed. The saved model contains a `Lambda` layer
(`tf.abs(x[0] - x[1])`, the L1 distance), which Keras can only deserialise with `safe_mode=False` (running code stored in
the file). `tests/test_model_service.py` proves both loaders give bit-identical predictions. `MODEL_LOAD_MODE=full`
uses Keras' own loader for trusted files.

## Calibration
```bash
python calibrate.py path/to/dataset --compare-interpolation --target-far 0.01
```
Dataset layout: `dataset/<person>/<images>`. Use **held-out** images or people the model was not trained on. It reports
pair AUC/EER, flags an inverted or non-discriminative model, simulates real 3-reference logins to sweep FAR/FRR for the
2-of-3 rule, and prints the `FACESECURE_*` values to use.

## Known limitations
* **No liveness detection.** A printed photo or screen replay of the user can pass. Treat the face as a second factor
  on top of the password, not a replacement for it.
* Accuracy is unproven until calibrated on real data; webcam images may differ from the training set.
* Rate limiting is per process; lockout is per e-mail (an attacker can lock a victim out for 15 min).
* JWT sessions are stateless; there is no server-side logout or revocation yet.
