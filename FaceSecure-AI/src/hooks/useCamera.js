import { useCallback, useEffect, useRef, useState } from "react";

function getCameraError(error) {
  if (error?.name === "NotAllowedError" || error?.name === "PermissionDeniedError") {
    return "Camera permission was denied. Allow camera access in your browser settings, then try again.";
  }
  if (error?.name === "NotFoundError" || error?.name === "DevicesNotFoundError") {
    return "No camera was found. Connect a camera and try again.";
  }
  if (error?.name === "NotReadableError" || error?.name === "TrackStartError") {
    return "The camera is already in use or could not be started. Close other camera apps and try again.";
  }
  if (error?.name === "OverconstrainedError") {
    return "The camera does not support the requested video settings.";
  }
  return error?.message || "The camera could not be started. Check browser support and camera permissions.";
}

export default function useCamera() {
  const [stream, setStream] = useState(null);
  const [status, setStatus] = useState("inactive");
  const [error, setError] = useState("");
  const streamRef = useRef(null);
  const mountedRef = useRef(true);

  const stop = useCallback(() => {
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
    if (mountedRef.current) {
      setStream(null);
      setStatus("inactive");
    }
  }, []);

  const start = useCallback(async () => {
    setError("");
    if (!navigator.mediaDevices?.getUserMedia) {
      setStatus("error");
      setError("This browser does not support camera access. Use a modern browser over HTTPS or localhost.");
      return;
    }

    stop();
    setStatus("requesting");
    try {
      const nextStream = await navigator.mediaDevices.getUserMedia({
        video: {
          facingMode: "user",
          width: { ideal: 1280 },
          height: { ideal: 720 },
        },
        audio: false,
      });

      if (!mountedRef.current) {
        nextStream.getTracks().forEach((track) => track.stop());
        return;
      }

      streamRef.current = nextStream;
      setStream(nextStream);
      setStatus("active");
    } catch (cameraError) {
      if (!mountedRef.current) return;
      setStatus("error");
      setError(getCameraError(cameraError));
    }
  }, [stop]);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
      streamRef.current?.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    };
  }, []);

  return { stream, status, error, start, stop, setError };
}
