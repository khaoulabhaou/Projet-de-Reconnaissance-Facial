import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { LogOut, ShieldCheck } from "lucide-react";
import { useNavigate } from "react-router-dom";
import LoadingAnimation from "../components/LoadingAnimation.jsx";
import { clearAccessSession, getAccessToken, getCurrentUser } from "../services/authService.js";

export default function Dashboard() {
  const navigate = useNavigate();
  const [user, setUser] = useState(null);

  useEffect(() => {
    const token = getAccessToken();
    if (!token) {
      navigate("/login", { replace: true });
      return undefined;
    }

    let active = true;
    getCurrentUser(token)
      .then((account) => {
        if (active) setUser(account);
      })
      .catch((requestError) => {
        if (!active) return;
        clearAccessSession();
        navigate("/login", {
          replace: true,
          state: {
            notice: requestError instanceof Error
              ? `Your account session could not be verified: ${requestError.message}`
              : "Your account session could not be verified. Please sign in again.",
          },
        });
      });

    return () => {
      active = false;
    };
  }, [navigate]);

  function handleSignOut() {
    clearAccessSession();
    navigate("/", { replace: true });
  }

  return (
    <main className="min-h-[calc(100vh-150px)] px-5 py-12 sm:px-8 sm:py-16">
      <motion.section initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="mx-auto max-w-3xl rounded-[28px] border border-slate-200 bg-white p-6 shadow-card sm:p-9">
        {!user ? (
          <LoadingAnimation label="Checking your authenticated session…" />
        ) : (
          <>
            <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-center">
              <div>
                <p className="inline-flex items-center gap-2 text-xs font-bold uppercase tracking-[0.17em] text-emerald-700">
                  <ShieldCheck size={15} /> Authenticated session
                </p>
                <h1 className="font-display mt-2 text-3xl font-extrabold tracking-tight text-slate-950">
                  Welcome{user.full_name ? `, ${user.full_name}` : ""}
                </h1>
                <p className="mt-2 text-sm text-slate-500">{user.email}</p>
              </div>
              <button type="button" onClick={handleSignOut} className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50">
                <LogOut size={16} /> Sign out
              </button>
            </div>
            <div className="mt-8 rounded-2xl border border-blue-100 bg-blue-50 p-5 text-sm leading-6 text-blue-900">
              You reached this page after password authentication and server-side face verification. This prototype does not implement liveness detection, and the face threshold has not been calibrated for real-world authentication.
            </div>
          </>
        )}
      </motion.section>
    </main>
  );
}
