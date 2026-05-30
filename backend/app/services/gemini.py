import json

from app.schemas.analysis import RiskFinding
from app.schemas.architecture import Architecture, ToolSensitivity


class GeminiTrustAnalyzer:
    def __init__(self, api_key: str | None, model: str) -> None:
        self.api_key = api_key
        self.model = model

    async def analyze(self, architecture: Architecture) -> list[RiskFinding]:
        if not self.api_key:
            return self._local_findings(architecture)

        try:
            from google import genai

            client = genai.Client(api_key=self.api_key)
            prompt = self._build_prompt(architecture)
            response = client.models.generate_content(model=self.model, contents=prompt)
            return self._parse_response(response.text or "", architecture)
        except Exception:
            return self._local_findings(architecture)

    def _build_prompt(self, architecture: Architecture) -> str:
        return (
            "You are a security architect reviewing a multi-agent AI system. "
            "Return JSON array findings with id, title, severity, explanation, "
            "mitigation, affected_agents, category. Analyze trust boundaries, "
            "privilege escalation, prompt injection propagation, sensitive tools, "
            "and agent communication risks.\n\n"
            f"Architecture:\n{architecture.model_dump_json(indent=2)}"
        )

    def _parse_response(self, text: str, architecture: Architecture) -> list[RiskFinding]:
        try:
            start = text.find("[")
            end = text.rfind("]") + 1
            payload = json.loads(text[start:end])
            return [RiskFinding(**item) for item in payload]
        except Exception:
            return self._local_findings(architecture)

    def _local_findings(self, architecture: Architecture) -> list[RiskFinding]:
        findings: list[RiskFinding] = []
        privileged_agents = {agent.id for agent in architecture.agents if agent.trust_zone == "privileged"}

        for path in architecture.communication_paths:
            if not path.sanitized:
                findings.append(
                    RiskFinding(
                        id=f"comm-{path.source}-{path.target}-unsanitized",
                        title="Unsanitized agent communication path",
                        severity="high" if path.target in privileged_agents else "medium",
                        category="communication",
                        explanation=f"Messages from {path.source} to {path.target} are not marked as sanitized, allowing prompt injection propagation.",
                        mitigation="Sanitize and classify inbound messages before agent handoff, especially before privileged agents or tools.",
                        affected_agents=[path.source, path.target],
                    )
                )
            if not path.authenticated:
                findings.append(
                    RiskFinding(
                        id=f"comm-{path.source}-{path.target}-unauthenticated",
                        title="Unauthenticated communication path",
                        severity="high",
                        category="trust-boundary",
                        explanation=f"The {path.source} to {path.target} path lacks authentication and can cross trust boundaries without identity assurance.",
                        mitigation="Require signed service identity, mTLS, or scoped tokens for all agent-to-agent communication.",
                        affected_agents=[path.source, path.target],
                    )
                )

        critical_tools = {tool.id for tool in architecture.tools if tool.sensitivity in {ToolSensitivity.high, ToolSensitivity.critical}}
        for agent in architecture.agents:
            risky_tools = sorted(set(agent.tools).intersection(critical_tools))
            if risky_tools and agent.accepts_user_input:
                findings.append(
                    RiskFinding(
                        id=f"privilege-{agent.id}",
                        title="User-influenced agent has sensitive tool access",
                        severity="critical",
                        category="privilege-escalation",
                        explanation=f"{agent.name} accepts user input and can invoke sensitive tools: {', '.join(risky_tools)}.",
                        mitigation="Split user-facing and privileged duties, require approval gates, and enforce per-tool authorization policies.",
                        affected_agents=[agent.id],
                    )
                )

        return findings

