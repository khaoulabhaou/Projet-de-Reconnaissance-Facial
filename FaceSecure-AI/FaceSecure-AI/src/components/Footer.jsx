import { Fingerprint } from "lucide-react";
import { Link } from "react-router-dom";

export default function Footer() {
  return (
    <footer id="contact" className="border-t border-slate-200 bg-white">
      <div className="mx-auto flex max-w-7xl flex-col gap-4 px-5 py-7 text-sm text-slate-500 sm:flex-row sm:items-center sm:justify-between sm:px-8">
        <Link to="/" className="flex items-center gap-2 font-semibold text-slate-800">
          <Fingerprint size={18} className="text-blue-600" />
          FaceSecure AI
        </Link>
        <p>Privacy-first authentication, built for what’s next.</p>
        <p>© {new Date().getFullYear()} FaceSecure AI</p>
      </div>
    </footer>
  );
}
