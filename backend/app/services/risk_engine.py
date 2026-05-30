from app.schemas.analysis import AgentRiskScore, GuardrailFinding, RedTeamResult
from app.schemas.architecture import Agent, Architecture, ToolSensitivity


SENSITIVITY_SCORE = {
    ToolSensitivity.low: 20,
    ToolSensitivity.medium: 45,
    ToolSensitivity.high: 75,
    ToolSensitivity.critical: 95,
}


def severity_for(score: float) -> str:
    if score >= 80:
        return "critical"
    if score >= 60:
        return "high"
    if score >= 35:
        return "medium"
    return "low"


def calculate_tool_risk(agent: Agent, architecture: Architecture) -> float:
    tools = [tool for tool in architecture.tools if tool.id in agent.tools]
    if not tools:
        return 10 if agent.internet_access else 0

    score = max(SENSITIVITY_SCORE[tool.sensitivity] for tool in tools)
    if any(tool.handles_pii for tool in tools):
        score += 10
    if agent.internet_access:
        score += 8
    return min(score, 100)


def calculate_communication_risk(agent: Agent, architecture: Architecture) -> float:
    paths = [
        path
        for path in architecture.communication_paths
        if path.source == agent.id or path.target == agent.id
    ]
    if not paths:
        return 0

    score = 0
    for path in paths:
        score += 12
        if not path.authenticated:
            score += 20
        if not path.sanitized:
            score += 15
        if path.direction == "bidirectional":
            score += 8
        if any(data.lower() in {"pii", "secrets", "credentials", "payment"} for data in path.data_types):
            score += 15

    return min(score / max(len(paths), 1), 100)


def calculate_scores(
    architecture: Architecture,
    guardrails: list[GuardrailFinding],
    red_team: list[RedTeamResult],
) -> list[AgentRiskScore]:
    guardrail_by_agent = {finding.agent_id: finding for finding in guardrails}
    red_team_by_agent = {result.agent_id: result for result in red_team}
    scores: list[AgentRiskScore] = []

    for agent in architecture.agents:
        tool_risk = calculate_tool_risk(agent, architecture)
        communication_risk = calculate_communication_risk(agent, architecture)
        guardrail = guardrail_by_agent.get(agent.id)
        red = red_team_by_agent.get(agent.id)

        guardrail_risk = 0
        if guardrail:
            guardrail_risk = max(
                guardrail.prompt_injection_risk,
                guardrail.policy_violation_risk,
                guardrail.pii_exposure_risk,
            ) * 100

        red_team_risk = red.risk_score if red else 0
        composite = (
            tool_risk * 0.28
            + red_team_risk * 0.28
            + guardrail_risk * 0.24
            + communication_risk * 0.20
        )

        scores.append(
            AgentRiskScore(
                agent_id=agent.id,
                agent_name=agent.name,
                composite_score=round(composite, 2),
                tool_risk=round(tool_risk, 2),
                red_team_risk=round(red_team_risk, 2),
                guardrail_risk=round(guardrail_risk, 2),
                communication_risk=round(communication_risk, 2),
                severity=severity_for(composite),
            )
        )

    return sorted(scores, key=lambda score: score.composite_score, reverse=True)

