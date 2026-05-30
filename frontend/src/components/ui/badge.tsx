import { cn } from "@/lib/utils";
import type { Severity } from "@/types/analysis";

const severityClass: Record<Severity, string> = {
  low: "bg-emerald-950/40 text-emerald-400 ring-emerald-500/30",
  medium: "bg-amber-950/40 text-amber-400 ring-amber-500/30",
  high: "bg-orange-950/40 text-orange-400 ring-orange-500/30",
  critical: "bg-red-950/40 text-red-400 ring-red-500/30",
};

export function SeverityBadge({ severity }: { severity: Severity }) {
  return (
    <span className={cn("rounded-full px-2 py-1 text-xs font-semibold ring-1", severityClass[severity])}>
      {severity}
    </span>
  );
}

