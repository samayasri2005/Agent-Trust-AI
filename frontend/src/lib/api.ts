import type { AnalysisResponse, Architecture } from "@/types/analysis";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function analyzeArchitecture(architecture: Architecture): Promise<AnalysisResponse> {
  const response = await fetch(`${API_BASE_URL}/api/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(architecture),
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || "Failed to analyze architecture");
  }

  return response.json();
}

export async function exportPdfReport(analysis: AnalysisResponse): Promise<Blob> {
  const response = await fetch(`${API_BASE_URL}/api/reports/pdf`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(analysis),
  });

  if (!response.ok) {
    throw new Error("Failed to export PDF report");
  }

  return response.blob();
}

