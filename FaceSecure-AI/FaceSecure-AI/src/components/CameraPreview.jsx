import { motion } from "framer-motion";
import { Camera, CameraOff, RefreshCw, Shield, Square, Video } from "lucide-react";
import { useEffect } from "react";
import StatusIndicator from "./StatusIndicator.jsx";

export default function CameraPreview({
  title = "Camera preview",
  stream,
  videoRef,
  status,
  capturedUrl,
  error,
  onActivate,
  onStop,
  onRestart,
  onCapture,
  disabled = false,
}) {
  useEffect(() => {
    if (videoRef.current && stream) {
      videoRef.current.srcObject = stream;
    }
  }, [stream, videoRef]);

  const cameraActive = Boolean(stream);

  return (
    <section className="overflow-hidden rounded-[28px] border border-slate-200 bg-white shadow-card">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 px-5 py-4 sm:px-6">
        <div>
          <h2 className="font-display font-bold text-slate-900">{title}</h2>
          <p className="mt-0.5 text-xs text-slate-500">Center your face inside the portrait capture guide.</p>
        </div>
        <StatusIndicator status={error ? "error" : capturedUrl ? "ready" : status} />
      </div>

      <div className="relative aspect-[4/3] min-h-[280px] overflow-hidden bg-slate-950 sm:aspect-video">
        {capturedUrl ? (
          <img src={capturedUrl} alt="Captured camera frame preview" className="h-full w-full object-contain" />
        ) : cameraActive ? (
          <>
            <video
              ref={videoRef}
              autoPlay
              muted
              playsInline
              aria-label="Live camera preview"
              className="h-full w-full object-cover"
            />
            <div className="pointer-events-none absolute inset-0 grid place-items-center bg-slate-950/10">
              <div className="camera-frame relative aspect-[92/112] h-[72%] max-w-[250px] border border-white/75 shadow-[0_0_0_999px_rgba(15,23,42,0.2)]">
                <span className="absolute -left-1 -top-1 h-7 w-7 rounded-tl-2xl border-l-2 border-t-2 border-cyan-300" />
                <span className="absolute -right-1 -top-1 h-7 w-7 rounded-tr-2xl border-r-2 border-t-2 border-cyan-300" />
                <span className="absolute -bottom-1 -left-1 h-7 w-7 rounded-bl-2xl border-b-2 border-l-2 border-cyan-300" />
                <span className="absolute -bottom-1 -right-1 h-7 w-7 rounded-br-2xl border-b-2 border-r-2 border-cyan-300" />
                <motion.div className="scan-line absolute left-2 right-2 h-px bg-cyan-300 shadow-[0_0_12px_2px_rgba(103,232,249,0.8)]" />
              </div>
            </div>
            <div className="absolute left-4 top-4 flex items-center gap-2 rounded-full bg-slate-950/55 px-3 py-1.5 text-xs font-medium text-white backdrop-blur">
              <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-emerald-400" />
              LIVE PREVIEW
            </div>
          </>
        ) : (
          <div className="absolute inset-0 flex flex-col items-center justify-center px-6 text-center">
            <div className="relative mb-5 grid h-20 w-20 place-items-center rounded-[28px] border border-white/10 bg-white/[0.07] text-blue-300">
              <Camera size={34} strokeWidth={1.4} />
              <span className="absolute -right-1 -top-1 h-5 w-5 rounded-full border-4 border-slate-950 bg-slate-500" />
            </div>
            <p className="font-display text-lg font-bold text-white">Camera is not active</p>
            <p className="mt-1 max-w-xs text-sm text-slate-400">Allow camera access to start a private, live preview.</p>
            {status === "requesting" ? (
              <div className="mt-5 flex items-center gap-2 text-sm text-blue-200">
                <RefreshCw size={16} className="animate-spin" /> Waiting for permission…
              </div>
            ) : (
              <button
                type="button"
                onClick={onActivate}
                disabled={disabled}
                className="mt-5 inline-flex items-center gap-2 rounded-xl bg-white px-4 py-2.5 text-sm font-semibold text-slate-900 transition hover:bg-blue-50"
              >
                <Video size={16} /> Activate camera
              </button>
            )}
          </div>
        )}
      </div>

      <div className="flex flex-col gap-3 p-5 sm:flex-row sm:items-center sm:justify-between sm:px-6">
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <Shield size={15} className="shrink-0 text-emerald-600" />
          Camera access is requested only when you activate it.
        </div>
        {cameraActive && !capturedUrl && (
          <div className="flex gap-2">
            <button
              type="button"
              onClick={onRestart}
              disabled={disabled}
              className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-50"
            >
              <RefreshCw size={15} /> Restart
            </button>
            <button
              type="button"
              onClick={onStop}
              disabled={disabled}
              className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm font-semibold text-slate-700 transition hover:border-red-200 hover:text-red-600"
            >
              <Square size={14} /> Stop
            </button>
            <button
              type="button"
              onClick={onCapture}
              disabled={disabled}
              className="inline-flex items-center justify-center gap-2 rounded-xl bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white shadow-lg shadow-blue-600/20 transition hover:bg-blue-700"
            >
              <Camera size={16} /> Capture face
            </button>
          </div>
        )}
        {!cameraActive && error && (
          <span className="inline-flex items-center gap-1.5 text-xs font-medium text-red-600">
            <CameraOff size={14} /> Camera unavailable
          </span>
        )}
      </div>
    </section>
  );
}
