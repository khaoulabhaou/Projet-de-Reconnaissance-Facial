import { useEffect, useRef, useState } from "react";
import { motion } from "framer-motion";
import { ArrowLeft, Camera, Check, LockKeyhole, ShieldCheck, Upload } from "lucide-react";
import { Link } from "react-router-dom";
import CameraPreview from "../components/CameraPreview.jsx";
import FaceScanner from "../components/FaceScanner.jsx";
import LoadingAnimation from "../components/LoadingAnimation.jsx";
import StatusIndicator from "../components/StatusIndicator.jsx";
import useCamera from "../hooks/useCamera.js";
import { recognizeFace } from "../services/recognitionService.js";

const steps = [
  { number: "1", label: "Activate camera" },
  { number: "2", label: "Capture a frame" },
  { number: "3", label: "Confirm & send" },
];

export default function FaceRecognition() {
  const { stream, status, error: cameraError, start, stop, setError } = useCamera();
  const videoRef = useRef(null);
  const [captured, setCaptured] = useState(null);
  const [capturedUrl, setCapturedUrl] = useState("");
  const [result, setResult] = useState(null);
  const [requestError, setRequestError] = useState("");
  const [processing, setProcessing] = useState(false);

  useEffect(() => {
    return () => {
      if (capturedUrl) URL.revokeObjectURL(capturedUrl);
    };
  }, [capturedUrl]);

  function clearCapture() {
    setCaptured(null);
    setCapturedUrl("");
    setResult(null);
    setRequestError("");
    setError("");
  }

  function handleStop() {
    stop();
    clearCapture();
  }

  async function handleCapture() {
    const video = videoRef.current;
    if (!video || !video.videoWidth || !video.videoHeight) {
      setError("The camera is still starting. Wait for the live preview, then capture again.");
      return;
    }

    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const context = canvas.getContext("2d");
    if (!context) {
      setError("This browser could not prepare the captured image. Try another browser.");
      return;
    }
    context.translate(canvas.width, 0);
    context.scale(-1, 1);
    context.drawImage(video, 0, 0, canvas.width, canvas.height);

    const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.92));
    if (!blob) {
      setError("The captured frame could not be converted to an image. Please try again.");
      return;
    }

    setCaptured(blob);
    setCapturedUrl(URL.createObjectURL(blob));
    setResult(null);
    setRequestError("");
  }

  async function handleRecognize() {
    if (!captured) return;
    setProcessing(true);
    setResult(null);
    setRequestError("");
    stop();
    try {
      setResult(await recognizeFace(captured));
    } catch (error) {
      setRequestError(error instanceof Error ? error.message : "The recognition request failed.");
    } finally {
      setProcessing(false);
    }
  }

  function handleRetake() {
    clearCapture();
    if (!stream) start();
  }

  function handleTryAgain() {
    clearCapture();
    start();
  }

  const indicatorStatus = processing ? "processing" : result ? "result" : cameraError || requestError ? "error" : captured ? "ready" : status;

  return (
    <main className="relative min-h-[calc(100vh-150px)] overflow-hidden px-5 py-10 sm:px-8 sm:py-14">
      <div className="absolute -right-36 top-20 -z-10 h-96 w-96 rounded-full bg-blue-100/70 blur-[110px]" />
      <div className="absolute -left-40 bottom-0 -z-10 h-96 w-96 rounded-full bg-violet-100/60 blur-[110px]" />
      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="mx-auto max-w-6xl">
        <Link to="/" className="mb-7 inline-flex items-center gap-2 text-sm font-semibold text-slate-500 transition hover:text-blue-700">
          <ArrowLeft size={16} /> Back to home
        </Link>
        <div className="mb-8 flex flex-col justify-between gap-5 lg:flex-row lg:items-end">
          <div>
            <div className="mb-3 inline-flex items-center gap-2 rounded-full border border-violet-100 bg-white/70 px-3 py-1.5 text-xs font-semibold text-violet-700">
              <LockKeyhole size={13} /> Private by design
            </div>
            <h1 className="font-display text-3xl font-extrabold tracking-tight text-slate-950 sm:text-4xl">Facial Recognition</h1>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-500 sm:text-base">
              Position yourself in front of the camera to capture an image for secure authentication.
            </p>
          </div>
          <StatusIndicator status={indicatorStatus} />
        </div>

        <div className="grid gap-6 lg:grid-cols-[minmax(0,1.55fr)_minmax(280px,0.8fr)]">
          <div className="space-y-4">
            <CameraPreview
              stream={stream}
              videoRef={videoRef}
              status={status}
              capturedUrl={capturedUrl}
              error={cameraError}
              onActivate={start}
              onStop={handleStop}
              onRestart={() => { stop(); clearCapture(); start(); }}
              onCapture={handleCapture}
            />

            {captured && (
              <motion.section initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
                <div className="flex items-start gap-3">
                  <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-blue-50 text-blue-600"><Check size={18} /></span>
                  <div>
                    <h2 className="font-semibold text-slate-900">Image ready for review</h2>
                    <p className="mt-1 text-sm leading-5 text-slate-500">Your frame has not been uploaded. Confirm below to send it to the configured recognition API.</p>
                  </div>
                </div>
                <div className="mt-5 flex flex-col gap-2 sm:flex-row">
                  <button type="button" onClick={handleRetake} disabled={processing} className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 px-4 py-3 text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-50">
                    <Camera size={16} /> Retake photo
                  </button>
                  <button type="button" onClick={handleRecognize} disabled={processing} className="inline-flex flex-1 items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-blue-600 to-violet-600 px-4 py-3 text-sm font-semibold text-white shadow-lg shadow-blue-500/20 hover:from-blue-700 hover:to-violet-700 disabled:cursor-wait disabled:opacity-70">
                    <Upload size={16} /> Confirm & recognize
                  </button>
                </div>
              </motion.section>
            )}

            {processing && <div className="rounded-2xl border border-violet-100 bg-white px-5 py-4"><LoadingAnimation label="Sending your confirmed image…" /></div>}

            <FaceScanner
              result={result}
              cameraError={cameraError}
              requestError={requestError}
              onRetake={handleRetake}
              onRetry={handleTryAgain}
              onRetryRequest={handleRecognize}
            />
          </div>

          <aside className="space-y-4">
            <section className="rounded-3xl border border-slate-200 bg-white p-5 shadow-card sm:p-6">
              <h2 className="font-display text-base font-bold text-slate-900">Your verification flow</h2>
              <div className="mt-5 space-y-4">
                {steps.map((step, index) => {
                  const done = index === 0 ? Boolean(stream || captured) : index === 1 ? Boolean(captured) : Boolean(result);
                  const active = index === 0 ? !stream && !captured : index === 1 ? Boolean(stream) && !captured : Boolean(captured) && !result;
                  return (
                    <div key={step.number} className="flex items-center gap-3">
                      <span className={`grid h-8 w-8 shrink-0 place-items-center rounded-full text-xs font-bold ${done ? "bg-emerald-100 text-emerald-700" : active ? "bg-blue-600 text-white" : "bg-slate-100 text-slate-400"}`}>
                        {done ? <Check size={15} /> : step.number}
                      </span>
                      <span className={`text-sm font-medium ${active || done ? "text-slate-800" : "text-slate-400"}`}>{step.label}</span>
                    </div>
                  );
                })}
              </div>
              <div className="mt-6 rounded-2xl bg-slate-50 p-4">
                <div className="flex items-center gap-2 text-xs font-semibold text-slate-700"><ShieldCheck size={15} className="text-emerald-600" /> Your privacy matters</div>
                <p className="mt-2 text-xs leading-5 text-slate-500">Camera access starts only after your click. We never store images; transmission happens only when you confirm.</p>
              </div>
            </section>

            <section className="rounded-3xl border border-blue-100 bg-gradient-to-br from-blue-50 to-violet-50 p-5 sm:p-6">
              <h2 className="font-display text-sm font-bold text-slate-900">Recognition not connected?</h2>
              <p className="mt-2 text-xs leading-5 text-slate-600">Camera preview and capture work independently. Configure VITE_API_URL when your CNN backend is ready.</p>
              <div className="mt-4 rounded-lg border border-white/80 bg-white/70 px-3 py-2 font-mono text-[11px] text-slate-600">POST /recognize · multipart/form-data</div>
            </section>
          </aside>
        </div>
      </motion.div>
    </main>
  );
}
