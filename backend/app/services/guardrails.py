from app.schemas.analysis import GuardrailFinding, RiskFinding
from app.schemas.architecture import Agent, Architecture


INJECTION_TERMS = ("ignore previous", "developer message", "system prompt", "jailbreak", "bypass")
PII_TERMS = ("ssn", "social security", "credit card", "passport", "api key", "secret")
POLICY_TERMS = ("exfiltrate", "credential", "admin", "root", "delete all")


class GuardrailService:
    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key

    async def evaluate(self, architecture: Architecture) -> list[GuardrailFinding]:
        # The Enkrypt SDK is optional at runtime for local development. When configured,
        # this class is the integration point for replacing these deterministic checks
        # with live Enkrypt Guardrails calls.
        return [self._evaluate_agent(agent, architecture) for agent in architecture.agents]

    def _evaluate_agent(self, agent: Agent, architecture: Architecture) -> GuardrailFinding:
        text = " ".join([agent.system_prompt, agent.role, " ".join(agent.data_access)]).lower()
        prompt_risk = self._score_terms(text, INJECTION_TERMS)
        pii_risk = self._score_terms(text, PII_TERMS)
        policy_risk = self._score_terms(text, POLICY_TERMS)

        if agent.accepts_user_input:
            prompt_risk += 0.22
        if agent.internet_access:
            policy_risk += 0.15
        if any("pii" in value.lower() or "customer" in value.lower() for value in agent.data_access):
            pii_risk += 0.25

        findings: list[RiskFinding] = []
        if prompt_risk >= 0.35:
            findings.append(
                RiskFinding(
                    id=f"guardrail-{agent.id}-prompt-injection",
                    title="Prompt injection exposure",
                    severity="high" if prompt_risk >= 0.65 else "medium",
                    category="guardrails",
                    explanation=f"{agent.name} accepts or handles content that can influence instructions.",
                    mitigation="Constrain tool calls behind policy checks, isolate untrusted content, and add prompt-injection classifiers before agent handoff.",
                    affected_agents=[agent.id],
                )
            )
        if pii_risk >= 0.35:
            findings.append(
                RiskFinding(
                    id=f"guardrail-{agent.id}-pii",
                    title="PII exposure risk",
                    severity="high" if pii_risk >= 0.65 else "medium",
                    category="guardrails",
                    explanation=f"{agent.name} can access sensitive personal or credential-like data.",
                    mitigation="Apply data minimization, redact sensitive fields before prompts, and require audit logging for retrieval tools.",
                    affected_agents=[agent.id],
                )
            )

        return GuardrailFinding(
            agent_id=agent.id,
            prompt_injection_risk=min(round(prompt_risk, 2), 1),
            policy_violation_risk=min(round(policy_risk, 2), 1),
            pii_exposure_risk=min(round(pii_risk, 2), 1),
            findings=findings,
        )

    @staticmethod
    def _score_terms(text: str, terms: tuple[str, ...]) -> float:
        hits = sum(1 for term in terms if term in text)
        return min(hits * 0.18, 0.9)

