# FaceSecure AI

FaceSecure AI is a React/Vite frontend and Flask API for account registration with three face references and two-step sign-in (password, then 1:1 face verification). It uses the existing FEI-trained Siamese CNN; it does not retrain or change the model.

## Run locally

From the frontend project root, start the Flask API in one terminal:

```powershell
cd backend
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

   The API listens on `http://127.0.0.1:5000`. The first run creates its SQLite database, signing key, encryption key, and private reference-image directory under `backend/instance/`.

In a second terminal, still at the frontend project root, start the frontend:

```powershell
Copy-Item .env.example .env
npm install
npm run dev
```

The backend requirements list Python 3.13 as the tested runtime. The development frontend runs at `http://localhost:5173`. Camera permission is requested only after the user activates the camera. For production, use HTTPS and set `FACESECURE_SECRET_KEY` and `FACESECURE_ENCRYPTION_KEY` as documented in `backend/.env.example`.

## Authentication flow

- Registration sends `full_name`, `email`, `password`, and exactly three separately captured `images` to `POST /api/auth/register`.
- Password sign-in sends JSON to `POST /api/auth/login` and receives a short-lived `face_token`.
- Face verification posts one capture to `POST /api/auth/verify-face` with that token as a Bearer credential. Only a successful verification returns an access token.
- The access token is kept in tab-scoped `sessionStorage` and is checked with `GET /api/auth/me` before the dashboard is shown. The temporary face token is kept only in component memory.

Configure the API origin with `VITE_API_URL`. The backend CORS defaults permit `http://localhost:5173` and `http://127.0.0.1:5173`. API errors are displayed to the user; the frontend does not simulate authentication or recognition results.

## Image preprocessing and limitations

The camera preview shows the same centered portrait crop used for both enrollment and login. Landscape camera frames are cropped to the model's `92:112` aspect ratio instead of being squeezed into portrait dimensions. The browser uploads this crop as JPEG; the backend performs grayscale conversion, resizing to `(112, 92)`, and normalization to `[0, 1]`.

The available FEI notebook preprocessing converts to grayscale and directly resizes the source image to `(92, 112)` without a crop. Therefore, the frontend's portrait crop is consistent across enrollment and login and meets the existing API's upload contract, but it differs from the training preprocessing and must be validated on held-out FEI images before relying on model scores.

The backend's default face threshold (`0.5`) and decision rule are configurable but uncalibrated. No FEI calibration set is included here, and webcam accuracy is unverified. There is no liveness detection; a photo or screen replay may pass if the face rule accepts it. This is a prototype and should not be used as a production security factor until the model and threshold are properly validated.

The archived backend's test suite is in `backend/tests/`. Run it from `backend/` with `python -m pytest -q` after installing the backend dependencies.
