import { motion } from "framer-motion";
import { ArrowLeft } from "lucide-react";
import { Link } from "react-router-dom";

export default function NotFound() {
  return (
    <main className="grid min-h-[60vh] place-items-center px-5 py-16">
      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="text-center">
        <p className="font-display text-7xl font-extrabold tracking-tight text-blue-600">404</p>
        <h1 className="font-display mt-4 text-2xl font-bold text-slate-900">This page isn’t here.</h1>
        <p className="mt-2 text-sm text-slate-500">Let’s get you back to somewhere safe.</p>
        <Link to="/" className="mt-6 inline-flex items-center gap-2 rounded-xl bg-slate-900 px-4 py-3 text-sm font-semibold text-white hover:bg-blue-700">
          <ArrowLeft size={16} /> Back to home
        </Link>
      </motion.div>
    </main>
  );
}
