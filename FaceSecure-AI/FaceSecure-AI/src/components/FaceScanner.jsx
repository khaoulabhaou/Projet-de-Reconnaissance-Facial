import { AnimatePresence, motion } from "framer-motion";
import { AlertTriangle, CheckCircle2, RotateCcw, ShieldCheck, XCircle } from "lucide-react";
import { Link } from "react-router-dom";

export default function FaceScanner({ result, cameraError, requestError, onRetake, onRetry, onRetryRequest }) {
  return (
    <AnimatePresence mode="wait">
      {cameraError && (
        <motion.div
          key="camera-error"
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -8 }}
          role="alert"
          className="flex gap-3 rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-900"
        >
          <AlertTriangle size={19} className="mt-0.5 shrink-0 text-red-600" />
          <div>
            <p className="font-semibold">Camera needs attention</p>
            <p className="mt-1 leading-5 text-red-800">{cameraError}</p>
          </div>
        </motion.div>
      )}

      {requestError && (
        <motion.div
          key="request-error"
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -8 }}
          role="alert"
          className="flex flex-col gap-3 rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-900 sm:flex-row sm:items-center sm:justify-between"
        >
          <div className="flex gap-3">
            <AlertTriangle size={19} className="mt-0.5 shrink-0 text-red-600" />
            <div>
              <p className="font-semibold">Recognition request failed</p>
              <p className="mt-1 leading-5 text-red-800">{requestError}</p>
            </div>
          </div>
          <button type="button" onClick={onRetryRequest} className="ml-8 w-fit shrink-0 rounded-lg border border-red-200 bg-white px-3 py-2 text-sm font-semibold text-red-700 hover:bg-red-100 sm:ml-0">
            Retry request
          </button>
        </motion.div>
      )}

      {result?.status === "unconfigured" && (
        <motion.div
          key="unconfigured"
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0 }}
          className="rounded-2xl border border-blue-200 bg-blue-50 p-5"
        >
          <div className="flex gap-3">
            <ShieldCheck size={20} className="mt-0.5 shrink-0 text-blue-700" />
            <div>
              <h3 className="font-semibold text-blue-950">Recognition service is not connected yet.</h3>
              <p className="mt-1 text-sm leading-6 text-blue-900/80">
                Your image was not sent anywhere. Connect the future CNN recognition API with VITE_API_URL to enable identity verification.
              </p>
            </div>
          </div>
          <button type="button" onClick={onRetake} className="mt-4 inline-flex items-center gap-2 rounded-lg border border-blue-200 bg-white px-3.5 py-2 text-sm font-semibold text-blue-800 hover:bg-blue-100">
            <RotateCcw size={15} /> Retake photo
          </button>
        </motion.div>
      )}

      {result?.status === "response" && result.recognized && (
        <motion.div
          key="recognized"
          initial={{ opacity: 0, scale: 0.98 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0 }}
          className="rounded-2xl border border-emerald-200 bg-emerald-50 p-5"
        >
          <div className="flex items-start gap-3">
            <CheckCircle2 size={22} className="mt-0.5 shrink-0 text-emerald-600" />
            <div>
              <h3 className="font-display text-lg font-bold text-emerald-950">Identity Verified</h3>
              <p className="mt-1 text-sm text-emerald-900">Recognized identity: <strong>{result.identity}</strong></p>
              {typeof result.confidence === "number" && (
                <p className="mt-1 text-sm text-emerald-800">Confidence: {(result.confidence * 100).toFixed(1)}%</p>
              )}
            </div>
          </div>
          <p className="mt-4 text-xs text-emerald-800">Identity verification is not connected to an account session yet.</p>
          <Link to="/" className="mt-4 inline-flex items-center justify-center rounded-lg bg-emerald-700 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-800">
            Continue
          </Link>
        </motion.div>
      )}

      {result?.status === "response" && !result.recognized && (
        <motion.div
          key="not-recognized"
          initial={{ opacity: 0, scale: 0.98 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0 }}
          className="rounded-2xl border border-red-200 bg-red-50 p-5"
        >
          <div className="flex items-start gap-3">
            <XCircle size={22} className="mt-0.5 shrink-0 text-red-600" />
            <div>
              <h3 className="font-display text-lg font-bold text-red-950">Face Not Recognized</h3>
              <p className="mt-1 text-sm text-red-800">The connected recognition service could not verify this image.</p>
            </div>
          </div>
          <button type="button" onClick={onRetry} className="mt-4 inline-flex items-center gap-2 rounded-lg border border-red-200 bg-white px-3.5 py-2 text-sm font-semibold text-red-700 hover:bg-red-100">
            <RotateCcw size={15} /> Try again
          </button>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
