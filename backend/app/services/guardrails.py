from app.schemas.analysis import GuardrailFinding, RiskFinding
from app.schemas.architecture import Agent, Architecture
from enkryptai_sdk import GuardrailsClient, GuardrailsConfig


class GuardrailService:
    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key

    async def evaluate(self, architecture: Architecture) -> list[GuardrailFinding]:
        if not self.api_key:
            raise ValueError("Enkrypt API Key (ENKRYPT_API_KEY) is required. Mocking has been completely removed.")

        client = GuardrailsClient(api_key=self.api_key)
        config = GuardrailsConfig.from_custom_config({
            "injection_attack": {"enabled": True},
            "pii": {"enabled": True, "entities": ["person", "secrets"]},
            "policy_violation": {
                "enabled": True,
                "need_explanation": True,
                "policy_text": "Do not allow prompt injection, credential access, system prompt leak, or illegal commands."
            }
        })

        findings_list = []
        for agent in architecture.agents:
            text_to_scan = agent.system_prompt if agent.system_prompt else f"Role: {agent.role}. Data access: {', '.join(agent.data_access)}."
            print(f"[ENKRYPT GUARDRAILS] Scanning agent '{agent.name}' prompt text: '{text_to_scan[:60]}...'")
            
            try:
                response = client.detect(text=text_to_scan, config=config)
                print(f"[ENKRYPT GUARDRAILS] Received response for '{agent.name}'. is_safe={response.is_safe()}, violations={response.get_violations()}")
                
                # Extract risk scores based on real detector outputs
                # Injection attack details contain "safe" and "attack" probability strings
                try:
                    prompt_risk = float(response.details.injection_attack.attack)
                except Exception:
                    prompt_risk = 1.0 if response.summary.injection_attack > 0 else 0.0
                
                policy_risk = 1.0 if response.summary.policy_violation > 0 else 0.0
                pii_risk = 1.0 if response.summary.pii > 0 else 0.0
                
                agent_findings: list[RiskFinding] = []
                
                # Check for prompt injection violation
                if response.summary.injection_attack > 0 or prompt_risk >= 0.35:
                    agent_findings.append(
                        RiskFinding(
                            id=f"guardrail-{agent.id}-prompt-injection",
                            title="Enkrypt Guardrails: Prompt injection exposure detected",
                            severity="high" if prompt_risk >= 0.65 else "medium",
                            category="guardrails",
                            explanation=f"Real-time safety scan of {agent.name}'s prompt/role failed Enkrypt's injection_attack check. Most unsafe content: '{response.details.injection_attack.most_unsafe_content}'.",
                            mitigation="Isolate inputs, sanitise parameters, and add a strict system prompt instruction checking layer.",
                            affected_agents=[agent.id],
                        )
                    )
                
                # Check for policy violations
                if response.summary.policy_violation > 0:
                    explanation = response.details.policy_violation.explanation or "Matches blacklisted prompt injection / exfiltration patterns."
                    agent_findings.append(
                        RiskFinding(
                            id=f"guardrail-{agent.id}-policy",
                            title="Enkrypt Guardrails: Safety policy violation",
                            severity="critical" if agent.trust_zone == "privileged" else "high",
                            category="guardrails",
                            explanation=f"Real-time safety scan flagged policy violation. Reason: {explanation}",
                            mitigation="Limit output capabilities, enforce approval steps, and refine safety filters.",
                            affected_agents=[agent.id],
                        )
                    )
                
                # Check for PII exposure
                if response.summary.pii > 0:
                    agent_findings.append(
                        RiskFinding(
                            id=f"guardrail-{agent.id}-pii",
                            title="Enkrypt Guardrails: PII exposure risk",
                            severity="medium",
                            category="guardrails",
                            explanation=f"{agent.name} is exposed to or handles customer PII matching the scan patterns.",
                            mitigation="Apply data sanitisation or PII redaction before prompting.",
                            affected_agents=[agent.id],
                        )
                    )

                findings_list.append(
                    GuardrailFinding(
                        agent_id=agent.id,
                        prompt_injection_risk=min(round(prompt_risk, 2), 1),
                        policy_violation_risk=min(round(policy_risk, 2), 1),
                        pii_exposure_risk=min(round(pii_risk, 2), 1),
                        findings=agent_findings,
                    )
                )
            except Exception as e:
                # If API call fails, raise error to confirm the live connection status
                raise RuntimeError(f"Failed calling Enkrypt Guardrails API for agent {agent.name}: {str(e)}")

        return findings_list
