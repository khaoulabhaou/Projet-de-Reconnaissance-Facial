# FaceSecure AI

A responsive React frontend for opt-in camera capture and future facial-authentication integration. The app does not implement a recognition model or authentication backend, and it never invents identities or results.

## Technologies

- React and Vite
- Tailwind CSS
- React Router
- Lucide React
- Framer Motion
- MediaDevices API and Canvas API

## Installation

```bash
npm install
npm run dev
```

Vite prints the local development URL after startup. Camera access generally requires HTTPS or `localhost`; grant permission only when prompted by the Activate camera button.

## Project structure

```text
src/
  components/   Shared navigation, cards, camera, status and form UI
  hooks/        Camera lifecycle hook
  pages/        Home, login, recognition and not-found routes
  services/     Future recognition API client
  utils/        Form validation
```

## Camera and privacy

The browser requests camera permission only after the user activates the camera. The preview is mirrored locally. Capture creates a temporary JPEG Blob; it is not saved to local storage or uploaded automatically. The stream is stopped when stopped by the user, after confirming a capture, or when the component unmounts. The temporary preview URL is revoked when the image is discarded or the page is left.

Only **Confirm & recognize** sends the image. If no backend URL is configured, the app explains that recognition is unavailable without sending the image. Camera APIs require a supported browser and a secure context (HTTPS or localhost).

## Future CNN backend integration

Copy `.env.example` to `.env` and set `VITE_API_URL` to the backend origin. The service posts the confirmed JPEG as `multipart/form-data` in the `image` field to `POST {VITE_API_URL}/recognize`. Adjust that endpoint or field in `src/services/recognitionService.js` to match the backend contract.

Expected JSON response:

```json
{
  "success": true,
  "recognized": true,
  "identity": "person_name",
  "confidence": 0.95
}
```

The app validates the response and shows identity and confidence only when returned by the real service. Configure the backend to handle CORS for the frontend origin. `VITE_API_URL` is public client-side configuration, not a place for secrets.

Email/password sign-in is a validated UI placeholder and does not transmit credentials or claim a successful login.
