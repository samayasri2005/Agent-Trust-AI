import { SeverityBadge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import type { RiskFinding } from "@/types/analysis";

export function FindingsList({ findings }: { findings: RiskFinding[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Security Recommendations</CardTitle>
        <CardDescription>Prioritized findings with affected agents and mitigations.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-3">
        {findings.map((finding) => (
          <div key={finding.id} className="rounded-md border p-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="font-medium">{finding.title}</p>
                <p className="text-xs uppercase tracking-wide text-muted-foreground">{finding.category}</p>
              </div>
              <SeverityBadge severity={finding.severity} />
            </div>
            <p className="mt-3 text-sm text-slate-700">{finding.explanation}</p>
            <p className="mt-2 text-sm text-slate-600">
              <span className="font-medium text-slate-900">Mitigation:</span> {finding.mitigation}
            </p>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}

