import { cn } from "@/lib/utils";
import type { Severity } from "@/types/analysis";

const severityClass: Record<Severity, string> = {
  low: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  medium: "bg-amber-50 text-amber-700 ring-amber-200",
  high: "bg-orange-50 text-orange-700 ring-orange-200",
  critical: "bg-red-50 text-red-700 ring-red-200",
};

export function SeverityBadge({ severity }: { severity: Severity }) {
  return (
    <span className={cn("rounded-full px-2 py-1 text-xs font-semibold ring-1", severityClass[severity])}>
      {severity}
    </span>
  );
}

