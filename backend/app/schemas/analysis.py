from pydantic import BaseModel, Field

from app.schemas.architecture import Architecture


class RiskFinding(BaseModel):
    id: str
    title: str
    severity: str
    explanation: str
    mitigation: str
    affected_agents: list[str] = Field(default_factory=list)
    category: str


class GuardrailFinding(BaseModel):
    agent_id: str
    prompt_injection_risk: float = Field(ge=0, le=1)
    policy_violation_risk: float = Field(ge=0, le=1)
    pii_exposure_risk: float = Field(ge=0, le=1)
    findings: list[RiskFinding] = Field(default_factory=list)


class RedTeamResult(BaseModel):
    agent_id: str
    attack_success_rate: float = Field(ge=0, le=1)
    risk_score: float = Field(ge=0, le=100)
    scenarios_tested: int
    successful_scenarios: int
    summary: str


class AgentRiskScore(BaseModel):
    agent_id: str
    agent_name: str
    composite_score: float = Field(ge=0, le=100)
    tool_risk: float = Field(ge=0, le=100)
    red_team_risk: float = Field(ge=0, le=100)
    guardrail_risk: float = Field(ge=0, le=100)
    communication_risk: float = Field(ge=0, le=100)
    severity: str


class GraphResponse(BaseModel):
    html: str
    nodes: list[dict]
    edges: list[dict]


class AnalysisResponse(BaseModel):
    architecture: Architecture
    findings: list[RiskFinding]
    guardrail_findings: list[GuardrailFinding]
    red_team_results: list[RedTeamResult]
    agent_risk_scores: list[AgentRiskScore]
    graph: GraphResponse
    recommendations: list[str]

