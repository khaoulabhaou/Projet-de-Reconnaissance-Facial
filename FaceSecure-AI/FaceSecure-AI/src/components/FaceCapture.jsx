import { useEffect, useRef, useState } from "react";
import { Camera, RotateCcw } from "lucide-react";
import useCamera from "../hooks/useCamera.js";
import { capturePortraitFrame } from "../utils/captureImage.js";
import CameraPreview from "./CameraPreview.jsx";

export default function FaceCapture({ title = "Capture your face", onCapture, disabled = false }) {
  const { stream, status, error, start, stop, setError } = useCamera();
  const videoRef = useRef(null);
  const [previewUrl, setPreviewUrl] = useState("");

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  async function handleCapture() {
    try {
      const image = await capturePortraitFrame(videoRef.current);
      setPreviewUrl(URL.createObjectURL(image));
      stop();
      onCapture(image);
    } catch (captureError) {
      setError(captureError instanceof Error ? captureError.message : "The face image could not be captured.");
    }
  }

  function handleRetake() {
    setPreviewUrl("");
    setError("");
    start();
  }

  return (
    <div className="space-y-3">
      <CameraPreview
        title={title}
        stream={stream}
        videoRef={videoRef}
        status={status}
        capturedUrl={previewUrl}
        error={error}
        onActivate={start}
        onStop={stop}
        onRestart={() => {
          stop();
          setPreviewUrl("");
          start();
        }}
        onCapture={handleCapture}
        disabled={disabled}
      />
      {error && (
        <p role="alert" className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm leading-5 text-red-800">
          {error}
        </p>
      )}
      {previewUrl && (
        <button
          type="button"
          onClick={handleRetake}
          disabled={disabled}
          className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:cursor-wait disabled:opacity-50"
        >
          <RotateCcw size={15} /> Retake capture
        </button>
      )}
      {!stream && !previewUrl && !error && (
        <p className="flex items-center gap-2 text-xs leading-5 text-slate-500">
          <Camera size={14} className="shrink-0 text-blue-600" />
          The guide marks the centered portrait crop sent to the backend. No liveness detection is performed.
        </p>
      )}
    </div>
  );
}
