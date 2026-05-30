"use client";

import { useMemo, useState } from "react";
import { AlertTriangle, Bot, Download, FileJson, Network, ShieldCheck, Upload } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { FindingsList } from "@/components/dashboard/FindingsList";
import { MetricCard } from "@/components/dashboard/MetricCard";
import { RedTeamTable } from "@/components/dashboard/RedTeamTable";
import { RiskRanking } from "@/components/dashboard/RiskRanking";
import { TrustGraph } from "@/components/dashboard/TrustGraph";
import { analyzeArchitecture, exportPdfReport } from "@/lib/api";
import { sampleArchitecture } from "@/lib/sample-architecture";
import type { AnalysisResponse, Architecture } from "@/types/analysis";

const initialJson = JSON.stringify(sampleArchitecture, null, 2);

export default function Home() {
  const [architectureJson, setArchitectureJson] = useState(initialJson);
  const [analysis, setAnalysis] = useState<AnalysisResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isExporting, setIsExporting] = useState(false);

  const summary = useMemo(() => {
    if (!analysis) return null;
    const maxScore = analysis.agent_risk_scores[0]?.composite_score ?? 0;
    const criticalFindings = analysis.findings.filter((finding) => finding.severity === "critical").length;
    const avgRedTeam =
      analysis.red_team_results.reduce((sum, result) => sum + result.attack_success_rate, 0) /
      Math.max(analysis.red_team_results.length, 1);
    return { maxScore, criticalFindings, avgRedTeam };
  }, [analysis]);

  async function handleAnalyze() {
    setError(null);
    setIsAnalyzing(true);
    try {
      const parsed = JSON.parse(architectureJson) as Architecture;
      const result = await analyzeArchitecture(parsed);
      setAnalysis(result);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Invalid architecture JSON");
    } finally {
      setIsAnalyzing(false);
    }
  }

  async function handleExport() {
    if (!analysis) return;
    setIsExporting(true);
    try {
      const blob = await exportPdfReport(analysis);
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = "agenttrust-security-report.pdf";
      anchor.click();
      URL.revokeObjectURL(url);
    } finally {
      setIsExporting(false);
    }
  }

  return (
    <main className="min-h-screen">
      <section className="border-b bg-white">
        <div className="mx-auto flex max-w-7xl flex-col gap-5 px-5 py-6 md:flex-row md:items-center md:justify-between">
          <div>
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-md bg-teal-600 text-white">
                <ShieldCheck className="h-5 w-5" />
              </div>
              <div>
                <h1 className="text-2xl font-semibold tracking-normal">AgentTrust AI</h1>
                <p className="text-sm text-muted-foreground">Trust analysis for multi-agent AI systems</p>
              </div>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Button variant="secondary" onClick={() => setArchitectureJson(initialJson)}>
              <FileJson className="h-4 w-4" />
              Load Sample
            </Button>
            <Button onClick={handleAnalyze} disabled={isAnalyzing}>
              <Upload className="h-4 w-4" />
              {isAnalyzing ? "Analyzing" : "Analyze"}
            </Button>
            <Button variant="secondary" onClick={handleExport} disabled={!analysis || isExporting}>
              <Download className="h-4 w-4" />
              PDF
            </Button>
          </div>
        </div>
      </section>

      <div className="mx-auto grid max-w-7xl gap-6 px-5 py-6 lg:grid-cols-[420px_minmax(0,1fr)]">
        <aside className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Architecture Upload</CardTitle>
              <CardDescription>Paste JSON describing agents, tools, and communication paths.</CardDescription>
            </CardHeader>
            <CardContent>
              <textarea
                value={architectureJson}
                onChange={(event) => setArchitectureJson(event.target.value)}
                spellCheck={false}
                className="h-[620px] w-full resize-y rounded-md border bg-slate-950 p-4 font-mono text-xs leading-5 text-slate-100 outline-none ring-primary focus:ring-2"
              />
              {error ? (
                <div className="mt-3 rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>
              ) : null}
            </CardContent>
          </Card>
        </aside>

        <section className="space-y-6">
          {analysis && summary ? (
            <>
              <div className="grid gap-4 md:grid-cols-4">
                <MetricCard title="Agents" value={String(analysis.architecture.agents.length)} detail="Modeled architecture participants" icon={<Bot className="h-4 w-4" />} />
                <MetricCard title="Paths" value={String(analysis.architecture.communication_paths.length)} detail="Agent communication edges" icon={<Network className="h-4 w-4" />} />
                <MetricCard title="Top Risk" value={`${summary.maxScore}/100`} detail="Highest composite agent score" icon={<AlertTriangle className="h-4 w-4" />} />
                <MetricCard title="Red Team" value={`${Math.round(summary.avgRedTeam * 100)}%`} detail="Average attack success rate" icon={<ShieldCheck className="h-4 w-4" />} />
              </div>

              <TrustGraph html={analysis.graph.html} />

              <div className="grid gap-6 xl:grid-cols-2">
                <RiskRanking scores={analysis.agent_risk_scores} />
                <Card>
                  <CardHeader>
                    <CardTitle>Architecture Overview</CardTitle>
                    <CardDescription>{analysis.architecture.description || "Validated multi-agent architecture."}</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-3">
                    {analysis.architecture.agents.map((agent) => (
                      <div key={agent.id} className="rounded-md border p-3">
                        <div className="flex items-center justify-between gap-2">
                          <p className="font-medium">{agent.name}</p>
                          <span className="rounded-full bg-slate-100 px-2 py-1 text-xs text-slate-700">{agent.trust_zone ?? "internal"}</span>
                        </div>
                        <p className="mt-1 text-sm text-muted-foreground">{agent.role}</p>
                      </div>
                    ))}
                  </CardContent>
                </Card>
              </div>

              <RedTeamTable results={analysis.red_team_results} />
              <FindingsList findings={analysis.findings} />

              <Card>
                <CardHeader>
                  <CardTitle>Security Recommendations</CardTitle>
                  <CardDescription>Controls to reduce prompt injection, data exposure, and privilege escalation risk.</CardDescription>
                </CardHeader>
                <CardContent>
                  <ul className="space-y-2 text-sm text-slate-700">
                    {analysis.recommendations.map((recommendation) => (
                      <li key={recommendation} className="rounded-md border p-3">
                        {recommendation}
                      </li>
                    ))}
                  </ul>
                </CardContent>
              </Card>
            </>
          ) : (
            <Card className="min-h-[360px]">
              <CardHeader>
                <CardTitle>Dashboard</CardTitle>
                <CardDescription>Run an analysis to populate the architecture overview, trust graph, agent rankings, red-team results, and recommendations.</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid gap-4 md:grid-cols-3">
                  <div className="rounded-md border p-4">
                    <Network className="h-5 w-5 text-teal-700" />
                    <p className="mt-3 font-medium">Trust Graph</p>
                    <p className="mt-1 text-sm text-muted-foreground">NetworkX and PyVis visualization with risky paths highlighted.</p>
                  </div>
                  <div className="rounded-md border p-4">
                    <AlertTriangle className="h-5 w-5 text-orange-600" />
                    <p className="mt-3 font-medium">Risk Engine</p>
                    <p className="mt-1 text-sm text-muted-foreground">Composite scoring across tools, guardrails, red-team, and communications.</p>
                  </div>
                  <div className="rounded-md border p-4">
                    <ShieldCheck className="h-5 w-5 text-teal-700" />
                    <p className="mt-3 font-medium">Reports</p>
                    <p className="mt-1 text-sm text-muted-foreground">Exportable PDF security report for reviews and audits.</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </section>
      </div>
    </main>
  );
}

