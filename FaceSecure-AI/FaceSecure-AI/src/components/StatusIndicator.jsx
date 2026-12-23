import { AlertCircle, CheckCircle2, LoaderCircle, ShieldCheck, Video, VideoOff } from "lucide-react";

const variants = {
  inactive: { label: "Camera inactive", icon: VideoOff, color: "text-slate-500", dot: "bg-slate-400" },
  requesting: { label: "Requesting permission", icon: LoaderCircle, color: "text-blue-600", dot: "bg-blue-500" },
  active: { label: "Camera active", icon: Video, color: "text-emerald-700", dot: "bg-emerald-500" },
  ready: { label: "Image ready", icon: CheckCircle2, color: "text-blue-700", dot: "bg-blue-500" },
  processing: { label: "Processing image", icon: LoaderCircle, color: "text-violet-700", dot: "bg-violet-500" },
  result: { label: "Response received", icon: ShieldCheck, color: "text-emerald-700", dot: "bg-emerald-500" },
  error: { label: "Action needed", icon: AlertCircle, color: "text-red-700", dot: "bg-red-500" },
};

export default function StatusIndicator({ status }) {
  const state = variants[status] || variants.inactive;
  const Icon = state.icon;

  return (
    <span className={`inline-flex items-center gap-2 rounded-full bg-white px-3 py-1.5 text-xs font-semibold shadow-sm ring-1 ring-slate-200 ${state.color}`}>
      <span className={`h-1.5 w-1.5 rounded-full ${state.dot}`} />
      <Icon size={14} className={status === "requesting" || status === "processing" ? "animate-spin" : ""} />
      {state.label}
    </span>
  );
}
