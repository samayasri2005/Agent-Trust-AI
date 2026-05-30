from app.core.config import Settings
from app.schemas.analysis import AnalysisResponse, RiskFinding
from app.schemas.architecture import Architecture
from app.services.gemini import GeminiTrustAnalyzer
from app.services.graph import build_graph
from app.services.guardrails import GuardrailService
from app.services.red_team import RedTeamService
from app.services.risk_engine import calculate_scores


class TrustAnalysisService:
    def __init__(self, settings: Settings) -> None:
        self.gemini = GeminiTrustAnalyzer(settings.gemini_api_key, settings.gemini_model)
        self.guardrails = GuardrailService(settings.enkrypt_api_key)
        self.red_team = RedTeamService(settings.enkrypt_api_key)

    async def analyze(self, architecture: Architecture) -> AnalysisResponse:
        model_findings = await self.gemini.analyze(architecture)
        guardrail_findings = await self.guardrails.evaluate(architecture)
        red_team_results = await self.red_team.run(architecture)
        risk_scores = calculate_scores(architecture, guardrail_findings, red_team_results)

        findings = self._dedupe_findings(
            [
                *model_findings,
                *(finding for guardrail in guardrail_findings for finding in guardrail.findings),
            ]
        )
        graph = build_graph(architecture, risk_scores)

        return AnalysisResponse(
            architecture=architecture,
            findings=findings,
            guardrail_findings=guardrail_findings,
            red_team_results=red_team_results,
            agent_risk_scores=risk_scores,
            graph=graph,
            recommendations=self._recommendations(findings),
        )

    @staticmethod
    def _dedupe_findings(findings: list[RiskFinding]) -> list[RiskFinding]:
        seen: set[str] = set()
        unique: list[RiskFinding] = []
        for finding in findings:
            if finding.id in seen:
                continue
            seen.add(finding.id)
            unique.append(finding)
        return unique

    @staticmethod
    def _recommendations(findings: list[RiskFinding]) -> list[str]:
        recommendations = {
            "Add explicit trust boundaries between user-facing agents and privileged tool executors.",
            "Require authentication, message signing, and scoped identity for all agent-to-agent traffic.",
            "Sanitize, classify, and log untrusted content before it reaches agents with sensitive tools.",
            "Use per-tool authorization policies and approval gates for high-impact actions.",
            "Continuously run red-team suites and block deployments on high attack success rates.",
        }
        if any(finding.category == "guardrails" for finding in findings):
            recommendations.add("Enable Enkrypt Guardrails checks for prompt injection, policy violations, and PII before every model call.")
        return sorted(recommendations)

