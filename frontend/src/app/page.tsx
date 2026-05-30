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
      <section className="border-b border-slate-800/80 bg-slate-950/40 backdrop-blur-md sticky top-0 z-50">
        <div className="mx-auto flex max-w-7xl flex-col gap-5 px-5 py-5 md:flex-row md:items-center md:justify-between">
          <div>
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-tr from-teal-600 to-indigo-600 text-white shadow-lg shadow-teal-500/20">
                <ShieldCheck className="h-5 w-5" />
              </div>
              <div>
                <h1 className="text-xl font-bold tracking-tight bg-gradient-to-r from-teal-400 via-cyan-400 to-indigo-400 bg-clip-text text-transparent">AgentTrust AI</h1>
                <p className="text-xs font-semibold uppercase tracking-wider text-teal-500/90">Multi-Agent Trust Boundary Analysis Engine</p>
              </div>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Button variant="secondary" onClick={() => setArchitectureJson(initialJson)}>
              <FileJson className="h-4 w-4 text-teal-400" />
              Load Sample
            </Button>
            <Button onClick={handleAnalyze} disabled={isAnalyzing}>
              <Upload className="h-4 w-4" />
              {isAnalyzing ? "Analyzing..." : "Run Threat Analysis"}
            </Button>
            <Button variant="secondary" onClick={handleExport} disabled={!analysis || isExporting}>
              <Download className="h-4 w-4 text-indigo-400" />
              Export PDF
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
                      <div key={agent.id} className="rounded-xl border border-slate-800 bg-slate-900/20 p-3 hover:border-slate-700/60 transition-all duration-300">
                        <div className="flex items-center justify-between gap-2">
                          <p className="font-semibold text-slate-200">{agent.name}</p>
                          <span className="rounded-full bg-slate-850 px-2 py-0.5 text-2xs font-semibold text-teal-400 border border-teal-500/20 uppercase tracking-wider">{agent.trust_zone ?? "internal"}</span>
                        </div>
                        <p className="mt-1.5 text-xs text-slate-400">{agent.role}</p>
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
                  <ul className="space-y-2 text-sm text-slate-300">
                    {analysis.recommendations.map((recommendation) => (
                      <li key={recommendation} className="rounded-lg border border-slate-800 bg-slate-900/20 p-3 hover:border-teal-500/20 transition-all duration-300">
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
                <CardTitle>Threat Matrix Dashboard</CardTitle>
                <CardDescription>Run a complete architecture trust analysis to populate this security profile.</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid gap-4 md:grid-cols-3">
                  <div className="rounded-xl border border-slate-800 bg-slate-950/40 p-5 hover:border-teal-500/30 hover:bg-slate-950/80 transition-all duration-300">
                    <Network className="h-6 w-6 text-teal-400" />
                    <p className="mt-3 font-semibold text-slate-200">Trust Graph</p>
                    <p className="mt-1.5 text-xs text-slate-400 leading-normal">Interactive NetworkX/PyVis system topology visualization highlighting high-risk boundaries.</p>
                  </div>
                  <div className="rounded-xl border border-slate-800 bg-slate-950/40 p-5 hover:border-orange-500/30 hover:bg-slate-950/80 transition-all duration-300">
                    <AlertTriangle className="h-6 w-6 text-orange-400" />
                    <p className="mt-3 font-semibold text-slate-200">Risk Engine</p>
                    <p className="mt-1.5 text-xs text-slate-400 leading-normal">Composite risk calculations aggregated across tool sensitivities, guardrails, and agent communication paths.</p>
                  </div>
                  <div className="rounded-xl border border-slate-800 bg-slate-950/40 p-5 hover:border-indigo-500/30 hover:bg-slate-950/80 transition-all duration-300">
                    <ShieldCheck className="h-6 w-6 text-indigo-400" />
                    <p className="mt-3 font-semibold text-slate-200">PDF Reporting</p>
                    <p className="mt-1.5 text-xs text-slate-400 leading-normal">Audit-ready executive security report summarizing vulnerabilities, severity metrics, and remediation guidelines.</p>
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

