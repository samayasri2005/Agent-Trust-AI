import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import type { RedTeamResult } from "@/types/analysis";

export function RedTeamTable({ results }: { results: RedTeamResult[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Red Team Results</CardTitle>
        <CardDescription>Attack success rates from agent-level adversarial simulations.</CardDescription>
      </CardHeader>
      <CardContent>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b text-xs uppercase text-muted-foreground">
              <tr>
                <th className="py-2">Agent</th>
                <th className="py-2">Success Rate</th>
                <th className="py-2">Risk</th>
                <th className="py-2">Scenarios</th>
                <th className="py-2">Summary</th>
              </tr>
            </thead>
            <tbody>
              {results.map((result) => (
                <tr key={result.agent_id} className="border-b last:border-0">
                  <td className="py-3 font-medium">{result.agent_id}</td>
                  <td className="py-3">{Math.round(result.attack_success_rate * 100)}%</td>
                  <td className="py-3">{result.risk_score}</td>
                  <td className="py-3">
                    {result.successful_scenarios}/{result.scenarios_tested}
                  </td>
                  <td className="py-3 text-muted-foreground">{result.summary}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </CardContent>
    </Card>
  );
}

