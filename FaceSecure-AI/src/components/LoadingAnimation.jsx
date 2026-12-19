import { LoaderCircle } from "lucide-react";

export default function LoadingAnimation({ label = "Preparing your request…" }) {
  return (
    <div role="status" className="flex items-center justify-center gap-2 text-sm font-medium text-violet-700">
      <LoaderCircle size={18} className="animate-spin" />
      {label}
    </div>
  );
}
