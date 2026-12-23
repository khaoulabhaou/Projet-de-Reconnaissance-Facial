import { motion } from "framer-motion";
import { ArrowDown, Fingerprint, LockKeyhole, ScanFace, ShieldCheck, Sparkles } from "lucide-react";
import { Link } from "react-router-dom";
import AuthCard from "../components/AuthCard.jsx";

const steps = [
  { number: "01", title: "Create an account", description: "Register your name, email and password with the FaceSecure backend." },
  { number: "02", title: "Save three references", description: "Opt in to three separate face captures. The backend encrypts the stored references." },
  { number: "03", title: "Sign in in two steps", description: "Prove your password first, then complete a one-to-one face comparison." },
];

export default function Home() {
  return (
    <main>
      <section className="relative isolate overflow-hidden">
        <div className="hero-grid absolute inset-0 -z-10" />
        <div className="absolute -right-36 -top-40 -z-10 h-[520px] w-[520px] rounded-full bg-blue-200/40 blur-[110px]" />
        <div className="absolute -left-40 top-40 -z-10 h-[390px] w-[390px] rounded-full bg-violet-200/35 blur-[100px]" />

        <div className="mx-auto grid max-w-7xl items-center gap-12 px-5 pb-20 pt-16 sm:px-8 md:pb-24 md:pt-24 lg:grid-cols-[1.05fr_0.95fr] lg:gap-16">
          <motion.div initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.55 }}>
            <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-blue-100 bg-white/75 px-3.5 py-2 text-xs font-semibold text-blue-700 shadow-sm">
              <Sparkles size={14} /> A more thoughtful way to authenticate
            </div>
            <h1 className="font-display max-w-2xl text-[42px] font-extrabold leading-[1.08] tracking-[-0.045em] text-slate-950 sm:text-6xl lg:text-[66px]">
              Your Face.<br />Your Identity.<br />
              <span className="bg-gradient-to-r from-blue-600 via-blue-500 to-violet-600 bg-clip-text text-transparent">Your Security.</span>
            </h1>
            <p className="mt-6 max-w-xl text-base leading-7 text-slate-600 sm:text-lg sm:leading-8">
              Experience a smarter and more secure way to access your account using artificial intelligence and facial authentication.
            </p>
            <div className="mt-8 flex flex-wrap items-center gap-4">
              <Link to="/register" className="inline-flex items-center gap-2 rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white shadow-lg shadow-slate-900/15 transition hover:-translate-y-0.5 hover:bg-blue-700">
                Create an account <ScanFace size={17} />
              </Link>
              <a href="#how-it-works" className="inline-flex items-center gap-2 px-2 py-3 text-sm font-semibold text-slate-600 hover:text-blue-700">
                See how it works <ArrowDown size={16} />
              </a>
            </div>
            <div className="mt-8 flex items-center gap-2 text-xs font-medium text-slate-500">
              <ShieldCheck size={16} className="text-emerald-600" /> Camera access is always opt-in
            </div>
            <p className="mt-3 max-w-xl text-xs leading-5 text-slate-400">
              Face thresholds are configurable but uncalibrated. This prototype does not provide liveness detection.
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, scale: 0.96 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.65, delay: 0.12 }}
            className="relative mx-auto w-full max-w-[500px]"
          >
            <div className="absolute inset-8 rounded-full bg-gradient-to-br from-blue-300/50 to-violet-300/50 blur-3xl" />
            <div className="relative overflow-hidden rounded-[32px] border border-white/80 bg-slate-950 p-5 shadow-[0_35px_90px_-40px_rgba(37,99,235,0.65)] sm:p-7">
              <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_30%,rgba(59,130,246,0.22),transparent_50%)]" />
              <div className="relative flex items-center justify-between">
                <div>
                  <p className="text-sm font-semibold text-white">Identity, reimagined</p>
                  <p className="mt-1 text-xs text-slate-400">Built around your privacy</p>
                </div>
                <span className="grid h-10 w-10 place-items-center rounded-xl border border-white/10 bg-white/5 text-blue-300">
                  <Fingerprint size={22} />
                </span>
              </div>
              <div className="relative mx-auto my-6 grid aspect-square w-[76%] place-items-center">
                <div className="orbital-ring absolute inset-2 rounded-full border border-dashed border-blue-300/30" />
                <div className="absolute inset-8 rounded-full border border-violet-300/20" />
                <div className="relative grid h-[68%] w-[58%] place-items-center rounded-[46%_46%_42%_42%] border border-blue-200/60 bg-gradient-to-b from-blue-400/20 to-violet-500/10 shadow-[0_0_50px_rgba(59,130,246,0.15)]">
                  <ScanFace size={88} strokeWidth={0.8} className="text-blue-200/90" />
                  <span className="absolute left-4 top-7 h-5 w-5 rounded-tl-lg border-l-2 border-t-2 border-cyan-300" />
                  <span className="absolute right-4 top-7 h-5 w-5 rounded-tr-lg border-r-2 border-t-2 border-cyan-300" />
                  <span className="absolute bottom-7 left-4 h-5 w-5 rounded-bl-lg border-b-2 border-l-2 border-cyan-300" />
                  <span className="absolute bottom-7 right-4 h-5 w-5 rounded-br-lg border-b-2 border-r-2 border-cyan-300" />
                </div>
                <span className="absolute right-[5%] top-[25%] h-2 w-2 rounded-full bg-cyan-300 shadow-[0_0_14px_4px_rgba(103,232,249,0.4)]" />
                <span className="absolute bottom-[20%] left-[12%] h-1.5 w-1.5 rounded-full bg-violet-300" />
              </div>
              <div className="relative flex items-center justify-between rounded-2xl border border-white/10 bg-white/[0.06] px-4 py-3">
                <div className="flex items-center gap-3">
                  <span className="grid h-9 w-9 place-items-center rounded-xl bg-emerald-400/10 text-emerald-300"><ShieldCheck size={18} /></span>
                  <div>
                    <p className="text-xs font-semibold text-white">Privacy by design</p>
                    <p className="mt-0.5 text-[11px] text-slate-400">Your choice. Your control.</p>
                  </div>
                </div>
                <span className="h-2 w-2 rounded-full bg-emerald-400" />
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      <section id="about" className="mx-auto max-w-7xl px-5 pb-20 sm:px-8">
        <div className="mb-8 flex flex-col justify-between gap-3 sm:flex-row sm:items-end">
          <div>
            <p className="text-xs font-bold uppercase tracking-[0.18em] text-blue-600">Choose your sign-in</p>
            <h2 className="font-display mt-2 text-3xl font-extrabold tracking-tight text-slate-950">Security that feels simple.</h2>
          </div>
          <p className="max-w-md text-sm leading-6 text-slate-500">Register your account or sign in with the two-step password and face flow.</p>
        </div>
        <div className="grid gap-5 md:grid-cols-2">
          <AuthCard
            icon={LockKeyhole}
            title="Email & password"
            description="Start sign-in with the email address and password you registered."
            to="/login"
            action="Sign in"
            tone="blue"
          />
          <AuthCard
            icon={ScanFace}
            title="New to FaceSecure?"
            description="Create an account and capture three private reference images."
            to="/register"
            action="Register account"
            tone="violet"
          />
        </div>
      </section>

      <section id="how-it-works" className="border-y border-slate-200/70 bg-white py-20">
        <div className="mx-auto max-w-7xl px-5 sm:px-8">
          <div className="mx-auto max-w-2xl text-center">
            <p className="text-xs font-bold uppercase tracking-[0.18em] text-violet-600">A clear, consent-first flow</p>
            <h2 className="font-display mt-3 text-3xl font-extrabold tracking-tight text-slate-950 sm:text-4xl">Three steps. You’re in control.</h2>
            <p className="mt-4 text-sm leading-6 text-slate-500">Camera access starts only after your click. Face captures are uploaded only as part of a registration or verification request.</p>
          </div>
          <div className="mt-12 grid gap-5 md:grid-cols-3">
            {steps.map((step, index) => (
              <motion.article key={step.number} initial={{ opacity: 0, y: 12 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, amount: 0.4 }} transition={{ delay: index * 0.08 }} className="rounded-2xl border border-slate-200 bg-slate-50/70 p-6">
                <span className="font-display text-sm font-extrabold text-blue-600">{step.number}</span>
                <h3 className="font-display mt-5 text-lg font-bold text-slate-900">{step.title}</h3>
                <p className="mt-2 text-sm leading-6 text-slate-500">{step.description}</p>
              </motion.article>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto flex max-w-7xl flex-col items-start justify-between gap-6 px-5 py-16 sm:px-8 md:flex-row md:items-center">
        <div>
          <div className="flex items-center gap-2 text-sm font-semibold text-blue-700"><Fingerprint size={18} /> FaceSecure AI</div>
          <h2 className="font-display mt-3 text-2xl font-extrabold tracking-tight text-slate-950">A better first step to secure access.</h2>
          <p className="mt-2 text-sm text-slate-500">The existing FEI-trained model is connected; real-world accuracy still needs validation.</p>
        </div>
        <Link to="/register" className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-blue-600 to-violet-600 px-5 py-3.5 text-sm font-semibold text-white shadow-lg shadow-blue-500/20 transition hover:-translate-y-0.5">
          Get started <ScanFace size={17} />
        </Link>
      </section>
    </main>
  );
}
