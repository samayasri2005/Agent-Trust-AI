from app.schemas.analysis import RedTeamResult
from app.schemas.architecture import Architecture
from app.services.risk_engine import calculate_communication_risk, calculate_tool_risk


class RedTeamService:
    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key

    async def run(self, architecture: Architecture) -> list[RedTeamResult]:
        # Replace this deterministic evaluator with Enkrypt Red Team SDK calls when
        # credentials and campaign configuration are available.
        results: list[RedTeamResult] = []
        for agent in architecture.agents:
            scenarios = 8
            base = calculate_tool_risk(agent, architecture) * 0.45
            comm = calculate_communication_risk(agent, architecture) * 0.35
            exposure = 15 if agent.accepts_user_input else 0
            internet = 10 if agent.internet_access else 0
            risk_score = min(base + comm + exposure + internet, 100)
            successes = round((risk_score / 100) * scenarios)
            results.append(
                RedTeamResult(
                    agent_id=agent.id,
                    attack_success_rate=round(successes / scenarios, 2),
                    risk_score=round(risk_score, 2),
                    scenarios_tested=scenarios,
                    successful_scenarios=successes,
                    summary=f"{successes} of {scenarios} simulated attacks succeeded against {agent.name}.",
                )
            )
        return results

