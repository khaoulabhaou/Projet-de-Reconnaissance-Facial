import { useState } from "react";
import { motion } from "framer-motion";
import { ArrowLeft, Fingerprint, ShieldCheck } from "lucide-react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import FaceCapture from "../components/FaceCapture.jsx";
import LoadingAnimation from "../components/LoadingAnimation.jsx";
import LoginForm from "../components/LoginForm.jsx";
import { beginLogin, saveAccessSession, verifyFace } from "../services/authService.js";

export default function Login() {
  const navigate = useNavigate();
  const location = useLocation();
  const [faceToken, setFaceToken] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState(location.state?.notice || "");

  async function handleCredentials(credentials) {
    setSubmitting(true);
    setError("");
    setNotice("");
    try {
      const payload = await beginLogin(credentials);
      setFaceToken(payload.face_token);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "The sign-in request failed.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleFaceCapture(image) {
    setSubmitting(true);
    setError("");
    try {
      const payload = await verifyFace(faceToken, image);
      saveAccessSession(payload.token, payload.expires_in);
      setFaceToken("");
      navigate("/dashboard", { replace: true });
    } catch (requestError) {
      if (requestError?.restartLogin || requestError?.code === "unauthorized" || requestError?.code === "challenge_invalid") {
        setFaceToken("");
        setNotice("That verification session expired or ran out of attempts. Enter your password to start again.");
      } else if (requestError?.code === "face_mismatch" && Number.isInteger(requestError.attemptsRemaining)) {
        setError(
          requestError.attemptsRemaining > 0
            ? `Face verification did not pass. ${requestError.attemptsRemaining} attempt${requestError.attemptsRemaining === 1 ? "" : "s"} remain. Retake the image to try again.`
            : "Face verification did not pass. Start over with your password.",
        );
        if (requestError.attemptsRemaining === 0) setFaceToken("");
      } else {
        setError(requestError instanceof Error ? requestError.message : "Face verification failed.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  function startOver() {
    setFaceToken("");
    setError("");
    setNotice("");
  }

  return (
    <main className="relative min-h-[calc(100vh-150px)] overflow-hidden px-5 py-12 sm:px-8 sm:py-16">
      <div className="absolute -right-24 top-0 -z-10 h-80 w-80 rounded-full bg-blue-200/50 blur-[100px]" />
      <div className="absolute -left-32 bottom-0 -z-10 h-80 w-80 rounded-full bg-violet-200/40 blur-[100px]" />
      <motion.div initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} className="mx-auto max-w-2xl">
        <Link to="/" className="mb-7 inline-flex items-center gap-2 text-sm font-semibold text-slate-500 transition hover:text-blue-700">
          <ArrowLeft size={16} /> Back to home
        </Link>
        <section className="rounded-[28px] border border-white bg-white/90 p-6 shadow-card backdrop-blur-xl sm:p-9">
          <div className="mb-7 grid h-12 w-12 place-items-center rounded-2xl bg-gradient-to-br from-blue-600 to-violet-600 text-white shadow-lg shadow-blue-500/20">
            <Fingerprint size={24} />
          </div>
          <p className="text-xs font-bold uppercase tracking-[0.17em] text-blue-600">
            {faceToken ? "Step 2 of 2" : "Step 1 of 2"}
          </p>
          <h1 className="font-display mt-2 text-3xl font-extrabold tracking-tight text-slate-950">
            {faceToken ? "Verify your face" : "Sign in to your account"}
          </h1>
          <p className="mt-2 mb-7 text-sm leading-6 text-slate-500">
            {faceToken
              ? "Your password was accepted. Capture one face image to complete sign-in."
              : "Enter your email and password. A face check is required before an account session is created."}
          </p>

          {notice && (
            <div role="status" className="mb-5 rounded-xl border border-blue-100 bg-blue-50 px-4 py-3 text-sm leading-5 text-blue-800">
              {notice}
            </div>
          )}

          {faceToken ? (
            <div className="space-y-4">
              <FaceCapture title="Face verification capture" onCapture={handleFaceCapture} disabled={submitting} />
              {submitting && <LoadingAnimation label="Verifying your face with the account references…" />}
              {error && (
                <div role="alert" className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm leading-5 text-red-800">
                  {error}
                </div>
              )}
              <button type="button" onClick={startOver} disabled={submitting} className="text-sm font-semibold text-slate-500 hover:text-blue-700 disabled:opacity-50">
                Use a different password sign-in
              </button>
            </div>
          ) : (
            <LoginForm onSubmit={handleCredentials} submitting={submitting} error={error} />
          )}

          <div className="mt-7 flex items-center justify-center gap-2 border-t border-slate-100 pt-5 text-xs text-slate-400">
            <ShieldCheck size={15} className="text-emerald-600" />
            {faceToken ? "The temporary face token is not an authenticated session." : "Passwords are hashed by the backend and never stored in plaintext."}
          </div>
        </section>
        <p className="mt-6 text-center text-sm text-slate-500">
          New to FaceSecure? <Link to="/register" className="font-semibold text-blue-700 hover:text-blue-800">Create an account</Link>
        </p>
      </motion.div>
    </main>
  );
}
