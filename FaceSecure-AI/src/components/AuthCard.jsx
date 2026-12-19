import { motion } from "framer-motion";
import { ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";

export default function AuthCard({ icon: Icon, title, description, to, action, tone }) {
  const isViolet = tone === "violet";

  return (
    <motion.div
      whileHover={{ y: -5 }}
      transition={{ duration: 0.22 }}
      className="group rounded-3xl border border-slate-200/80 bg-white p-6 shadow-card sm:p-7"
    >
      <div
        className={`mb-7 grid h-12 w-12 place-items-center rounded-2xl ${
          isViolet ? "bg-violet-50 text-violet-600" : "bg-blue-50 text-blue-600"
        }`}
      >
        <Icon size={23} strokeWidth={2} />
      </div>
      <h3 className="font-display text-xl font-bold tracking-tight text-slate-900">{title}</h3>
      <p className="mt-2 min-h-[48px] text-sm leading-6 text-slate-500">{description}</p>
      <Link
        to={to}
        className={`mt-7 flex items-center justify-between rounded-xl px-4 py-3.5 text-sm font-semibold text-white transition ${
          isViolet
            ? "bg-gradient-to-r from-violet-600 to-blue-600 shadow-lg shadow-violet-500/15 hover:shadow-violet-500/30"
            : "bg-slate-900 hover:bg-blue-700"
        }`}
      >
        {action}
        <ArrowRight size={17} className="transition group-hover:translate-x-1" />
      </Link>
    </motion.div>
  );
}
