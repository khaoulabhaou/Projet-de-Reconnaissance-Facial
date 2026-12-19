import { motion } from "framer-motion";
import { ArrowLeft, Fingerprint, ShieldCheck } from "lucide-react";
import { Link } from "react-router-dom";
import LoginForm from "../components/LoginForm.jsx";

export default function Login() {
  return (
    <main className="relative overflow-hidden px-5 py-12 sm:px-8 sm:py-16">
      <div className="absolute -right-24 top-0 -z-10 h-80 w-80 rounded-full bg-blue-200/50 blur-[100px]" />
      <div className="absolute -left-32 bottom-0 -z-10 h-80 w-80 rounded-full bg-violet-200/40 blur-[100px]" />
      <motion.div initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} className="mx-auto max-w-md">
        <Link to="/" className="mb-7 inline-flex items-center gap-2 text-sm font-semibold text-slate-500 transition hover:text-blue-700">
          <ArrowLeft size={16} /> Back to home
        </Link>
        <section className="rounded-[28px] border border-white bg-white/90 p-6 shadow-card backdrop-blur-xl sm:p-9">
          <div className="mb-7 grid h-12 w-12 place-items-center rounded-2xl bg-gradient-to-br from-blue-600 to-violet-600 text-white shadow-lg shadow-blue-500/20">
            <Fingerprint size={24} />
          </div>
          <p className="text-xs font-bold uppercase tracking-[0.17em] text-blue-600">Welcome back</p>
          <h1 className="font-display mt-2 text-3xl font-extrabold tracking-tight text-slate-950">Sign in to your account</h1>
          <p className="mt-2 mb-7 text-sm leading-6 text-slate-500">Enter your details to continue. This demo does not connect to an authentication service.</p>
          <LoginForm />
          <div className="mt-7 flex items-center justify-center gap-2 border-t border-slate-100 pt-5 text-xs text-slate-400">
            <ShieldCheck size={15} className="text-emerald-600" /> Your credentials are never transmitted
          </div>
        </section>
        <p className="mt-6 text-center text-xs text-slate-400">New to FaceSecure? Backend sign-up can be added later.</p>
      </motion.div>
    </main>
  );
}
