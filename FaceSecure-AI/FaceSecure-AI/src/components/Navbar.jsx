import { useState } from "react";
import { Link, NavLink } from "react-router-dom";
import { ArrowUpRight, Fingerprint, Menu, X } from "lucide-react";

const links = [
  { label: "Home", to: "/" },
  { label: "About", to: "/#about" },
  { label: "How it works", to: "/#how-it-works" },
  { label: "Contact", to: "/#contact" },
];

export default function Navbar() {
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <header className="relative z-20 border-b border-slate-200/70 bg-white/80 backdrop-blur-xl">
      <nav className="mx-auto flex h-[76px] max-w-7xl items-center justify-between px-5 sm:px-8">
        <Link to="/" className="flex items-center gap-2.5" aria-label="FaceSecure AI home">
          <span className="grid h-10 w-10 place-items-center rounded-xl bg-gradient-to-br from-blue-600 to-violet-600 text-white shadow-lg shadow-blue-500/20">
            <Fingerprint size={22} strokeWidth={2.2} />
          </span>
          <span className="font-display text-[17px] font-extrabold tracking-tight text-slate-900">
            FaceSecure<span className="text-blue-600"> AI</span>
          </span>
        </Link>

        <div className="hidden items-center gap-8 md:flex">
          {links.map((link) =>
            link.to.includes("#") ? (
              <a key={link.label} href={link.to} className="text-sm font-medium text-slate-600 transition hover:text-blue-600">
                {link.label}
              </a>
            ) : (
              <NavLink key={link.label} to={link.to} className="text-sm font-medium text-slate-600 transition hover:text-blue-600">
                {link.label}
              </NavLink>
            ),
          )}
        </div>

        <Link
          to="/register"
          className="hidden items-center gap-2 rounded-full bg-slate-900 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-700 sm:flex"
        >
          Create account <ArrowUpRight size={16} />
        </Link>

        <button
          type="button"
          className="grid h-10 w-10 place-items-center rounded-xl border border-slate-200 text-slate-700 sm:hidden"
          onClick={() => setMenuOpen((open) => !open)}
          aria-label={menuOpen ? "Close navigation menu" : "Open navigation menu"}
          aria-expanded={menuOpen}
        >
          {menuOpen ? <X size={20} /> : <Menu size={20} />}
        </button>
      </nav>

      {menuOpen && (
        <div className="absolute left-0 right-0 top-full border-b border-slate-200 bg-white px-5 py-4 shadow-xl sm:hidden">
          <div className="mx-auto flex max-w-7xl flex-col gap-1">
            {links.map((link) =>
              link.to.includes("#") ? (
                <a key={link.label} href={link.to} onClick={() => setMenuOpen(false)} className="rounded-lg px-3 py-3 text-sm font-medium text-slate-700 hover:bg-slate-50">
                  {link.label}
                </a>
              ) : (
                <Link key={link.label} to={link.to} onClick={() => setMenuOpen(false)} className="rounded-lg px-3 py-3 text-sm font-medium text-slate-700 hover:bg-slate-50">
                  {link.label}
                </Link>
              ),
            )}
            <Link
              to="/register"
              onClick={() => setMenuOpen(false)}
              className="mt-2 flex items-center justify-center gap-2 rounded-xl bg-slate-900 px-4 py-3 text-sm font-semibold text-white"
            >
              Create account <ArrowUpRight size={16} />
            </Link>
          </div>
        </div>
      )}
    </header>
  );
}
