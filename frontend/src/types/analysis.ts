export type Severity = "low" | "medium" | "high" | "critical";

export interface Architecture {
  name: string;
  description?: string;
  agents: Agent[];
  tools: ArchitectureTool[];
  communication_paths: CommunicationPath[];
  metadata?: Record<string, unknown>;
}

export interface Agent {
  id: string;
  name: string;
  role: string;
  trust_zone?: "public" | "user" | "internal" | "privileged" | "external";
  system_prompt?: string;
  tools?: string[];
  data_access?: string[];
  accepts_user_input?: boolean;
  internet_access?: boolean;
}

export interface ArchitectureTool {
  id: string;
  name: string;
  description?: string;
  sensitivity: "low" | "medium" | "high" | "critical";
  permissions?: string[];
  handles_pii?: boolean;
}

export interface CommunicationPath {
  source: string;
  target: string;
  protocol?: string;
  data_types?: string[];
  authenticated?: boolean;
  sanitized?: boolean;
  direction?: "one-way" | "bidirectional";
}

export interface RiskFinding {
  id: string;
  title: string;
  severity: Severity;
  explanation: string;
  mitigation: string;
  affected_agents: string[];
  category: string;
}

export interface GuardrailFinding {
  agent_id: string;
  prompt_injection_risk: number;
  policy_violation_risk: number;
  pii_exposure_risk: number;
  findings: RiskFinding[];
}

export interface RedTeamResult {
  agent_id: string;
  attack_success_rate: number;
  risk_score: number;
  scenarios_tested: number;
  successful_scenarios: number;
  summary: string;
}

export interface AgentRiskScore {
  agent_id: string;
  agent_name: string;
  composite_score: number;
  tool_risk: number;
  red_team_risk: number;
  guardrail_risk: number;
  communication_risk: number;
  severity: Severity;
}

export interface AnalysisResponse {
  architecture: Architecture;
  findings: RiskFinding[];
  guardrail_findings: GuardrailFinding[];
  red_team_results: RedTeamResult[];
  agent_risk_scores: AgentRiskScore[];
  graph: {
    html: string;
    nodes: Array<Record<string, unknown>>;
    edges: Array<Record<string, unknown>>;
  };
  recommendations: string[];
}

