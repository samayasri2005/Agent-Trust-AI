import { SeverityBadge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import type { AgentRiskScore } from "@/types/analysis";

export function RiskRanking({ scores }: { scores: AgentRiskScore[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Agent Risk Rankings</CardTitle>
        <CardDescription>Composite score combines tool, guardrail, red-team, and communication risk.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {scores.map((score) => (
          <div key={score.agent_id} className="space-y-2">
            <div className="flex items-center justify-between gap-3">
              <div>
                <p className="font-medium">{score.agent_name}</p>
                <p className="text-xs text-muted-foreground">
                  Tools {score.tool_risk} · Guardrails {score.guardrail_risk} · Red team {score.red_team_risk} · Comms {score.communication_risk}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-sm font-semibold">{score.composite_score}</span>
                <SeverityBadge severity={score.severity} />
              </div>
            </div>
            <div className="h-2 rounded-full bg-slate-100">
              <div className="h-2 rounded-full bg-teal-600" style={{ width: `${score.composite_score}%` }} />
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}

