import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { ArrowLeft, Check, Fingerprint, ShieldCheck } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import FaceCapture from "../components/FaceCapture.jsx";
import LoadingAnimation from "../components/LoadingAnimation.jsx";
import { registerAccount } from "../services/authService.js";
import { validateRegistration } from "../utils/validation.js";

const EMPTY_IMAGES = [null, null, null];

export default function Register() {
  const navigate = useNavigate();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [images, setImages] = useState(EMPTY_IMAGES);
  const [activeSlot, setActiveSlot] = useState(0);
  const [previewUrls, setPreviewUrls] = useState([]);
  const [fieldErrors, setFieldErrors] = useState({});
  const [requestError, setRequestError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    const urls = images.map((image) => (image ? URL.createObjectURL(image) : ""));
    setPreviewUrls(urls);
    return () => urls.forEach((url) => url && URL.revokeObjectURL(url));
  }, [images]);

  function handleCapture(image) {
    const updatedImages = [...images];
    updatedImages[activeSlot] = image;
    setImages(updatedImages);
    setFieldErrors((current) => ({ ...current, images: undefined }));
    setRequestError("");
    const nextEmptySlot = updatedImages.findIndex((entry) => !entry);
    setActiveSlot(nextEmptySlot === -1 ? null : nextEmptySlot);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    const nextErrors = validateRegistration({ fullName, email, password, confirmPassword });
    if (images.some((image) => !image)) nextErrors.images = "Capture all three face images before submitting.";
    setFieldErrors(nextErrors);
    setRequestError("");
    if (Object.keys(nextErrors).length > 0) return;

    setSubmitting(true);
    try {
      await registerAccount({ fullName, email, password, images });
      navigate("/login", {
        replace: true,
        state: { notice: "Your account was created. Sign in with your password and then complete face verification." },
      });
    } catch (error) {
      setRequestError(error instanceof Error ? error.message : "Registration failed.");
      if (error?.fields) {
        const fields = { ...error.fields };
        if (fields.full_name) {
          fields.fullName = fields.full_name;
          delete fields.full_name;
        }
        setFieldErrors((current) => ({ ...current, ...fields }));
      }
    } finally {
      setSubmitting(false);
    }
  }

  const capturedCount = images.filter(Boolean).length;

  return (
    <main className="relative min-h-[calc(100vh-150px)] overflow-hidden px-5 py-10 sm:px-8 sm:py-14">
      <div className="absolute -right-24 top-0 -z-10 h-80 w-80 rounded-full bg-blue-200/50 blur-[100px]" />
      <div className="absolute -left-32 bottom-0 -z-10 h-80 w-80 rounded-full bg-violet-200/40 blur-[100px]" />
      <motion.div initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} className="mx-auto max-w-5xl">
        <Link to="/" className="mb-7 inline-flex items-center gap-2 text-sm font-semibold text-slate-500 transition hover:text-blue-700">
          <ArrowLeft size={16} /> Back to home
        </Link>
        <section className="rounded-[28px] border border-white bg-white/90 p-6 shadow-card backdrop-blur-xl sm:p-9">
          <div className="mb-7 grid h-12 w-12 place-items-center rounded-2xl bg-gradient-to-br from-blue-600 to-violet-600 text-white shadow-lg shadow-blue-500/20">
            <Fingerprint size={24} />
          </div>
          <p className="text-xs font-bold uppercase tracking-[0.17em] text-blue-600">Create your account</p>
          <h1 className="font-display mt-2 text-3xl font-extrabold tracking-tight text-slate-950">Register with FaceSecure</h1>
          <p className="mt-2 mb-8 max-w-2xl text-sm leading-6 text-slate-500">
            Add your account details, then capture three separate reference images. They are sent only when you submit registration.
          </p>

          <form onSubmit={handleSubmit} noValidate className="grid gap-8 lg:grid-cols-[minmax(0,0.82fr)_minmax(0,1.18fr)]">
            <div className="space-y-5">
              <div>
                <label htmlFor="full-name" className="mb-2 block text-sm font-semibold text-slate-700">Full name</label>
                <input id="full-name" name="full_name" autoComplete="name" value={fullName} onChange={(event) => setFullName(event.target.value)} aria-invalid={Boolean(fieldErrors.fullName)} className="w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm outline-none focus:border-blue-400 focus:ring-4 focus:ring-blue-100" />
                {fieldErrors.fullName && <p className="mt-1.5 text-xs text-red-600">{fieldErrors.fullName}</p>}
              </div>
              <div>
                <label htmlFor="register-email" className="mb-2 block text-sm font-semibold text-slate-700">Email address</label>
                <input id="register-email" name="email" type="email" autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} aria-invalid={Boolean(fieldErrors.email)} className="w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm outline-none focus:border-blue-400 focus:ring-4 focus:ring-blue-100" />
                {fieldErrors.email && <p className="mt-1.5 text-xs text-red-600">{fieldErrors.email}</p>}
              </div>
              <div>
                <label htmlFor="register-password" className="mb-2 block text-sm font-semibold text-slate-700">Password</label>
                <input id="register-password" name="password" type="password" autoComplete="new-password" value={password} onChange={(event) => setPassword(event.target.value)} aria-invalid={Boolean(fieldErrors.password)} className="w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm outline-none focus:border-blue-400 focus:ring-4 focus:ring-blue-100" />
                {fieldErrors.password && <p className="mt-1.5 text-xs text-red-600">{fieldErrors.password}</p>}
                <p className="mt-1.5 text-xs text-slate-400">Use 8–128 characters.</p>
              </div>
              <div>
                <label htmlFor="confirm-password" className="mb-2 block text-sm font-semibold text-slate-700">Confirm password</label>
                <input id="confirm-password" name="confirm_password" type="password" autoComplete="new-password" value={confirmPassword} onChange={(event) => setConfirmPassword(event.target.value)} aria-invalid={Boolean(fieldErrors.confirmPassword)} className="w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm outline-none focus:border-blue-400 focus:ring-4 focus:ring-blue-100" />
                {fieldErrors.confirmPassword && <p className="mt-1.5 text-xs text-red-600">{fieldErrors.confirmPassword}</p>}
              </div>
            </div>

            <div className="space-y-5">
              <div className="flex flex-wrap items-end justify-between gap-3">
                <div>
                  <h2 className="font-display text-lg font-bold text-slate-900">Three face captures</h2>
                  <p className="mt-1 text-sm text-slate-500">Progress: {capturedCount}/3</p>
                </div>
                <div className="flex gap-2" aria-label={`${capturedCount} of 3 images captured`}>
                  {images.map((image, index) => (
                    <span key={index} className={`grid h-8 w-8 place-items-center rounded-full text-xs font-bold ${image ? "bg-emerald-100 text-emerald-700" : activeSlot === index ? "bg-blue-600 text-white" : "bg-slate-100 text-slate-400"}`}>
                      {image ? <Check size={15} /> : index + 1}
                    </span>
                  ))}
                </div>
              </div>

              {activeSlot !== null ? (
                <FaceCapture key={activeSlot} title={`Capture ${activeSlot + 1} of 3`} onCapture={handleCapture} disabled={submitting} />
              ) : (
                <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-900">
                  All three images are ready. You can retake an individual capture below.
                </div>
              )}

              <div className="grid grid-cols-3 gap-3">
                {images.map((image, index) => (
                  <div key={index} className="min-w-0">
                    <button
                      type="button"
                      onClick={() => setActiveSlot(index)}
                      disabled={submitting}
                      className={`group relative block aspect-[92/112] w-full overflow-hidden rounded-xl border bg-slate-100 text-left disabled:opacity-50 ${activeSlot === index ? "border-blue-500 ring-2 ring-blue-100" : "border-slate-200"}`}
                      aria-label={image ? `Retake face image ${index + 1}` : `Capture face image ${index + 1}`}
                    >
                      {image ? (
                        <img src={previewUrls[index]} alt={`Face reference capture ${index + 1}`} className="h-full w-full object-cover" />
                      ) : (
                        <span className="grid h-full place-items-center text-2xl font-bold text-slate-300">{index + 1}</span>
                      )}
                    </button>
                    <p className="mt-1.5 text-center text-xs font-medium text-slate-500">
                      {image ? "Captured · retake" : `Image ${index + 1}`}
                    </p>
                  </div>
                ))}
              </div>
              {fieldErrors.images && <p className="text-xs text-red-600">{fieldErrors.images}</p>}
            </div>

            <div className="space-y-4 lg:col-span-2">
              {requestError && (
                <div role="alert" className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm leading-5 text-red-800">
                  {requestError}
                </div>
              )}
              {submitting && <LoadingAnimation label="Creating your account and protecting your reference images…" />}
              <button
                type="submit"
                disabled={submitting || capturedCount !== 3}
                className="flex w-full items-center justify-center gap-2 rounded-xl bg-slate-900 px-4 py-3.5 text-sm font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
              >
                Create account
              </button>
            </div>
          </form>

          <div className="mt-7 flex items-center justify-center gap-2 border-t border-slate-100 pt-5 text-xs text-slate-400">
            <ShieldCheck size={15} className="text-emerald-600" />
            Reference images are encrypted by the backend and are not publicly accessible.
          </div>
        </section>
        <p className="mt-6 text-center text-sm text-slate-500">
          Already registered? <Link to="/login" className="font-semibold text-blue-700 hover:text-blue-800">Sign in</Link>
        </p>
      </motion.div>
    </main>
  );
}
